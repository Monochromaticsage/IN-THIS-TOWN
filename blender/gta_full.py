"""Full LOOP video: 'In this town, everyone's playing GTA 6. Except me.'
usage: python gta_full.py <shot_id> [--still f1 f2 ...]
The last shot (g42) pushes into Ruby's TV until the screen fills the frame; the first shot (g01) starts on
the identical screen and pulls back. With the narration's last line flowing into the first, the video loops.
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
bpy = K.bpy
R = math.radians
Z = 0.18
OUT = os.path.join(K.HERE, "out/gta")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
SEAM_LENS = 30
SEAM_FRAC = 0.9


class Ctx:
    def __init__(self, sid):
        i = [k for k, s in enumerate(T["shots"]) if s["id"] == sid][0]
        self.shot = T["shots"][i]
        self.g0 = round(self.shot["cut"] * K.FPS)
        self.g1 = round(self.shot["cut_end"] * K.FPS)
        self.n = self.g1 - self.g0
        self.words = [w for w in T["words"] if self.shot["cut"] - 0.01 <= w["start"] < self.shot["cut_end"]]

    def f(self, t):
        return max(1, int(round((t - self.shot["cut"]) * K.FPS)) + 1)

    def w(self, sub, k=0):
        m = [x for x in self.words if sub.lower() in x["w"].lower()]
        return self.f(m[min(k, len(m) - 1)]["start"]) if m else 1


# ------------------------------------------------------------------ helpers
def tilt(cam, frames_targets):
    tg = cam.constraints[0].target
    for f, loc in frames_targets:
        tg.location = loc
        tg.keyframe_insert("location", frame=f)


def move(cam, frames_locs):
    for f, loc in frames_locs:
        cam.location = loc
        cam.keyframe_insert("location", frame=f)


def cams(*pairs):
    """pairs: (frame, camera) — bind cameras with timeline markers."""
    sc = bpy.context.scene
    for f, c in pairs:
        mk = sc.timeline_markers.new("c", frame=f)
        mk.camera = c
    sc.camera = pairs[0][1]


def sun(v=None):
    K.SUN_FROM = v or (-7, 9, 11)


SOUTH = (-7, -9, 11)


def street(seed=3, span=(-21, 21), cars=(), skip=(), tv_windows=True, clouds=True):
    K.WIN = "#63c9ff" if tv_windows else None
    K.world("day"); K.ground()
    K.neighborhood(seed=seed, span=span, cars=cars, skip=set(skip), clouds=clouds)
    K.WIN = None


def park(seed=2):
    K.world("day"); K.ground()
    Q.playground(0, -8.0)
    rnd = random.Random(seed)
    for i in range(10):
        K.tree(-18 + i * 4 + rnd.uniform(-1, 1), -13 + rnd.uniform(-2, 2), 1.0 + rnd.uniform(0, 0.4), seed=i)
    for i in range(5):
        K.tree(-14 + i * 7, 7 + rnd.uniform(0, 3), 1.1, seed=i + 20)
    K.fence(-12, 12, -11.0)
    bm = K.mat(K.hexc("#a0683c"), 0.6)
    b = K.empty("bench", (-5.0, -5.5, 0))
    K.box("bseat", (2.0, 0.6, 0.1), (0, 0, 0.55), bm, 0.03, b)
    K.box("bback", (2.0, 0.1, 0.5), (0, 0.28, 0.9), bm, 0.03, b)
    for sx in (-0.8, 0.8):
        K.box("bleg", (0.1, 0.5, 0.55), (sx, 0, 0.27), K.mat(K.hexc("#495057"), 0.5), 0.01, b)
    K.backdrop()
    for k in range(5):
        K.cloud(-25 + k * 13, -60, 16 + (k % 2) * 3, 1.6, seed=k)


def hall_set():
    """Town hall faces +y (camera on the +y side, sun from +y)."""
    sun()
    K.world("day"); K.ground()
    K.box("plaza", (30, 14, 0.06), (0, 1.0, 0.03), K.mat(K.hexc("#dee2e6"), 0.7), 0)
    h = K.town_hall(0, -4.0)
    h.rotation_euler = (0, 0, math.pi)
    for x in (-10, 10):
        K.tree(x, -1.5, 1.2, seed=int(x))
    K.backdrop()


def stadium(crowd=24, cheer_f=None, ctl=True, scores=None, f1=200, faces=("determined", "smile", "shock"), sunv=SOUTH):
    sun(sunv)
    K.world("day")
    sun(); K.ground(color="#3fae35")
    Q.field(0, 0)
    st, fans = Q.stands(0, 15.0, 0, rows=4, length=26, crowd=crowd, f0=1, f1=f1, seed=3, cheer_f=cheer_f, ctl=ctl, faces=faces)
    Q.stands(-23.5, 0, R(-90), rows=3, length=18, crowd=0)
    if scores:
        Q.scoreboard(15, 16.5, 5.0, scores, w=6.0)
    K.backdrop()
    for k in range(4):
        K.cloud(-30 + k * 18, 60, 18 + (k % 2) * 4, 1.8, seed=k)
    return fans


def handheld(parent, loc):
    r = K.empty("hh", loc, parent)
    K.box("hhb", (0.8, 0.12, 0.42), (0, 0, 0), K.mat(K.hexc("#2b2d33"), 0.4), 0.06, r)
    K.prim("plane", "hhs", (0, -0.065, 0), (0.24, 0.135, 1), Q.emit_img(os.path.join(K.TEX, "game_bg.png"), 1.3), r,
           rot=(R(90), 0, 0), size=2)
    return r


def gamer_team(y=0.0, xs=(-2.4, -0.8, 0.8, 2.4), rot=0, faces=("determined", "nervous", "shock", "smile"), ctl=True, f1=200):
    specs = [("baker", P.CROWD[0], dict(extra=(Q.baker_hat,), **Q.BAKER)), ("mail", None, dict(extra=(Q.mail_bag,), **Q.MAILMAN)),
             ("gran", P.GRANNY, {}), ("friend", Q.FRIEND, {})]
    out = []
    for i, ((nm, sp, kw), x) in enumerate(zip(specs, xs)):
        d = dict(sp or {})
        d.update(kw)
        c = P.char(nm, (x, y, 0), rot, d, face=faces[i % len(faces)], scale=0.95 if nm == "gran" else 1.0)
        if ctl:
            Q.game_pose(c, 1, f1)
        out.append(c)
    return out


def rivals(n=5, x0=3.0, y0=0.0, rot=-90, face="happy", spacing=1.3, seed=1):
    out = []
    for i in range(n):
        h, hc = Q.RIVAL_HAIR[i % len(Q.RIVAL_HAIR)]
        c = P.char(f"riv{i}", (x0 + (i % 2) * 1.1, y0 + (i - n / 2 + 0.5) * spacing, 0), rot, Q.RIVAL, hair=h, hair_color=hc, face=face)
        out.append(c)
    return out


def ruby(loc, rot=180, face="happy", **kw):
    return P.char("ruby", loc, rot, P.RUBY, face=face, **kw)


def family_room(phase0, n, couch="#f783ac", wall="#e7f5ff"):
    t = Q.couch_tv_room(wall=wall, couch=couch, phase0=phase0, f0=1, f1=n + 2)
    fam = []
    for i, (x, sp, sc, fc) in enumerate(((-1.0, P.CROWD[0], 1.0, "determined"), (0.0, P.CROWD[4], 0.8, "shock"),
                                         (1.0, P.CROWD[6], 1.0, "determined"))):
        c = P.char(f"fam{i}", (x, -1.0, 0.05), 180, sp, face=fc, scale=sc)
        Q.sit(c, 1, hipz=-0.27 if sc == 1.0 else -0.2)
        Q.game_pose(c, 1, n + 2)
        fam.append(c)
    return t, fam


# ===================================================================== SHOTS
def g01(C):
    t, fam = family_room(phase0=-1, n=C.n)
    a, tg = Q.screen_pose(t, SEAM_FRAC, SEAM_LENS)
    m = 40
    c1 = K.camera(1, m, a, (0.3, -4.2, 3.6), tg, (0, 3.0, 1.2), lens=SEAM_LENS)
    c2 = K.camera(m, C.n, (2.2, 2.7, 2.45), (1.9, 2.4, 2.4), (0, -1.0, 1.45), lens=24)
    cams((1, c1), (m + 1, c2))


def g02(C):
    street(seed=3)
    r = ruby((0, -4.8, Z), 180, face="happy")
    r.idle(1, C.n, amp=3)
    r.wave(4, C.n, arm="L")
    r.key(1, legR=0)
    Q.soccer_ball((0.3, -4.35, Z + 0.22))
    K.camera(1, C.n, (0.25, -1.5, 2.0), (0.25, -1.9, 2.0), (0, -4.8, 1.9), lens=28, dof=2.6)


def g03(C):
    street(seed=4)
    r = ruby((0, -4.8, Z), 180, face="happy")
    r.idle(1, C.n, amp=2)
    b = Q.soccer_ball((0.25, -4.35, Z + 0.25))
    hs = [C.w("Huss", k) for k in range(3)]
    keys = [(1, (0.25, -4.35, Z + 0.25))]
    for k, f in enumerate(hs):
        Q.kick(r, f, leg="R", amt=-55, wind=15)
        keys.append((f, (0.25, -4.35, Z + 0.45)))
        top = hs[k + 1] if k + 1 < len(hs) else min(C.n, f + 16)
        keys.append(((f + top) // 2, (0.25 + 0.05 * k, -4.3, Z + 2.0)))
        if k + 1 == len(hs):
            keys.append((min(C.n + 6, f + 18), (0.3, -4.3, Z + 0.45)))
    Q.ball_path(b, keys, spin=1080)
    r.face_seq([(0, "happy"), (hs[1], "determined")])
    K.camera(1, C.n, (0.7, -1.8, 1.05), (0.6, -2.1, 1.1), (0.1, -4.6, 1.45), lens=24)


def g04(C):
    Q.bakery(burnt_f=1, oven_x=0.9)
    tv = Q.tv(-1.7, 0.45, math.pi, cabinet=False, w=1.0, z=1.45, f1=C.n + 2)
    K.box("tvst", (0.3, 0.2, 0.12), (-1.7, 0.45, 1.2), K.mat(K.hexc("#15161a"), 0.4), 0.02)
    bk = P.char("baker", (-1.7, 1.6, 0), 0, dict(extra=(Q.baker_hat,), **Q.BAKER), face="determined")
    Q.game_pose(bk, 1, C.n, up=0.35)
    K.point_light((-1.7, 0.9, 1.9), "#6cc6ff", 120, 0.4)
    K.camera(1, C.n, (-1.0, -3.4, 2.15), (-1.15, -2.9, 2.1), (-1.25, 1.4, 1.8), lens=24)


def g05(C):
    ov = Q.bakery(burnt_f=1, oven_x=0.9)
    fl = K.point_light((0.9, 1.9, 1.3), "#ff7b22", 90, 0.5)
    for f in range(1, C.n + 1, 3):
        fl.data.energy = 60 + (f * 37 % 50)
        fl.data.keyframe_insert("energy", frame=f)
    Q.smoke((0.9, 2.5, 2.3), 1, C.n + 30, n=10, color="#2b2d33", spread=0.4, rise=1.6, seed=7)
    K.camera(1, C.n, (1.3, -1.2, 1.8), (1.2, -0.7, 1.75), (0.9, 3.0, 1.75), lens=26)


def g06(C):
    street(seed=5)
    mm = P.char("mail", (0.0, -3.95, Z), 180, dict(extra=(Q.mail_bag,), **Q.MAILMAN), face="determined")
    Q.sit(mm, 1, hipz=-0.68, legs=-75)
    mm.key(1, armL=-62, armR=-62, armLz=22, armRz=22, headx=10)
    for f in range(1, C.n, 3):
        mm.key(f, armL=-62 + (3 if f % 2 else -3), armR=-62 - (3 if f % 2 else -3), armLz=22, armRz=22)
    handheld(mm.hip, (0, -0.72, 0.52))
    for i in range(5):
        Q.envelope((0.9 + i * 0.18, -3.75 + (i % 2) * 0.12, Z + 0.02), s=1.0).rotation_euler = (R(90), 0, R(i * 23))
    K.camera(1, C.n, (0.9, -0.9, 1.05), (0.7, -1.3, 1.05), (0.0, -4.0, 1.05), lens=24, dof=3.0)


def g07(C):
    street(seed=6)
    mb = K.empty("mbox", (1.0, -6.3, Z))
    K.box("mbp", (0.1, 0.1, 1.1), (0, 0, 0.55), K.mat(K.hexc("#6b4226"), 0.7), 0.01, mb)
    K.box("mbb", (0.5, 0.7, 0.42), (0, 0, 1.25), K.mat(K.hexc("#1c7ed6"), 0.4), 0.08, mb)
    K.box("mbflag", (0.04, 0.3, 0.08), (0.27, 0.1, 1.15), K.mat(K.hexc("#e03131"), 0.5), 0.01, mb)
    K.prim("plane", "web", (0.0, -0.36, 1.25), (0.2, 0.2, 1), K.mat(K.hexc("#f1f3f5"), 0.5), mb, rot=(R(90), 0, 0), size=2)
    Q.letters_wind(1, C.n, n=7, y=-6.2, seed=4, x0=-6, x1=7)
    K.camera(1, C.n, (2.7, -3.2, 1.25), (2.5, -3.4, 1.3), (0.9, -6.3, 1.3), lens=26)


def granny_room(n):
    K.world("indoor")
    K.room(w=10, d=8, h=4, wall="#fff4e6", floor="#b07a50", back_window=True)
    Q.armchair(0, 0.6, 0, "#c2255c")
    K.calendar(1.25, 3.82, 2.5, "TUESDAY")
    K.table(-1.6, 0.6, w=0.8, d=0.8, h=0.8, color="#8b5a2b")
    K.yarn(-1.6, 0.6, 0.95)
    cat = K.cat("cat", (1.4, -0.5, 0), rot=R(-20), color="#adb5bd", scale=0.5)
    K.frame_pic(-2.4, 3.83, 2.5, 1.0, 0.8)
    gl = K.point_light((0.0, -2.4, 1.6), "#6cc6ff", 220, 0.6)
    g = P.char("gran", (0, 0.55, 0.12), 0, P.GRANNY, face="shock", scale=0.95)
    Q.sit(g, 1, hipz=-0.3)
    Q.game_pose(g, 1, n + 2)
    return g


def g08(C):
    g = granny_room(C.n)
    K.camera(1, C.n, (0.5, -3.3, 1.95), (0.25, -2.75, 1.85), (0, 0.55, 1.4), lens=26)


def g09(C):
    g = granny_room(C.n)
    K.camera(1, C.n, (0.45, -1.25, 1.95), (0.38, -0.95, 1.95), (0.25, 0.55, 1.85), lens=32, dof=2.4)


def g10(C):
    street(seed=7, span=(-28, 28))
    tw = K.prim("ico", "tumble", (-7, -1.2, 0.45), (0.4, 0.4, 0.4), K.mat(K.hexc("#a8763e"), 0.9), subdivisions=1)
    wf = tw.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.06
    Q.ball_path(tw, [(1, (-7, -1.2, 0.45)), (C.n // 2, (-1.5, -1.0, 0.75)), (C.n, (4.5, -0.9, 0.45))], spin=900)
    K.camera(1, C.n, (0, 4.6, 4.2), (0, 4.2, 3.9), (0, -3.5, 0.9), lens=20)


def g11(C):
    park()
    K.camera(1, C.n, (0.5, 3.5, 2.3), (0.2, 2.9, 2.2), (0.0, -7.5, 1.3), lens=22)


def g12(C):
    park()
    r = ruby((0, -3.0, 0), 180, face="smile")
    r.idle(1, C.n, amp=3)
    fb = C.w("ball")
    r.key(1, head=0); r.key(12, head=-25); r.key(22, head=25); r.key(fb, head=0)
    r.face_seq([(0, "smile"), (fb, "happy")])
    Q.soccer_ball((0.35, -2.5, 0.22))
    r.key(fb - 2, legR=0); r.key(fb + 4, legR=-25)
    K.camera(1, C.n, (0.3, 1.0, 1.7), (0.3, 0.5, 1.65), (0, -3.0, 1.4), lens=26, dof=3.0)


def wall_set():
    park()
    Q.brick_wall(0, -7.2, w=7, h=3.2)
    sg = P.sign_board(2.6, -6.6, ["KICKS:", "500"], rot=math.pi * 0.85, color="#2b2f3a", w=1.2, h=1.1, z=0, size=0.24)
    K.box("bag", (0.6, 0.35, 0.7), (-2.0, -5.6, 0.35), K.mat(K.hexc("#7048e8"), 0.6), 0.1)


def g13(C):
    wall_set()
    r = ruby((-0.3, -4.6, 0), 0, face="determined")
    b = Q.soccer_ball((-0.05, -5.0, 0.22))
    keys, f = [], 1
    while f <= C.n + 10:
        keys.append((f, (-0.05, -5.0, 0.22)))
        keys.append((f + 5, (-0.05, -6.7, 0.6)))
        Q.kick(r, f + 1, leg="R", amt=-50, wind=20)
        f += 10
    Q.ball_path(b, keys, spin=1400)
    K.camera(1, C.n, (4.6, -3.6, 1.6), (4.3, -3.9, 1.6), (0.0, -5.6, 1.2), lens=24)


def g14(C):
    wall_set()
    r = ruby((-0.3, -4.6, 0), 0, face="determined")
    b = Q.soccer_ball((-0.05, -5.0, 0.22))
    hs = [C.w("Huss", k) for k in range(3)]
    keys = [(1, (-0.05, -5.0, 0.22))]
    for f in hs:
        keys += [(f, (-0.05, -5.0, 0.22)), (f + 5, (-0.05, -6.7, 0.7)), (f + 11, (-0.05, -5.0, 0.22))]
        Q.kick(r, f + 1, leg="R", amt=-60, wind=25)
    Q.ball_path(b, sorted(set(keys)), spin=1400)
    K.camera(1, C.n, (2.3, -3.5, 0.55), (2.2, -3.6, 0.55), (-0.1, -5.4, 0.6), lens=24)


def g15(C):
    t = Q.couch_tv_room(wall="#e3fafc", couch="#ffa94d", phase0=0, f0=1, f1=C.n + 2)
    fr = P.char("friend", (-0.6, -1.0, 0.05), 180, Q.FRIEND, face="happy")
    Q.sit(fr, 1)
    Q.game_pose(fr, 1, C.n)
    fr.key(1, head=0); fr.key(10, head=-35); fr.key(C.w("drive") - 2, head=-35); fr.key(C.w("drive") + 6, head=0)
    r = ruby((2.6, -0.4, 0), -100, face="smile")
    r.idle(1, C.n, amp=3)
    Q.soccer_ball((2.9, -0.0, 0.22))
    m = C.w("drive") - 3
    c1 = K.camera(1, m, (1.6, 2.3, 1.85), (1.4, 2.1, 1.85), (-0.2, -1.0, 1.5), lens=24)
    c2 = K.camera(m, C.n, (1.0, -2.8, 2.3), (0.8, -2.3, 2.2), (0, 3.0, 1.45), lens=30)
    cams((1, c1), (m, c2))


def g16(C):
    street(seed=8, span=(-28, 28))
    fsc = C.w("soccer")
    fsp = C.w("sports") - 2
    r = ruby((0, -4.8, Z), 180, face="smile")
    r.idle(1, fsp - 2, amp=3)
    r.key(1, armR=0, armRz=4); r.key(fsc - 6, armR=0, armRz=4); r.key(fsc, armR=-150, armRz=30); r.key(fsc + 8, armR=0, armRz=4)
    sg = r.sunglasses()
    for o in [sg] + list(sg.children) + [x for x in r.neck.children if "_sgl" in x.name]:
        K.vis(o, fsc, None)
    r.face_seq([(0, "smile"), (fsc + 2, "sly")])
    r.key(fsp - 1, x=0, y=-4.8, rot=180)
    r.walk(fsp, fsp + 30, (-6, -4.6), (6, -4.6), step=3, swing=65)
    Q.speed_lines(r.root, fsp, fsp + 32, n=10)
    c1 = K.camera(1, fsp - 1, (0.2, -2.5, 2.25), (0.2, -2.8, 2.25), (0, -4.8, 2.2), lens=30, dof=2.0)
    c2 = K.camera(fsp, C.n, (0.0, -1.6, 0.9), (0.0, -1.6, 0.9), (0.0, -4.8, 1.3), lens=18)
    cams((1, c1), (fsp, c2))


def mayor_at_hall(face="happy"):
    hall_set()
    my = P.char("mayor", (0, -2.2, 0), 180, P.MAYOR, face=face)
    return my


def g17(C):
    my = mayor_at_hall("smile")
    my.idle(1, C.n, amp=2)
    fl = int(C.n * 0.72)
    e = Q.envelope((5.0, -0.5, 9.0), s=1.6)
    for f, loc, rt in ((1, (5.0, -0.5, 9.0), (0.3, 1.0, 0.2)), (fl // 2, (1.5, -1.0, 4.5), (2.0, 3.5, 1.0)),
                       (fl, (-0.5, -1.62, 1.72), (0, 0, math.pi))):
        e.location = loc; e.rotation_euler = rt
        e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_euler", frame=f)
    my.key(fl - 6, armR=0, armRz=4); my.key(fl, armR=-80, armRz=0)
    my.face_seq([(0, "smile"), (fl, "shock")])
    K.camera(1, C.n, (-0.5, 1.9, 1.9), (-0.4, 1.3, 1.95), (0.4, -2.2, 2.6), (0, -2.2, 2.1), lens=26)


def letter_set(face="shock"):
    my = mayor_at_hall(face)
    my.key(1, armL=-75, armR=-75, armLz=10, armRz=10)
    lt = Q.letter_sheet((0, -1.3, 1.6), rot=(R(90), 0, math.pi), s=0.55)
    return my, lt


def g18(C):
    my, lt = letter_set()
    K.camera(1, C.n, (0, -0.25, 1.74), (0, -0.4, 1.73), (0, -1.3, 1.72), lens=35, dof=3.0)


def g19(C):
    my, lt = letter_set()
    ff = C.w("Forever")
    c1 = K.camera(1, ff, (0, -0.3, 1.52), (0, -0.45, 1.51), (0, -1.3, 1.5), lens=35, dof=3.0)
    c2 = K.camera(ff, C.n, (0.0, 1.6, 2.6), (0.0, 0.4, 2.55), (0, -2.2, 2.45), lens=30)
    K.shake(c2, ff, C.n, amp=0.03)
    cams((1, c1), (ff, c2))


def g20(C):
    street(seed=9)
    rnd = random.Random(3)
    for i in range(6):
        x = -4.0 + i * 1.6
        c = P.char(f"p{i}", (x, -8.0, Z), 180, P.CROWD[i], face=rnd.choice(["shock", "determined"]))
        c.walk(1 + i % 3, C.n, (x, -8.0 - (i % 2) * 0.6), (x * 0.6, -3.6), step=5, swing=55)
    K.camera(1, C.n, (0.0, 0.6, 1.6), (0.0, 0.3, 1.6), (0.0, -6.0, 1.7), lens=20)


def g21(C):
    hall_set()
    K.podium(0, -2.2).rotation_euler = (0, 0, math.pi)
    my = P.char("mayor", (0, -2.9, 0.5), 180, P.MAYOR, face="determined")
    K.box("riser", (2.4, 1.6, 0.5), (0, -3.0, 0.25), K.mat(K.hexc("#adb5bd"), 0.6), 0.04)
    team = gamer_team(y=-0.2, rot=180, f1=C.n + 2)
    fp = [C.w("four") + k * 7 for k in range(4)]
    my.key(1, armR=0, armRz=4)
    for k, f in enumerate(fp):
        my.key(f, armR=-95, armRz=-30 + k * 20)
    K.camera(1, C.n, (-0.3, 5.0, 2.5), (-0.2, 4.3, 2.4), (0, -1.2, 2.0), lens=24)


def g22(C):
    hall_set()
    team = gamer_team(y=-0.2, rot=180, f1=C.n + 2)
    r = ruby((-4.6, -0.2, 0), 90, face="happy")
    r.walk(1, 14, (-5.4, -0.2), (-3.9, -0.2), step=4, swing=40)
    r.key(15, rot=180); r.key(18, hipz=0.25, armL=170, armR=170, armLz=-15, armRz=-15); r.key(24, hipz=0)
    Q.soccer_ball((-4.3, 0.3, 0.22))
    K.camera(1, C.n, (-3.5, 3.6, 1.9), (-3.4, 3.4, 1.9), (-3.3, -0.2, 1.6), lens=28)


def training_set():
    sun(SOUTH)
    K.world("day")
    sun(); K.ground(color="#4ec23a")
    for i in range(6):
        Q.cone(-5 + i * 2, -2.0, "#ff922b")
    Q.goal(9, 0, 0)
    K.backdrop()
    P.sign_board(-6.5, 1.8, ["TRAINING", "DAY 1"], rot=math.pi * 0.05, color="#2b8a3e", w=1.8, h=1.2, z=0, size=0.26)


def g23(C):
    training_set()
    team = gamer_team(y=0.5, xs=(-3.0, -1.2, 0.6, 2.4), rot=0, f1=C.n + 2)
    for c in team:
        Q.sit(c, 1, hipz=-0.55)
    r = ruby((0, -3.4, 0), 180, face="determined")
    r.idle(1, C.n, amp=3)
    b = Q.soccer_ball((0.3, -3.0, 0.22))
    K.camera(1, C.n, (-1.0, -11.5, 4.6), (-0.4, -10.4, 4.2), (0, -0.6, 0.6), lens=24)


def g24(C):
    training_set()
    team = gamer_team(y=2.6, xs=(-3.0, -1.2, 0.6, 2.4), rot=0, f1=C.n + 2)
    for c in team:
        Q.sit(c, 1, hipz=-0.55)
    fr = C.w("run")
    r = ruby((0, 0, 0), 0, face="determined")
    r.idle(1, fr - 4, amp=3)
    r.key(fr - 3, armL=0, armR=0, hipz=0); r.key(fr, armL=160, armR=160, armLz=-25, armRz=-25, hipz=0.25); r.key(fr + 6, hipz=0.05)
    for c in team:
        c.face_seq([(0, "smile"), (fr + 2, "shock")])
    cam = K.camera(1, C.n, (0.3, -2.6, 1.95), (0.25, -2.2, 1.95), (0, 0.0, 1.95), lens=28, dof=2.6)
    K.shake(cam, fr, fr + 10, amp=0.05)


def g25(C):
    training_set()
    team = gamer_team(y=0.0, faces=("worried", "nervous", "worried", "nervous"), f1=C.n + 2)
    for k, c in enumerate(team):
        c.key(1, headx=18, head=0)
        c.key(20 + k * 5, headx=22, head=(15 if k % 2 else -15))
        c.key(C.n, headx=18, head=0)
    gr = team[2]
    gr.key(30, armL=-100, armR=-100, armLz=22, armRz=22)
    cam = K.camera(1, C.n, (-2.4, -3.2, 1.5), (2.4, -3.2, 1.5), (-2.4, 0.0, 1.45), (2.4, 0.0, 1.45), lens=28)
    K._linear(cam); K._linear(cam.constraints[0].target)


def g26(C):
    stadium(crowd=24, f1=C.n + 2)
    team = gamer_team(y=-2.0, xs=(-2.0, -2.0, -2.0, -2.0), ctl=False)
    for k, c in enumerate(team):
        c.root.location = (-2.0, -3.0 + k * 1.3, 0)
        c.root.rotation_euler = (0, 0, R(90))
    r = ruby((-2.0, 2.2, 0), 90, face="determined")
    rv = rivals(5, x0=2.0, y0=0.0, rot=-90, face="sly")
    Q.soccer_ball((0, 0, 0.22))
    K.camera(1, C.n, (-17, -21, 8.0), (-14, -19, 11.0), (0, 0, 0.5), lens=20)


def g27(C):
    fans = stadium(crowd=24, f1=C.n + 2, faces=("determined", "shock"))
    cam = K.camera(1, C.n, (-7.5, 9.6, 2.6), (7.5, 9.6, 2.6), (-7.5, 15.5, 2.3), (7.5, 15.5, 2.3), lens=26)
    K._linear(cam); K._linear(cam.constraints[0].target)


def g28(C):
    stadium(crowd=16, f1=C.n + 2)
    rv = rivals(5, x0=3.0, y0=0.0, rot=-90, face="happy")
    for k, c in enumerate(rv):
        for f in range(1 + k, C.n + 1, 8):
            c.key(f, hipz=0.08, armL=-40, armR=-40, armLz=30, armRz=30, headx=-12, lean=-8)
            c.key(f + 4, hipz=0.0, armL=-30, armR=-30, armLz=30, armRz=30, headx=-4, lean=0)
    rv[2].key(10, armR=-95, armRz=0)
    K.camera(1, C.n, (-1.6, -1.6, 1.75), (-1.2, -1.3, 1.7), (3.4, 0.0, 1.6), lens=26)


def g29(C):
    stadium(crowd=12, f1=C.n + 2)
    g = P.char("gran", (0, 0, 0), 20, P.GRANNY, face="determined", scale=0.95)
    g.key(1, armR=-95, armRz=8, armL=0, armLz=4)
    Q.controller(g.arms[1], (0, -0.05, -0.85))
    fp = C.w("pause")
    g.key(fp, armR=-95, armRz=8); g.key(fp + 3, armR=-100, armRz=8); g.key(fp + 6, armR=-95, armRz=8)
    rv = P.char("riv0", (6, -2.5, 0), -90, Q.RIVAL, hair="boy", hair_color="#1b1b1b", face="happy")
    rv.walk(1, C.n, (6, -2.5), (-6, -2.5), step=5, swing=55)
    b = Q.soccer_ball((5.4, -2.5, 0.22))
    Q.ball_path(b, [(1, (5.4, -2.5, 0.22)), (C.n, (-6.6, -2.5, 0.22))], spin=-1500)
    K.camera(1, C.n, (0.6, -4.0, 1.6), (0.5, -3.7, 1.6), (0, 0, 1.5), lens=24)


def g30(C):
    stadium(crowd=12, f1=C.n + 2)
    fr = C.w("respawn")
    lay = P.char("baker", (0, 0, 0.25), 0, dict(extra=(Q.baker_hat,), **Q.BAKER), face="worried")
    lay.root.rotation_euler = (R(-90), 0, R(15))
    K.vis(lay.root, None, fr)
    for o in lay.root.children_recursive:
        K.vis(o, None, fr)
    up = P.char("baker2", (0.5, 0.6, 0), 10, dict(extra=(Q.baker_hat,), **Q.BAKER), face="happy")
    for o in [up.root] + list(up.root.children_recursive):
        K.vis(o, fr + 2, None)
    up.key(fr + 2, hipz=0.4, armL=150, armR=150, armLz=-20, armRz=-20); up.key(fr + 8, hipz=0, armL=40, armR=40, armLz=40, armRz=40)
    P.flash((0.5, 0.3, 1.5), fr + 1, size=2.5, color="#ffe066")
    K.camera(1, C.n, (0.6, -4.2, 2.4), (0.5, -3.8, 2.3), (0.2, 0.2, 0.9), lens=26)


def g31(C):
    stadium(crowd=12, f1=C.n + 2)
    mm = P.char("mail", (0, 0, 0), 0, dict(extra=(Q.mail_bag,), **Q.MAILMAN), face="worried")
    Q.game_pose(mm, 1, 20, jitter=False)
    mm.key(1, head=0); mm.key(12, head=-40); mm.key(24, head=40); mm.key(36, head=0)
    mm.key(30, armL=-30, armR=-30, armLz=-60, armRz=-60, hipz=0.05); mm.key(C.n, armL=-30, armR=-30, armLz=-60, armRz=-60)
    rv = P.char("riv1", (-6, 2.5, 0), 90, Q.RIVAL, hair="cap", hair_color="#3b2314", face="sly")
    rv.walk(1, C.n, (-6, 2.5), (6, 2.5), step=5, swing=55)
    K.camera(1, C.n, (0.35, -2.9, 1.95), (0.3, -2.6, 1.95), (0, 0, 1.8), lens=28, dof=3.0)


def g32(C):
    stadium(crowd=16, f1=C.n + 2, scores=[(1, "0", "2"), (C.w("three"), "0", "3")])
    K.camera(1, C.n, (12.0, 8.0, 4.4), (12.6, 9.5, 4.8), (15, 16.5, 5.0), lens=30)


def g33(C):
    stadium(crowd=12, f1=C.n + 2)
    r = ruby((0, 0, 0), 0, face="determined")
    r.idle(1, C.n, amp=2)
    b = Q.soccer_ball((0.25, -0.5, 0.22))
    ft = C.w("took")
    r.key(1, legR=0); r.key(ft, legR=0); r.key(ft + 4, legR=-30)
    K.camera(1, C.n, (0.6, -1.9, 0.6), (0.55, -1.7, 0.62), (0.1, 0.0, 1.15), lens=20)


def g34(C):
    stadium(crowd=12, f1=C.n + 2)
    x0, x1 = -7.0, 6.0
    r = ruby((x0, 0, 0), 90, face="determined")
    r.run(1, C.n, (x0, 0), (x1, 0))
    b = Q.soccer_ball((x0 + 0.6, 0, 0.22))
    keys = []
    for f in range(1, C.n + 6, 5):
        t = (f - 1) / max(C.n - 1, 1)
        x = x0 + (x1 - x0) * t + 0.7
        keys.append((f, (x, 0.1 * math.sin(f), 0.22 + (0.12 if (f // 5) % 2 else 0))))
    Q.ball_path(b, keys, spin=2200)
    for k, x in enumerate((-3.0, 0.5, 3.8)):
        rv = P.char(f"riv{k}", (x, 0.9 if k % 2 else -0.9, 0), -90, Q.RIVAL, hair=Q.RIVAL_HAIR[k][0], hair_color=Q.RIVAL_HAIR[k][1],
                    face="shock")
        fpass = int(1 + (x - x0) / (x1 - x0) * (C.n - 1))
        rv.key(1, rot=-90, lean=0); rv.key(fpass, rot=-90, lean=0); rv.key(fpass + 6, rot=150, lean=35, hipz=-0.3)
    cam = K.camera(1, C.n, (x0 + 1.5, -5.0, 1.6), (x1 + 1.5, -5.0, 1.6), (x0 + 1.5, 0, 1.1), (x1 + 1.5, 0, 1.1), lens=24)
    K._linear(cam); K._linear(cam.constraints[0].target)


def g35(C):
    stadium(crowd=12, f1=C.n + 2, sunv=(9, -6, 11))
    kp = P.char("keeper", (18.4, 0, 0), -90, Q.RIVAL, hair="cap", hair_color="#3b2314", face="shock")
    r = ruby((12.0, -0.5, 0), 90, face="determined")
    fs = [C.w("One"), C.w("Two"), C.w("Three")]
    tgts = [(20.4, -2.0, 1.6), (20.4, 2.1, 0.6), (20.4, 0.6, 2.0)]
    for k, (f, tg) in enumerate(zip(fs, tgts)):
        b = Q.soccer_ball((12.6, -0.5, 0.22))
        Q.ball_path(b, [(1, (12.6, -0.5, 0.22)), (max(2, f - 8), (12.6, -0.5, 0.22)), (f, tg), (f + 6, (21.3, tg[1], 0.3))], spin=1500)
        for o in [b] + list(b.children):
            K.vis(o, max(1, f - 8) if k else 1, (fs[k + 1] - 8) if k + 1 < len(fs) else None)
        Q.kick(r, f - 7, leg="R", amt=-80, wind=35)
        side = -1 if tg[1] < 0 else 1
        kp.key(f - 5, x=18.4, y=0.0, hipz=0, armL=20, armR=20, armLz=30, armRz=30)
        kp.key(f + 1, x=18.4, y=side * 0.9, hipz=0.45, armL=170, armR=170, armLz=-20, armRz=-20)
        kp.key(f + 8, x=18.4, y=side * 1.0, hipz=0.0, armL=60, armR=60, armLz=20, armRz=20)
    K.camera(1, C.n, (21.4, 1.7, 1.0), (21.4, 1.6, 1.05), (12.5, -0.3, 1.0), lens=22)


def g36(C):
    stadium(crowd=12, f1=C.n + 2, scores=[(1, "3", "3")])
    m = C.w("One")
    fk = C.w("Huss")
    K.box("clkb", (2.6, 0.2, 0.9), (15, 16.4, 6.9), K.mat(K.hexc("#1b1d22"), 0.5), 0.04)
    clock = K.text("00:01", (15, 16.27, 6.85), 0.7, K.mat(K.hexc("#ff4040"), 0.4, emit=2.0), extrude=0)
    r = ruby((12.0, 0, 0), 90, face="determined")
    r.key(1, legR=0); r.key(fk - 8, legR=40, armL=-40, armR=40); r.key(fk, legR=-95, armL=40, armR=-40); r.key(fk + 8, legR=-20, armL=0, armR=0)
    b = Q.soccer_ball((12.55, 0, 0.22))
    Q.ball_path(b, [(1, (12.55, 0, 0.22)), (fk, (12.55, 0, 0.22)), (fk + 10, (20.3, 0.9, 1.9)), (C.n + 4, (21.2, 1.0, 0.4))], spin=1800)
    P.flash((12.6, 0, 0.4), fk, size=1.2, color="#ffffff")
    c1 = K.camera(1, m, (12.0, 9.0, 4.6), (12.5, 10.0, 4.9), (15, 16.5, 5.4), lens=30)
    c2 = K.camera(m, C.n, (10.2, -1.9, 0.55), (10.4, -1.8, 0.6), (14.0, 0.0, 1.0), lens=20)
    cams((1, c1), (m, c2))


def g37(C):
    fans = stadium(crowd=24, cheer_f=1, ctl=False, f1=C.n + 2, faces=("happy",))
    Q.confetti((0, 12.0, 0.5), 1, C.n, n=70, area=8, top=9)
    K.camera(1, C.n, (0, 9.2, 3.0), (0, 9.6, 3.1), (0, 15.5, 3.0), lens=24)


def g38(C):
    stadium(crowd=16, cheer_f=1, ctl=False, f1=C.n + 2, faces=("happy",))
    fg = C.w("Grandma")
    team = gamer_team(y=0.0, xs=(-2.6, -1.3, 1.3, 2.6), faces=("happy", "happy", "sad", "happy"), ctl=False)
    r = ruby((0, 0.2, 0), 0, face="happy")
    for k, c in enumerate([r] + [t for i, t in enumerate(team) if i != 2]):
        for f in range(1 + k * 2, C.n + 1, 12):
            c.key(f, hipz=0.3, armL=170, armR=170, armLz=-15, armRz=-15)
            c.key(f + 6, hipz=0.0, armL=150, armR=150, armLz=-10, armRz=-10)
    g = team[2]
    g.key(1, armL=-95, armR=-95, armLz=26, armRz=26, headx=14)
    Q.controller(g.hip, (0, -0.68, 0.88))
    Q.tears(g, fg, C.n + 2, every=5)
    Q.confetti((0, 0, 0.1), 1, C.n, n=60, area=5, top=7, seed=5)
    c1 = K.camera(1, fg, (0.3, -6.0, 2.2), (0.2, -5.4, 2.1), (0, 0, 1.6), lens=24)
    c2 = K.camera(fg, C.n, (1.0, -1.9, 2.0), (1.0, -1.7, 2.0), (1.3, 0, 1.95), lens=32, dof=2.0)
    cams((1, c1), (fg, c2))


def g39(C):
    street(seed=10, span=(-28, 28), tv_windows=False)
    m = C.n // 2
    rnd = random.Random(8)
    spots = [(-4.5, -4.6, P.CROWD[0]), (-2.0, -1.2, P.CROWD[4]), (1.2, -4.8, P.CROWD[1]), (3.8, -1.6, P.CROWD[5]),
             (-6.5, 1.5, P.CROWD[2]), (6.0, 1.0, P.CROWD[3])]
    for i, (x, y, sp) in enumerate(spots):
        z = Z if abs(y) > 3.4 else 0.04
        c = P.char(f"pl{i}", (x, y, z), rnd.choice([150, 180, 210]), sp, face="happy", scale=rnd.choice([0.8, 1.0]))
        b = Q.soccer_ball((x + 0.1, y + 0.45, z + 0.22))
        keys = []
        for f in range(1 + i, C.n + 12, 14):
            keys += [(f, (x + 0.1, y + 0.45, z + 0.3)), (f + 7, (x + 0.1, y + 0.45, z + 1.6 + 0.3 * (i % 2)))]
            Q.kick(c, f + 1, leg="R", amt=-50, wind=15)
        Q.ball_path(b, keys, spin=900)
    bk = P.char("baker", (0.4, 2.2, 0.04), 200, dict(extra=(Q.baker_hat,), **Q.BAKER), face="happy")
    hb = Q.soccer_ball((0.4, 2.2, 3.4))
    Q.ball_path(hb, [(f, (0.4, 2.3, 3.0 if (f // 8) % 2 else 4.2)) for f in range(1, C.n + 12, 8)], spin=600)
    for f in range(1, C.n + 1, 8):
        bk.key(f, headx=-20 if (f // 8) % 2 else 0, hipz=0.1 if (f // 8) % 2 else 0)
    g = P.char("gran", (2.2, 2.6, 0.04), 160, P.GRANNY, face="happy", scale=0.95)
    gb = Q.soccer_ball((2.3, 3.1, 0.3))
    Q.ball_path(gb, [(f, (2.3, 3.05, 0.35 if (f // 7) % 2 == 0 else 1.3)) for f in range(1, C.n + 12, 7)], spin=700)
    for f in range(1, C.n + 1, 14):
        Q.kick(g, f + 1, leg="L", amt=-45, wind=10)
    c1 = K.camera(1, m, (0.0, 8.5, 4.2), (0.0, 7.6, 3.8), (0, -1.5, 1.0), lens=20)
    c2 = K.camera(m, C.n, (1.2, 5.8, 1.9), (1.3, 5.4, 1.9), (1.3, 2.4, 1.7), lens=26)
    cams((1, c1), (m, c2))


def g40(C):
    street(seed=11, tv_windows=False)
    r = ruby((0, -2.4, 0.04), 180, face="sly")
    r.walk(1, C.n, (0, -2.4), (0, 0.4), step=8, swing=22, rot=180)
    for f in range(1, C.n + 2, 8):
        r.key(f, armL=-58, armR=-58, armLz=22, armRz=22)
    Q.controller(r.hip, (0, -0.74, 0.5))
    for i, x in enumerate((-3.0, 3.5)):
        c = P.char(f"pl{i}", (x, -4.8, Z), 180, P.CROWD[i + 2], face="happy")
        b = Q.soccer_ball((x + 0.1, -4.3, Z + 0.3))
        Q.ball_path(b, [(f, (x + 0.1, -4.3, Z + (0.3 if (f // 6) % 2 == 0 else 1.4))) for f in range(1, C.n + 12, 6)], spin=600)
        for f in range(1, C.n + 1, 12):
            Q.kick(c, f + 1, leg="R", amt=-50, wind=15)
    cam = K.camera(1, C.n, (0.2, 4.6, 1.9), (0.2, 5.0, 1.9), (0, -1.2, 1.6), (0, 0.2, 1.7), lens=26)


def ruby_room(n, phase0=0):
    t = Q.couch_tv_room(wall="#fff0f6", couch="#9775fa", rug="#ffd43b", phase0=phase0, f0=1, f1=n + 2)
    r = ruby((0, -1.0, 0.05), 180, face="happy")
    Q.sit(r, 1)
    Q.game_pose(r, 1, n + 2)
    bowl = K.prim("sphere", "bowl", (1.1, -1.0, 0.72), (0.28, 0.28, 0.14), K.mat(K.hexc("#e03131"), 0.4), segments=16, ring_count=8)
    for i in range(8):
        K.prim("ico", "pop", (1.0 + (i % 3) * 0.1, -1.05 + (i // 3) * 0.08, 0.84), (0.06, 0.06, 0.06), K.mat(K.hexc("#fff3bf"), 0.7),
               subdivisions=1)
    return t, r


def g41(C):
    t, r = ruby_room(C.n)
    r.face_seq([(0, "happy"), (C.w("finally"), "sly")])
    K.camera(1, C.n, (1.55, 2.25, 1.85), (1.25, 1.95, 1.8), (0.0, -1.0, 1.5), lens=26)


def g42(C):
    t, r = ruby_room(C.n, phase0=-1 - C.n)
    b, tg = Q.screen_pose(t, SEAM_FRAC, SEAM_LENS)
    K.camera(1, C.n, (0.3, -3.4, 3.8), b, (0, 3.0, 1.2), tg, lens=SEAM_LENS)


# ===================================================================== main
if __name__ == "__main__":
    sid = sys.argv[1]
    C = Ctx(sid)
    s = K.reset(samples=6)
    globals()[sid](C)
    print("SHOT", sid, "frames", C.n)
    if "--still" in sys.argv:
        fr = [int(a) for a in sys.argv[sys.argv.index("--still") + 1:]] or [C.n // 2]
        for f in fr:
            f = min(max(f, 1), C.n)
            s.frame_set(f)
            s.render.filepath = os.path.join(OUT, "stills", f"{sid}_{f}.png")
            bpy.ops.render.render(write_still=True)
    else:
        K.render(os.path.join(OUT, "frames", sid) + "/", 1, C.n)
