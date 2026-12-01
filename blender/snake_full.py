"""Full LOOP video 5: 'In this town, the letter S is banned.'
usage: python snake_full.py <shot_id> [--build | --still f1 f2 ...]
Wide shots when we arrive somewhere, close-ups on faces, push-ins on punchlines. Every T-H line is also a speech bubble.
Loop seam: s29 pushes into the 9:16 'NO S' poster until it fills the frame; s01 starts on the identical poster and
pulls back (the poster is emissive, so the two frames match exactly).
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
import props3 as U
import props4 as V
import props5 as S
from mathutils import Vector, Quaternion
bpy = K.bpy
R = math.radians
OUT = os.path.join(K.HERE, "out/snake")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
PL = 0.1            # plaza surface height
SEAM_LENS = 30
SEAM_FILL = 1.04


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
def cams(*pairs):
    sc = bpy.context.scene
    for f, c in pairs:
        mk = sc.timeline_markers.new("c", frame=f)
        mk.camera = c
    sc.camera = pairs[0][1]


def ruby(loc, rot=0, face="smile", **kw):
    return P.char("ruby", loc, rot, P.RUBY, face=face, **kw)


def talk(c, C, moods=((0, "happy", "smile"),), f0=1, f1=None):
    def mood(f):
        m = moods[0]
        for x in moods:
            if x[0] <= f:
                m = x
        return m
    seq = [(0, mood(0)[2])]
    for x in moods:
        seq.append((max(0, x[0]), x[2]))
    for w in C.words:
        fs, fe = C.f(w["start"]), C.f(w["end"])
        if fs < f0 or (f1 and fs > f1):
            continue
        _, op, cl = mood(fs)
        seq.append((fs, op))
        seq.append((max(fs + 2, fe - 1), cl))
    seq.sort(key=lambda x: x[0])
    ded = {}
    for f, e in seq:
        ded[f] = e
    c.face_seq(sorted(ded.items()))


def thumb_up(c, f_on=None, f_off=None, arm="R"):
    a = c.arms[1 if arm == "R" else 0]
    t = K.box(c.name + "_thumb", (0.13, 0.22, 0.14), (0, -0.27, -0.7), K.mat(K.hexc(K.SKIN), 0.6), 0.04, a)
    if f_on or f_off:
        K.vis(t, f_on, f_off)
    return t


def head_top(c_loc, scale=1.0):
    return c_loc[2] + 2.85 * scale


def crowd(spots, f1, face="happy", seed=1, cheer=False, march=None, signs=None, start=0):
    """spots: [(x,y), ...]. march: (dx, dy) walk offset over the shot. signs: list of line tuples."""
    rnd = random.Random(seed)
    out = []
    for i, (x, y) in enumerate(spots):
        sp = P.CROWD[(i + start) % len(P.CROWD)]
        c = P.char(f"cr{i}", (x, y, PL), 180, sp, face=face)
        if march:
            c.walk(1, f1, (x, y), (x + march[0], y + march[1]), step=8, swing=26, rot=180)
        elif cheer:
            c.dance(1 + rnd.randint(0, 6), f1, style=0, beat=10 + rnd.randint(0, 3))
        else:
            c.idle(1, f1, amp=3, phase=i)
        if signs:
            ln = signs[i % len(signs)]
            if ln:
                S.protest_sign(c.arms[1], (0, 0.0, -1.3), ln, s=1.0)
                for f in range(1, f1 + 8, 8):
                    c.key(f, armR=-172, armRz=-4)
        out.append(c)
    return out


def stars_north(n=90, seed=3):
    rnd = random.Random(seed)
    m = K.mat((1, 1, 1), 0.5, emit=8)
    for i in range(n):
        K.prim("ico", "star", (rnd.uniform(-90, 90), rnd.uniform(70, 110), rnd.uniform(10, 60)), (0.14,) * 3, m,
               subdivisions=1)


def mayor(loc, rot=0, face="determined"):
    return P.char("mayor", loc, rot, S.MAYOR, face=face)


STEP = (0.0, 12.4, 0.9)          # top step of the town hall, centre


# ===================================================================== SHOTS
def s01(C):
    pb = S.town_square(seed=5)
    r = ruby((-4.4, 6.4, PL), 0, face="smile")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(20, armL=-150, armLz=-30, headtilt=-8)
    talk(r, C)
    w = P.char("walker", (3, 2.0, PL), 0, P.CROWD[2], face="happy")
    w.walk(1, C.n + 10, (6, 2.0), (-1, 2.4), step=8, swing=26)
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    c = K.camera(1, C.n, a, (-3.2, -5.2, 2.8), tg, (-3.6, 8.0, 3.3), lens=SEAM_LENS)


def s02(C):
    S.town_square(seed=5)
    g = P.char("guy", (1.2, 3.0, PL), 0, P.CROWD[3], face="happy")
    sn = S.snake((2.6, 2.2, PL + 0.1), rot=R(70), s=1.0)
    fs = C.w("Say")
    fj = C.w("jail")
    g.key(1, armR=0, armRz=4)
    g.key(fs, armR=-92, armRz=30, head=-20)
    g.face_seq([(0, "happy"), (fj + 4, "shock")])
    S.bubble(["SNAKE!"], (1.2, 2.7, head_top((0, 0, PL)) + 0.7), (2.0, -6.0, 2.5), fs, fj + 2, size=0.32)
    cg = S.cage((1.2, 3.0, PL), s=1.0)
    U.fall(cg, fj - 4, fj + 2, (1.2, 3.0, 14.0), (1.2, 3.0, PL))
    K.vis(cg, fj - 4, None)
    g.key(fj + 4, armL=150, armR=150, armLz=-20, armRz=-20)
    for f in range(fj + 6, C.n, 4):
        g.key(f, armLz=-20 + (10 if (f // 4) % 2 else -6))
    cp = S.cop("cop", (-2.2, 4.5, PL), -20, face="determined")
    cp.key(1, armR=0)
    cp.key(fj + 4, armR=-150, armRz=-10)
    K.camera(1, C.n, (2.6, -6.5, 2.5), (2.2, -5.8, 2.5), (0.6, 4.0, 1.9), (0.6, 4.0, 2.1), lens=26)
    K.shake(bpy.context.scene.camera, fj + 2, fj + 8, 0.06)


def s03(C):
    S.town_square(seed=5)
    a = P.char("ta", (-1.0, 3.5, PL), 30, P.CROWD[0], face="happy")
    b = P.char("tb", (1.0, 3.5, PL), -30, P.CROWD[6], face="happy")
    cam = (0.1, -3.4, 2.4)
    fu = C.w("T-H")
    a.key(1, armR=0)
    a.key(8, armR=-60, armRz=20)
    b.key(1, armL=0)
    S.bubble(["THUP, DUDE?"], (-1.15, 3.3, PL + 3.65), cam, 6, None, size=0.18, tail=1)
    S.bubble(["THAME OLD,", "THAME OLD."], (1.1, 3.3, PL + 3.4), cam, max(18, fu - 4), None, size=0.18, tail=-1)
    talk(a, C, moods=((0, "happy", "smile"),), f0=1, f1=14)
    b.face_seq([(0, "smile"), (fu - 4, "happy"), (fu + 6, "smile")])
    K.camera(1, C.n, cam, (0.1, -3.0, 2.4), (0, 3.5, 2.2), lens=30)


def narrator_pass(r):
    card = K.empty("npass", (0, -0.26, 0.42), r.hip)
    K.box("npc", (0.42, 0.03, 0.28), (0, 0, 0), K.mat(K.hexc("#ffffff"), 0.5, emit=0.3), 0.02, card)
    K.box("npcb", (0.42, 0.031, 0.07), (0, 0, 0.1), K.mat(K.hexc("#4dabf7"), 0.5, emit=0.3), 0.0, card)
    t = K.text("NARRATOR", (0, -0.02, -0.03), 0.07, K.mat(K.hexc("#212529"), 0.5), parent=card, extrude=0.003)
    t.data.font = U.bold_font()
    t2 = K.text("ALL ACCESS", (0, -0.02, -0.1), 0.045, K.mat(K.hexc("#e03131"), 0.5), parent=card, extrude=0.003)
    t2.data.font = U.bold_font()
    for sx in (-0.15, 0.15):
        K.box("lany", (0.04, 0.02, 0.5), (sx, 0.0, 0.33), K.mat(K.hexc("#4dabf7"), 0.5), 0.0, card).rotation_euler = (0, R(-sx * 60), 0)
    return card


def s04(C):
    S.town_square(seed=5)
    r = ruby((-1.0, 4.0, PL), 0, face="smile")
    narrator_pass(r)
    talk(r, C, moods=((0, "happy", "smile"), (C.w("checked"), "wink", "wink")))
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    fn = C.w("Narrators")
    r.key(fn, armR=-60, armRz=-30)
    r.key(fn + 6, armR=-62, armRz=-40, headtilt=6)
    r.key(C.w("checked"), armR=-20, armRz=4, headtilt=-6)
    thumb_up(r, C.w("checked"), None, arm="L")
    r.key(C.w("checked") + 4, armL=-118, armLz=-10)
    K.camera(1, C.n, (-0.8, 1.6, 2.4), (-0.85, 1.85, 2.4), (-1.0, 4.0, 2.1), lens=32)


# ---- school
def school(n, kids=True):
    K.world("indoor")
    P.classroom()
    K.box("ceil", (12.4, 8.4, 0.12), (0, 0, 4.26), K.mat(K.hexc("#f1f3f5"), 0.8), 0)
    for (x, y) in ((-3.0, 0.0), (0.0, 0.0), (3.0, 0.0), (-3.0, -2.4), (0.0, -2.4), (3.0, -2.4)):
        P.school_desk(x, y)
    out = []
    if kids:
        for i, (x, y) in enumerate(((-3.0, -0.6), (3.0, -0.6), (-3.0, -3.0), (3.0, -3.0))):
            c = P.char(f"kid{i}", (x, y, 0), 180, P.CROWD[(i * 2 + 1) % 8], face="smile", scale=0.8)
            Q.sit(c, 1, hipz=-0.27, legs=-80)
            out.append(c)
    return out


def teacher(loc=(0.8, 2.6, 0)):
    return P.char("teacher", loc, 0, S.TEACHER, face="determined")


def s05(C):
    kids = school(C.n)
    r = ruby((0.0, -0.6, 0), 180, face="smile", scale=0.8)
    Q.sit(r, 1, hipz=-0.27, legs=-80)
    t = teacher()
    fy = C.w("yelled")
    t.key(1, armL=0, armR=0)
    t.key(fy, armR=-150, armRz=-10, armL=-40, armLz=10, lean=-6)
    for f in range(fy, C.n, 5):
        t.key(f, hipz=0.05 if (f // 5) % 2 else 0.0)
    t.face_seq([(0, "determined"), (fy, "scream")])
    cam = (1.4, -2.9, 2.75)
    S.bubble(["THIT DOWN", "AND THUT UP!"], (-0.5, 2.4, 3.55), cam, fy + 2, None, size=0.27, tail=1)
    for k in kids + [r]:
        k.key(fy + 4, hipz=-0.27)
        k.key(fy + 7, hipz=0.05)
        k.key(fy + 11, hipz=-0.27)
        k.face_seq([(0, "smile"), (fy + 5, "shock")])
    K.camera(1, C.n, cam, (1.2, -2.4, 2.7), (0.3, 2.0, 1.9), lens=28)


def s06(C):
    school(C.n, kids=False)
    cp = S.cop("cop", (-4.6, 2.4, 0), 25, face="smile")
    cp.key(1, armR=0, armRz=4)
    thumb_up(cp, 1)
    cp.key(6, armR=-118, armRz=-10, headtilt=8)
    cp.nod(10, times=2, step=6, amt=12)
    cp.face_seq([(0, "smile"), (C.w("legal"), "wink")])
    K.camera(1, C.n, (-3.4, -0.2, 2.2), (-3.5, 0.1, 2.25), (-4.5, 2.4, 2.25), lens=32)


def s07(C):
    kids = school(C.n)
    fr = P.char("friend", (-4.5, 1.6, 0), 120, S.FRIEND, face="sad")
    fr.walk(1, 40, (-5.0, 2.6), (-1.6, 1.4), step=6, swing=34)
    fr.key(42, armL=-150, armR=-150, armLz=-40, armRz=-40, headx=-10)
    for f in range(42, C.n, 6):
        fr.key(f, hipz=0.05 if (f // 6) % 2 else 0.0)
    Q.tears(fr, 4, C.n, every=5)
    cam = (1.6, -4.2, 2.4)
    S.bubble(["THOMEBODY THTOLE", "MY THANDWICH!"], (-1.6, 1.2, 3.9), cam, C.w("thomebody"), None, size=0.21, tail=-1)
    K.camera(1, C.n, cam, (1.3, -3.6, 2.4), (-2.6, 1.6, 1.9), (-1.6, 1.4, 2.0), lens=28)


def s08(C):
    school(C.n, kids=False)
    r = ruby((0.0, -0.6, 0), 0, face="smile")
    sw = V.sandwich((0, -0.12, -0.95), r.arms[1], s=0.75)
    sw.rotation_euler = (R(90), 0, 0)
    r.key(1, armR=-92, armRz=0, body=-22, head=22)
    for f in range(1, C.n, 8):
        r.key(f, armR=-100 if (f // 8) % 2 else -88, armRz=0, hipz=0.01 if (f // 8) % 2 else 0, body=-22)
    seq = [(0, "smile")]
    for f in range(1, C.n, 6):
        seq.append((f, "puff" if (f // 6) % 2 else "smile"))
    seq.append((C.w("me"), "happy"))
    seq.append((C.w("me") + 5, "puff"))
    r.face_seq(sorted(seq))
    cr = K.mat(K.hexc("#eab56e"), 0.7)
    for i in range(6):
        cb = K.box("crumb", (0.04, 0.04, 0.03), (0.1 * (i - 3), -0.4, 2.0), cr, 0.01)
        V.drop_bounce(cb, 4 + i * 9, (0.1 * (i - 3), -0.35, 1.95), (0.1 * (i - 3), -0.5, 0.02), dur=10, h=0.05)
    K.camera(1, C.n, (0.2, -3.3, 2.2), (0.2, -3.0, 2.2), (0.1, -0.6, 2.0), lens=SEAM_LENS + 4)


# ---- police
def bank_street(n):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    K.road(80, y=0)
    for i, x in enumerate((-14, -7, 7, 14)):
        K.house(x, 9.5, rot=0, seed=i + 2)
    bk, sh, top = U.bank(0, 10.5, rot=0, steps=4)
    K.backdrop()
    for k in range(5):
        K.cloud(-30 + k * 15, 70, 16 + (k % 2) * 4, 1.6, seed=k)


def s09(C):
    bank_street(C.n)
    rb = S.robber("robber", (0, 6.0, 0.18), 0, face="sly")
    S.money_bag(rb.arms[1], (0, -0.1, -1.05), s=1.0)
    ft = C.w("Thtop")
    rb.walk(1, ft, (1.4, 6.8), (2.6, 3.8), step=5, swing=45)
    rb.key(ft + 2, armL=150, armR=120, armLz=-20, armRz=-20, legL=0, legR=0)
    rb.face_seq([(0, "sly"), (ft + 1, "shock")])
    cp = S.cop("cop", (-1.8, 2.4, 0.18), -60, face="determined")
    cp.key(1, armR=0)
    cp.key(ft, armR=-92, armRz=-6)
    cp.face_seq([(0, "determined"), (ft, "scream")])
    cam = (1.0, -7.0, 2.6)
    S.bubble(["THTOP RIGHT THERE!"], (-1.3, 2.2, 3.8), cam, ft, C.w("Put"), size=0.25, tail=-1)
    S.bubble(["PUT YOUR", "HANDTH UP!"], (-1.5, 2.2, 3.95), cam, C.w("Put"), None, size=0.28, tail=-1)
    K.camera(1, C.n, cam, (0.6, -6.3, 2.6), (0.5, 4.6, 2.0), (0.4, 4.0, 2.0), lens=24)


def s10(C):
    bank_street(C.n)
    rb = S.robber("robber", (2.2, 3.4, 0.18), -60, face="happy")
    bag = S.money_bag(None, (0, 0, 0), s=1.0)
    cp = S.cop("cop", (0.0, 2.6, 0.18), 60, face="shock")
    fl = C.w("laughed")
    fg = C.w("gave")
    for f in range(1, fg, 5):
        rb.key(f, lean=25 if (f // 5) % 2 else 15, armL=-30, armR=-30, armLz=-40, armRz=-40, hipz=0.03 if (f // 5) % 2 else 0)
    rb.key(fg, lean=0, armR=-80, armRz=-20, armL=0, armLz=4)
    bag.parent = rb.arms[1]
    bag.location = (0, -0.1, -1.05)
    cp.face_seq([(0, "shock"), (fg + 6, "nervous")])
    rb.face_seq([(0, "happy"), (fg, "wink")])
    K.camera(1, C.n, (1.6, -2.0, 2.3), (1.4, -1.6, 2.3), (1.1, 3.0, 2.0), lens=30)


# ---- ice cream
def s11(C):
    sun_south_street(C.n)
    S.ice_cream_kiosk(0.0, 7.0, rot=0)
    v = S.vendor("vendor", (0.4, 7.4, 0.18), 0, face="happy")
    r = ruby((0.6, 4.6, 0.18), 160, face="smile")
    r.key(1, armR=0)
    r.key(C.w("thix"), armR=-150, armRz=-8)
    cam = (3.6, 0.6, 2.4)
    S.bubble(["THIX THCOOPTH", "OF THTRAWBERRY!"], (0.9, 4.3, 3.45), cam, C.w("thix"), None, size=0.2, tail=-1)
    v.nod(C.w("thtrawberry") + 4, times=2)
    talk(r, C, f0=C.w("asked"))
    K.camera(1, C.n, cam, (3.3, 1.0, 2.4), (0.4, 6.0, 2.0), lens=28)


def sun_south_street(n):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    K.road(80, y=0)
    for i, x in enumerate((-14, -7, 7, 14)):
        K.house(x, 9.5, rot=0, seed=i + 5)
        K.tree(x + 3.4, 6.5, 1.0, seed=i)
    K.backdrop()
    for k in range(5):
        K.cloud(-30 + k * 15, 70, 16 + (k % 2) * 4, 1.6, seed=k)


def s12(C):
    sun_south_street(C.n)
    S.ice_cream_kiosk(0.0, 7.0, rot=0)
    r = ruby((0.6, 4.6, 0.18), 0, face="deadpan")
    S.sock_cone(r.arms[1], (0, -0.12, -0.95), s=1.1).rotation_euler = (R(90), 0, 0)
    r.key(1, armR=-100, armRz=0, body=-20, head=20)
    f2 = C.w("thock", 1)
    r.key(f2, armR=-100, armRz=0)
    r.key(f2 + 4, armR=-122, armRz=0, headx=-6, head=20)
    for f in range(f2 + 4, C.n, 4):
        r.key(f, armR=-122 + (8 if (f // 4) % 2 else -8), armRz=0)
    r.face_seq([(0, "deadpan"), (f2, "scream")])
    cam = (0.8, 1.55, 2.4)
    S.bubble(["A THOCK?!"], (0.35, 4.4, 3.35), cam, f2, None, size=0.15, tail=1)
    K.camera(1, C.n, cam, (0.78, 1.85, 2.4), (0.72, 4.5, 2.2), lens=32)


# ---- TV robot
def living_room(n):
    K.world("indoor")
    K.room(10, 8, 4.0, wall="#ffe8cc", floor="#c98b5a", back_window=True)
    K.box("ceil", (10.4, 8.4, 0.12), (0, 0, 4.06), K.mat(K.hexc("#fff4e6"), 0.8), 0)
    K.couch(0, 2.6, rot=math.pi)
    tv = K.empty("tvr", (0, -2.4, 0))
    tv.rotation_euler = (0, 0, math.pi)
    K.box("tvb", (2.6, 0.14, 1.55), (0, 0.08, 1.6), K.mat(K.hexc("#15161a"), 0.35), 0.03, tv)
    K.box("tvc", (2.8, 0.7, 0.7), (0, 0.15, 0.35), K.mat(K.hexc("#8b5a2b"), 0.6), 0.04, tv)
    K.prim("plane", "tvs", (0, -0.002, 1.6), (1.22, 0.69, 1), Q.emit_img(os.path.join(K.TEX, "tv_robot.png"), 1.3), tv,
           rot=(R(90), 0, 0), size=2)
    return tv


def s13(C):
    living_room(C.n)
    r = ruby((0.3, 2.2, 0), 0, face="smile")
    Q.sit(r, 1, hipz=-0.3, legs=-85)
    fn = C.w("noticed")
    fr = C.w("robot")
    r.key(1, armL=0, armR=0)
    r.key(fn, headtilt=0)
    r.key(fn + 6, headtilt=-10, headx=4)
    r.key(fr, armR=-60, armRz=-20)
    r.face_seq([(0, "smile"), (fn, "sly"), (fr, "determined")])
    c1 = K.camera(1, fn, (2.6, -1.4, 2.2), (2.4, -1.2, 2.2), (0.2, 2.0, 1.4), lens=26)
    c2 = K.camera(fn, C.n, (-1.6, 0.6, 1.9), (-1.4, 0.2, 1.9), (0.0, -2.4, 1.6), (0, -2.4, 1.6), lens=30)
    cams((1, c1), (C.w("mayor"), c2))


def s14(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("indoor")
    K.box("studio", (14, 0.2, 6), (0, 3.5, 3), K.mat(K.hexc("#1c3d8f"), 0.6), 0)
    K.box("sfloor", (14, 10, 0.1), (0, 0, -0.05), K.mat(K.hexc("#343a40"), 0.6), 0)
    t = K.text("CITY NEWS", (0, 3.38, 4.2), 0.7, K.mat(K.hexc("#ffffff"), 0.4, emit=0.6), extrude=0.02)
    t.data.font = U.bold_font()
    rb = S.robot((0, 1.2, 0), rot=0)
    S.news_podium(0, 0.35, label="MAYOR")
    fb = C.w("beep")
    for f in range(1, C.n, 8):
        rb["head"].rotation_euler = (0, 0, R(6 if (f // 8) % 2 else -6))
        rb["head"].keyframe_insert("rotation_euler", frame=f)
    cam = (0.5, -3.2, 2.5)
    S.bubble(["BEEP."], (0.85, 1.0, 2.9), cam, fb, None, size=0.3, tail=-1)
    for k, x in enumerate((-2.5, 2.8)):
        fl = K.point_light((x, -1.0, 2.5), "#ffffff", 0, 0.3)
        for f, e in ((k * 9 + 10, 0), (k * 9 + 11, 1500), (k * 9 + 13, 0), (k * 9 + 40, 0), (k * 9 + 41, 1500), (k * 9 + 43, 0)):
            fl.data.energy = e
            fl.data.keyframe_insert("energy", frame=f)
    K.camera(1, C.n, cam, (0.4, -2.8, 2.5), (0, 1.0, 2.2), lens=32)


# ---- night: sneaking into city hall
def s15(C):
    S.town_square(seed=5, night=True)
    stars_north()
    K.moon(18, 80, 40, s=5)
    for x in (-11, 11):
        K.point_light((x + 0.65, 3.0, 3.8), "#ffd88a", 300, 0.4)
    r = ruby((3.5, 6.0, PL), 0, face="determined")
    fl = S.flashlight(r.arms[1], (0, -0.1, -0.95))
    r.walk(1, C.n, (3.5, 6.5), (0.5, 11.0), step=10, swing=18, rot=-30)
    for f in range(1, C.n, 10):
        r.key(f, hipz=0.1 if (f // 10) % 2 else 0.0, armR=-70, armRz=-10, lean=10)
    r.root.keyframe_insert("location", frame=1)
    sp = K.spot((3.5, 6.0, 1.8), (1.0, 12.0, 0.8), "#fff3bf", 900, 28)
    sp.parent = r.arms[1]
    sp.location = (0, -0.2, -1.0)
    K.camera(1, C.n, (5.6, 1.6, 2.8), (3.8, 4.4, 2.6), (3.0, 7.0, 2.0), (1.0, 10.5, 2.4), lens=24)


def hall_interior(n):
    """City hall office: back wall at y=2.9 with a tall mirror (a 'mirror room' behind the opening)."""
    K.world("indoor")
    wall = K.mat(K.hexc("#f3d9fa"), 0.7)
    K.box("hfloor", (12, 10, 0.1), (0, 0, -0.05), K.mat(K.hexc("#8b5a35"), 0.6), 0)
    ow, oz0, oz1 = 1.3, 0.2, 2.6
    K.box("hwl", (5.35, 0.2, 4.4), (-(ow / 2 + 2.675), 2.9, 2.2), wall, 0)
    K.box("hwr", (5.35, 0.2, 4.4), ((ow / 2 + 2.675), 2.9, 2.2), wall, 0)
    K.box("hwt", (ow, 0.2, 4.4 - oz1), (0, 2.9, oz1 + (4.4 - oz1) / 2), wall, 0)
    K.box("hwb", (ow, 0.2, oz0), (0, 2.9, oz0 / 2), wall, 0)
    for sx in (-1, 1):
        K.box("hws", (0.2, 10, 4.4), (sx * 6, -2, 2.2), wall, 0)
    mr = K.mat(K.hexc("#d0ebff"), 0.6)
    K.box("mback", (3.0, 0.1, 3.4), (0, 5.4, 1.7), mr, 0)
    K.box("mfl", (3.0, 2.6, 0.1), (0, 4.1, 0.0), K.mat(K.hexc("#9c6b46"), 0.6), 0)
    for sx in (-1, 1):
        K.box("msd", (0.1, 2.6, 3.4), (sx * 1.5, 4.1, 1.7), mr, 0)
    K.box("mtop", (3.0, 2.6, 0.1), (0, 4.1, 3.0), mr, 0)
    S.mirror_frame(0, 2.78, z=1.4, w=ow, h=2.4)
    K.point_light((0, 4.0, 2.6), "#ffffff", 120, 0.6)
    for x in (-3.5, 3.5):
        K.frame_pic(x, 2.78, 2.6, 1.2, 0.9, "#ffd43b")
    K.box("hrug", (3.6, 2.4, 0.02), (0, 1.0, 0.01), K.mat(K.hexc("#c92a2a"), 0.7), 0.0)


MIRROR_Y = 2.85
RUBY_PEEK = (-0.35, -1.6, 0)
BANNER = (-2.0, 12.3, 4.9)   # the NO P banner, between the columns left of the mayor


def mayor_pair(n, keys, faces, at=(0.0, 1.9)):
    """Real mayor facing the mirror (+y) and his reflection behind the glass, mirrored."""
    m = mayor((at[0], at[1], 0), 180, face=faces[0][1])
    ry = 2 * MIRROR_Y - at[1]
    rf = P.char("mayorr", (at[0], ry, 0), 0, S.MAYOR, face=faces[0][1])
    for f, pose in keys:
        m.key(f, **pose)
        mp = dict(pose)
        for a_, b_ in (("armL", "armR"), ("armLz", "armRz")):
            if a_ in pose or b_ in pose:
                mp[a_], mp[b_] = pose.get(b_, 0), pose.get(a_, 0)
        for k_ in ("head", "headtilt", "body"):
            if k_ in mp:
                mp[k_] = -mp[k_]
        rf.key(f, **mp)
    m.face_seq(faces)
    rf.face_seq(faces)
    return m, rf


def s16(C):
    hall_interior(C.n)
    S.curtain(0, -0.9, z_top=3.6, w=5.0, gap=1.6)
    fm = C.w("mirror")
    mayor_pair(C.n, [(1, dict(armL=0, armR=0, armLz=4, armRz=4)), (fm, dict(armR=-60, armRz=-20)),
                     (fm + 10, dict(armR=-70, armRz=-30, armL=-50, armLz=-20))], [(0, "determined")])
    r = ruby((-0.7, -1.6, 0), 165, face="shock")
    r.key(1, lean=8, headtilt=-10, armL=0, armR=-40, armRz=-30)
    K.camera(1, C.n, (0.95, -4.6, 2.4), (0.75, -4.1, 2.35), (-0.1, 2.2, 1.9), lens=24)


def s17(C):
    hall_interior(C.n)
    f1, f2, f3 = C.w("Thuper"), C.w("Thilly"), C.w("Thixty")
    keys = [(1, dict(armL=0, armR=0, armLz=4, armRz=4))]
    for k, f in enumerate((f1, f2, f3)):
        keys.append((f, dict(armR=-100, armRz=-20, armL=-30 - 20 * k, armLz=-10, headtilt=8 * (1 if k % 2 else -1))))
        keys.append((f + 10, dict(armR=-80, armRz=-10, armL=-10, armLz=4, headtilt=0)))
    keys.append((C.n - 10, dict(armL=-150, armR=-150, armLz=-42, armRz=-42, headtilt=0)))
    faces = [(0, "determined"), (f1, "happy"), (f1 + 8, "determined"), (f2, "happy"), (f2 + 8, "nervous"),
             (f3, "happy"), (f3 + 10, "sad"), (C.n - 10, "scream")]
    mayor_pair(C.n, keys, faces)
    cam = (1.25, 0.05, 2.3)
    ry = 2 * MIRROR_Y - 1.9
    bl = (0.35, 2.72, 3.05)
    S.bubble(["THUPER", "THPAGHETTI."], bl, cam, f1, f2, size=0.12, tail=-1)
    S.bubble(["THILLY", "THNAKETH."], bl, cam, f2, f3, size=0.12, tail=-1)
    S.bubble(["THIXTY THIX", "THAUTHAGETH."], bl, cam, f3, None, size=0.12, tail=-1)
    K.camera(1, C.n, cam, (1.15, 0.25, 2.3), (0.0, ry, 2.15), (0.0, ry, 2.2), lens=40)


def s18(C):
    hall_interior(C.n)
    S.curtain(0, -0.9, z_top=3.6, w=5.0, gap=1.6)
    r = ruby(RUBY_PEEK, 165, face="shock")
    r.key(1, lean=8, headtilt=-10, armL=0, armR=0)
    K.point_light((-0.4, 0.2, 2.8), "#fff0dd", 70, 0.6)
    r.key(C.w("couldn't"), armL=-150, armR=-150, armLz=-22, armRz=-22)
    r.face_seq([(0, "shock"), (C.w("banned"), "determined")])
    mayor_pair(C.n, [(1, dict(armL=0, armR=-80, armRz=-10))], [(0, "determined")])
    K.camera(1, C.n, (-0.05, 1.05, 2.2), (-0.22, 0.4, 2.15), (-0.37, -1.3, 2.1), (-0.37, -1.3, 2.15), lens=30)


# ---- the video goes public
SIDE_SUN = (14, -4, 11)


def s19(C):
    S.town_square(seed=5)
    S.screen((0, 12.0, 5.2), 0, "tv_mayor.png", W=5.6)
    for x in (-11.0, 11.0):
        sc = S.screen((x, 8.0, 4.0), 0, "tv_mayor.png", W=3.6)
        for sx in (-1.2, 1.2):
            K.box("spost", (0.2, 0.2, 3.0), (x + sx, 8.15, 1.5), K.mat(K.hexc("#495057"), 0.4), 0.02)
    r = ruby((1.6, 1.0, PL), 0, face="determined")
    r.key(1, armR=-100, armRz=-26, armL=0)
    ph = U.phone((1.33, 0.32, 2.05), rot=0, tex="phone_rec.png", s=1.2)
    r.face_seq([(0, "determined"), (C.w("played"), "sly")])
    rnd = random.Random(19)
    for i, (x, y) in enumerate(((-4, 5), (-1.5, 6.5), (2.5, 6.0), (5, 5.5), (-6.5, 7.5), (7.5, 7.0))):
        c = P.char(f"lk{i}", (x, y, PL), 180 + rnd.uniform(-20, 20), P.CROWD[i], face="shock")
        c.key(1, armL=0, armR=0)
        c.key(C.w("played") + rnd.randint(0, 10), armL=-150, armR=-150, armLz=-40, armRz=-40)
    for sc in ([K.point_light((0, 9.5, 5.0), "#9ad0ff", 400, 1.0)]):
        pass
    K.camera(1, C.n, (2.4, -2.6, 2.4), (2.6, -3.6, 2.7), (0.6, 8.0, 3.4), (0.4, 9.0, 4.0), lens=26)


MARCH_SIGNS = [("FREE THE $",), ("WE WANT $",), ("$$$$!",), ("GIVE IT", "BACK!"), None, ("$ IS LIFE",)]


def march_crowd(C, signs, seed=1, n=12, y0=-6.0, march=(0, 6.0), face="determined"):
    rnd = random.Random(seed)
    spots = []
    for i in range(n):
        spots.append((-6.0 + (i % 6) * 2.4 + rnd.uniform(-0.4, 0.4), y0 + (i // 6) * 2.2 + rnd.uniform(-0.3, 0.3)))
    cr = []
    for i, (x, y) in enumerate(spots):
        c = P.char(f"mc{i}", (x, y, PL), 180, P.CROWD[i % 8], face=face)
        c.walk(1, C.n, (x, y), (x + march[0], y + march[1]), step=9, swing=24, rot=180)
        ln = signs[i % len(signs)]
        if ln:
            sg = S.protest_sign(c.arms[1], (0, 0.0, -1.25), ln)
            sg.rotation_euler = (math.pi, 0, 0)
            for f in range(1, C.n + 9, 9):
                c.key(f, armR=-170 + (8 if (f // 9) % 2 else 0), armRz=-4)
        cr.append(c)
    return cr


def s20(C):
    S.town_square(seed=5)
    K.SUN_FROM = SIDE_SUN
    march_crowd(C, MARCH_SIGNS, n=18, y0=-7.0, march=(0, 7.0))
    r = ruby((0.4, -0.6, PL), 180, face="determined")
    r.walk(1, C.n, (0.4, -0.6), (0.4, 6.4), step=9, swing=24, rot=180)
    for f in range(1, C.n + 9, 9):
        r.key(f, armL=-160 if (f // 9) % 2 else -140, armLz=-6)
    K.camera(1, C.n, (2.2, 10.2, 4.2), (2.5, 9.8, 4.4), (0.0, 0.0, 1.6), (0.0, 2.5, 1.6), lens=28)


def podium_mayor(face="determined"):
    K.podium(0.0, 11.75)
    m = mayor((0.0, 12.45, 0.9), 0, face=face)
    m.key(1, armL=0, armR=0, armLz=4, armRz=4)
    return m


def backs_crowd(n=10, seed=3, face="determined", cheer=False, f1=100):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = -6 + (i % 5) * 3.0 + rnd.uniform(-0.5, 0.5), 5.0 + (i // 5) * 1.8 + rnd.uniform(-0.3, 0.3)
        c = P.char(f"bk{i}", (x, y, PL), 180 + rnd.uniform(-10, 10), P.CROWD[(i + 2) % 8], face=face)
        if cheer:
            c.dance(1 + rnd.randint(0, 6), f1, style=0, beat=10 + rnd.randint(0, 3))
        else:
            c.idle(1, f1, amp=3, phase=i)
        out.append(c)
    return out


def s21(C):
    S.town_square(seed=5)
    m = podium_mayor()
    backs_crowd(f1=C.n)
    ff = C.w("Fine")
    m.key(ff, armR=-60, armRz=-20, armL=-60, armLz=-20)
    m.key(ff + 8, armR=-90, armRz=20, armL=-90, armLz=20, headtilt=-6)
    m.face_seq([(0, "nervous"), (ff, "sad")])
    cam = (1.5, 3.2, 3.3)
    S.bubble(["FINE! THE LETTER $", "ITH LEGAL AGAIN!"], (0.3, 12.0, 4.6), cam, ff, None, size=0.22, tail=-1)
    K.camera(1, C.n, cam, (1.3, 4.2, 3.4), (0.2, 12.4, 3.1), lens=30)


def s22(C):
    S.town_square(seed=5, poster=None)
    m = podium_mayor(face="sad")
    cr = backs_crowd(n=10, cheer=True, f1=C.n)
    Q.confetti((0, 5.5, PL), 1, C.n, n=110, area=7.0, top=8.0)
    gs = P.char("snakeguy", (3.2, 3.0, PL), 20, P.CROWD[5], face="happy")
    S.snake((0, -0.45, 0.65), rot=R(90), s=0.9).parent = gs.hip
    gs.key(1, armL=-70, armR=-70, armLz=-50, armRz=-50)
    cam = (0.6, -5.0, 3.2)
    words = (("Sunshine", (-2.0, 5.2, 4.6)), ("Sausages", (0.4, 6.8, 4.5)), ("Seriously", (2.2, 3.2, 4.0)))
    for k, (wd, loc) in enumerate(words):
        S.bubble([wd.upper() + "!"], loc, cam, C.w(wd), None, size=0.34, tail=-1 if k % 2 == 0 else 1,
                 color=("#fff3bf", "#ffe3e3", "#d3f9d8")[k])
    r = ruby((-1.2, 3.0, PL), 0, face="happy")
    r.dance(1, C.n, style=0, beat=11)
    K.camera(1, C.n, cam, (0.4, -4.4, 3.1), (0.0, 6.0, 2.6), lens=24)


def s23(C):
    S.town_square(seed=5, poster=None)
    m = podium_mayor(face="sly")
    backs_crowd(n=10, f1=C.n, face="happy")
    fb = C.w("banned")
    S.falling_banner(BANNER, fb - 4, "poster_nop.png", W=2.0)
    m.face_seq([(0, "smile"), (C.w("smiled"), "sly"), (fb, "evil")])
    m.key(fb, armL=0, armLz=4)
    m.key(fb + 6, armL=-120, armLz=10)
    K.camera(1, C.n, (-1.0, 2.8, 4.4), (-1.0, 4.0, 4.4), (-0.8, 12.3, 3.4), (-1.0, 12.3, 3.7), lens=26)


def s24(C):
    S.town_square(seed=5, poster=None)
    m = podium_mayor(face="evil")
    S.falling_banner(BANNER, -10, "poster_nop.png", W=2.0)
    backs_crowd(n=10, f1=2, face="deadpan")
    tw = S.tumbleweed((4.5, 1.2, PL + 0.6), s=1.0)
    for f in range(1, C.n + 1, 2):
        u = f / C.n
        tw.location = (4.5 - 9.0 * u, 1.2, PL + 0.6 + abs(math.sin(u * 7)) * 0.6)
        tw.rotation_euler = (0, -u * 18, 0)
        tw.keyframe_insert("location", frame=f)
        tw.keyframe_insert("rotation_euler", frame=f)
    K.camera(1, C.n, (0.0, -3.2, 2.0), (0.0, -3.0, 2.0), (0.0, 8.0, 1.6), lens=22)


def s25(C):
    S.town_square(seed=5, poster=None)
    S.falling_banner(BANNER, -10, "poster_nop.png", W=2.0)
    b = P.char("boy", (0.6, 2.0, PL), 0, P.CROWD[0], face="worried", scale=0.65)
    pz = S.pizza_slice(b.arms[1], (0, -0.12, -0.95), s=1.0)
    pz.rotation_euler = (R(-60), 0, 0)
    b.key(1, armR=-95, armRz=0, body=-22, head=22)
    talk(b, C, moods=((0, "nervous", "worried"),), f0=C.w("can"))
    cam = (0.8, -0.4, 1.6)
    S.bubble(["CAN I HAVE", "A FIZZA?"], (0.3, 1.9, 2.3), cam, C.w("can"), None, size=0.08, tail=1,
             txt="#868e96")
    K.camera(1, C.n, cam, (0.78, -0.1, 1.6), (0.55, 2.0, 1.55), lens=34)


def s26(C):
    kids = school(C.n)
    for k in kids:
        S.pencil(k.arms[1], (0, -0.1, -1.0), s=1.3)
        k.key(1, armR=-120, armRz=-10)
        k.face_seq([(0, "nervous")])
    r = ruby((0.0, -0.6, 0), 180, face="deadpan", scale=0.8)
    Q.sit(r, 1, hipz=-0.27, legs=-80)
    t = teacher()
    fy = C.w("yelled")
    t.key(1, armR=0)
    t.key(fy, armR=-150, armRz=-10)
    t.face_seq([(0, "determined"), (fy, "scream")])
    cam = (1.4, -2.9, 2.75)
    S.bubble(["FUT YOUR FENCILS", "DOWN, FLEASE!"], (0.0, 2.4, 3.6), cam, fy + 2, None, size=0.2, tail=1)
    K.camera(1, C.n, cam, (1.2, -2.4, 2.7), (0.3, 2.0, 1.9), lens=28)


P_SIGNS = [("FREE THE F",), ("WE WANT", "FIZZA!"), ("FENCILS?!",), None, ("GIVE IT", "BACK!"), ("UN-BAN P",)]


def s27(C):
    S.town_square(seed=5, poster=None)
    K.SUN_FROM = SIDE_SUN
    S.falling_banner(BANNER, -10, "poster_nop.png", W=2.0)
    m = podium_mayor(face="nervous")
    fp = C.w("panicked")
    ff = C.w("Fine")
    m.key(fp, armL=0, armR=0)
    m.key(fp + 6, armL=-160, armR=-160, armLz=-25, armRz=-25, hipz=0.1)
    for f in range(fp + 6, C.n, 4):
        m.key(f, hipz=0.1 if (f // 4) % 2 else 0.0, armLz=-25 + (10 if (f // 4) % 2 else 0))
    m.face_seq([(0, "nervous"), (fp, "scream"), (ff, "nervous")])
    march_crowd(C, P_SIGNS, seed=4, n=18, y0=-7.0, march=(0, 6.0), face="determined")
    cam2 = (1.4, 6.2, 2.6)
    S.bubble(["FINE! WE GO BACK", "TO THE OLD RULE!"], (0.4, 12.0, 4.7), cam2, ff, None, size=0.22, tail=-1)
    c1 = K.camera(1, fp, (2.2, 10.2, 4.2), (2.5, 9.8, 4.4), (0.0, 0.0, 1.6), (0.0, 2.0, 1.6), lens=28)
    c2 = K.camera(fp, C.n, cam2, (1.2, 7.0, 2.7), (0.0, 12.4, 3.0), lens=28)
    cams((1, c1), (fp, c2))


def s28(C):
    S.town_square(seed=5, poster=None)
    K.SUN_FROM = SIDE_SUN
    S.falling_banner(BANNER, -10, "poster_nop.png", W=2.0)
    m = podium_mayor(face="deadpan")
    r = ruby((1.0, 6.0, PL), 180, face="determined")
    talk(r, C, moods=((0, "happy", "determined"),), f1=C.w("The") - 2)
    r.key(1, armR=-60, armRz=30, headtilt=8)
    ft = C.w("The")
    camr = (1.3, 9.4, 2.4)
    S.bubble(["WAIT.", "WHICH ONE?"], (0.65, 6.1, 3.35), camr, 2, None, size=0.13, tail=1)
    m.face_seq([(0, "deadpan")])
    camm = (0.4, 8.6, 2.7)
    S.bubble(["THE", "FIRTHT ONE."], (0.55, 12.3, 4.2), camm, ft, None, size=0.15, tail=-1)
    c1 = K.camera(1, ft, camr, (1.25, 9.1, 2.4), (1.0, 6.0, 2.15), lens=32)
    c2 = K.camera(ft, C.n, camm, (0.35, 9.0, 2.7), (0.0, 12.45, 2.95), lens=32)
    cams((1, c1), (ft, c2))


def s29(C):
    pb = S.town_square(seed=5)
    wk = P.char("worker", (-4.8, 7.9, PL), 90, P.CROWD[3], face="happy")
    V.ladder((-4.9, 8.2, PL), PL + 3.6, rot=0, lean=0, w=0.7)
    wk.key(1, z=PL + 1.6, armR=-150, armRz=-30)
    for f in range(1, 16, 4):
        wk.key(f, armR=-150 if (f // 4) % 2 else -120)
    r = ruby((-4.4, 3.6, PL), 0, face="deadpan")
    r.key(1, armR=-158, armRz=-38, headx=10)
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, (-5.0, -2.4, 3.2), a, (-6.0, 8.0, 3.6), tg, lens=SEAM_LENS)


# ===================================================================== main
if __name__ == "__main__":
    sid = sys.argv[1]
    C = Ctx(sid)
    s = K.reset(samples=6)
    globals()[sid](C)
    for cu in bpy.data.curves:
        if isinstance(cu, bpy.types.TextCurve):
            cu.font = U.bold_font()
    print("SHOT", sid, "frames", C.n)
    if "--build" in sys.argv:
        sys.exit(0)
    if "--still" in sys.argv:
        fr = [int(a) for a in sys.argv[sys.argv.index("--still") + 1:]] or [C.n // 2]
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for f in fr:
            f = min(max(f, 1), C.n)
            s.frame_set(f)
            s.render.filepath = os.path.join(OUT, "stills", f"{sid}_{f}.png")
            bpy.ops.render.render(write_still=True)
    else:
        K.render(os.path.join(OUT, "frames", sid) + "/", 1, C.n)
