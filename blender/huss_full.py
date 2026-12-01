"""Full LOOP video 6: 'In this town, saying huss is forbidden.'
usage: python huss_full.py <shot_id> [--build | --still f1 f2 ...]
Wide shots when we arrive somewhere, close-ups on faces, push-ins on punchlines. Every HUSS is also a speech bubble.
Loop seam: s34 pushes into the 9:16 'NO HUSSING' poster until it fills the frame; s01 starts on the identical poster
and pulls back (the poster is emissive, so the two frames match).
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
import props3 as U
import props4 as V
import props5 as S
import props6 as H
from mathutils import Vector
bpy = K.bpy
R = math.radians
OUT = os.path.join(K.HERE, "out/huss")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
PL = 0.1            # plaza surface height
SEAM_LENS = 30
SEAM_FILL = 1.04
POSTER_TEX = "poster_nohuss.png"
HUSS = ["HUSS! HUSS!", "HUSS!"]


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


def keyloc(o, pairs, linear=True):
    """pairs: [(frame, (x, y, z)), ...]"""
    for f, p in pairs:
        o.location = p
        o.keyframe_insert("location", frame=f)
    if linear:
        K._linear(o)


def keyscale(o, pairs):
    for f, s in pairs:
        o.scale = (s,) * 3 if isinstance(s, (int, float)) else s
        o.keyframe_insert("scale", frame=f)


def strain(c, f0, f1, amp=4, step=3):
    for f in range(f0, f1, step):
        c.key(f, lean=amp if (f // step) % 2 else -amp, headtilt=amp if (f // step) % 2 else -amp)


def sit(c, f=1, hipz=-0.27):
    c.key(f, hipz=hipz, legL=-90, legR=-90)


def sign_post(loc, rot, tex, W=1.2, h=1.6):
    r = K.empty("spost", loc)
    r.rotation_euler = (0, 0, rot)
    K.box("spp", (0.1, 0.1, h), (0, 0.06, h / 2), K.mat(K.hexc("#868e96"), 0.4, metal=0.5), 0.01, r)
    b = H.emit_board((0, 0, h + W * 0.33 - 0.05), 0.0, tex, W, strength=0.9, frame="#adb5bd")
    b.parent = r
    return r


def street(seed=4):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    K.neighborhood(day=True, seed=seed)


def steam(loc, f0, f1, n=10, seed=3, rise=0.6):
    rnd = random.Random(seed)
    m = K.mat(K.hexc("#f1f3f5"), 0.9, emit=0.3)
    for i in range(n):
        st = f0 + int(i * (f1 - f0) / n)
        p = K.prim("ico", "steam", loc, (0.02,) * 3, m, subdivisions=2)
        p.keyframe_insert("location", frame=st)
        p.keyframe_insert("scale", frame=st)
        p.location = (loc[0] + rnd.uniform(-0.15, 0.15), loc[1] + rnd.uniform(-0.1, 0.1), loc[2] + rise)
        p.scale = (0.07,) * 3
        p.keyframe_insert("location", frame=st + 26)
        p.keyframe_insert("scale", frame=st + 26)
        K.vis(p, st, st + 27)


def steam_lines(loc, f0, f1, n=3, h=0.32, seed=2):
    """Cartoon heat/steam squiggles rising from a spot."""
    rnd = random.Random(seed)
    m = K.mat(K.hexc("#ffffff"), 0.5, emit=1.2)
    for i in range(n):
        x = loc[0] + (i - (n - 1) / 2) * 0.09
        piv = K.empty("stl", (x, loc[1], loc[2]))
        for k in range(3):
            seg = K.box("stls", (0.025, 0.025, h / 3), (0.03 * (1 if k % 2 else -1), 0, h / 6 + k * h / 3),
                        m, 0.01, piv)
            seg.rotation_euler = (0, R(25 if k % 2 else -25), 0)
        ph = rnd.randint(0, 10)
        for f in range(f0 - ph, f1 + 12, 12):
            piv.location = (x, loc[1], loc[2])
            piv.scale = (1, 1, 0.2)
            piv.keyframe_insert("location", frame=f)
            piv.keyframe_insert("scale", frame=f)
            piv.location = (x, loc[1], loc[2] + 0.12)
            piv.scale = (1, 1, 1.0)
            piv.keyframe_insert("location", frame=f + 8)
            piv.keyframe_insert("scale", frame=f + 8)
            piv.location = (x, loc[1], loc[2] + 0.2)
            piv.scale = (1, 1, 0.05)
            piv.keyframe_insert("location", frame=f + 11)
            piv.keyframe_insert("scale", frame=f + 11)


def town(poster=True, seed=5):
    return S.town_square(seed=seed, poster=POSTER_TEX if poster else None)


def puddle(loc, f0, f1, f_shrink=None, r_=1.6):
    p = K.prim("cyl", "puddle", loc, (r_, r_, 0.01), H.black_mat(), vertices=32)
    keyscale(p, [(f0, (0.01, 0.01, 1)), (f1, (1, 1, 1))])
    if f_shrink:
        keyscale(p, [(f_shrink, (1, 1, 1)), (f_shrink + 5, (0.01, 0.01, 1))])
    return p


# ===================================================================== SHOTS
def s01(C):
    pb = town()
    r = ruby((-4.4, 6.4, PL), 0, face="smile")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(20, armR=-150, armRz=-30, headtilt=-8)
    talk(r, C)
    w = P.char("walker", (3, 2.0, PL), 0, P.CROWD[2], face="nervous")
    w.walk(1, C.n + 10, (6, 2.0), (-1, 2.4), step=8, swing=0)
    w.key(1, armR=-128, armRz=-36, armL=0)
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, a, (-3.2, -5.2, 2.8), tg, (-3.6, 8.0, 3.3), lens=SEAM_LENS)


JAR_GUY = (4.4, 0.4)


def jar_guy(C, face="strain"):
    g = P.char("guy", (*JAR_GUY, PL), 20, P.CROWD[0], face=face)
    return g


def bench_reader(C):
    b = P.char("reader", (5.65, 1.6, 0.0), 0, P.CROWD[4], face="smile")
    sit(b)
    K.box("paper", (0.9, 0.04, 0.6), (0, -0.62, 0.6), K.mat(K.hexc("#f1f3f5"), 0.7), 0.01, b.hip)
    b.key(1, armL=-75, armR=-75, armLz=18, armRz=18)
    return b


def s02(C):
    town()
    g = jar_guy(C, "determined")
    jar, lid = H.pickle_jar(g.hip, (0, -0.62, 0.5), s=1.0)
    g.key(1, armL=-72, armR=-72, armLz=32, armRz=32)
    fh = C.w("huss")
    g.face_seq([(0, "determined"), (fh - 2, "strain")])
    strain(g, fh - 2, C.n + 1)
    for f in range(fh - 2, C.n + 1, 6):
        lid.rotation_euler = (0, 0, R(25 if (f // 6) % 2 else -10))
        lid.keyframe_insert("rotation_euler", frame=f)
    b = bench_reader(C)
    b.key(fh + 10, head=0)
    b.key(fh + 18, head=35, headx=-6)
    b.face_seq([(0, "smile"), (fh + 16, "shock")])
    cam = (6.5, -5.4, 2.4)
    S.bubble(HUSS, (3.6, 0.6, PL + 3.45), cam, fh, None, size=0.2, tail=1)
    K.camera(1, C.n, cam, (6.2, -4.8, 2.35), (4.8, 1.2, 1.85), (4.8, 1.2, 1.9), lens=28)


def s03(C):
    town()
    g = jar_guy(C, "strain")
    g.key(1, armL=-72, armR=-72, armLz=32, armRz=32)
    ft = C.w("takes")
    fa = C.w("away")
    hs = H.husser("husser", (4.4, 3.6, -7.0), 0, s=2.2, eyes_on=16)
    keyloc(hs.root, [(1, (4.4, 3.6, -7.0)), (14, (4.4, 3.6, PL))], linear=False)
    hs.key(1, armL=0, armR=0, armLz=6, armRz=6)
    hs.key(ft - 8, armL=-20, armR=-20, armLz=-30, armRz=-30)
    hs.key(ft, armL=-80, armR=-80, armLz=14, armRz=14, lean=12)
    hs.key(ft + 8, armL=-60, armR=-60, armLz=14, armRz=14, lean=0)
    puddle((4.4, 3.6, PL + 0.012), 1, 8, fa + 6, r_=1.9)
    g.face_seq([(0, "strain"), (18, "shock"), (ft, "scream")])
    g.key(16, rot=20, head=0)
    g.key(24, rot=170, headx=-25)
    keyloc(g.root, [(ft, (*JAR_GUY, PL)), (ft + 6, (4.4, 1.9, 2.1))], linear=False)
    g.key(ft + 2, armL=150, armR=150, armLz=-20, armRz=-20, legL=-25, legR=25)
    for f in range(ft + 4, fa + 2, 4):
        g.key(f, legL=-30 if (f // 4) % 2 else 30, legR=30 if (f // 4) % 2 else -30)
    keyloc(hs.root, [(fa - 1, (4.4, 3.6, PL)), (fa + 6, (4.4, 3.6, -7.5))], linear=False)
    keyloc(g.root, [(fa - 1, (4.4, 1.9, 2.1)), (fa + 6, (4.4, 2.4, -5.5))], linear=False)
    jr, lid = H.pickle_jar(None, (4.6, -0.16, PL + 1.45))
    keyloc(jr, [(ft, (4.6, -0.16, PL + 1.45)), (ft + 7, (4.7, -0.3, PL + 0.27))], linear=False)
    keyloc(lid, [(ft + 7, (0, 0, 0.29)), (ft + 11, (0.1, -0.1, 1.1)), (ft + 17, (0.4, -0.3, -0.22))], linear=False)
    b = bench_reader(C)
    b.key(1, head=35, headx=-6)
    b.face_seq([(0, "shock")])
    b.key(ft, armL=-75, armR=-75)
    b.key(ft + 5, armL=-160, armR=-160, armLz=-20, armRz=-20)
    K.camera(1, C.n, (7.4, -7.4, 1.8), (6.9, -6.7, 1.9), (4.5, 2.0, 3.2), (4.5, 2.0, 3.0), lens=26)
    K.shake(bpy.context.scene.camera, fa, fa + 8, 0.05)


def s04(C):
    street(seed=2)
    mb, door, flag = H.mailbox(1.3, -5.6, R(180))
    r = ruby((0.55, -5.15, 0.18), 160, face="smile")
    fo = 10
    door.keyframe_insert("rotation_euler", frame=fo)
    door.rotation_euler = (R(-100), 0, 0)
    door.keyframe_insert("rotation_euler", frame=fo + 6)
    r.key(1, armR=0, armRz=4, body=0, headx=0)
    r.key(fo, armR=-80, armRz=20, body=-30, head=-20)
    r.key(fo + 8, armR=-85, armRz=24, body=-35, head=-30, lean=10, headx=10)
    H.moth((1.3, -5.15, 1.55), fo + 12, fo + 50)
    fy = C.w("They")
    r.key(fy, armR=-85, armRz=24, body=-35, head=-30, lean=10)
    r.key(fy + 6, armR=0, armRz=4, body=0, head=0, lean=0, headx=0)
    talk(r, C, moods=((0, "sad", "deadpan"), (fy, "sad", "deadpan")), f0=fy)
    K.camera(1, C.n, (0.0, -1.9, 2.15), (0.1, -2.3, 2.1), (0.95, -5.4, 1.7), lens=26)


STRONG_AT = (0.0, 1.2)


def strongman(face="determined"):
    c = P.char("strong", (*STRONG_AT, 0.0), 0, H.STRONG, face=face, scale=1.2)
    H.muscles(c)
    H.headband(c, "#ffd43b")
    return c


def onlookers(n=4, face="happy", seed=2):
    out = []
    spots = [(-4.2, 4.6), (-2.6, 5.0), (3.0, 4.8), (4.6, 4.4)][:n]
    for i, (x, y) in enumerate(spots):
        c = P.char(f"ol{i}", (x, y, 0.18), 180 + (20 if x < 0 else -20) - 180, P.CROWD[(i + seed) % 8], face=face)
        out.append(c)
    return out


def lifted_car(f_pump0, f_pump1, period=12):
    car = K.car(STRONG_AT[0], STRONG_AT[1] + 0.1, 0, "#1c7ed6")
    for f in range(f_pump0, f_pump1 + 1, period // 2):
        up = ((f - f_pump0) // (period // 2)) % 2 == 0
        car.location = (STRONG_AT[0], STRONG_AT[1] + 0.1, 3.05 if up else 2.75)
        car.keyframe_insert("location", frame=f)
    return car


def pump(c, f0, f1, period=12):
    for f in range(f0, f1 + 1, period // 2):
        up = ((f - f0) // (period // 2)) % 2 == 0
        c.key(f, armL=-180 if up else -158, armR=-180 if up else -158, armLz=-6, armRz=-6, hipz=0 if up else -0.08)


def s05(C):
    street(seed=4)
    st = strongman()
    fh = C.w("Huss")
    pump(st, 1, C.n + 6)
    lifted_car(1, C.n + 6)
    st.face_seq([(0, "determined"), (fh - 2, "strain")])
    strain(st, fh - 2, C.n + 1, amp=3)
    for i, c in enumerate(onlookers(4)):
        c.face_seq([(0, "happy"), (fh + 4 + i * 2, "shock")])
        c.key(1, armL=0, armR=0)
        c.key(10 + i * 3, armL=-150, armR=-150, armLz=-20, armRz=-20)
        c.key(18 + i * 3, armL=-130, armR=-130, armLz=-25, armRz=-25)
    cam = (3.2, -6.6, 2.4)
    S.bubble(HUSS, (1.9, 1.0, 5.1), cam, fh, None, size=0.28, tail=-1)
    K.camera(1, C.n, cam, (2.8, -5.9, 2.5), (0.2, 1.2, 2.6), (0.2, 1.2, 2.5), lens=26)


def s06(C):
    street(seed=4)
    fo = C.w("out")
    fc = C.w("came")
    fb = C.w("on")
    st = strongman("strain")
    pump(st, 1, fo + 2)
    car = lifted_car(1, fo + 2)
    keyscale(st.root, [(fo + 1, 1.2), (fo + 2, 0.001)])
    car.keyframe_insert("location", frame=fo + 2)
    car.keyframe_insert("rotation_euler", frame=fo + 2)
    car.location = (0.3, 2.4, 0.0)
    car.rotation_euler = (R(4), R(-3), R(12))
    car.keyframe_insert("location", frame=fo + 6)
    car.keyframe_insert("rotation_euler", frame=fo + 6)
    for x in (-0.2, 0.22):
        sh = H.sneaker((x, 0.4, 0.05), R(8 if x > 0 else -6))
        K.vis(sh, fo + 3, None)
    steam_lines((-0.2, 0.42, 0.3), fb, C.n + 12, seed=2)
    steam_lines((0.22, 0.42, 0.3), fb, C.n + 12, seed=5)
    obs = onlookers(4, face="happy")
    for i, c in enumerate(obs):
        c.key(1, armL=-130, armR=-130, armLz=-25, armRz=-25)
        c.face_seq([(0, "happy"), (fb, "shock")])
        c.key(fb, armL=-130, armR=-130, armLz=-25, armRz=-25)
        c.key(fb + 4, armL=-150, armR=-150, armLz=-28, armRz=-28)
    cam = K.camera(1, C.n, (2.6, -5.4, 2.3), (2.2, -4.6, 2.0), (0.0, 1.6, 2.0), (0.0, 1.6, 1.4), lens=30)
    H.blackout(cam, [(fo, fb), (fb + 2, fb + 4)], eyes=[(fo + 6, fb, (0.0, 0.03))])


def s07(C):
    street(seed=4)
    car = K.car(0.3, 2.4, R(12), "#1c7ed6")
    car.rotation_euler = (R(4), R(-3), R(12))
    for x in (-0.2, 0.22):
        H.sneaker((x, 0.4, 0.05), R(8 if x > 0 else -6))
    steam_lines((-0.2, 0.42, 0.3), 1, C.n + 12, seed=2)
    steam_lines((0.22, 0.42, 0.3), 1, C.n + 12, seed=5)
    for i, c in enumerate(onlookers(2, face="shock")):
        pass
    K.camera(1, C.n, (0.75, -1.5, 0.75), (0.6, -1.15, 0.65), (0.0, 0.45, 0.3), (0.0, 0.45, 0.28), lens=32)


def sue(loc, rot=90, face="determined"):
    c = P.char("sue", loc, rot, H.SUE, face=face)
    H.headband(c)
    return c


def s08(C):
    H.race_track(stands_crowd=40, f1=C.n + 10, cheer_f=1)
    fh = C.w("Huss")
    x0, x1 = -16.0, 1.5
    s = sue((x0, 0.0, 0.06), 90)
    s.run(1, C.n, (x0, 0.0), (x1, 0.0))
    s.face_seq([(0, "determined"), (fh - 2, "strain")])
    for k, (yy, sp) in enumerate(((-1.6, P.CROWD[5]), (1.6, P.CROWD[3]))):
        o = P.char(f"runner{k}", (x0 - 3, yy, 0.06), 90, sp, face="strain")
        o.run(1, C.n, (x0 - 3.5 - k, yy), (x1 - 5.5 - k * 1.2, yy))
    cam0, cam1 = (-15.0, -8.5, 2.4), (0.5, -8.5, 2.4)
    xh = x0 + (x1 - x0) * (fh - 1) / (C.n - 1)
    b = S.bubble(HUSS, (xh + 1.8, 0.0, 3.6), ((cam0[0] + cam1[0]) / 2, -8.5, 2.4), fh, None, size=0.26, tail=-1)
    keyloc(b, [(fh, (xh + 1.8, 0.0, 3.6)), (C.n, (x1 + 1.8, 0.0, 3.6))])
    K.camera(1, C.n, cam0, cam1, (-14.0, 0.0, 1.8), (1.0, 0.0, 1.8), lens=26)


def s09(C):
    H.race_track(stands_crowd=40, f1=C.n + 10, cheer_f=1)
    H.finish_tape(f_break=8)
    fn = C.w("nothing")
    s = sue((4.0, 0.0, 0.06), 90)
    s.run(1, fn + 4, (4.0, 0.0), (29.5, 0.0))
    keyscale(s.root, [(fn + 3, 1.0), (fn + 6, 0.001)])
    s.face_seq([(0, "happy")])
    for k, (yy, sp) in enumerate(((1.6, P.CROWD[5]), (3.2, P.CROWD[3]))):
        o = P.char(f"runner{k}", (-1.0, yy, 0.06), 90, sp, face="strain")
        o.run(1, 30 + k * 8, (-1.5 - k, yy), (6.5 + k * 0.5, yy))
        o.key(32 + k * 8, rot=90)
        o.key(40 + k * 8, rot=60 if k == 0 else 120, head=0)
        o.face_seq([(0, "strain"), (30 + k * 8, "shock")])
    H.void_hole((30.5, 0.0, 0.06), 2.2, R(-90))
    K.camera(1, C.n, (0.5, -3.6, 2.8), (2.5, -3.0, 2.8), (10.0, 0.0, 1.4), (24.0, 0.0, 2.0), lens=30)


def s10(C):
    H.race_track(stands_crowd=40, f1=C.n + 10, cheer_f=None)
    S.screen((0.0, 5.0, 3.6), 0.0, "race_board.png", W=5.0)
    K.box("rbpole", (0.2, 0.2, 2.2), (0, 5.2, 1.1), K.mat(K.hexc("#495057"), 0.4))
    r = ruby((1.15, 1.4, 0.06), -10, face="deadpan")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(8, armL=-35, armR=-35, armLz=-50, armRz=-50, headtilt=8)
    talk(r, C, moods=((0, "deadpan", "deadpan"),))
    K.camera(1, C.n, (0.7, -2.9, 2.4), (0.7, -2.4, 2.4), (0.4, 3.0, 2.6), lens=26)


GUS_AT = (-0.65, 2.6)


def gus(face="happy"):
    c = P.char("gus", (*GUS_AT, 0.1), 90, H.GUS, face=face)
    H.headset(c)
    sit(c)
    return c


def stage_set():
    H.stage_room()
    ch, top = H.gaming_chair((GUS_AT[0] - 0.12, GUS_AT[1], 0.1), R(90))
    H.gaming_desk(0.55, GUS_AT[1], R(-90))
    return ch, top


def audience(n=12, f1=200, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        x = -5 + (i % 6) * 2.0 + rnd.uniform(-0.3, 0.3)
        y = -3.0 - (i // 6) * 1.6
        c = P.char(f"aud{i}", (x, y, 0), 180, P.CROWD[(i + seed) % 8], face="happy", scale=0.95)
        c.dance(1 + rnd.randint(0, 6), f1, style=0, beat=12 + rnd.randint(0, 3))
        stick = K.box("glow", (0.06, 0.06, 0.5), (0, 0, -0.9), K.mat(K.hexc(("#69db7c", "#f783ac", "#66d9e8")[i % 3]), 0.3,
                                                                     emit=8), 0.01, c.arms[1])


def s11(C):
    ch, top = stage_set()
    g = gus("determined")
    fv = C.w("vanished")
    for f in range(1, fv, 3):
        g.key(f, armL=-75 + (6 if (f // 3) % 2 else -4), armR=-75 + (-5 if (f // 3) % 2 else 6), armLz=20, armRz=20)
    g.face_seq([(0, "determined"), (12, "strain")])
    keyscale(g.root, [(fv, 1.0), (fv + 1, 0.001)])
    top.keyframe_insert("rotation_euler", frame=fv + 1)
    top.rotation_euler = (0, 0, R(-540))
    top.keyframe_insert("rotation_euler", frame=C.n + 30)
    K._linear(top)
    audience(12, C.n + 10)
    cam = (-3.8, -7.0, 5.2)
    S.bubble(HUSS, (-1.7, 2.4, 3.4), cam, 10, fv, size=0.24, tail=1)
    c = K.camera(1, C.n, cam, (-3.4, -6.2, 5.0), (-0.3, 2.6, 1.9), (-0.4, 2.6, 1.6), lens=26)
    H.blackout(c, [(fv - 1, fv + 2)], eyes=[(fv - 1, fv + 2, (0.0, 0.02))])


def s12(C):
    ch, top = stage_set()
    top.rotation_euler = (0, 0, R(-200))
    top.keyframe_insert("rotation_euler", frame=1)
    top.rotation_euler = (0, 0, R(-560))
    top.keyframe_insert("rotation_euler", frame=C.n)
    K._linear(top)
    hs = K.empty("hsdrop", (0, 0, 0.12), top)
    m = K.mat(K.hexc("#212529"), 0.4)
    K.box("hsband", (0.5, 0.08, 0.06), (0, -0.05, 0.0), m, 0.02, hs)
    for sx in (-0.25, 0.25):
        K.box("hscup", (0.1, 0.2, 0.2), (sx, -0.05, 0.05), m, 0.03, hs)
    K.camera(1, C.n, (-2.5, 0.9, 1.75), (-2.3, 1.15, 1.7), (-0.6, 2.6, 1.15), lens=30)


def s13(C):
    H.hallway()
    H.plate_tower(1.05, 1.7, n=13)
    mom = P.char("gusmom", (-0.55, 1.05, 0), 165, H.GUSMOM, face="smile")
    pl = H.plate((0, 0, 0), food=True, parent=mom.arms[1])
    pl.location = (0, -0.25, -0.95)
    fk = 6
    mom.key(1, armL=0, armLz=4)
    for i in range(3):
        mom.key(fk + i * 5, armL=-100, armLz=-10)
        mom.key(fk + i * 5 + 2, armL=-75, armLz=-10)
    mom.key(fk + 16, armL=0, armLz=4)
    mom.key(1, armR=-80, armRz=10)
    cam = (2.3, -3.7, 2.1)
    S.bubble(["DINNER,", "SWEETIE!"], (-0.75, 0.9, 3.05), cam, fk + 4, None, size=0.16, tail=1)
    talk(mom, C, moods=((0, "happy", "smile"),), f0=200)
    K.camera(1, C.n, cam, (2.1, -3.3, 2.05), (0.25, 1.5, 1.7), lens=28)


SIGNS = [((-2.2, 0.6), R(10), "sign_nohuss.png"), ((2.6, 1.8), R(-15), "sign_shhh.png"),
         ((-5.0, 3.8), R(15), "sign_zone.png"), ((5.0, 4.8), R(-10), "sign_nohuss.png"),
         ((0.6, 6.0), 0.0, "sign_shhh.png"), ((-2.6, 9.6), 0.0, "sign_nohuss.png"),
         ((3.6, 9.4), 0.0, "sign_zone.png"), ((-8.6, 2.2), R(20), "sign_shhh.png")]


def signs():
    for (x, y), rot, tex in SIGNS:
        sign_post((x, y, PL), rot, tex, W=1.3)


def hand_mouth(c, f=1):
    c.key(f, armR=-128, armRz=-36, armL=0)


def s14(C):
    town()
    signs()
    for k, (a, b) in enumerate((((-6, 2.6), (2, 2.8)), ((5, 7.0), (-2, 6.6)), ((1.5, -0.8), (5.5, 0.2)))):
        w = P.char(f"mw{k}", (*a, PL), 0, P.CROWD[(k + 3) % 8], face="nervous")
        w.walk(1, C.n + 10, a, b, step=8, swing=0)
        hand_mouth(w)
    K.camera(1, C.n, (-5.0, -5.4, 3.4), (-1.0, -5.8, 3.1), (-2.4, 4.0, 2.0), (1.4, 4.0, 2.0), lens=24)


def lifter(name, loc, rot, spec=None, face="puff", s=1.0):
    c = P.char(name, loc, rot, spec or H.LIFTER, face=face, scale=s)
    H.muscles(c)
    return c


def s15(C):
    H.gym()
    a = lifter("la", (-2.3, 3.2, 0), 15, P.CROWD[1])
    for k, arm in enumerate(a.arms):
        H.dumbbell(arm, (0, 0, -0.9), (0, 0, R(90)))
    for f in range(1, C.n + 10, 12):
        a.key(f, armL=-10, armR=-10, armLz=6, armRz=6)
        a.key(f + 6, armL=-110, armR=-110, armLz=6, armRz=6)
    b = lifter("lb", (0.2, 2.0, 0), 0, H.LIFTER)
    bar = H.barbell((0.2, 2.2, 1.8))
    for f in range(1, C.n + 10, 16):
        b.key(f, hipz=0.0, armL=-20, armR=-20, armLz=-80, armRz=-80)
        b.key(f + 8, hipz=-0.45, armL=-20, armR=-20, armLz=-80, armRz=-80)
        bar.location = (0.2, 2.2, 1.8)
        bar.keyframe_insert("location", frame=f)
        bar.location = (0.2, 2.2, 1.35)
        bar.keyframe_insert("location", frame=f + 8)
    c = lifter("lc", (2.5, 3.3, 0), -15, P.CROWD[6])
    H.dumbbell(c.arms[1], (0, 0, -0.9), (0, 0, R(90)))
    for f in range(1, C.n + 10, 14):
        c.key(f, armR=-160, armRz=-10, armL=0)
        c.key(f + 7, armR=-100, armRz=-10)
    t = P.char("tiptoe", (-2.0, 0.2, 0), -70, P.CROWD[5], face="nervous")
    t.walk(1, C.n + 10, (-2.2, -0.6), (1.4, -0.3), step=10, swing=14)
    t.key(1, armR=-128, armRz=-36)
    K.camera(1, C.n, (0.1, -6.4, 2.9), (0.1, -5.8, 2.8), (0.0, 2.2, 1.8), lens=24)


def s16(C):
    H.gym()
    fa = C.w("Hus")
    fh = C.w("hello")
    fc = C.w("Close")
    g = lifter("lifter", (0.3, 1.2, 0), 0, H.LIFTER, face="puff")
    bar = H.barbell((0.3, 1.2, 2.6), w=2.1)
    for f in range(1, fa, 12):
        g.key(f, armL=-180, armR=-180, armLz=0, armRz=0, hipz=0)
        g.key(f + 6, armL=-172, armR=-172, armLz=0, armRz=0, hipz=-0.05)
        bar.location = (0.3, 1.2, 2.6)
        bar.keyframe_insert("location", frame=f)
        bar.location = (0.3, 1.12, 2.5)
        bar.keyframe_insert("location", frame=f + 6)
    g.key(fa, armL=-180, armR=-180, armLz=0, armRz=0, hipz=0)
    bar.location = (0.3, 1.2, 2.6)
    bar.keyframe_insert("location", frame=fa)
    g.face_seq([(0, "puff"), (fa, "strain"), (fa + 8, "shock"), (fh, "nervous"), (fc, "smile")])
    # drops the bar, slaps a hand over his mouth, then waves
    bar.keyframe_insert("rotation_euler", frame=fa + 8)
    keyloc(bar, [(fa + 8, (0.3, 1.2, 2.6)), (fa + 14, (0.3, 0.3, 0.32))], linear=False)
    bar.rotation_euler = (R(20), 0, R(8))
    bar.keyframe_insert("rotation_euler", frame=fa + 14)
    g.key(fa + 8, armL=-180, armR=-180, armLz=0, armRz=0)
    g.key(fa + 12, armL=0, armR=-128, armLz=4, armRz=-36)
    g.key(fh - 2, armR=-128, armRz=-36, armL=0)
    g.key(fh + 2, armR=-165, armRz=20)
    for i in range(4):
        g.key(fh + 4 + i * 4, armR=-165, armRz=30 if i % 2 else -5)
    g.key(fc, armR=-150, armRz=-40, headx=6)
    g.key(fc + 8, armR=-130, armRz=-60, headx=0)
    cam = (0.9, -2.4, 2.4)
    S.bubble(["HUS..."], (-0.25, 0.9, 3.3), cam, fa, fh - 2, size=0.15, tail=1)
    S.bubble(["...HELLO!"], (-0.15, 0.9, 3.3), cam, fh, None, size=0.15, tail=1)
    for k, (x, y, rot) in enumerate(((-2.4, 3.4, -150), (2.6, 3.6, 150))):
        o = lifter(f"stare{k}", (x, y, 0), 180, P.CROWD[k + 1], face="puff")
        o.key(fa + 3, rot=180)
        o.key(fa + 9, rot=51 if x < 0 else 316)
        o.face_seq([(0, "puff"), (fa + 6, "shock"), (fc + 4, "deadpan")])
    K.camera(1, C.n, cam, (0.85, -2.1, 2.35), (0.2, 1.2, 2.3), lens=28)


RUBY_ROOM = (0.4, 1.4)


def s17(C):
    H.bedroom()
    r = ruby((*RUBY_ROOM, 0), 0, face="sly")
    r.key(1, armR=0, armRz=4)
    r.key(10, armR=-165, armRz=8, headtilt=-6)
    talk(r, C, moods=((0, "sly", "sly"),))
    K.camera(1, C.n, (0.75, -1.9, 2.1), (0.7, -1.6, 2.1), (0.4, 1.4, 2.05), lens=32)


def s18(C):
    H.bedroom()
    f1, f2, f3 = C.w("strongest"), C.w("fastest"), C.w("best")
    fc = C.w("choosing")
    r = ruby((2.8, 2.75, 0), -25, face="determined")
    r.key(1, armL=0, armLz=4, body=0)
    for k, (fw, xz) in enumerate(((f1, -95), (f2, -105), (f3, -112))):
        r.key(fw, armL=-25, armLz=xz, body=-10 - k * 4, head=-25)
    r.key(fc - 6, armL=-25, armLz=-112, body=-18, head=-25, rot=-25)
    r.key(fc, armL=0, armLz=4, body=0, head=0, rot=-5)
    r.key(fc + 4, armL=-150, armR=-150, armLz=-22, armRz=-22)
    talk(r, C, moods=((0, "determined", "determined"), (fc, "shock", "shock")))
    ring_m = K.mat(K.hexc("#ff3b3b"), 0.3, emit=6)
    for fw, x in ((f1, 0.26 - 0.03), (f2, 1.2), (f3, 2.14)):
        rg = K.prim("torus", "hl", (x, 3.72, 2.6), (1.0, 1.0, 1.25), ring_m, rot=(R(90), 0, 0), major_radius=0.36,
                    minor_radius=0.035)
        keyscale(rg, [(fw - 1, 0.01), (fw + 3, 1.15), (fw + 6, 1.0)])
        K.vis(rg, fw, None)
    c1 = K.camera(1, fc, (1.85, -1.5, 2.4), (1.95, -1.0, 2.4), (1.75, 3.6, 2.35), (1.85, 3.6, 2.35), lens=26)
    c2 = K.camera(fc, C.n, (2.5, -0.2, 2.25), (2.6, 0.8, 2.2), (2.8, 2.75, 2.1), lens=28)
    cams((1, c1), (fc, c2))


def s19(C):
    H.bedroom()
    r = ruby((3.7, 0.6, 0), -95, face="happy")
    r.key(1, armR=0, armRz=4)
    r.key(8, armR=-95, armRz=0)
    K.box("thumb", (0.13, 0.22, 0.14), (0, -0.27, -0.7), K.mat(K.hexc(K.SKIN), 0.6), 0.04, r.arms[1])
    talk(r, C, moods=((0, "happy", "smile"),))
    K.camera(1, C.n, (1.2, 0.05, 2.2), (1.45, 0.15, 2.2), (4.2, 0.6, 2.1), lens=28)


MACHINE_AT = (-0.9, 0.9)


def mom(loc, rot=0, face="happy", bowling=False):
    c = P.char("mom", loc, rot, H.MOM, face=face)
    if bowling:
        H.bowling_shirt(c)
    else:
        H.goggles(c)
    return c


def s20(C):
    H.garage(night=False)
    H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10)
    U.sparkles((MACHINE_AT[0], MACHINE_AT[1] - 0.3, 1.6), 1, C.n, n=10, area=(0.6, 0.3, 0.6), color="#ffe066")
    m = mom((0.75, 0.55, 0), -15, face="happy")
    U.wrench(m.arms[1], (0, -0.05, -0.95)) if hasattr(U, "wrench") else None
    m.key(1, armR=-40, armRz=10)
    for f in range(1, C.n, 10):
        m.key(f, armR=-60 if (f // 10) % 2 else -30, armRz=10)
    m.key(1, armL=-150, armLz=-20)
    t = K.text("INVENTOR OF THE YEAR", (-0.5, 4.3, 3.9), 0.26, K.mat(K.hexc("#e8590c"), 0.5), extrude=0.01)
    t.data.font = U.bold_font()
    K.camera(1, C.n, (0.6, -3.4, 2.1), (0.4, -2.8, 2.0), (-0.1, 1.0, 1.7), lens=28)


def s21(C):
    H.garage(night=True)
    H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10)
    fh = C.w("huss")
    fw = C.w("When")
    fg = C.w("gone")
    m = mom((0.75, 0.6, 0), -15, face="strain")
    part = K.box("part", (0.9, 0.6, 0.5), (0, 0, 0), K.mat(K.hexc("#5c7cfa"), 0.4, metal=0.3), 0.05)
    keyloc(part, [(1, (0.75, 0.7, 2.9)), (fh + 30, (0.75, 0.7, 2.9))])
    m.key(1, armL=-172, armR=-172, armLz=-20, armRz=-20)
    strain(m, 1, fh + 30, amp=3)
    keyscale(m.root, [(fh + 30, 1.0), (fh + 31, 0.001)])
    keyscale(part, [(fh + 30, 1.0), (fh + 31, 1.0)])
    keyloc(part, [(fh + 31, (0.75, 0.7, 2.9)), (fh + 36, (0.9, 0.3, 0.25))], linear=False)
    gg = K.empty("gog", (0.6, 0.2, 0.05))
    K.box("gogb", (0.6, 0.1, 0.06), (0, 0, 0), K.mat(K.hexc("#343a40"), 0.5), 0.02, gg)
    for sx in (-0.15, 0.15):
        K.prim("cyl", "gogl", (sx, -0.04, 0.05), (0.11, 0.11, 0.04), K.mat(K.hexc("#66d9e8"), 0.1, emit=0.4), gg,
               rot=(R(90), 0, 0), vertices=14)
    K.vis(gg, fh + 31, None)
    steam((0.6, 0.2, 0.15), fh + 32, C.n + 20, n=6)
    r = ruby((3.6, -1.2, 0), -60, face="shock")
    r.run(fw, fw + 16, (4.4, -2.6), (2.0, -0.4))
    r.key(fw + 22, rot=-30, armL=-150, armR=-150, armLz=-22, armRz=-22)
    keyscale(r.root, [(1, 0.001), (fw - 1, 0.001), (fw, 1.0)])
    cam = (3.9, -5.6, 2.8)
    S.bubble(HUSS, (-0.6, 0.4, 3.9), cam, fh, fh + 30, size=0.22, tail=1)
    c = K.camera(1, C.n, cam, (3.6, -5.1, 2.7), (0.3, 0.6, 1.7), lens=24)
    H.blackout(c, [(fh + 28, fh + 33)], eyes=[(fh + 28, fh + 33, (0.0, 0.03))])


def s22(C):
    H.garage(night=True)
    H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10)
    H.walkie(None, (-0.42, 0.52, 0.9), s=1.0, rot=(0, 0, R(15)))
    K.camera(1, C.n, (0.6, -1.7, 1.9), (0.0, -0.55, 1.35), (-0.9, 0.9, 1.4), (-0.42, 0.52, 1.12), lens=30)


def blanket(cover_to=2.3):
    K.box("blanket", (2.4, cover_to + 0.2, 0.58), (-3.4, (cover_to - 0.2) / 2, 1.02), K.mat(K.hexc("#f783ac"), 0.8), 0.14)


def lying_ruby(face="sleep"):
    r = ruby((-3.4, 0.55, 1.02), 0, face=face)
    r.root.rotation_euler = (R(-90), 0, 0)
    return r


def s23(C):
    H.bedroom()
    fu = C.w("Until")
    lying_ruby("sleep")
    blanket()
    H.walkie(None, (-1.35, 3.05, 0.7), s=1.0, rot=(0, 0, R(-20)), on=[(fu + 4, C.n + 10)])
    K.camera(1, C.n, (-2.9, 0.4, 3.5), (-2.85, 0.7, 3.35), (-2.65, 2.85, 1.1), (-2.65, 2.9, 1.05), lens=24)


def sitting_ruby(face="shock", f=1):
    r = ruby((-3.4, 1.9, 0.2), 0, face=face)
    sit(r, f)
    return r


def s24(C):
    H.bedroom()
    fm = C.w("Mom")
    r = sitting_ruby("sleep")
    K.box("blanket", (2.4, 2.2, 0.36), (-3.4, 0.9, 0.95), K.mat(K.hexc("#f783ac"), 0.8), 0.12)
    r.face_seq([(0, "sleep"), (fm - 3, "shock")])
    r.key(1, armL=0, armR=0, headx=20)
    r.key(fm - 3, armL=-150, armR=-150, armLz=-22, armRz=-22, headx=0)
    H.walkie(None, (-1.35, 3.05, 0.7), s=1.0, rot=(0, 0, R(-20)), on=[(1, C.n + 10)])
    c1cam = (-0.85, 1.25, 1.35)
    S.bubble(["RUBY? RUBY,", "CAN YOU HEAR ME?"], (-1.4, 2.95, 1.62), c1cam, 3, None, size=0.052, tail=1)
    c2cam = (-2.5, -1.1, 2.0)
    S.bubble(["MOM?!"], (-2.95, 1.6, 2.95), c2cam, fm, None, size=0.15, tail=-1)
    c1 = K.camera(1, fm, c1cam, (-0.95, 1.5, 1.33), (-1.4, 3.05, 1.28), lens=32)
    c2 = K.camera(fm, C.n, c2cam, (-2.6, -0.8, 2.0), (-3.3, 1.7, 1.75), lens=30)
    cams((1, c1), (fm, c2))


def ruby_walkie_bed(face="worried"):
    r = sitting_ruby(face)
    K.box("blanket", (2.4, 2.2, 0.36), (-3.4, 0.9, 0.95), K.mat(K.hexc("#f783ac"), 0.8), 0.12)
    r.key(1, armR=-158, armRz=-30, armL=0)
    H.walkie(r.arms[1], (0.0, -0.18, -0.8), s=0.9, rot=(R(180), 0, 0), on=[(1, 400)])
    return r


def s25(C):
    H.bedroom()
    r = ruby_walkie_bed("worried")
    f1, f2, f3 = C.w("Husser"), C.w("building"), C.w("needs")
    r.face_seq([(0, "shock"), (f2, "worried"), (f3 + 8, "determined")])
    cam = (-2.6, -1.1, 2.2)
    for lines, fa, fb in ((["THE HUSSER", "ISN'T EVIL."], f1 - 2, f2 - 1), (["HE'S BUILDING", "A TEAM..."], f2, f3 - 1),
                          (["...AND HE NEEDS", "ONE MORE."], f3, None)):
        S.bubble(lines, (-2.85, 1.7, 2.95), cam, fa, fb, size=0.09, tail=-1)
    K.camera(1, C.n, cam, (-2.8, -0.7, 2.15), (-3.15, 1.7, 2.25), lens=30)


def s26(C):
    H.bedroom()
    r = ruby_walkie_bed("worried")
    r.key(1, headtilt=-10)
    talk(r, C, moods=((0, "worried", "worried"),))
    cam = (-2.85, -0.45, 2.15)
    S.bubble(["A TEAM", "FOR WHAT?"], (-3.6, 1.55, 3.0), cam, 2, None, size=0.07, tail=1)
    K.camera(1, C.n, cam, (-2.95, -0.2, 2.15), (-3.35, 1.8, 2.2), lens=32)


def team(f1=200, cheer_f=None, ruby_in=False, trophy_f=None):
    hs = H.husser("husser", (0.0, -0.6, 0), 0, s=1.55, bowling=True)
    ball = H.bowling_ball((0, 0, 0), hs.arms[1], "#9c36b5", 0.24)
    ball.location = (0, -0.1, -0.98)
    mm = mom((-1.4, -1.4, 0), 10, face="happy", bowling=True)
    st = P.char("strong", (-2.65, -1.8, 0), 15, H.STRONG, face="happy", scale=1.15)
    H.muscles(st)
    H.bowling_shirt(st)
    su = P.char("sue", (1.4, -1.6, 0), -10, H.SUE, face="happy")
    H.headband(su)
    H.bowling_shirt(su)
    gu = P.char("gus", (2.6, -1.9, 0), -15, H.GUS, face="tongue")
    H.headset(gu)
    H.bowling_shirt(gu)
    for f in range(1, f1 + 10, 6):
        su.key(f, legL=-40 if (f // 6) % 2 else 10, legR=10 if (f // 6) % 2 else -40, armL=30 if (f // 6) % 2 else -30,
               armR=-30 if (f // 6) % 2 else 30, hipz=0.05 if (f // 6) % 2 else 0)
    return hs, mm, st, su, gu


def s27(C):
    H.bowling_alley("bowl_finals.png", scatter={2.2: 26})
    hs, mm, st, su, gu = team(C.n)
    mm.key(1, armR=-158, armRz=-30)
    H.walkie(mm.arms[1], (0.0, -0.18, -0.8), s=0.9, rot=(R(180), 0, 0), on=[(1, 400)])
    st.key(1, armL=-160, armR=-160, armLz=-30, armRz=-30)
    gu.key(1, armR=-170, armRz=-10)
    hs.key(1, armR=-40)
    for f in range(1, C.n + 10, 10):
        hs.key(f, armR=-40 if (f // 10) % 2 else -60)
    ball = H.bowling_ball((2.2, 1.0, 0.25), None, "#40c057", 0.22)
    keyloc(ball, [(1, (2.2, 1.0, 0.25)), (26, (2.2, 13.5, 0.25))])
    cam = (0.3, -11.0, 3.1)
    S.bubble(["BOWLING. WE'RE", "IN THE FINALS!"], (-1.1, -1.6, 4.25), cam, 2, None, size=0.25, tail=1)
    K.camera(1, C.n, cam, (0.25, -10.2, 3.05), (0.0, -0.8, 3.1), (0.0, -0.8, 3.0), lens=26)


BRO_AT = (0.1, 0.55)


def brother(face="strain", loc=None, rot=-55):
    c = P.char("bro", (*(loc or BRO_AT), 0), rot, H.BRO, face=face, scale=0.66)
    return c


def bro_lift(b, f0, f1, mach):
    b.key(f0, armL=-70, armR=-70, armLz=30, armRz=30, hipz=-0.12, lean=10)
    strain(b, f0, f1, amp=4)
    for f in range(f0, f1, 8):
        mach.location = (MACHINE_AT[0], MACHINE_AT[1], 0.0 if (f // 8) % 2 else 0.05)
        mach.keyframe_insert("location", frame=f)


def s28(C):
    H.garage(night=True)
    mach = H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10)
    fm = C.w("My")
    fh = C.w("Huss")
    for k, (x, z) in enumerate(((-3.0, 3.85), (-2.0, 3.85))):
        bx = K.box("fallbox", (0.6, 0.45, 0.5), (x, 4.05, z), K.mat(K.hexc("#c08552"), 0.8), 0.03)
        keyloc(bx, [(1, (x, 4.05, z)), (7 + k * 2, (x + 0.3, 3.0, 0.25))], linear=False)
        bx.keyframe_insert("rotation_euler", frame=1)
        bx.rotation_euler = (R(30 + k * 20), R(15), R(40))
        bx.keyframe_insert("rotation_euler", frame=7 + k * 2)
    b = brother("strain")
    bro_lift(b, 1, C.n + 10, mach)
    b.face_seq([(0, "strain")])
    r = ruby((3.0, -1.0, 0), -60, face="shock")
    r.key(1, armL=-150, armR=-150, armLz=-22, armRz=-22)
    cam2 = (0.5, -2.6, 1.5)
    S.bubble(HUSS, (-0.3, 0.1, 1.95), cam2, fh, None, size=0.1, tail=1)
    c1 = K.camera(1, fm, (2.4, -3.2, 2.3), (2.2, -2.9, 2.25), (-0.2, 1.0, 1.2), lens=24)
    c2 = K.camera(fm, C.n, cam2, (0.45, -2.2, 1.45), (-0.2, 0.7, 1.0), lens=30)
    cams((1, c1), (fm, c2))


def s29(C):
    H.garage(night=True)
    mach = H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10)
    b = brother("strain")
    bro_lift(b, 1, C.n + 10, mach)
    hs = H.husser("husser", (0.6, 2.1, 0), 0, s=1.6, eyes_on=C.w("glowing"))
    hs.key(1, armL=0, armR=0, armLz=6, armRz=6, lean=8)
    K.camera(1, C.n, (0.9, -2.7, 1.7), (0.85, -2.4, 1.72), (0.25, 0.7, 1.75), lens=24)


def s30(C):
    H.garage(night=True)
    mach = H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10, on=False)
    fp = C.w("picked")
    fl = C.w("looked")
    fb = C.w("back")
    ft = C.w("Too")
    bx, by = BRO_AT
    b = brother("shock")
    hs = H.husser("husser", (0.6, 2.1, 0), 0, s=1.6)
    hs.key(1, armL=0, armR=0, armLz=6, armRz=6)
    hs.key(fp, armL=-60, armR=-60, armLz=24, armRz=24, lean=18)
    hs.key(fp + 8, armL=-95, armR=-95, armLz=24, armRz=24, lean=0)
    hs.key(fl, headtilt=0, headx=0)
    hs.key(fl + 6, headtilt=20, headx=10)
    hs.key(fl + 18, headtilt=-15, headx=10)
    hs.key(fb, headtilt=0, headx=0, armL=-95, armR=-95, armLz=24, armRz=24)
    hs.key(fb + 8, armL=-60, armR=-60, armLz=24, armRz=24, lean=18)
    hs.key(fb + 16, armL=0, armR=0, armLz=6, armRz=6, lean=0)
    keyloc(b.root, [(fp + 2, (bx, by, 0)), (fp + 10, (0.55, 0.6, 2.0)), (fb, (0.55, 0.6, 2.0)),
                    (fb + 8, (bx, by, 0))], linear=False)
    b.key(fp + 2, rot=-55)
    b.key(fp + 10, rot=0)
    b.key(fb + 8, rot=-55)
    b.key(fp + 4, legL=-20, legR=20, armL=-150, armR=-150, armLz=-20, armRz=-20)
    b.face_seq([(0, "shock"), (fb + 8, "sad")])
    cam = (2.4, -4.8, 2.6)
    S.bubble(["TOO SMALL."], (-0.5, 1.4, 4.55), cam, ft, None, size=0.24, tail=1)
    K.camera(1, C.n, cam, (2.2, -4.4, 2.6), (0.2, 1.2, 2.6), lens=24)


RUBY_DOOR = (2.6, -0.6)


def s31(C):
    H.garage(night=True)
    H.machine((*MACHINE_AT, 0), 0.0, f0=1, f1=C.n + 10, on=False)
    b = brother("sad")
    r = ruby((*RUBY_DOOR, 0), -65, face="scream")
    for f in range(1, C.n + 10, 8):
        r.key(f, armR=-100, armRz=-5 if (f // 8) % 2 else 10, armL=-30, armLz=-30, lean=8)
    talk(r, C, moods=((0, "scream", "scream"),))
    cam = (1.3, -3.4, 2.3)
    S.bubble(["STOP SAYING", "HUSS, HUSS, HUSS!"], (2.0, -0.3, 3.25), cam, C.w("stop"), None, size=0.085, tail=1)
    K.camera(1, C.n, cam, (1.4, -3.1, 2.3), (2.3, -0.5, 2.2), lens=30)


def s32(C):
    H.garage(night=True)
    r = ruby((*RUBY_DOOR, 0), -65, face="nervous")
    r.key(1, armR=-100, armRz=10, armL=-30, armLz=-30, lean=8)
    r.key(10, armR=-40, armRz=0, armL=0, armLz=4, lean=0, head=0)
    r.key(24, head=25, headx=-5)
    hs = H.husser("husser2", (3.35, 1.05, 0), -30, s=1.6, eyes_on=6)
    cam = (1.45, -2.6, 2.2)
    S.bubble(["...OOPS."], (2.2, -0.18, 2.95), cam, 4, None, size=0.07, tail=1)
    K.camera(1, C.n, cam, (1.6, -2.25, 2.2), (2.6, -0.4, 2.45), lens=30)


def s33(C):
    fw = C.w("We")
    H.bowling_alley("bowl_win.png")
    hs, mm, st, su, gu = team(C.n)
    for c in (hs, mm, st, su, gu):
        sc0 = c.root.scale[0]
        keyscale(c.root, [(1, 0.001), (fw - 1, 0.001), (fw, sc0)])
    r = ruby((0.0, -0.4, 0), 180, face="happy")
    H.bowling_shirt(r)
    r.key(1, armR=-60, armRz=0, legL=0, rot=180)
    r.key(fw, rot=180)
    r.key(6, armR=40, armRz=0, legL=-30, lean=10)
    r.key(12, armR=-80, armRz=0, legL=10, lean=20)
    r.key(fw - 2, armR=-80, armRz=0, legL=10, lean=20)
    ball = H.bowling_ball((0.0, -0.7, 0.5), None, "#f03e3e", 0.22)
    keyloc(ball, [(1, (0.22, -0.95, 0.55)), (12, (0.2, 0.2, 0.25)), (22, (0.75, 3.0, 0.22)), (fw, (0.95, 9.0, 0.16))])
    r.face_seq([(0, "determined"), (24, "nervous"), (fw, "happy")])
    # the win: everybody jumps, the Husser lifts the trophy
    keyloc(r.root, [(fw, (0.0, -0.4, 0)), (fw + 1, (0.2, -2.6, 0))], linear=False)
    r.key(fw + 1, rot=0, armR=0, legL=0, lean=0)
    r.key(fw + 6, armL=-40, armR=-40, armLz=-50, armRz=-50, headtilt=10)
    tr = H.trophy(hs.arms[0], (0, -0.05, -1.05), s=1.6)
    tr.rotation_euler = (R(180), 0, 0)
    K.vis(tr, fw, None)
    hs.key(fw, armL=-178, armLz=-8, armR=-40)
    for i, c in enumerate((mm, st, su, gu)):
        c.dance(fw + i * 2, C.n + 10, style=0, beat=10)
    Q.confetti((0, -1.5, 0.5), fw, C.n, n=70, area=4.5, top=6.5)
    c1 = K.camera(1, fw, (0.55, -4.6, 2.1), (0.5, -4.2, 2.0), (0.3, 6.0, 0.8), (0.6, 8.0, 0.4), lens=30)
    c2 = K.camera(fw, C.n, (0.5, -9.4, 2.8), (0.5, -8.8, 2.8), (0.0, -1.2, 3.0), lens=26)
    cams((1, c1), (fw, c2))


def s34(C):
    pb = town()
    hs = H.husser("husser", (-4.15, 7.3, PL), -20, s=1.55, bowling=True)
    H.hammer(hs.arms[0], (0, -0.1, -0.95))
    for f in range(1, C.n + 10, 8):
        hs.key(f, armL=-150 if (f // 8) % 2 else -110, armLz=-20, body=20)
    cam0 = (-5.0, -2.4, 3.2)
    S.bubble(["TEAM'S FULL."], (-4.4, 6.8, 5.4), cam0, 6, None, size=0.15, tail=-1)
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, cam0, a, (-6.0, 8.0, 3.6), tg, lens=SEAM_LENS)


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
