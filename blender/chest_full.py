"""Full LOOP video 8: 'In this town, every ten years, the biggest treasure hunt in the world begins.'
usage: python chest_full.py <shot_id> [--build | --still f1 f2 ...]
Wide shots for the city chaos, close-ups on faces and chests, slow push-ins on punchlines (socks, pigeons, the door).
Loop seam: c36 pushes into the giant 9:16 downtown screen ('THE GREAT CHEST HUNT') until it fills the frame; c01 starts
on the identical screen and pulls back over the plaza (the screen is emissive, so both frames match).
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
import props3 as U
import props4 as V
import props5 as S
import props7 as B
import props8 as E
from mathutils import Vector, Matrix
bpy = K.bpy
R = math.radians
OUT = os.path.join(K.HERE, "out/chest")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
SEAM_LENS = 30
SEAM_FILL = 1.04
DOOR = (-1.155, E.SCREEN[1] - 0.02, 1.225)   # the pixel door drawn in the lower-left corner of screen_left.png
ZB = E.SCREEN[2] - E.SCREEN_H / 2            # screen bottom / hallway floor height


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


def granny(loc, rot=0, face="determined"):
    return P.char("granny", loc, rot, P.GRANNY, face=face)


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
    for f, p in pairs:
        o.location = p
        o.keyframe_insert("location", frame=f)
    if linear:
        K._linear(o)


def keyscale(o, pairs):
    for f, s in pairs:
        o.scale = (s,) * 3 if isinstance(s, (int, float)) else s
        o.keyframe_insert("scale", frame=f)


def keyrot(o, pairs):
    for f, r in pairs:
        o.rotation_euler = tuple(R(a) for a in r)
        o.keyframe_insert("rotation_euler", frame=f)


def sit(c, f=1, hipz=-0.27):
    c.key(f, hipz=hipz, legL=-90, legR=-90)


def crouch(c, f=1):
    """Kneeling in front of something low (a chest)."""
    c.key(f, hipz=-0.25, legL=-45, legR=-10, lean=16)


def pop(txt, loc, f, cam, size=0.5, color="#ffd43b", f_end=None, rise=0.3):
    return U.cash_pop(txt, loc, f, cam, size=size, color=color, rise=rise, f_end=f_end, outline="#212529")


def world_pos(o, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    return o.matrix_world.translation.copy()


def dust(center, f, n=10, seed=2, color="#c9b38f", r=1.2):
    rnd = random.Random(seed)
    m = K.mat(K.hexc(color), 0.9)
    for i in range(n):
        a = rnd.uniform(0, 6.28)
        p = K.prim("ico", "dust", center, (0.2,) * 3, m, subdivisions=2)
        K.vis(p, f, f + 20)
        keyscale(p, ((f, 0.15), (f + 8, rnd.uniform(0.35, 0.55)), (f + 20, 0.05)))
        keyloc(p, ((f, center), (f + 20, (center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, center[2] + rnd.uniform(0.1, 0.6)))), False)


def towers(lit_f=None, seed=3):
    """Tall buildings either side of the screen. lit_f: frames at which their own screens light up WINNER."""
    rnd = random.Random(seed)
    cols = ["#4dabf7", "#f783ac", "#ffa94d", "#69db7c", "#9775fa"]
    gl = K.mat(K.hexc("#fff3bf"), 0.2, emit=0.6)
    out = []
    for i, (x, y, w, h) in enumerate(((-10.5, 14, 6, 18), (10.5, 14, 6, 21), (-17, 24, 7, 26), (17, 24, 7, 24), (0, 34, 12, 30))):
        m = K.mat(K.hexc(cols[(i + seed) % len(cols)]), 0.6)
        K.box("tw", (w, 8, h), (x, y + 4, h / 2), m, 0.05)
        for j in range(int(h // 2.6)):
            for k in range(int(w // 1.8)):
                if rnd.random() < 0.8:
                    K.box("twin", (0.9, 0.06, 1.2), (x - w / 2 + 1.1 + k * 1.8, y - 0.02, 1.8 + j * 2.6), gl, 0.0)
        out.append((x, y, w, h))
    scr = []
    if lit_f:
        for k, (x, y, w, h) in enumerate(out[:4]):
            sw, sh = 3.0, 5.33
            z = min(h - sh / 2 - 1.0, 9.0)
            K.box("twsf", (sw + 0.3, 0.2, sh + 0.3), (x, y - 0.12, z), K.mat(K.hexc("#212529"), 0.4), 0.03)
            dark = K.prim("plane", "twsd", (x, y - 0.25, z), (sw / 2, sh / 2, 1), K.mat(K.hexc("#101418"), 0.3), rot=(R(90), 0, 0), size=2)
            lit = K.prim("plane", "twsl", (x, y - 0.26, z), (sw / 2, sh / 2, 1), Q.emit_img(os.path.join(E.TEX, "screen_winner.png"), 1.0),
                         rot=(R(90), 0, 0), size=2)
            f = lit_f[k % len(lit_f)]
            K.vis(dark, 1, f)
            K.vis(lit, f)
            scr.append(lit)
    return scr


def downtown(f1, states=(("screen_hunt.png", 0, None),), sunset=False, open_f=None, hall=False, lit_f=None, open_deg=88):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    if sunset:
        E.sunset()
    K.ground()
    S.plaza(5)
    pb = E.screen_building(states, open_f=open_f, hall=hall, open_deg=open_deg)
    towers(lit_f)
    K.backdrop()
    return pb


def city(sunset=False, cars=(), skip=(), seed=3, span=(-28, 28)):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    if sunset:
        E.sunset()
    K.ground()
    K.neighborhood(day=True, span=span, seed=seed, skip=skip, cars=cars)


def runners(spots, f0, f1, seed=1, faces=("scream", "shock", "tongue", "determined")):
    """spots: [(start, end)] each char runs start->end."""
    rnd = random.Random(seed)
    out = []
    for i, (a, b) in enumerate(spots):
        c = E.person(f"run{seed}_{i}", (a[0], a[1], 0), 0, i + seed, rnd.choice(faces))
        c.run(f0 + rnd.randint(0, 4), f1, a, b)
        out.append(c)
    return out


def ready_pose(c, f=1):
    c.key(f, hipz=-0.16, lean=24, armL=35, armR=-45, legL=-30, legR=20)


def shake_hands(c, f0, f1, step=2, base=-58):
    k = 0
    for f in range(f0, f1 + 1, step):
        j = 5 if k % 2 else -5
        c.key(f, armL=base + j, armR=base - j, armLz=18, armRz=18)
        k += 1


def chest_sparkle(loc, f0, f1, seed=1):
    U.sparkles((loc[0], loc[1], loc[2] + 0.6), f0, f1, n=6, area=(0.8, 0.4, 0.5), seed=seed, size=0.07)


# ===================================================================== SHOTS
def c01(C):
    pb = downtown(C.n)
    r = ruby((2.3, 3.4, 0), -22, face="happy")
    r.idle(1, C.n + 10)
    talk(r, C, moods=((0, "happy", "smile"),))
    spots = [(-3.2, 2.0, 175), (-4.6, 3.6, 185), (3.9, 1.0, 180), (5.2, 2.8, 170), (-2.6, -0.6, 180), (2.9, -1.4, 190),
             (-5.8, 0.6, 175), (6.2, 0.2, 185), (-1.2, -2.2, 180)]
    E.crowd(spots, C.n, seed=1, faces=("happy", "shock", "determined"))
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, a, (3.4, -4.4, 2.3), tg, (0.9, 6.0, 2.6), lens=SEAM_LENS)


def c02(C):
    city(cars=((-12, -1), (9, 1), (20, -1)))
    rnd = random.Random(4)
    spots = []
    # roofs (1-floor ridge ~4.8, 2-floor ~8.0), lawns, sidewalks, cars, tree tops
    for x in range(-28, 29, 7):
        i = (x + 28) // 7
        for side, yy in ((-1, -9.5), (1, 9.5)):
            ii = 3 + i + (9 if side > 0 else 0)
            H = 3.2 * (1 + (ii % 3 == 0))
            if rnd.random() < 0.55:
                spots.append(((x + rnd.uniform(-0.8, 0.8), yy, H + 1.4), rnd.uniform(-30, 30), 1.5))
            spots.append(((x + rnd.uniform(-1.5, 1.5), side * rnd.uniform(4.6, 6.0), 0), rnd.uniform(0, 360), 1.4))
    for x, side in ((-12, -1), (9, 1), (20, -1)):
        spots.append(((x, side * 2.55, 1.72), 90, 0.9))
    for x in (-17.6, -3.6, 10.4, 24.4):
        spots.append(((x, -6.46, 4.05), 20, 0.8))
    for k, (p, rot, s) in enumerate(spots):
        E.chest(p, rot, s)
        if k % 3 == 0:
            chest_sparkle(p, 1, C.n, seed=k)
    K.camera(1, C.n, (-17.0, -3.0, 11.0), (-9.0, -3.5, 10.0), (-2.0, 3.0, 0.5), (6.0, 3.0, 0.5), lens=24)


def c03(C):
    K.world("night")
    K.ground(color="#2b5c2f")
    K.stars(60, seed=3)
    fo = C.w("inside")
    xs = (-3.0, -1.5, 0.0, 1.5, 3.0)
    for i, x in enumerate(xs):
        if i == 2:
            ch = E.chest((x, 0, 0), 0, 1.15, open_f=fo, open_to=-60, glow=True)
        else:
            E.chest((x, 0.4 * abs(i - 2), 0), (i - 2) * 8, 1.0)
    tk = E.token((0, 0, 0.45), 0.9, spin=(1, C.n + 10, C.n / 48))
    K.vis(tk, fo + 4)
    keyloc(tk, ((fo + 4, (0, -0.05, 0.45)), (fo + 26, (0, -0.1, 1.45))), False)
    lt = K.point_light((0, -0.3, 1.2), "#ffd43b", 0, 0.4)
    lt.data.energy = 0
    lt.data.keyframe_insert("energy", frame=fo)
    lt.data.energy = 260
    lt.data.keyframe_insert("energy", frame=fo + 8)
    K.spot((0, -2.5, 5.0), (0, 0, 0.4), "#fff3bf", 900, 30)
    U.sparkles((0, -0.1, 1.5), C.w("Diamond"), C.n + 5, n=14, area=(1.4, 0.4, 1.0), seed=3)
    K.camera(1, C.n, (0.0, -5.6, 1.8), (0.0, -3.0, 1.45), (0, 0, 0.7), (0, 0, 1.15), lens=35)


def c04(C):
    downtown(C.n)
    r = ruby((0, 2.0, 0), 0, face="happy")
    talk(r, C, moods=((0, "happy", "happy"), (C.w("Forever"), "evil", "evil")))
    for f in range(1, C.n + 10, 24):
        r.key(f, armL=-110, armR=-110, armLz=28, armRz=28, headtilt=8, body=4)
        r.key(f + 12, armL=-110, armR=-110, armLz=28, armRz=28, headtilt=-8, body=-4)
    U.sparkles((0, 1.7, 2.6), 1, C.n + 5, n=16, area=(1.8, 0.4, 1.2), seed=4)
    cam = (0.0, -2.6, 2.1)
    pop("ANYTHING!", (0.0, 1.0, 2.95), C.w("anything"), cam, 0.2, "#63e6ff", f_end=C.w("Forever"), rise=0.1)
    pop("FOREVER!", (0.0, 1.0, 2.95), C.w("Forever"), cam, 0.22, "#ffd43b", rise=0.1)
    K.camera(1, C.n, cam, (0.0, -1.7, 2.0), (0, 2.0, 2.0), (0, 2.0, 2.05), lens=35)


def c05(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    U.mansion(0, 14, 0)
    K.backdrop()
    r = ruby((0, 2.2, 0), 0, face="happy")
    ff = C.w("Free")
    talk(r, C, moods=((0, "happy", "smile"), (ff, "happy", "happy")))
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(ff - 3, armL=0, armR=0, armLz=4, armRz=4)
    r.key(ff + 3, armL=150, armR=150, armLz=35, armRz=35, hipz=0.1)
    r.key(ff + 8, armL=145, armR=145, armLz=30, armRz=30, hipz=0)
    cam = (2.0, -7.0, 1.4)
    pop("FREE!", (0.0, 0.0, 3.3), ff, cam, 1.3, "#40c057", rise=0.2)
    K.camera(1, C.n, cam, (1.6, -5.6, 1.3), (0, 8, 3.5), (0, 8, 3.2), lens=24)


def c06(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground(color="#7bd96b")
    K.box("runway", (60, 10, 0.05), (0, 6, 0.025), K.mat(K.hexc("#495057"), 0.8), 0)
    for k in range(-6, 7):
        K.box("rwl", (2.0, 0.25, 0.01), (k * 4.5, 6, 0.055), K.mat(K.hexc("#f8f9fa"), 0.6), 0)
    E.jet((0.5, 6.5, 1.72), 90)
    K.backdrop()
    K.box("carpet", (1.4, 5.0, 0.03), (3.5, 1.8, 0.02), K.mat(K.hexc("#e03131"), 0.7), 0)
    r = ruby((3.5, 1.2, 0), -10, face="happy")
    r.sunglasses()
    ff = C.w("Free")
    talk(r, C, moods=((0, "sly", "smile"), (ff, "happy", "happy")))
    r.wave(1, ff - 2)
    r.key(ff + 2, armR=150, armRz=30, armL=150, armLz=30)
    cam = (2.0, -6.5, 1.6)
    pop("FREE!", (3.5, 0.6, 3.5), ff, cam, 0.7, "#40c057")
    K.camera(1, C.n, cam, (1.6, -5.8, 1.6), (1.5, 4.0, 2.2), (1.3, 4.0, 2.1), lens=22)


def c07(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    K.house(0, 8.5, rot=0, seed=2, floors=1)
    K.fence(-6, 6, 5.0)
    K.tree(4.6, 5.5, 1.0, seed=2)
    E.kiddie_pool((0.6, 1.6, 0), 1.5)
    d = E.dolphin((0.6, 1.6, 0.55), -25)
    for f in range(1, C.n + 10, 12):
        d.location = (0.6, 1.6, 0.5)
        d.keyframe_insert("location", frame=f)
        d.location = (0.6, 1.6, 0.62)
        d.keyframe_insert("location", frame=f + 6)
    fh = C.w("homework")
    for f in range(fh, C.n + 10, 4):
        d.rotation_euler = (0, 0, R(-25 + (8 if (f // 4) % 2 else -8)))
        d.keyframe_insert("rotation_euler", frame=f)
    K.box("dsk", (1.2, 0.7, 0.06), (-0.85, 0.15, 0.8), K.mat(K.hexc("#ffd8a8"), 0.6), 0.02)
    for sx in (-1.35, -0.35):
        K.box("dskl", (0.06, 0.06, 0.8), (sx, 0.15, 0.4), K.mat(K.hexc("#868e96"), 0.4), 0.01)
    hw = E.homework_page((-0.85, 0.1, 1.25), -10, 0.62)
    K.vis(hw, fh)
    r = ruby((-1.9, 1.4, 0), -20, face="happy")
    fa = C.w("Also")
    talk(r, C, moods=((0, "happy", "smile"), (fa, "wink", "happy")))
    r.key(fa, armR=0, armRz=4)
    r.key(fa + 4, armR=-150, armRz=-10)
    cam = (0.4, -4.4, 1.9)
    pop("ALSO FREE!", (-0.6, 0.4, 2.65), fa, cam, 0.36, "#40c057")
    pop("A+", (-0.4, -0.1, 1.75), fh + 10, cam, 0.3, "#e03131", rise=0.15)
    K.camera(1, C.n, cam, (0.1, -3.6, 1.8), (-0.8, 1.4, 1.0), (-0.9, 1.4, 1.05), lens=28)


def start_line(f1, crouched=True):
    K.box("startline", (16, 0.3, 0.02), (0, -2.0, 0.11), K.mat(K.hexc("#ffffff"), 0.5), 0)
    r = ruby((0.4, -2.2, 0), 180, face="determined")
    g = granny((-1.0, -2.2, 0), 180)
    E.crowbar(g.arms[1], (0, -0.1, -0.9), (R(90), 0, 0))
    nb = P.char("neighbor", (1.8, -2.2, 0), 180, U.NEIGHBOR, face="determined")
    sh = E.shovel(nb.arms[1], (0, 0, -0.9), (R(90), 0, 0))
    others = []
    for i, x in enumerate((-5.4, -4.0, -2.6, 3.2, 4.6, 6.0)):
        others.append(E.person(f"line{i}", (x, -2.2 + (0.25 if i % 2 else 0), 0), 180, i + 3, "determined"))
    every = [r, g, nb] + others
    if crouched:
        for c in every:
            ready_pose(c, 1)
    return r, g, nb, others


def c08(C):
    downtown(C.n)
    r, g, nb, others = start_line(C.n)
    talk(r, C, moods=((0, "determined", "determined"),))
    K.camera(1, C.n, (6.2, 0.4, 1.6), (5.4, 0.0, 1.6), (-0.6, -2.2, 1.3), (-0.4, -2.2, 1.3), lens=24)


def c09(C):
    f3, f2, f1 = C.w("Three"), C.w("Two"), C.w("One")
    downtown(C.n, states=(("screen_hunt.png", 0, f3), ("screen_3.png", f3, f2), ("screen_2.png", f2, f1), ("screen_1.png", f1, None)))
    start_line(C.n)
    K.camera(1, C.n, (0.9, -7.4, 3.0), (0.9, -5.2, 3.3), (0, 10, 3.4), (0, 10, 3.6), lens=28)


def c10(C):
    downtown(C.n)
    rnd = random.Random(10)
    spots = []
    for i in range(16):
        a = -2.6 + i * 0.35
        x0 = -5.5 + i * 0.75
        spots.append(((x0, -2.2), (x0 + math.cos(a + 1.4) * 14, -2.2 + math.sin(a - 1.4) * 9 - 4)))
    run = runners(spots, 1, C.n + 6, seed=10)
    for k, c in enumerate(run[::3]):
        c.key(4 + k * 3, armL=160, armR=160, armLz=-20, armRz=-20)
    g = granny((-1.0, -2.2, 0), 0, face="evil")
    g.run(2, C.n + 6, (-1.0, -2.2), (-9.0, -9.0))
    E.crowbar(g.arms[1], (0, -0.1, -0.9), (R(90), 0, 0))
    Q.confetti((0, -2, 0.2), 1, C.n, n=40, area=8.0, top=6.0)
    cam = K.camera(1, C.n, (0, -16.5, 8.5), (0, -14.0, 7.2), (0, -1.0, 0.8), (0, -2.0, 0.8), lens=24)
    K.shake(cam, 1, C.n, amp=0.05)


def c11(C):
    city(seed=5, span=(-14, 14))
    fp = C.w("People", 1)
    fd = C.w("dive")
    # rooftop climbers on the south-row house at x=0 (1 floor: ridge ~4.8)
    K.box("ladL", (0.08, 0.08, 4.4), (1.6, -6.9, 2.2), K.mat(K.hexc("#adb5bd"), 0.4), 0.01)
    K.box("ladR", (0.08, 0.08, 4.4), (2.3, -6.9, 2.2), K.mat(K.hexc("#adb5bd"), 0.4), 0.01)
    for k in range(9):
        K.box("ladS", (0.7, 0.06, 0.06), (1.95, -6.9, 0.4 + k * 0.45), K.mat(K.hexc("#adb5bd"), 0.4), 0.01)
    E.chest((-0.6, -9.5, 4.55), 0, 0.9)
    c1 = E.person("roof1", (-1.4, -9.5, 4.7), 20, 2, "determined")
    c1.key(1, armL=150, armR=150, armLz=-10, armRz=-10)
    c2 = E.person("roof2", (0.9, -9.5, 4.7), -30, 4, "scream")
    c2.wave(1, C.n)
    c3 = E.person("climb", (1.95, -6.5, 0.4), 0, 6, "strain")
    for k, f in enumerate(range(1, C.n, 6)):
        c3.key(f, z=0.4 + k * 0.18, armL=150 if k % 2 else 120, armR=120 if k % 2 else 150, legL=-40 if k % 2 else 0, legR=0 if k % 2 else -40)
    # fountain with searchers + a diver
    E.fountain((6.0, -1.0, 0), 2.2, C.n + 10)
    s1 = E.person("fw1", (5.2, -1.6, 0.45), 30, 7, "determined")
    s1.key(1, lean=50, armL=-40, armR=-40)
    s2 = E.person("fw2", (6.9, -0.4, 0.45), -150, 8, "tongue")
    s2.key(1, lean=40, armL=-60, armR=-30)
    dv = E.person("diver", (10.5, -1.2, 0), -90, 9, "scream")
    dv.key(1, x=10.5, z=0)
    dv.key(fd - 6, x=10.5, z=0, lean=0, armL=0, armR=0)
    dv.key(fd, x=9.2, z=2.6, lean=70, armL=175, armR=175)
    dv.key(fd + 8, x=6.6, z=0.2, lean=110, armL=175, armR=175)
    dv.key(fd + 10, x=6.5, z=-1.6)
    U.splash((6.4, -1.1, 0.5), fd + 9, n=36, height=3.0, spread=2.2)
    cA = K.camera(1, fp, (-3.5, -1.0, 3.2), (-2.6, -1.6, 3.6), (0.0, -9.0, 3.6), (0.3, -9.0, 4.2), lens=26)
    cB = K.camera(fp, C.n, (1.8, -4.4, 2.6), (2.4, -4.0, 2.4), (6.2, -1.0, 1.2), (6.2, -1.0, 1.0), lens=26)
    cams((1, cA), (fp, cB))


def c12(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    K.house(0, 9.0, rot=0, seed=6, floors=1)
    K.fence(-7, 7, 5.6)
    K.backdrop()
    for k, (x, y) in enumerate(((-3.5, 3.5), (3.6, 3.2), (-4.4, -0.8), (4.2, -1.2), (0.4, 4.4), (-1.4, -2.8), (2.2, -3.2))):
        E.garden_hole((x, y, 0), 1.0 + 0.2 * (k % 2))
    E.garden_hole((0.0, 0.6, 0), 1.4)
    nb = P.char("neighbor", (0.0, 0.6, -0.55), 0, U.NEIGHBOR, face="strain")
    ff = C.w("found")
    sh = E.shovel(None, (0.9, 0.2, 1.0), (R(-25), R(20), 0))
    for f in range(1, ff - 4, 10):
        nb.key(f, armL=-70, armR=-50, lean=20)
        nb.key(f + 5, armL=-20, armR=-10, lean=5)
    keys = E.car_keys(None, (0, 0, 0), 2.0)
    keys.parent = nb.arms[1]
    keys.location = (0, 0, -0.95)
    keys.rotation_euler = (R(180), 0, 0)
    K.vis(keys, ff)
    nb.key(ff, armR=0, armL=0, lean=0)
    nb.key(ff + 5, armR=175, armRz=-5, armL=20, lean=-5)
    nb.face_seq([(0, "strain"), (ff, "happy"), (C.w("2009"), "laugh")])
    U.sparkles((0.3, 0.3, 3.1), ff + 4, C.n + 5, n=10, area=(0.8, 0.3, 0.6), seed=2)
    K.camera(1, C.n, (0.8, -7.0, 3.4), (0.4, -3.4, 2.6), (0, 1.5, 1.0), (0.2, 0.6, 2.6), lens=28)


def c13(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    S.plaza(5)
    K.backdrop()
    fc = C.w("crowbar")
    xs = [-4.5 + k * 1.5 for k in range(7)]
    t_end = max(fc - 6, 12)
    g = granny((-6.0, -0.9, 0), 90, face="evil")
    cb = E.crowbar(g.arms[1], (0, -0.1, -0.9), (R(90), 0, 0))
    keyloc(g.root, ((1, (-6.0, -0.9, 0)), (t_end, (xs[-1] + 0.9, -0.9, 0))))
    for f in range(1, t_end, 4):
        g.key(f, armR=-100, armL=40, lean=25)
        g.key(f + 2, armR=-40, armL=20, lean=25)
    for k, x in enumerate(xs):
        fo = 1 + int((x + 6.0) / (xs[-1] + 6.9) * (t_end - 1))
        E.chest((x, 0.0, 0), 0, 1.0, open_f=fo)
        so = E.sock((x, 0.0, 0.4), (0, 0, 0), E.SOCKS[k % 7], 0.8)
        K.vis(so, fo)
        keyloc(so, ((fo, (x, 0.0, 0.4)), (fo + 8, (x + 0.6, -0.6, 2.4)), (fo + 18, (x + 1.1, -1.4, 0.05))), False)
        keyrot(so, ((fo, (0, 0, 0)), (fo + 18, (300, 120, 60))))
    g.key(t_end + 2, armR=175, armRz=-10, armL=0, lean=0, rot=0)
    cam = (1.0, -6.6, 2.4)
    pop("CROWBAR!", (xs[-1] + 0.6, -1.4, 3.3), fc + 2, cam, 0.34, "#e03131")
    K.camera(1, C.n, cam, (2.6, -4.6, 2.4), (-1.0, 0, 0.8), (xs[-1] + 0.9, -0.9, 2.0), lens=26)


def c14(C):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    S.plaza(5)
    K.backdrop()
    fk = E.forklift((-9.0, 0.5, 0), 90, lift=((1, 0.8),))
    keyloc(fk["root"], ((1, (-7.5, 0.5, 0)), (C.n + 4, (3.5, 0.5, 0))))
    g = granny((0, 0, 0), 0, face="evil")
    E.driver(g, fk)
    g.sunglasses()
    for k in range(3):
        E.chest((0, -0.7, 0.25 + k * 0.62), 90 + k * 8, 0.9, parent=fk["carriage"])
    cam = (0.0, -7.4, 1.3)
    pop("+1 FORKLIFT", (0.0, -0.8, 3.6), max(2, C.w("forklift") - 2), cam, 0.34, "#ffd43b")
    cm = K.camera(1, C.n, cam, (0.4, -6.6, 1.3), (-6.5, 0.5, 1.4), (3.8, 0.5, 1.5), lens=28)
    K._linear(cm)
    K._linear(cm.constraints[0].target)


def chest_set(seed=2):
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    K.house(-1.0, 9.0, rot=0, seed=seed, floors=1)
    K.tree(4.0, 5.0, 1.0, seed=seed)
    K.fence(-7, 7, 5.8)
    K.backdrop()


def c15(C):
    chest_set(2)
    fo = C.w("open")
    fe = C.w("Empty")
    ch = E.chest((0, 0, 0), 0, 1.3, open_f=fo)
    r = ruby((0, 1.45, 0), 0, face="happy")
    crouch(r)
    r.key(1, armL=-70, armR=-70, armLz=12, armRz=12)
    r.key(fo, armL=-90, armR=-90)
    r.key(fo + 6, armL=-130, armR=-130, armLz=10, armRz=10)
    r.face_seq([(0, "happy"), (fo + 4, "happy"), (fe, "deadpan")])
    tw = S.tumbleweed((0, 0.0, 0.5), 0.45)
    K.vis(tw, fe)
    keyloc(tw, ((fe, (0, 0.0, 0.6)), (fe + 6, (0, -0.6, 0.85)), (fe + 12, (-0.3, -1.2, 0.3)), (C.n + 10, (-1.8, -4.0, 0.3))), False)
    keyrot(tw, ((fe, (0, 0, 0)), (C.n + 10, (-720, 0, 0))))
    K.camera(1, C.n, (0.8, -2.9, 2.0), (0.5, -2.3, 1.95), (0, 0.5, 1.05), (0, 0.5, 1.15), lens=30)


def c16(C):
    chest_set(3)
    for k, (x, y, rot) in enumerate(((-2.6, 2.0, 30), (2.4, 2.6, -20))):
        old = E.chest((x, y, 0), rot, 1.0)
        E.open_now(old)
    fs = C.w("sock")
    fo = max(2, fs - 10)
    E.chest((0, 0, 0), 0, 1.3, open_f=fo)
    r = ruby((0, 1.45, 0), 0, face="happy")
    crouch(r)
    r.key(1, armL=-70, armR=-70, armLz=12, armRz=12)
    r.key(fo + 6, armL=-130, armR=-130, armLz=10, armRz=10)
    r.face_seq([(0, "determined"), (fo + 3, "happy"), (fs + 4, "deadpan")])
    so = E.sock((0.3, 0, 0.4), (0, 0, 0), "#ff6b6b", 1.6)
    K.vis(so, fs - 2)
    keyloc(so, ((fs - 2, (0.3, 0, 0.4)), (fs + 6, (0.35, -0.15, 1.2)), (fs + 10, (0.35, -0.15, 1.1))), False)
    keyrot(so, ((fs, (0, 0, -40)), (C.n + 10, (0, 0, 160))))
    U.sparkles((0.35, -0.15, 1.5), fs + 2, C.n + 5, n=8, area=(0.8, 0.3, 0.6), seed=6)
    K.camera(1, C.n, (0.2, -3.0, 2.0), (0.1, -2.3, 1.95), (0, 0.5, 1.1), (0, 0.4, 1.25), lens=30)


def c17(C):
    chest_set(4)
    for k, (x, y, rot) in enumerate(((-2.6, 2.0, 30), (2.4, 2.6, -20), (-1.8, -1.2, 10))):
        old = E.chest((x, y, 0), rot, 1.0)
        E.open_now(old)
    fo = max(2, C.w("Third") + 4)
    fs = C.w("Another")
    fd = C.w("Different")
    E.chest((0.6, 0, 0), 0, 1.3, open_f=fo)
    r = ruby((0.6, 1.45, 0), 0, face="deadpan")
    crouch(r)
    red = E.sock((0, 0, 0), (0, 0, 0), "#ff6b6b", 0.8)
    red.parent = r.arms[0]
    red.location = (0, 0.1, -0.95)
    red.rotation_euler = (R(180), 0, 0)
    r.key(1, armL=-20, armR=-70, armRz=12)
    r.key(fo + 6, armR=-130, armRz=10)
    blue = E.sock((0.9, 0, 0.4), (0, 0, 0), "#4dabf7", 1.6)
    K.vis(blue, fs - 2)
    keyloc(blue, ((fs - 2, (0.9, 0, 0.4)), (fs + 6, (0.95, -0.15, 1.2)), (fs + 10, (0.95, -0.15, 1.1))), False)
    r.key(fd, armL=-20, armR=-130)
    r.key(fd + 5, armL=-95, armLz=-10, armR=-130)
    r.face_seq([(0, "deadpan"), (fs + 2, "sad"), (fd + 3, "deadpan")])
    K.camera(1, C.n, (0.4, -3.2, 2.0), (0.5, -2.1, 1.9), (0.6, 0.5, 1.1), (0.6, 0.5, 1.35), lens=30)


def c18(C):
    n = C.n
    st = [(f"screen_count{k}.png", 1 + k * (n // 4) if k else 0, 1 + (k + 1) * (n // 4) if k < 3 else None) for k in range(4)]
    downtown(C.n, states=st)
    run = runners([((-9, -1), (9, 2)), ((8, -3), (-8, 0)), ((-6, 3), (7, -4)), ((5, 5), (-9, -2))], 1, C.n + 6, seed=18)
    for c in run[:2]:
        E.chest((0, -0.7, 1.0), 0, 0.6, parent=c.root)
        c.key(1, armL=-80, armR=-80)
    K.camera(1, C.n, (2.0, -10.0, 2.2), (1.2, -7.6, 2.6), (0, 6, 3.8), (0, 9, 3.9), lens=26)


def c19(C):
    f1, f2, f3 = C.w("opened"), C.w("found"), C.w("Nope")
    fa = max(1, C.w("Chests") - 2)
    fb = max(fa + 1, C.w("Socks") - 2)
    fc = max(fb + 1, C.w("Diamond") - 2)
    pb = downtown(C.n, states=(("screen_count3.png", 0, fa), ("screen_stats1.png", fa, fb), ("screen_stats2.png", fb, fc),
                                ("screen_stats.png", fc, None)))
    a, tg = S.fill_pose(pb, 0.9, 30)
    K.camera(1, C.n, (a[0], a[1] - 1.5, a[2]), (a[0], a[1] + 1.0, a[2]), tg, tg, lens=30)


def c20(C):
    city(sunset=True, seed=6, span=(-21, 21))
    for k, (x, y) in enumerate(((-8, 5.0), (3, 5.4), (-2, -5.2), (9, -5.0), (15, 5.3), (-14, -5.0))):
        E.chest_pile((x, y), n=14, seed=k + 2, spread=1.6, layers=2)
    rnd = random.Random(20)
    for k in range(40):
        E.lying_sock((rnd.uniform(-18, 18), rnd.uniform(-3.5, 3.5), 0.12), E.SOCKS[k % 7], rnd.uniform(0, 360), 0.9)
    for k, (x, y, rot) in enumerate(((-6.0, 3.2, 10), (5.0, -3.0, 170), (11, 3.0, -20))):
        c = E.person(f"tired{k}", (x, y, 0), rot, k + 2, "sleep")
        sit(c, 1, hipz=-0.62)
        c.key(1, armL=-10, armR=-10, headx=20)
    K.camera(1, C.n, (-15.0, -2.5, 7.5), (-10.0, -2.5, 7.0), (-2.0, 2.5, 0.5), (3.0, 2.5, 0.5), lens=24)


def c21(C):
    fch = C.w("changes")
    fl = C.w("left")
    st = [("screen_stats.png", 0, fch)]
    for k in range(4):
        st.append(("screen_left.png" if k % 2 == 0 else "screen_stats.png", fch + k * 2, fch + k * 2 + 2))
    st.append(("screen_left.png", fch + 8, None))
    downtown(C.n, states=st, sunset=True)
    spots = [(-2.4, 1.0, 180), (-0.8, 0.6, 175), (1.0, 0.8, 185), (2.6, 1.2, 180), (-3.6, -0.6, 180), (3.8, -0.4, 180)]
    E.crowd(spots, C.n, seed=21, faces=("shock",), idle=False)
    K.camera(1, C.n, (0.4, -8.0, 2.0), (0.2, -0.6, 3.2), (0, 10, 3.4), (0, 10, 3.6), lens=30)


def c22(C):
    fp = C.w("pigeons")
    fs = C.w("stop")
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True)
    spots = [(-2.4, 1.0, 180), (-0.8, 0.6, 175), (1.0, 0.8, 185), (2.6, 1.2, 180), (-3.6, -0.6, 180), (3.8, -0.4, 180),
             (-1.6, -1.8, 180), (1.8, -2.0, 180)]
    crowd = E.crowd(spots, C.n, seed=22, faces=("shock",), idle=False)
    for c in crowd[::2]:
        c.key(1, armL=-30, armR=-30, armLz=20, armRz=20)
    r = ruby((0.2, -0.4, 0), 180, face="shock")
    # pigeons fly in, then freeze in mid-air on "stop"
    for k, (p0, p1, rot) in enumerate((((-2.0, 3.0, 5.5), (-0.62, -4.3, 3.45), 8), ((2.5, 4.0, 6.0), (0.7, -4.0, 4.2), -10),
                                       ((0.5, 5.0, 4.5), (0.05, -3.4, 2.75), 0))):
        E.pigeon(p0, rot, 1.5, path=((1, p0), (fs, p1)), flap=(1, fs))
    cA = K.camera(1, fp, (0.2, 6.5, 2.6), (0.2, 5.8, 2.5), (0, -0.6, 1.6), (0, -0.6, 1.6), lens=26)
    cB = K.camera(fp, C.n, (0.0, -8.4, 3.5), (0.0, -7.8, 3.5), (0.0, -4.0, 3.5), (0.0, -4.0, 3.5), lens=30)
    cams((1, cA), (fp, cB))


def c23(C):
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True)
    ft = C.w("third")
    for k, (x, y, rz, ry) in enumerate(((-6.5, 2.0, 40, 90), (-3.6, 4.5, -20, -90))):
        wr = E.forklift((x, y, 0.75), rz, color="#868e96")
        wr["root"].rotation_euler = (0, R(ry), R(rz))
        U.dark_cloud(x, y, 2.8, 0.5, seed=k)
    fk = E.forklift((-1.0, -1.0, 0), 117, lift=((1, 1.0),))
    keyloc(fk["root"], ((1, (-1.5, -1.6, 0)), (C.n + 4, (2.8, 0.6, 0))))
    g = granny((0, 0, 0), 0, face="determined")
    E.driver(g, fk)
    g.sunglasses()
    E.chest((0, -0.8, 0.25), 90, 0.9, parent=fk["carriage"])
    K.box("fk3", (0.9, 0.06, 0.9), (0, 1.52, 1.6), K.mat(K.hexc("#ffffff"), 0.5), 0.02, fk["root"])
    t = K.text("3", (0, 1.56, 1.42), 0.75, K.mat(K.hexc("#e03131"), 0.4), parent=fk["root"], extrude=0.01, rot=(R(90), 0, R(180)))
    for k, (x, y) in enumerate(((4.5, 3.0), (-5.0, -1.5), (5.5, -2.0))):
        c = E.person(f"dig{k}", (x, y, 0), 30 * k, k + 4, "strain")
        for f in range(1 + k * 3, C.n + 10, 10):
            c.key(f, armL=-80, armR=-80, lean=30)
            c.key(f + 5, armL=-20, armR=-20, lean=10)
    cam = (3.8, -7.2, 2.4)
    pop("#3", (0.6, 0.0, 3.6), ft, cam, 0.6, "#ffd43b")
    K.camera(1, C.n, cam, (4.4, -5.8, 2.2), (-2.4, 0.6, 1.3), (0.8, 0.0, 1.5), lens=26)


def bench_ruby(face="sleep"):
    B.bench(0, 3.0, L=3.0)
    r = ruby((0, 3.0, 0), 180, face=face)
    sit(r)
    return r


def c24(C):
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True)
    r = bench_ruby("deadpan")
    fs = C.w("sit")
    r.key(1, armL=-8, armR=-8, armLz=10, armRz=10, headx=10)
    r.face_seq([(0, "deadpan"), (fs, "sleep")])
    run = runners([((-9, 0), (-14, 9)), ((9, -2), (12, 8)), ((-6, -5), (6, -6))], 1, C.n + 6, seed=24)
    K.camera(1, C.n, (-2.6, -2.6, 1.7), (-1.9, -1.0, 1.9), (0.0, 6.0, 2.4), (0.0, 7.0, 2.8), lens=28)


def c25(C):
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True)
    r = bench_ruby("sleep")
    fsee = C.w("see")
    fc = C.w("corner")
    r.key(1, armL=-8, armR=-8, armLz=10, armRz=10, headx=10)
    r.key(fsee, headx=10, lean=0)
    r.key(fsee + 4, headx=-6, lean=12, armL=-30, armR=-30)
    r.face_seq([(0, "sleep"), (fsee, "shock")])
    cA = K.camera(1, fc, (0.2, 5.0, 1.8), (0.15, 4.6, 1.8), (0, 3.0, 1.85), (0, 3.0, 1.85), lens=32)
    cB = K.camera(fc, C.n, (-0.6, 4.2, 1.5), (-1.08, 7.3, 1.28), DOOR, DOOR, lens=35)
    cams((1, cA), (fc, cB))
    U.sparkles(DOOR, C.w("pixels"), C.n + 5, n=6, area=(0.3, 0.05, 0.3), seed=2, size=0.04)


def c26(C):
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True)
    B.bench(0, 3.0, L=3.0)
    ft = C.w("touch")
    fk = C.w("Click")
    r = ruby((-0.4, 6.0, 0), 180, face="determined")
    r.walk(1, max(ft - 6, 8), (-0.4, 6.0), (-1.45, 9.15), step=8)
    r.key(max(ft - 5, 9), rot=180)
    r.key(ft - 2, armR=0, armRz=4)
    r.key(ft + 3, armR=-62, armRz=-14)
    r.face_seq([(0, "determined"), (fk, "shock")])
    cam = (1.9, 6.6, 1.8)
    pop("CLICK!", (DOOR[0] + 0.6, DOOR[1] - 0.4, DOOR[2] + 1.1), fk, cam, 0.28, "#63e6ff", rise=0.15)
    U.sparkles(DOOR, fk, C.n + 5, n=8, area=(0.4, 0.05, 0.4), seed=5, size=0.05)
    K.camera(1, C.n, cam, (1.6, 7.4, 1.7), (-0.9, 8.6, 1.4), DOOR, lens=28)


def c27(C):
    fo = C.w("opens")
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True, open_f=fo, hall=True)
    E.hall_chest()
    r = ruby((-0.9, 9.1, 0), 180, face="shock")
    r.key(fo, y=9.1, armR=-62, armRz=-14)
    r.key(fo + 10, y=8.4, armR=0, armRz=4)
    r.shock(fo + 2)
    K.camera(1, C.n, (1.6, 4.0, 2.2), (1.2, 5.6, 2.0), (-0.3, 12.0, 2.0), (0.0, 16.0, 1.6), lens=28)


def c28(C):
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True, open_f=-30, hall=True)
    ch = E.hall_chest()
    r = ruby((0.0, 10.4, ZB), 180, face="determined")
    r.walk(1, C.n + 6, (0.0, 10.4), (0.0, 17.5), step=10, swing=22)
    r.key(1, z=ZB)
    U.sparkles((0, E.SCREEN[1] + 12.6, ZB + 0.9), C.w("Glowing"), C.n + 5, n=12, area=(1.0, 0.4, 0.8), seed=8)
    K.camera(1, C.n, (0.4, 7.6, ZB + 2.2), (0.2, 12.4, ZB + 1.7), (0, 20, ZB + 1.2), (0, 22.6, ZB + 0.8), lens=30)


def c29(C):
    fo = C.w("open")
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True, open_f=-30, hall=True)
    ch = E.hall_chest(open_f=fo)
    cy = E.SCREEN[1] + 12.6
    r = ruby((0, cy - 1.15, ZB), 180, face="nervous")
    crouch(r)
    r.key(1, z=ZB)
    shake_hands(r, 1, fo - 2, step=2, base=-70)
    r.key(fo + 4, armL=-140, armR=-140, armLz=10, armRz=10)
    r.face_seq([(0, "nervous"), (fo + 5, "shock")])
    lt = K.point_light((0, cy - 0.6, ZB + 1.2), "#ffd43b", 0, 1.0)
    lt.data.keyframe_insert("energy", frame=fo)
    lt.data.energy = 220
    lt.data.keyframe_insert("energy", frame=fo + 8)
    K.camera(1, C.n, (1.2, cy + 1.0, ZB + 1.55), (1.0, cy + 0.8, ZB + 1.5), (0, cy - 0.9, ZB + 1.2), (0, cy - 0.9, ZB + 1.3), lens=30)


def c30(C):
    downtown(C.n, states=(("screen_left.png", 0, None),), sunset=True, open_f=-30, hall=True)
    cy = E.SCREEN[1] + 12.6
    ch = E.hall_chest()
    E.open_now(ch)
    r = ruby((0, cy - 1.15, ZB), 180, face="shock")
    crouch(r)
    r.key(1, z=ZB, armL=-140, armR=-140, armLz=10, armRz=10)
    tk = E.token((0, cy - 0.05, ZB + 0.6), 0.75, spin=(1, C.n + 10, C.n / 40))
    keyloc(tk, ((1, (0, cy - 0.05, ZB + 0.55)), (C.n, (0, cy - 0.1, ZB + 1.55))), False)
    U.sparkles((0, cy - 0.1, ZB + 1.4), 1, C.n + 5, n=16, area=(1.2, 0.5, 1.0), seed=9)
    K.point_light((0, cy - 0.7, ZB + 1.5), "#ffd43b", 200, 0.8)
    K.camera(1, C.n, (1.15, cy + 1.0, ZB + 1.15), (0.9, cy + 0.8, ZB + 1.35), (0, cy - 0.1, ZB + 1.1), (0, cy - 0.1, ZB + 1.5), lens=32)


def c31(C):
    fl = C.w("lights")
    fw = C.w("Winner")
    downtown(C.n, states=(("screen_left.png", 0, fl), ("screen_winner.png", fl, None)), sunset=True,
             lit_f=[fl + 3, fl + 6, fl + 9, fl + 12])
    r = ruby((0.0, 8.4, 0), 0, face="happy")
    tk = E.token((0, 0, 0), 0.6)
    r.hold(tk, "R")
    r.key(1, armR=170, armRz=-10)
    for f in range(fw, C.n + 10, 8):
        r.key(f, hipz=0.25)
        r.key(f + 4, hipz=0.0)
    spots = [(-2.4, 4.0, 180), (-0.9, 3.4, 170), (1.0, 3.6, 190), (2.6, 4.2, 180), (-3.8, 2.4, 180), (3.8, 2.6, 180), (-1.6, 1.8, 180), (1.8, 1.6, 180)]
    crowd = E.crowd(spots, C.n, seed=31, faces=("shock",), idle=False)
    for k, c in enumerate(crowd):
        c.key(fw + k, armL=0, armR=0)
        c.key(fw + k + 5, armL=150, armR=150, armLz=-20, armRz=-20)
    Q.confetti((0, 6, 0.3), fw, C.n + 10, n=70, area=7.0, top=8.0)
    cA = K.camera(1, fw, (0.0, -12.0, 3.0), (0.0, -11.0, 3.2), (0, 10, 7.0), (0, 10, 7.0), lens=18)
    cB = K.camera(fw, C.n, (0.5, -0.2, 2.0), (0.4, 1.4, 2.2), (0, 8.4, 2.4), (0, 8.4, 2.9), lens=24)
    cams((1, cA), (fw, cB))


def c32(C):
    downtown(C.n, states=(("screen_winner.png", 0, None),), sunset=True)
    fd = C.w("drops")
    fa = C.w("And", 1)          # "Grandma" also contains "and"
    ff = C.w("forklift")
    g = granny((0, 1.0, 0), 0, face="shock")
    cb = E.crowbar(g.arms[1], (0, -0.1, -0.9), (R(20), 0, 0))
    g.key(1, armR=-25, armRz=6, armL=172, armLz=-8)
    K.vis(cb, 1, fd)
    p = world_pos(cb, fd)
    cf = E.crowbar(None, tuple(p), (0, R(0), 0))
    K.vis(cf, fd)
    keyloc(cf, ((fd, tuple(p)), (fd + 7, (p.x + 0.2, p.y - 0.2, 0.08))), False)
    keyrot(cf, ((fd, (0, 0, 0)), (fd + 7, (0, 90, 30))))
    # she has been holding her forklift over her head with one hand the whole time
    fk = E.forklift((0, 0, 0), 90)
    hp = world_pos(g.arms[0], 1)
    top = (hp.x + 0.25, hp.y, hp.z + 0.9 - 0.35)
    keyloc(fk["root"], ((1, top), (ff + 2, top), (ff + 7, (top[0], top[1] - 0.9, 0.0))), False)
    keyrot(fk["root"], ((ff + 2, (0, 0, 90)), (ff + 7, (0, -14, 90)), (ff + 10, (0, 0, 90))))
    g.key(ff + 2, armL=172, armLz=-8)
    g.key(ff + 6, armL=40, armLz=10)
    g.face_seq([(0, "shock"), (ff + 6, "sad")])
    dust((0.4, 0.0, 0.2), ff + 7, n=12, r=2.2)
    cA = K.camera(1, fa, (0.4, -2.6, 1.6), (0.35, -2.2, 1.6), (0.2, 1.0, 1.35), (0.25, 1.0, 1.25), lens=35)
    cB = K.camera(fa, C.n, (1.2, -8.5, 2.2), (1.0, -8.0, 2.0), (0, 0.6, 2.2), (0, 0.6, 1.8), lens=28)
    cams((1, cA), (fa, cB))
    K.shake(cB, ff + 7, ff + 16, amp=0.12)


def c33(C):
    downtown(C.n, states=(("screen_winner.png", 0, None),), sunset=True)
    r = ruby((0, 2.0, 0), 0, face="sly")
    tk = E.token((0, 0, 0), 0.45)
    tk.parent = r.root
    tk.location = (0, -0.62, 1.4)
    r.key(1, armL=-62, armR=-62, armLz=22, armRz=22)
    talk(r, C, moods=((0, "sly", "sly"), (C.w("anything"), "happy", "happy")))
    piv = K.empty("orbit", (0, 2.0, 2.9))
    keyrot(piv, ((1, (0, 0, 0)), (C.n + 10, (0, 0, 300))))
    U.interp(piv, "LINEAR", "rotation_euler")
    items = []
    j = E.jet((0, 0, 0), 0)
    items.append((j, 0.05))
    d = E.dolphin((0, 0, 0), 0)
    items.append((d, 0.2))
    m = E.chest((0, 0, 0), 0, 1.0)
    items.append((m["root"], 0.35))
    for k, (o, s) in enumerate(items):
        o.parent = piv
        o.scale = (s,) * 3
        a = R(k * 120)
        o.location = (math.cos(a) * 0.95, math.sin(a) * 0.95, 0.15 * (k - 1))
    U.sparkles((0, 2.0, 2.8), 1, C.n + 5, n=10, area=(1.4, 1.0, 0.5), seed=33)
    K.camera(1, C.n, (0.0, -2.2, 2.3), (0.0, -1.4, 2.4), (0, 2.0, 2.3), (0, 2.0, 2.45), lens=32)


def c34(C):
    downtown(C.n, states=(("screen_winner.png", 0, None),), sunset=True)
    fw = C.w("wished")
    fc = C.w("chest")
    fk = C.w("know")
    r = ruby((0, 2.6, 0), 0, face="happy")
    tk = E.token((0, 0, 0), 0.55, glow=4.0)
    r.hold(tk, "R")
    r.key(1, armR=-40, armRz=4)
    r.key(fw, armR=-40)
    r.key(fw + 5, armR=170, armRz=-10)
    r.key(fc + 8, armR=170)
    r.key(fc + 14, armR=-30)
    U.sparkles((0.5, 2.5, 3.6), fw + 4, fc + 10, n=10, area=(0.6, 0.4, 0.6), seed=34)
    ch = E.chest((0, 0.9, 9.0), 0, 1.3)
    keyloc(ch["root"], ((1, (0, 0.9, 12.0)), (fc, (0, 0.9, 9.0)), (fc + 6, (0, 0.9, 0.0)), (fc + 9, (0, 0.9, 0.35)), (fc + 12, (0, 0.9, 0.0))), False)
    dust((0, 0.9, 0.2), fc + 6, n=10, r=1.6)
    r.face_seq([(0, "happy"), (fc + 6, "shock"), (fk, "determined")])
    for f in range(fk, C.n + 10, 6):
        r.key(f, armL=-75, armR=-75, armLz=-18, armRz=-18, lean=10)
        r.key(f + 3, armL=-75, armR=-75, armLz=-26, armRz=-26, lean=10)
    cam = K.camera(1, C.n, (1.6, -4.4, 1.8), (1.2, -3.0, 1.6), (0, 2.0, 1.9), (0, 1.6, 1.3), lens=28)
    K.shake(cam, fc + 6, fc + 12, amp=0.1)


def c35(C):
    downtown(C.n, states=(("screen_winner.png", 0, None),), sunset=True)
    fs = C.w("sock")
    E.chest((0, 0.9, 0), 0, 1.3, open_f=1)
    r = ruby((0, 2.35, 0), 0, face="deadpan")
    crouch(r)
    r.key(1, armL=-130, armR=-130, armLz=10, armRz=10)
    so = E.sock((0.3, 0.9, 0.5), (0, 0, 0), "#51cf66", 1.6)
    keyloc(so, ((1, (0.3, 0.9, 0.5)), (max(fs, 3), (0.3, 0.85, 0.6)), (max(fs, 3) + 6, (0.38, 0.75, 1.2)), (max(fs, 3) + 9, (0.38, 0.75, 1.1))), False)
    K.camera(1, C.n, (0.1, -1.7, 1.95), (0.05, -1.3, 1.9), (0, 1.3, 1.3), (0, 1.3, 1.4), lens=30)


def c36(C):
    fnx = C.w("next")
    pb = downtown(C.n, states=(("screen_winner.png", 0, fnx), ("screen_hunt.png", fnx, None)), sunset=True)
    r = ruby((-0.6, 4.4, 0), 100, face="deadpan")
    so = E.sock((0, 0, 0), (0, 0, 0), "#51cf66", 0.8)
    r.hold(so, "R")
    so.location = (0, 0.1, -0.95)
    so.rotation_euler = (R(180), 0, 0)
    r.walk(1, C.n + 4, (-0.6, 4.4), (3.9, 3.5), step=10, swing=22)
    talk(r, C, moods=((0, "sad", "deadpan"),))
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, (1.4, -4.6, 2.2), a, (0.6, 4.4, 2.0), tg, lens=SEAM_LENS)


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
