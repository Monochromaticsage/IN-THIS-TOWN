"""Full LOOP video 7: 'In this town, everybody goes out partying. Except me.'
usage: python party_full.py <shot_id> [--build | --still f1 f2 ...]
Wide shots when we arrive somewhere, close-ups on faces, push-ins on punchlines. Every HUSS is also a speech bubble.
Loop seam: s34 pushes into the 9:16 'PARTY TONIGHT (AND EVERY NIGHT)' poster until it fills the frame; s01 starts on the
identical poster and pulls back to Ruby alone with her basketball (the poster is emissive, so the two frames match).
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
import props7 as B
from mathutils import Vector, Matrix
bpy = K.bpy
R = math.radians
OUT = os.path.join(K.HERE, "out/party")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
SEAM_LENS = 30
SEAM_FILL = 1.04
HUSS = ["HUSS!"]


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
    for f, p in pairs:
        o.location = p
        o.keyframe_insert("location", frame=f)
    if linear:
        K._linear(o)


def keyscale(o, pairs):
    for f, s in pairs:
        o.scale = (s,) * 3 if isinstance(s, (int, float)) else s
        o.keyframe_insert("scale", frame=f)


def sit(c, f=1, hipz=-0.27):
    c.key(f, hipz=hipz, legL=-90, legR=-90)


def wpos(c, lx, ly, lz):
    """World position of a point given in a character's root-local frame (x right, -y front, z up)."""
    rot = c.root.rotation_euler.z
    s = c.root.scale[0]
    v = Matrix.Rotation(rot, 3, "Z") @ Vector((lx * s, ly * s, 0))
    l = c.root.location
    return (l.x + v.x, l.y + v.y, l.z + lz * s)


def hold_front(c, ball, f0=1, f1=None, z=1.45, fwd=-0.72):
    """Both hands forward holding the ball in front of the chest (ball parented to the root)."""
    ball.parent = c.root
    ball.location = (0, fwd, z)
    c.key(f0, armL=-62, armR=-62, armLz=22, armRz=22)
    return ball


def tuck(c, ball, side="L"):
    """Ball tucked under one arm (parented to the hip)."""
    ball.parent = c.hip
    ball.location = (-0.92 if side == "L" else 0.92, -0.18, 0.28)
    return ball


def tuck_walk(c, f0, f1, start, end, step=8, side="L"):
    c.walk(f0, f1, start, end, step=step, swing=26)
    a, az = ("armL", "armLz") if side == "L" else ("armR", "armRz")
    for f in range(f0, f1 + 2, step):
        c.key(f, **{a: -6, az: -26})
    c.key(f1 + 1, **{a: -6, az: -26})


def bubble_huss(locs, frames, cam, size=0.12):
    for (l, f, t) in zip(locs, frames, (-1, 1, -1, 1)):
        S.bubble(HUSS, l, cam, f, None, size=size, tail=t)


def shades_slide(c, f0, f1, top=0.48):
    """Sunglasses resting on the head that slide down onto the eyes."""
    g = K.mat(K.hexc("#111111"), 0.15)
    piv = K.empty(c.name + "_sgp", (0, 0, top), c.neck)
    K.box(c.name + "_sg", (0.66, 0.04, 0.06), (0, -0.33, 0.43), g, 0.01, piv)
    for x in (-0.16, 0.16):
        K.box(c.name + "_sgl", (0.24, 0.05, 0.16), (x, -0.335, 0.38), g, 0.03, piv)
    piv.keyframe_insert("location", frame=f0)
    piv.location = (0, 0, 0)
    piv.keyframe_insert("location", frame=f1)
    return piv


def firework(center, f, color="#ff3cac", n=22, r=2.2, seed=1):
    rnd = random.Random(seed)
    m = K.mat(K.hexc(color), 0.3, emit=8)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        e = rnd.uniform(-1, 1)
        d = (math.cos(a) * math.sqrt(1 - e * e), 0.4 * math.sin(a) * math.sqrt(1 - e * e), e)
        p = K.prim("ico", "fw", center, (0.1,) * 3, m, subdivisions=1)
        p.keyframe_insert("location", frame=f)
        p.keyframe_insert("scale", frame=f)
        p.location = (center[0] + d[0] * r, center[1] + d[1] * r, center[2] + d[2] * r - 0.4)
        p.keyframe_insert("location", frame=f + 12)
        p.scale = (0.01,) * 3
        p.keyframe_insert("scale", frame=f + 18)
        K.vis(p, f, f + 19)


def zzz_world(head, f0, f1, cam, every=14, rise=1.3):
    m = K.mat(K.hexc("#4dabf7"), 0.4, emit=1.4)
    k = 0
    for f in range(f0, f1, every):
        t = K.text("Z", head, 0.24 + 0.07 * (k % 3), m, extrude=0.02)
        t.rotation_euler = (R(90), 0, U.face_to(head, cam))
        t.keyframe_insert("location", frame=f)
        t.location = (head[0] + 0.5, head[1], head[2] + rise)
        t.keyframe_insert("location", frame=f + 32)
        K.vis(t, f, f + 32)
        k += 1


def laugh_bob(c, f0, f1, amp=16, step=5, seed=0, point=False):
    o = random.Random(seed).randint(0, 3)
    for f in range(f0 + o, f1 + 6, step * 2):
        c.key(f, lean=amp, headx=-10, armL=-40, armLz=15)
        c.key(f + step, lean=amp * 0.3, headx=-2, armL=-30, armLz=10)
        if point:
            c.key(f, armR=-95, armRz=0)
            c.key(f + step, armR=-85, armRz=0)
        else:
            c.key(f, armR=-40, armRz=15)
            c.key(f + step, armR=-30, armRz=10)


def jumping_jacks(c, f0, f1, beat=8):
    i = 0
    for f in range(f0, f1 + 6, beat):
        up = i % 2 == 0
        c.key(f, armL=0, armR=0, armLz=-150 if up else 0, armRz=-150 if up else 0,
              legL=0, legR=0, hipz=0.12 if up else 0)
        i += 1


# ------------------------------------------------------------------ the party street
POSTER = B.POSTER


def street(party=True, f1=200, poster=True, lights=True):
    return B.party_street(seed=6, f1=f1, party=party, poster=poster, lights=lights)


# ===================================================================== SHOTS
def s01(C):
    pb = street(f1=C.n)
    r = ruby((3.75, 4.55, 0), -12, face="deadpan")
    ball = B.basketball((0, 0, 0))
    B.dribble(r, ball, 1, C.n + 10, side="R", period=14)
    r.key(1, armL=0, armLz=4)
    talk(r, C, moods=((0, "smile", "deadpan"), (C.w("Except"), "sad", "sad")))
    B.dancers([(-0.6, 7.0, 10), (4.6, 7.1, -10), (6.9, 6.9, 20), (-3.0, 6.6, 0)], C.n, seed=2)
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, a, (4.7, -4.4, 2.3), tg, (3.0, 5.6, 2.5), lens=SEAM_LENS)


def s02(C):
    street(f1=C.n)
    spots = [(-6.0, 5.8, 0), (-4.4, 6.2, 20), (-0.6, 7.0, -10), (4.6, 7.1, 10), (8.4, 6.0, 0), (11, 6.4, -20),
             (-7.6, -5.9, 180), (-3.2, -6.2, 170), (4.0, -6.0, 190), (9.0, -5.8, 180)]
    B.dancers(spots, C.n, seed=3)
    K.dance_floor(1.0, 0.0, n=5, size=1.1, f0=1, f1=C.n + 10)
    B.dancers([(0.4, -0.4, 10), (1.6, 0.5, -20), (2.0, -0.8, 30)], C.n, seed=5)
    K.disco_ball(1.0, 0.0, 5.6, 1, C.n + 10)
    K.box("dcable", (0.03, 0.03, 3.0), (1.0, 0.0, 7.6), K.mat(K.hexc("#212529"), 0.5), 0)
    Q.confetti((2, 0, 0.2), 1, C.n, n=60, area=6.0, top=7.0)
    K.camera(1, C.n, (-6.4, -4.6, 5.2), (-5.2, -4.4, 4.8), (1.5, 4.2, 1.2), (2.0, 4.4, 1.4), lens=24)


def s03(C):
    K.NIGHT = True
    K.WIN = "#ff5cc8"
    K.world("night")
    K.ground(color="#2f7a3a")
    K.house(0, 9.0, rot=0, seed=4, floors=2)
    K.NIGHT = False
    K.WIN = None
    K.stars(80, seed=4)
    K.fence(-8, 8, 4.8)
    B.pool(0, 2.0, 6.4, 3.6)
    B.string_lights((-4, 4.4, 3.4), (4, 4.4, 3.4), n=14, sag=0.6, seed=2)
    B.string_lights((-4, -0.4, 3.0), (4, -0.4, 3.0), n=14, sag=0.5, seed=4)
    K.point_light((0, 1.0, 3.5), "#ff3cac", 300, 2.0)
    swim = []
    rnd = random.Random(3)
    for i, (x, y) in enumerate(((-1.9, 2.4), (0.2, 1.6), (2.1, 2.6))):
        c = P.char(f"swim{i}", (x, y, -0.6), rnd.choice((-20, 0, 20)), P.CROWD[i + 2], face="happy")
        ring = K.prim("torus", "sring", (0, 0, 0.88), (0.62, 0.55, 0.6), K.mat(K.hexc(("#ffd43b", "#ff6b6b", "#4dabf7")[i]), 0.35),
                      c.root, major_radius=1.0, minor_radius=0.3)
        for f in range(1 + i * 3, C.n + 10, 12):
            c.key(f, z=-0.6, armL=-150, armR=-150, armLz=-20, armRz=-20)
            c.key(f + 6, z=-0.52, armL=-170, armR=-170, armLz=-10, armRz=-10)
        swim.append(c)
    U.party_hat(swim[1], "#51cf66")
    g = P.char("poolguy", (3.9, 0.0, 0.2), -30, P.CROWD[0], face="tongue")
    U.party_hat(g, "#ffd43b")
    g.dance(1, C.n + 10, style=1, beat=10)
    ff = C.w("Foam")
    B.foam((0, 2.0, 0.3), ff, ff + 22, n=34, area=(2.9, 1.6), top=1.3)
    for c in swim:
        c.face_seq([(0, "happy"), (ff + 8, "shock")])
    K.camera(1, C.n, (0.5, -3.6, 3.4), (0.4, -3.1, 3.2), (0, 2.2, 0.9), (0, 2.2, 1.0), lens=24)


def s04(C):
    K.world("night")
    K.ground(color="#2f7a3a")
    K.dance_floor(0, 1.0, n=4, size=1.0, f0=1, f1=C.n + 10)
    K.disco_ball(0, 1.0, 3.0, 1, C.n + 10)
    K.box("dcable", (0.03, 0.03, 2.0), (0, 1.0, 4.4), K.mat(K.hexc("#212529"), 0.5), 0)
    K.fence(-5, 5, 3.4)
    t = K.text("DOGGY DISCO", (0, 3.3, 2.2), 0.42, K.mat(K.hexc("#ff3cac"), 0.4, emit=3.0), extrude=0.02)
    B.string_lights((-3, 3.2, 2.9), (3, 3.2, 2.9), n=12, sag=0.4, seed=5)
    for sp, col in (((-2.5, -1.0, 3.0), "#ff3cac"), ((2.5, -1.0, 3.0), "#42e8ff"), ((0, 3.0, 3.2), "#ffe066")):
        K.spot(sp, (0, 1.0, 0.3), col, 700, 40)
    dogs = []
    for i, (x, y, col, ear, hat) in enumerate(((-0.95, 0.9, "#c98b4a", "#7a4a22", "#f06595"),
                                                (0.05, 1.45, "#f1f3f5", "#adb5bd", "#4dabf7"),
                                                (1.0, 0.85, "#343a40", "#212529", "#ffd43b"))):
        dg = P.dog(f"dog{i}", (x, y, 0.06), R(-10 + i * 10), color=col, scale=0.75, ear=ear)
        B.dog_hat(dg, hat)
        if i != 1:
            B.dog_shades(dg)
        B.dog_bop(dg, 1 + i * 2, C.n + 10, beat=8, amp=16, jump=0.12 if i == 1 else 0.04)
        dogs.append(dg)
    K.point_light((0, -1.6, 2.4), "#ffffff", 260, 1.0)
    for f, z in ((1, 0), (C.n // 2, 360)):
        dogs[1]["root"].rotation_euler = (0, 0, R(z))
        dogs[1]["root"].keyframe_insert("rotation_euler", frame=f)
    U.interp(dogs[1]["root"], "LINEAR", "rotation_euler")
    K.camera(1, C.n, (0.3, -3.9, 1.9), (0.15, -3.4, 1.8), (0, 1.0, 0.75), (0, 1.0, 0.8), lens=28)


# ------------------------------------------------------------------ our team's gym
def team_bench(n_frames, sleeper=False):
    B.bench(0, 4.2, 5.0)
    out = []
    for i, x in enumerate((-1.8, -0.6, 0.6)):
        c = P.char(f"pl{i}", (x, 4.3, 0), 0, B.TEAM[i], face=("sleep", "tongue", "smile")[i])
        B.jersey(c, (7, 23, 0)[i])
        sit(c)
        out.append(c)
    U.party_hat(out[1], "#f06595")
    return out


def coach(loc, rot=0, face="happy", hat=True):
    c = P.char("coach", loc, rot, B.COACH, face=face)
    B.whistle(c)
    if hat:
        U.party_hat(c, "#ffd43b")
    return c


def s05(C):
    B.home_gym(score=((1, "2", "118", "1:12"),))
    vis_ = []
    for i, (a, b) in enumerate((((7.5, 1.2), (-6.0, 0.8)), ((9.0, -0.8), (-4.5, -1.2)))):
        v = P.char(f"vis{i}", (*a, 0), 0, dict(shirt="#e03131", pants="#e03131", hair="boy", hair_color="#1b1b1b",
                                              hoodie=False), face="determined")
        B.jersey(v, (10, 4)[i])
        v.run(1 + i * 4, C.n + 4, a, b)
        vis_.append(v)
    ball = B.basketball((0, 0, 0))
    ball.parent = vis_[0].arms[1]
    ball.location = (0, -0.1, -0.92)
    p1 = P.char("pl1", (-2.2, 2.4, 0), 20, B.TEAM[1], face="tongue")
    B.jersey(p1, 23)
    sit(p1)
    U.phone((0, -0.1, -0.85), 0.0, parent=p1.arms[1], s=0.55)
    p1.key(1, armR=-160, armRz=-10, armL=0, armLz=10)
    p2 = P.char("pl2", (1.2, 3.0, 0), -15, B.TEAM[2], face="happy")
    B.jersey(p2, 0)
    pz = S.pizza_slice(p2.arms[1], (0, -0.25, -0.75), s=1.3)
    for f in range(1, C.n + 10, 16):
        p2.key(f, armR=-120, armRz=-25)
        p2.key(f + 8, armR=-95, armRz=-20)
    p3 = P.char("pl3", (-0.2, 1.4, 0.24), 0, B.TEAM[3], face="sleep")
    B.jersey(p3, 11)
    p3.root.rotation_euler = (R(-90), 0, R(70))
    p4 = P.char("pl4", (3.2, 1.6, 0), 30, B.TEAM[4], face="wink")
    B.jersey(p4, 1)
    p4.wave(1, C.n + 10, arm="L")
    K.camera(1, C.n, (0.6, -6.6, 2.6), (0.3, -5.9, 2.65), (0.2, 6.0, 2.7), (0.1, 6.0, 2.8), lens=22)


def s06(C):
    B.home_gym(score=((1, "2", "118", "1:12"),))
    team_bench(C.n)
    c = coach((-0.2, 2.6, 0), 0, face="happy")
    fb = C.w("hat")
    B.party_horn(c, fb)
    B.party_horn(c, 8)
    for f in range(1, C.n + 10, 12):
        c.key(f, body=10, headtilt=6, armL=-30, armR=-30, armLz=-40, armRz=-40)
        c.key(f + 6, body=-10, headtilt=-6, armL=-10, armR=-10, armLz=-25, armRz=-25)
    U.sparkles((0.4, 2.4, 3.2), fb, C.n, n=8, area=(0.4, 0.2, 0.3))
    K.camera(1, C.n, (0.0, -0.9, 2.5), (-0.1, -0.5, 2.45), (-0.2, 2.6, 2.3), lens=30)


def s07(C):
    B.home_gym(score=((1, "2", "118", "1:12"),))
    B.bench(0, 3.0, 4.4)
    t = P.char("tall", (1.65, 3.0, 0.93), 0, B.TEAM[0], face="sleep", scale=1.35)
    B.jersey(t, 99)
    t.root.rotation_euler = (R(-90), 0, R(90))
    t.key(1, armL=-8, armR=-8, armLz=-30, armRz=-30)
    for f in range(1, C.n + 10, 20):
        t.hip.scale = (1, 1, 1)
        t.hip.keyframe_insert("scale", frame=f)
        t.hip.scale = (1.04, 1.06, 1)
        t.hip.keyframe_insert("scale", frame=f + 10)
    fw = C.w("With")
    B.pillow((-1.55, 3.0, 0.78), 0.0)
    B.teddy((-0.45, 2.8, 1.3), R(-90), s=1.0)
    head = (-1.3, 3.0, 1.35)
    cam1 = (1.7, -2.7, 2.7)
    zzz_world(head, 2, C.n, cam1, every=13)
    c1 = K.camera(1, fw, cam1, (1.4, -2.3, 2.6), (-0.2, 3.0, 0.9), lens=26)
    c2 = K.camera(fw, C.n, (-0.9, 1.75, 2.75), (-1.0, 1.95, 2.6), (-1.35, 3.0, 1.15), lens=30)
    cams((1, c1), (fw, c2))


def s08(C):
    B.home_gym(score=((1, "2", "118", "1:12"),))
    team_bench(C.n)
    c = coach((1.9, 3.3, 0), -56, face="smile")
    r = ruby((-1.1, 1.3, 0), 124, face="happy")
    fs = C.w("sure")
    fa = C.w("As", 1)
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(8, armR=-60, armRz=0, armL=-40, armLz=10)
    talk(r, C, moods=((0, "happy", "smile"), (fa + 6, "deadpan", "deadpan")), f1=fs - 2)
    r.face_seq([(fs - 1, "happy"), (fa + 8, "deadpan")])
    c.face_seq([(0, "smile"), (fs, "happy")])
    c.key(fs - 2, armR=0, armRz=0)
    c.key(fs + 3, armR=-90, armRz=-20)
    c.key(fa, armR=-90, armRz=-20, armL=0)
    c.key(fa + 6, armL=-80, armLz=10)
    lst = K.empty("list", (0, -0.15, -0.8), c.arms[0])
    lp = K.box("listp", (0.36, 0.02, 1.0), (0, 0, -0.5), K.mat(K.hexc("#ffffff"), 0.7), 0.0, lst)
    tx = K.text("SNACKS:\n- CHIPS\n- JUICE\n- PIZZA\n- MORE CHIPS", (0, -0.02, -0.25), 0.055, K.mat(K.hexc("#212529"), 0.5),
                parent=lst, extrude=0)
    lst.rotation_euler = (R(80), 0, 0)
    keyscale(lst, [(1, (1, 1, 0.01)), (fa + 4, (1, 1, 0.01)), (fa + 14, (1, 1, 1.0)), (fa + 30, (1, 1, 2.6))])
    cam = (-2.3, -1.6, 2.5)
    S.bubble(["SURE!"], (1.5, 3.2, 3.55), cam, fs, fa, size=0.16, tail=1)
    S.bubble(["AS LONG AS YOU", "BRING SNACKS."], (1.3, 3.2, 3.75), cam, fa, None, size=0.13, tail=1)
    K.camera(1, C.n, cam, (-2.0, -1.2, 2.45), (0.6, 3.6, 2.0), (0.7, 3.6, 2.1), lens=26)


def s09(C):
    B.home_gym(score=((1, "2", "118", "1:12"),))
    team_bench(C.n)
    r = ruby((0, 1.2, 0), 0, face="happy")
    B.captain_band(r)
    r.key(1, armL=-35, armR=-35, armLz=8, armRz=8)
    fo = C.w("Of")
    talk(r, C, moods=((0, "happy", "smile"), (fo, "deadpan", "deadpan")))
    tray = K.empty("tray", (0, 0.62, 1.22))
    K.box("trayb", (1.7, 0.8, 0.05), (0, 0, 0), K.mat(K.hexc("#adb5bd"), 0.3, metal=0.6), 0.02, tray)
    rnd = random.Random(5)
    for sx, levels in ((-0.62, 5), (0.62, 5), (-0.2, 1), (0.2, 1)):
        for k in range(levels):
            if (k + int(sx * 10)) % 2:
                o = U.snack_bag(tray, (sx + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.1, 0.1), 0.26 + k * 0.42))
            else:
                o = U.juice_box(tray, (sx + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.1, 0.1), 0.18 + k * 0.42))
            o.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3))
    K.box("flagst", (0.03, 0.03, 0.7), (0.62, 0.62, 3.55), K.mat(K.hexc("#868e96"), 0.4), 0)
    H.emit_board((0.62, 0.6, 4.05), 0.0, "sign_snacks.png", 0.8, strength=0.9, frame="#e03131")
    c1 = K.camera(1, fo, (0, -1.0, 2.2), (0, -0.8, 2.2), (0, 1.2, 2.15), lens=30)
    c2 = K.camera(fo, C.n, (0, -2.6, 2.3), (0, -4.0, 2.4), (0, 1.2, 2.1), (0, 1.2, 2.2), lens=30)
    cams((1, c1), (fo, c2))


def s10(C):
    street(f1=C.n)
    r = ruby((-5.0, 4.4, 0), 0, face="determined")
    ball = B.basketball((0, 0, 0))
    tuck(r, ball, "R")
    tuck_walk(r, 1, C.n + 6, (-5.0, 4.4), (0.6, 4.4), side="R")
    ds = B.dancers([(-4.6, 6.9, 0), (-3.7, 7.3, 10), (3.9, 7.2, -10), (6.6, 7.0, 0)], C.n, seed=7)
    fb = 18
    cam = (-3.4, -5.3, 2.5)
    S.bubble(["RUBY! PARTY?!"], (-4.0, 6.0, 3.6), cam, fb, None, size=0.16, tail=1)
    r.shake_no(fb + 8, times=3, step=4)
    K.camera(1, C.n, cam, (-1.4, -5.3, 2.5), (-2.4, 4.4, 2.1), (-0.2, 4.6, 2.2), lens=26)


# ------------------------------------------------------------------ the old gym (Ruby trains alone at night)
SPOT = (0.0, 0.4)


def duck(loc):
    r = K.empty("duck", loc)
    y = K.mat(K.hexc("#ffd43b"), 0.4)
    K.prim("sphere", "dkb", (0, 0, 0.08), (0.14, 0.18, 0.09), y, r, segments=12, ring_count=8)
    K.prim("sphere", "dkh", (0, -0.12, 0.2), (0.08,) * 3, y, r, segments=12, ring_count=8)
    K.prim("cone", "dkk", (0, -0.21, 0.19), (0.04, 0.04, 0.06), K.mat(K.hexc("#f76707"), 0.4), r, rot=(R(90), 0, 0), vertices=8)
    return r


def s11(C):
    B.old_gym(f1=C.n)
    fl = C.w("One")
    fb = C.w("One", 1)
    r = ruby((-4.4, -5.4, 0), 0, face="determined")
    b1 = B.basketball((0, 0, 0))
    tuck(r, b1)
    K.vis(b1, None, fb)
    tuck_walk(r, 1, 46, (-4.4, -5.4), SPOT)
    r.key(47, rot=math.degrees(math.atan2(4.4, -5.8)))
    r.key(58, rot=0)
    b2 = B.basketball((0, 0, 0))
    hold_front(r, b2, fb, z=1.5)
    r.key(fb - 1, armL=-6, armLz=-26, armR=0, armRz=4)
    K.vis(b2, fb, None)
    c1 = K.camera(1, fl, (-5.6, -6.2, 4.4), (-5.2, -5.8, 4.2), (0.2, 2.0, 1.6), (0.2, 2.0, 1.8), lens=22)
    c2 = K.camera(fl, fb, (0.9, 0.4, 3.9), (0.8, 0.7, 4.0), (0.0, 2.6, 4.5), lens=30)
    c3 = K.camera(fb, C.n, (0.0, -1.7, 2.0), (0.0, -1.3, 2.0), (0.0, 0.4, 1.8), lens=30)
    cams((1, c1), (fl, c2), (fb, c3))


def train_ruby(C, face="strain", period=6, extra=None):
    r = ruby((*SPOT, 0), 0, face=face)
    ball = B.basketball((0, 0, 0))
    B.dribble(r, ball, 1, C.n + 10, side="R", period=period)
    r.key(1, armL=-20, armLz=-20, lean=8)
    return r, ball


def s12(C):
    B.old_gym(f1=C.n)
    r, ball = train_ruby(C, period=6)
    r.face_seq([(0, "strain")])
    cam = (0.7, -2.6, 1.95)
    bubble_huss([(-0.7, 0.2, 2.85), (0.75, 0.2, 3.05), (-0.05, 0.2, 3.45)],
                [C.w("Huss"), C.w("huss", 1), C.w("huss", 2)], cam, size=0.11)
    K.camera(1, C.n, cam, (0.55, -2.3, 1.95), (0.0, 0.4, 1.85), lens=28)


def s13(C):
    B.old_gym(f1=C.n, sky="#0b1430")
    r, ball = train_ruby(C, period=7)
    r.face_seq([(0, "worried"), (C.w("Huss"), "strain")])
    U.rain((0, -0.3), 1, C.n, area=(1.9, 2.0), top=6.0, bottom=0.05, n=90, period=9, seed=3)
    K.prim("cyl", "puddle", (0.2, -0.2, 0.012), (1.8, 1.4, 0.01), K.mat(K.hexc("#74c0fc"), 0.05, emit=0.25), vertices=32)
    dk = duck((-1.5, 0.6, 0.02))
    keyloc(dk, [(1, (-1.6, 0.7, 0.02)), (C.n, (-0.8, -0.6, 0.02))])
    fl = K.point_light((0, -0.3, 6.8), "#dbe4ff", 0, 2.0)
    for f, e in ((1, 9000), (3, 0), (5, 6000), (7, 0)):
        fl.data.energy = e
        fl.data.keyframe_insert("energy", frame=f)
    cam = (1.6, -3.4, 2.25)
    bubble_huss([(-0.95, 0.2, 2.9), (0.95, 0.2, 3.1), (-0.1, 0.2, 3.5)],
                [C.w("Huss"), C.w("huss", 1), C.w("huss", 2)], cam, size=0.11)
    K.camera(1, C.n, cam, (1.35, -3.0, 2.2), (0.0, 0.3, 1.7), lens=26)


def s14(C):
    B.old_gym(f1=C.n, sky="#2b3a6e")
    r, ball = train_ruby(C, period=7)
    B.scarf(r)
    B.beanie(r)
    r.face_seq([(0, "determined"), (C.w("Huss"), "strain")])
    B.snow((0, -0.3), 1, C.n, area=(1.9, 2.0), top=6.0, n=110)
    K.box("snowlayer", (3.8, 4.2, 0.05), (0, -0.3, 0.025), K.mat(K.hexc("#f8f9fa"), 0.8), 0.1)
    rnd = random.Random(2)
    for i in range(7):
        K.prim("sphere", "snowpile", (rnd.uniform(-1.6, 1.6), rnd.uniform(-2.0, 1.4), 0.0),
               (rnd.uniform(0.25, 0.5), rnd.uniform(0.25, 0.5), 0.14), K.mat(K.hexc("#f8f9fa"), 0.8), segments=12, ring_count=6)
    sm = B.snowman((-2.1, 1.6, 0), R(-30), s=1.1)
    hat = K.prim("cone", "smhat", (-2.1, 1.6, 1.82), (0.13, 0.13, 0.26), K.mat(K.hexc("#f06595"), 0.5), vertices=14)
    cam = (-2.0, -3.6, 2.25)
    bubble_huss([(-0.55, 0.2, 3.0), (0.8, 0.2, 3.1), (0.15, 0.2, 3.5)],
                [C.w("Huss"), C.w("huss", 1), C.w("huss", 2)], cam, size=0.11)
    K.camera(1, C.n, cam, (-1.8, -3.2, 2.2), (-0.9, 0.6, 1.5), lens=26)


def s15(C):
    B.old_gym(f1=C.n)
    fh = C.w("Huss")
    r, ball = train_ruby(C, period=7)
    U.party_hat(r, "#f06595")
    r.face_seq([(0, "sad"), (fh, "strain")])
    seat = (-3.0, 3.5, 0.61)
    B.cupcake((seat[0], seat[1] - 0.05, seat[2]))
    cd = K.empty("card", (seat[0] + 0.42, seat[1] + 0.08, seat[2] + 0.17))
    K.box("cardb", (0.42, 0.02, 0.3), (0, 0, 0), K.mat(K.hexc("#fff0f6"), 0.6), 0.005, cd)
    K.text("HAPPY B-DAY\nRUBY!\n- LOVE, RUBY", (0, -0.015, 0.0), 0.05, K.mat(K.hexc("#c2255c"), 0.5), parent=cd, extrude=0)
    cd.rotation_euler = (R(-12), 0, R(-15))
    B.balloon((-2.25, 3.6, 1.75), "#f06595", f_deflate=fh + 8, f1=C.n + 5, string=1.0)
    c1 = K.camera(1, fh, (-2.55, 2.15, 1.2), (-2.6, 2.3, 1.18), (-2.85, 3.55, 0.85), lens=30)
    cam = (1.1, -2.7, 1.95)
    c2 = K.camera(fh, C.n, cam, (0.95, -2.4, 1.95), (-0.5, 0.8, 1.7), lens=26)
    bubble_huss([(-0.85, 0.2, 2.9), (0.9, 0.2, 3.05), (-0.05, 0.2, 3.45)],
                [fh, C.w("huss", 1), C.w("huss", 2)], cam, size=0.11)
    cams((1, c1), (fh, c2))


def s16(C):
    B.old_gym(f1=C.n)
    rim = (0.0, 5.1, 3.6)
    r = ruby((*SPOT, 0), 180, face="determined")
    fj = C.w("janitor")
    fn = C.w("The")
    # shot 1: clank off the rim
    for f0 in (3, fn + 8):
        r.key(f0, armL=-30, armR=-30, armLz=10, armRz=10, hipz=-0.1)
        r.key(f0 + 4, armL=-175, armR=-175, armLz=0, armRz=0, hipz=0.05)
        r.key(f0 + 14, armL=0, armR=0, armLz=4, armRz=4, hipz=0)
    b1 = B.basketball((0, 0, 0))
    path = [(1, (0, 1.05, 1.5)), (4, (0, 1.05, 1.5))] + B.arc((0, 1.05, 2.5), (0, 4.62, 3.7), 1.6, 7, 21)
    path += [(27, (0.9, 3.2, 2.7)), (35, (1.6, 2.4, 0.25)), (46, (2.8, 1.6, 0.25)), (C.n + 5, (3.4, 1.0, 0.25))]
    keyloc(b1, path, linear=False)
    B.spin_ball(b1, 7, 46, turns=3)
    # shot 2: bonk the janitor
    j = P.char("janitor", (4.6, 3.9, 0), 90, B.JANITOR, face="smile")
    mop = K.empty("mopr", (0, -0.15, -0.75), j.arms[1])
    K.box("moph", (0.06, 0.06, 1.7), (0, 0, -0.3), K.mat(K.hexc("#8b5a2b"), 0.6), 0.01, mop)
    K.box("mopm", (0.5, 0.3, 0.14), (0, 0, -1.15), K.mat(K.hexc("#dee2e6"), 0.9), 0.05, mop)
    j.walk(fn - 4, fj - 6, (4.6, 3.9), (1.1, 3.9), step=10, swing=10)
    j.key(fj - 6, rot=-90)
    j.key(fj - 2, rot=20)
    for f in range(fn - 4, C.n + 10, 10):
        j.key(f, armR=-40, armRz=-10)
        j.key(f + 5, armR=-20, armRz=10)
    b2 = B.basketball((0, 0, 0))
    K.vis(b2, fn, None)
    path2 = [(1, (0, 1.05, 1.5)), (fn + 11, (0, 1.05, 1.5))] + B.arc((0, 1.05, 2.5), (0.88, 3.36, 2.4), 1.2, fn + 12, fj + 1)
    path2 += [(fj + 7, (0.3, 2.5, 2.9)), (fj + 15, (-0.3, 1.8, 0.25)), (C.n + 5, (-0.9, 1.2, 0.25))]
    keyloc(b2, path2, linear=False)
    j.face_seq([(0, "smile"), (fj + 1, "shock"), (fj + 8, "worried")])
    j.key(fj, headx=0, lean=0)
    j.key(fj + 3, headx=20, lean=-6)
    j.key(fj + 10, headx=0, lean=0)
    U.dizzy_stars(j, fj + 2, C.n + 5)
    K.vis(b1, None, fn)
    # chalk tally board and the pile of missed balls
    K.box("chalk", (2.4, 0.06, 1.1), (3.4, 6.02, 3.6), K.mat(K.hexc("#2b3a2e"), 0.9), 0.02)
    cm = K.mat(K.hexc("#f8f9fa"), 0.6, emit=0.4)
    for f0, f1, txt in ((1, 24, "MISSES: 999"), (24, fj + 2, "MISSES: 1,000"), (fj + 2, None, "JANITOR: 1,000")):
        t = K.text(txt, (3.4, 5.98, 3.6), 0.24, cm, extrude=0)
        K.vis(t, f0, f1)
    rnd = random.Random(4)
    for i in range(18):
        K.vis(B.basketball((5.2 + rnd.uniform(-0.9, 0.9), 4.6 + rnd.uniform(-0.8, 0.8), 0.25 + (i // 9) * 0.38)), None, None)
    cam2 = (3.5, 0.3, 2.3)
    S.bubble(["BONK!"], (1.8, 3.6, 3.3), cam2, fj + 1, None, size=0.17, color="#ffd43b", tail=-1)
    K.point_light((2.0, 3.2, 3.6), "#ffe8b0", 160, 1.0)
    c1 = K.camera(1, fn, (-5.5, -4.0, 2.6), (-5.2, -3.6, 2.6), (0.2, 2.8, 2.6), lens=26)
    c2 = K.camera(fn, C.n, cam2, (3.2, 0.6, 2.3), (1.0, 3.7, 1.9), lens=28)
    cams((1, c1), (fn, c2))


# ------------------------------------------------------------------ the championship
BENCH = (-4.5, 7.25)
BOOTH = (2.5, 5.6)


def gold_line(f1, faces=("determined",), xs=(-2.4, -1.2, 0.0, 1.2, 2.4), y=0.0, crossed=True):
    out = []
    for i, x in enumerate(xs):
        c = P.char(f"gold{i}", (x, y, 0), 0, B.GOLD[i % 5], face=faces[i % len(faces)])
        B.jersey(c, (1, 2, 3, 4, 5)[i % 5], "#212529")
        if crossed:
            c.key(1, armL=-80, armR=-80, armLz=38, armRz=38)
        out.append(c)
    return out


def our_team(f1, shades=True, hats=True, tall=True):
    specs = [("coach", B.COACH, 1.0), ("p0", B.TEAM[0], 1.35 if tall else 1.0), ("p1", B.TEAM[1], 1.0),
             ("p2", B.TEAM[2], 1.0), ("p3", B.TEAM[3], 1.0)]
    out = []
    for i, (nm, sp, sc) in enumerate(specs):
        c = P.char(nm, (0, 0, 0), 0, sp, face="happy", scale=sc)
        if nm == "coach":
            B.whistle(c)
        else:
            B.jersey(c, (99, 23, 0, 7)[i - 1])
        if shades:
            c.sunglasses()
        if hats:
            U.party_hat(c, ("#ffd43b", "#f06595", "#4dabf7", "#51cf66", "#ff922b")[i])
        out.append(c)
    return out


def s17(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, cheer_f=1, faces=("happy", "smile", "tongue"))
    gs = gold_line(C.n, xs=(2.0, 3.6, 5.2, 6.8, 8.4), y=0.6, crossed=False)
    for c in gs:
        jumping_jacks(c, 1, C.n + 6, beat=8)
    fg = C.w("Goldvale")
    for x in (-11.0, 11.0):
        U.sparkles((x, -6.8, 1.2), fg, C.n, n=16, area=(0.4, 0.4, 1.6), color="#fcc419", size=0.14)
    K.camera(1, C.n, (-13.0, -12.0, 8.6), (-10.6, -10.4, 7.2), (2.5, 3.0, 2.6), (3.0, 3.0, 2.4), lens=22)


def s18(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, cheer_f=1, faces=("happy", "smile"))
    fe = C.w("Even")
    fa = C.w("abs")
    gs = gold_line(C.n)
    for i, c in enumerate(gs):
        c.key(1 + i * 2, lean=-4)
        c.key(20 + i * 2, lean=2)
    gs[2].sunglasses()
    m = B.mascot("mascot", (5.5, 1.6, 0), -10)
    for f in range(fe, C.n + 10, 12):
        m.key(f, armL=-20, armR=-20, armLz=-80, armRz=-80, hipz=0)
        m.key(f + 6, armL=0, armR=0, armLz=-150, armRz=-150, hipz=0.06)
    U.sparkles((5.4, 1.1, 1.4), fa, C.n, n=10, area=(0.35, 0.1, 0.35), color="#ffffff", size=0.1)
    c1 = K.camera(1, fe, (0.0, -6.6, 2.35), (0.0, -5.9, 2.3), (0.0, 0.0, 1.95), lens=24)
    c2 = K.camera(fe, C.n, (5.25, -2.1, 2.15), (5.35, -1.7, 2.1), (5.5, 1.6, 1.85), lens=28)
    cams((1, c1), (fe, c2))


def s19(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("worried", "shock", "smile"))
    fd = C.w("DJ")
    fc = C.w("coach")
    tm = our_team(C.n)
    for i, c in enumerate(tm):
        x0 = -7.4 - i * 1.5
        c.walk(1, C.n + 4, (x0, 2.6), (x0 + 10.0, 2.6), step=10, swing=22)
    dj = P.char("dj", (BOOTH[0] + 6, BOOTH[1] + 0.75, 0), 0, B.DJ, face="happy")
    H.headset(dj)
    bt = B.dj_booth((BOOTH[0] + 6, BOOTH[1], 0), 0.0, 1, C.n + 10)
    keyloc(bt, [(1, (BOOTH[0] + 6.5, BOOTH[1], 0)), (fc, (BOOTH[0] + 6.5, BOOTH[1], 0)), (fd + 10, (*BOOTH, 0))], linear=False)
    keyloc(dj.root, [(1, (BOOTH[0] + 6.5, BOOTH[1] + 0.75, 0)), (fc, (BOOTH[0] + 6.5, BOOTH[1] + 0.75, 0)),
                     (fd + 10, (BOOTH[0], BOOTH[1] + 0.75, 0))], linear=False)
    dj.dance(fd + 10, C.n + 10, style=1, beat=10)
    for sp, col in (((-4, -4, 9), "#ff3cac"), ((4, -4, 9), "#42e8ff"), ((0, 2, 10), "#b197fc")):
        s = K.spot(sp, (0, 2, 0), col, 0, 45)
        s.data.keyframe_insert("energy", frame=fd + 6)
        s.data.energy = 6000
        s.data.keyframe_insert("energy", frame=fd + 9)
    K.camera(1, C.n, (-2.6, -8.6, 2.3), (-2.0, -8.0, 2.3), (-1.6, 3.0, 1.9), lens=22)


def bench_scene(n, ruby_only=False):
    B.bench(*BENCH, 5.0)
    bt = B.dj_booth((*BOOTH, 0), 0.0, 1, n + 10)
    dj = P.char("dj", (BOOTH[0], BOOTH[1] + 0.75, 0), 0, B.DJ, face="happy")
    H.headset(dj)
    dj.dance(1, n + 10, style=1, beat=10)
    return dj


def s20(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("worried", "nervous"), score=((1, "61", "62", "0:10"),))
    fm = C.w("For")
    bench_scene(C.n)
    tm = our_team(C.n)
    co = tm[0]
    co.root.location = (BENCH[0], BENCH[1] - 0.85, 0)
    co.face_seq([(0, "happy")])
    co.key(fm, armL=-150, armR=-150, armLz=-20, armRz=-20)
    co.key(fm + 8, armL=-170, armR=-170, armLz=-10, armRz=-10, hipz=0.1)
    co.key(fm + 16, armL=-150, armR=-150, armLz=-20, armRz=-20, hipz=0)
    Q.tears(co, fm, C.n)
    for i, c in enumerate(tm[1:]):
        x0 = BENCH[0] + (-2.0, -1.15, 1.15, 2.0)[i]
        c.root.location = (x0, BENCH[1] - 1.25, 0)
        c.dance(fm + i * 2, C.n + 10, style=i % 3, beat=10)
    Q.confetti((BENCH[0], BENCH[1] - 1.5, 0.3), fm + 4, C.n, n=50, area=2.5, top=5.0)
    c1 = K.camera(1, fm, (0.0, -3.4, 7.1), (0.0, -2.6, 7.35), (0.0, 4.0, 8.2), lens=24)
    c2 = K.camera(fm, C.n, (-4.5, 0.6, 2.4), (-4.5, 1.3, 2.3), (-4.5, 6.4, 1.9), lens=26)
    cams((1, c1), (fm, c2))


def s21(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("worried", "nervous"))
    fb = C.w("There")
    fme = C.w("Me")
    bench_scene(C.n)
    co = coach((-1.0, 6.4, 0), 11, face="worried")
    co.key(1, head=0)
    co.key(12, head=0)
    co.key(20, head=-55, headx=-6)
    r = ruby((BENCH[0] + 1.9, BENCH[1] + 0.05, 0), 0, face="smile")
    sit(r)
    tray = K.empty("ltray", (BENCH[0] + 1.9, BENCH[1] - 0.55, 1.02))
    K.box("ltrayb", (0.8, 0.5, 0.04), (0, 0, 0), K.mat(K.hexc("#adb5bd"), 0.3, metal=0.6), 0.01, tray)
    U.snack_bag(tray, (-0.2, 0, 0.24))
    U.juice_box(tray, (0.2, 0, 0.17))
    r.key(1, armL=-50, armR=-50, armLz=15, armRz=15)
    r.key(fme, armL=-50, armR=-50, armLz=15, armRz=15)
    for k, f in enumerate(range(fme + 2, C.n + 10, 5)):
        r.key(f, armR=-140, armRz=-15 if k % 2 else 10)
    r.face_seq([(0, "smile"), (fme, "nervous")])
    c1 = K.camera(1, fb, (-0.45, 3.3, 2.4), (-0.5, 3.6, 2.4), (-1.0, 6.4, 2.25), lens=30)
    c2 = K.camera(fb, C.n, (-4.6, 1.8, 1.9), (-3.3, 4.3, 1.75), (-4.3, 7.2, 1.1), (-2.65, 7.2, 1.55), lens=26)
    cams((1, c1), (fb, c2))


def s22(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("laugh",), laugh_f=1)
    gs = gold_line(C.n, faces=("laugh",), xs=(-1.6, 0.0, 1.6), y=2.6, crossed=False)
    for i, c in enumerate(gs):
        laugh_bob(c, 1, C.n, seed=i, point=(i == 1))
    K.camera(1, C.n, (0.3, -3.2, 2.1), (0.3, -2.8, 2.15), (0.0, 8.0, 3.2), lens=22)


SHOOT = (-2.0, 0.0)     # Ruby's last-second spot, facing +x toward the right hoop (rim at (11.5, 0, 3.6))


def s23(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, cheer_f=None, faces=("nervous", "worried", "laugh"))
    fg = C.w("got")
    fball = C.w("ball")
    r = ruby((*SHOOT, 0), 90, face="nervous")
    r.key(1, armL=-160, armR=-160, armLz=-20, armRz=-20)
    for k, f in enumerate(range(1, fg, 6)):
        r.key(f, armLz=-30 if k % 2 else -10, armRz=-30 if k % 2 else -10)
    r.key(fg, armL=-160, armR=-160, armLz=-20, armRz=-20)
    r.key(fball, armL=-62, armR=-62, armLz=22, armRz=22)
    r.face_seq([(0, "nervous"), (fball, "determined")])
    p = P.char("passer", (-4.9, 1.8, 0), -115, B.TEAM[2], face="happy")
    B.jersey(p, 0)
    p.sunglasses()
    U.party_hat(p, "#4dabf7")
    p.key(1, armL=-62, armR=-62, armLz=22, armRz=22)
    p.key(fg - 3, armL=-62, armR=-62, armLz=22, armRz=22)
    p.key(fg + 1, armL=-90, armR=-90, armLz=10, armRz=10)
    ball = B.basketball((0, 0, 0))
    a = wpos(p, 0, -0.72, 1.45)
    b = wpos(r, 0, -0.72, 1.45)
    mid = (a[0] + (b[0] - a[0]) * 0.55, a[1] + (b[1] - a[1]) * 0.55, 0.25)
    keyloc(ball, [(1, a), (fg - 2, a), (fg + 3, mid), (fball, b), (C.n + 5, b)], linear=False)
    g = P.char("bigG", (-0.4, -0.35, 0), -90, B.GOLD[0], face="evil", scale=1.35)
    B.jersey(g, 1, "#212529")
    for k, f in enumerate(range(1, C.n + 10, 8)):
        g.key(f, armL=-160, armR=-160, armLz=-30 if k % 2 else -10, armRz=-30 if k % 2 else -10, hipz=0.05 if k % 2 else 0)
    K.camera(1, C.n, (-2.8, -6.4, 2.45), (-2.6, -5.9, 2.4), (-2.4, 0.4, 1.9), lens=22)


def s24(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("nervous", "worried"))
    fh = C.w("Huss")
    r = ruby((*SHOOT, 0), 90, face="determined")
    r.key(1, armL=-62, armR=-62, armLz=22, armRz=22, hipz=-0.08)
    r.key(fh - 6, armL=-62, armR=-62, armLz=22, armRz=22, hipz=-0.24, lean=12)
    r.key(fh - 1, armL=-175, armR=-175, armLz=0, armRz=0, hipz=0.0, lean=0)
    r.key(fh - 6, z=0)
    r.key(fh + 3, z=0.55)
    r.key(fh + 10, z=0.0)
    r.face_seq([(0, "determined"), (fh - 6, "strain"), (fh + 4, "determined")])
    ball = B.basketball((0, 0, 0))
    h0 = wpos(r, 0, -0.72, 1.45 - 0.08)
    h1 = wpos(r, 0, -0.72, 1.45 - 0.24)
    up = wpos(r, 0, -0.25, 2.95)
    keyloc(ball, [(1, h0), (fh - 6, h1), (fh - 1, up), (fh + 2, (up[0] + 0.6, up[1], up[2] + 0.8)),
                  (fh + 12, (up[0] + 4.0, up[1], up[2] + 4.0))], linear=False)
    cam = (0.6, -0.95, 2.3)
    S.bubble(HUSS, (-1.6, -0.75, 3.45), cam, fh, None, size=0.17, tail=-1)
    gy = P.char("bigG", (0.2, 0.9, 0), -110, B.GOLD[0], face="shock", scale=1.35)
    gy.key(1, armL=-160, armR=-160, armLz=-20, armRz=-20)
    K.camera(1, C.n, cam, (0.2, -0.78, 2.35), (-2.0, 0.0, 2.3), lens=28)


def s25(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("shock",), score=((1, "61", "62", "0:01"), (8, "63", "62", "0:00")))
    rim = hpR["rim"]
    ball = B.basketball((0, 0, 0))
    keyloc(ball, [(1, (rim[0] - 0.9, 0.0, 5.4)), (6, (rim[0] - 0.05, 0.0, 3.85)), (9, (rim[0], 0.0, 3.3)),
                  (13, (rim[0] + 0.05, 0.0, 2.5)), (20, (rim[0] + 0.25, 0.1, 0.25)), (26, (rim[0] + 0.4, 0.15, 1.0)),
                  (32, (rim[0] + 0.55, 0.2, 0.25))], linear=False)
    B.spin_ball(ball, 1, 32, turns=1.5, axis=1)
    B.swish(hpR, 7)
    U.sparkles((rim[0], 0.0, 3.4), 8, C.n, n=12, area=(0.6, 0.3, 0.5), color="#fff3a0", size=0.1)
    K.camera(1, C.n, (9.45, -1.95, 3.05), (9.6, -1.75, 3.1), (rim[0], 0.0, 3.45), lens=30)


def s26(C):
    fs = C.w("The", 1)
    fd = C.w("dropped")
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, faces=("shock",), score=((1, "63", "62", "0:00"),))
    dj = bench_scene(C.n)
    dj.root.animation_data_clear() if dj.root.animation_data else None
    for a in (dj.hip, dj.neck, *dj.arms, *dj.legs):
        a.animation_data_clear() if a.animation_data else None
    for k, f in enumerate(range(1, fd, 6)):
        dj.key(f, armL=-60, armR=-60, armLz=10 if k % 2 else 25, armRz=10, body=8 if k % 2 else -8)
    dj.key(fd, armL=-60, armR=-60, armLz=15, armRz=15, body=0)
    dj.key(fd + 4, armL=-160, armR=-160, armLz=-25, armRz=-25)
    dj.face_seq([(0, "happy"), (fd, "shock")])
    for o in list(dj.neck.children_recursive):
        if "_hs" in o.name:
            o.hide_render = True
    hp = B.headphones((BOOTH[0], BOOTH[1] + 0.75, 2.12))
    keyloc(hp, [(1, (BOOTH[0], BOOTH[1] + 0.75, 2.12)), (fd + 2, (BOOTH[0], BOOTH[1] + 0.75, 2.12)),
                (fd + 6, (BOOTH[0] + 0.1, BOOTH[1] + 0.3, 1.9)), (fd + 11, (BOOTH[0] + 0.2, BOOTH[1] - 0.05, 1.12))], linear=False)
    hp.keyframe_insert("rotation_euler", frame=fd + 2)
    hp.rotation_euler = (R(70), R(25), R(30))
    hp.keyframe_insert("rotation_euler", frame=fd + 11)
    gs = gold_line(C.n, faces=("shock",), xs=(4.0, 5.6, 7.2), y=1.0, crossed=False)
    for c in gs:
        c.key(1, armL=-20, armR=-20, armLz=-30, armRz=-30)
    tw = S.tumbleweed((-9.0, -1.5, 0.6), s=0.8)
    keyloc(tw, [(fs, (-9.0, -1.5, 0.6)), (C.n + 5, (6.0, -1.0, 0.6))])
    U.spin(tw, fs, C.n + 5, axis=1, speed=14)
    c1 = K.camera(1, fs, (2.3, 3.4, 2.25), (2.35, 3.7, 2.2), (2.5, 6.1, 1.95), lens=30)
    c2 = K.camera(fs, C.n, (-1.2, -9.4, 3.0), (-0.8, -9.0, 3.0), (0.5, 3.0, 2.4), lens=22)
    cams((1, c1), (fs, c2))


WIN_AT = (10.2, 0.1)


def s27(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, cheer_f=1, faces=("scream", "happy"), score=((1, "63", "62", "0:00"),))
    r = ruby((*WIN_AT, 0), -20, face="scream")
    for f in range(1, C.n + 10, 8):
        r.key(f, armL=-170, armR=-170, armLz=-15, armRz=-15, z=0)
        r.key(f + 4, armL=-160, armR=-160, armLz=-25, armRz=-25, z=0.35)
    tm = our_team(C.n, shades=True, hats=True)
    for i, c in enumerate(tm):
        a = (2.0 - i * 1.4, -1.0 + (i % 2) * 2.2)
        b = (WIN_AT[0] - 1.6 + (i % 3) * 0.9, WIN_AT[1] + (1.4 if i % 2 else -1.3))
        c.run(1, C.n - 6, a, b)
        c.key(C.n - 4, armL=-160, armR=-160, armLz=-20, armRz=-20)
        c.face_seq([(0, "scream")])
    Q.confetti((WIN_AT[0] - 1, 0.5, 0.3), 1, C.n, n=90, area=5.0, top=7.5)
    K.camera(1, C.n, (2.4, -7.8, 2.9), (3.2, -7.2, 2.8), (8.6, 1.0, 2.1), lens=24)


def s28(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, cheer_f=1, faces=("happy", "smile"), score=((1, "63", "62", "0:00"),))
    co = coach((8.9, 0.7, 0), 65, face="shock")
    co.key(1, armL=-30, armR=-30, armLz=-40, armRz=-40)
    co.key(14, armL=-80, armR=-80, armLz=-60, armRz=-60)
    talk(co, C, moods=((0, "shock", "happy"),), f0=C.w("Ruby"))
    co.face_seq([(0, "shock")]) if False else None
    r = ruby((*WIN_AT, 0), -115, face="deadpan")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    Q.confetti((9.6, 0.4, 0.3), 1, C.n, n=60, area=3.0, top=5.5)
    cam = (9.35, -3.5, 2.4)
    S.bubble(["RUBY, SINCE WHEN CAN", "YOU PLAY LIKE THAT?!"], (8.75, 0.55, 3.75), cam, C.w("Ruby"), None, size=0.11, tail=-1)
    K.camera(1, C.n, cam, (9.4, -3.1, 2.4), (9.6, 0.4, 2.2), lens=26)


def s29(C):
    hpL, hpR, fans = B.arena(crowd=44, f1=C.n, cheer_f=1, faces=("happy", "smile"), score=((1, "63", "62", "0:00"),))
    fs = C.w("since")
    r = ruby((*WIN_AT, 0), -22, face="deadpan")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(fs - 10, armR=0, armRz=4)
    r.key(fs - 6, armR=-150, armRz=-20)
    r.key(fs + 2, armR=-150, armRz=-20)
    r.key(fs + 7, armR=0, armRz=4)
    shades_slide(r, fs - 4, fs + 1)
    talk(r, C, moods=((0, "deadpan", "deadpan"),))
    Q.confetti((10.0, 0.0, 0.3), 1, C.n, n=50, area=2.5, top=5.0)
    cam = (9.85, -2.05, 2.25)
    S.bubble(["SINCE YOU WERE", "OUT PARTYING."], (10.95, 0.05, 3.05), cam, fs, None, size=0.095, tail=-1)
    K.camera(1, C.n, cam, (9.9, -1.75, 2.25), (10.2, 0.1, 2.15), lens=30)


# ------------------------------------------------------------------ the town trains, then parties again
def cancelled():
    st = K.empty("cancel", (POSTER[0], POSTER[1] - 0.06, POSTER[2]))
    st.rotation_euler = (0, R(-28), 0)
    K.box("cnb", (3.0, 0.04, 0.5), (0, 0, 0), K.mat(K.hexc("#e03131"), 0.5, emit=0.5), 0.02, st)
    t = K.text("CANCELLED", (0, -0.03, 0), 0.34, K.mat(K.hexc("#ffffff"), 0.5, emit=0.6), parent=st, extrude=0)


def pushups(c, f0, f1, step=8):
    c.root.rotation_euler = (R(78), 0, c.root.rotation_euler.z)
    z0 = c.root.location.z
    for k, f in enumerate(range(f0, f1 + 8, step)):
        c.root.location.z = z0 + (0.25 if k % 2 else 0.0)
        c.root.keyframe_insert("location", frame=f)
        c.key(f, armL=-90, armR=-90, armLz=0, armRz=0)


def s30(C):
    street(party=False, f1=C.n)
    cancelled()
    fj = C.w("Just")
    hf = [C.w("Huss"), C.w("huss", 1), C.w("huss", 2)]
    co = coach((-6.0, 6.6, 0), 0, face="strain", hat=False)
    jumping_jacks(co, 1, C.n + 6, beat=10)
    p = P.char("trainer1", (-3.6, 6.8, 0), 0, B.TEAM[1], face="strain")
    B.jersey(p, 23)
    bb = B.basketball((0, 0, 0))
    B.dribble(p, bb, 1, C.n + 10, period=8)
    dj = P.char("trainerdj", (4.1, 6.4, 0.7), 180, B.DJ, face="strain")
    H.headset(dj)
    pushups(dj, 1, C.n + 6)
    t = P.char("trainer3", (6.7, 6.8, 0), -10, B.TEAM[0], face="strain", scale=1.2)
    B.jersey(t, 99)
    for arm in t.arms:
        H.dumbbell(arm, (0, -0.05, -0.65), (0, 0, R(90)))
    for k, f in enumerate(range(1, C.n + 10, 12)):
        t.key(f, armL=-170 if k % 2 else -10, armR=-170 if k % 2 else -10, armLz=-15, armRz=-15)
    cam2a, cam2b = (-4.2, -4.9, 2.7), (2.4, -4.9, 2.7)
    for (x, z), f, tl in zip(((-6.0, 3.7), (-3.6, 3.7), (4.3, 2.6)), hf, (-1, 1, -1)):
        S.bubble(HUSS, (x, 6.6, z), (x * 0.5, -4.9, 2.7), f, None, size=0.2, tail=tl)
    S.bubble(HUSS, (6.7, 6.6, 3.9), (3.0, -4.9, 2.7), hf[2] + 2, None, size=0.2, tail=1)
    c1 = K.camera(1, fj, (-9.6, -5.0, 7.6), (-8.6, -4.8, 7.0), (2.0, 4.0, 1.0), (2.4, 4.0, 1.2), lens=24)
    c2 = K.camera(fj, C.n, cam2a, cam2b, (-3.4, 6.6, 1.6), (3.6, 6.6, 1.6), lens=24)
    cams((1, c1), (fj, c2))


def s31(C):
    K.world("night")
    K.ground(color="#2f7a3a")
    K.NIGHT = True
    K.house(0, 7.5, rot=0, seed=11)
    K.NIGHT = False
    K.fence(-6, 6, 4.0)
    K.point_light((0, 2.0, 2.8), "#ffd88a", 260, 1.0)
    K.point_light((0, -3.0, 3.0), "#9db8ff", 120, 2.0)
    d0 = P.dog("dog0", (-1.1, 1.0, 0.0), R(-10), color="#c98b4a", scale=0.75)
    B.dog_band(d0)
    bb = B.basketball((0, 0, 0), r=0.2)
    for k, f in enumerate(range(1, C.n + 10, 8)):
        bb.location = (-1.1 + 0.05, 0.3, 0.75)
        bb.keyframe_insert("location", frame=f)
        bb.location = (-1.1 + 0.05, 0.35, 0.2)
        bb.keyframe_insert("location", frame=f + 4)
        d0["head"].rotation_euler = (R(-25), 0, 0)
        d0["head"].keyframe_insert("rotation_euler", frame=f)
        d0["head"].rotation_euler = (R(15), 0, 0)
        d0["head"].keyframe_insert("rotation_euler", frame=f + 4)
    d1 = P.dog("dog1", (0.2, 1.6, 0.0), 0.0, color="#f1f3f5", scale=0.75, ear="#adb5bd")
    B.dog_band(d1, "#4dabf7")
    for k, f in enumerate(range(1, C.n + 10, 10)):
        d1["body"].location = (0, 0, 0)
        d1["body"].rotation_euler = (0, 0, 0)
        d1["body"].keyframe_insert("location", frame=f)
        d1["body"].keyframe_insert("rotation_euler", frame=f)
        d1["body"].location = (0, 0, -0.18)
        d1["body"].rotation_euler = (R(-10), 0, 0)
        d1["body"].keyframe_insert("location", frame=f + 5)
        d1["body"].keyframe_insert("rotation_euler", frame=f + 5)
    d2 = P.dog("dog2", (1.3, 0.9, 0.0), R(15), color="#343a40", scale=0.75, ear="#212529")
    B.dog_band(d2, "#51cf66")
    db = H.dumbbell(d2["head"], (0, -0.48, 0.05), (0, 0, R(90)))
    db.scale = (1.6, 1.6, 1.6)
    for k, f in enumerate(range(1, C.n + 10, 9)):
        d2["head"].rotation_euler = (R(-20 if k % 2 else 10), 0, 0)
        d2["head"].keyframe_insert("rotation_euler", frame=f)
    cam = (0.2, -2.9, 1.4)
    S.bubble(["HUSS!"], (0.2, 1.6, 1.85), cam, C.w("training"), None, size=0.1, tail=-1)
    K.camera(1, C.n, cam, (0.15, -2.5, 1.35), (0.0, 1.0, 0.7), lens=28)


def s32(C):
    fw = C.w("Then")
    street(party=True, f1=C.n)
    # calendar on Ruby's wall (built off to the side of the street, at x=40)
    wall = K.box("calwall", (6, 0.2, 5), (40, 0.3, 2.5), K.mat(K.hexc("#9775fa"), 0.85), 0)
    K.box("calb", (1.8, 0.06, 2.1), (40, 0.17, 2.0), K.mat(K.hexc("#ffffff"), 0.6), 0.03)
    K.box("calt", (1.8, 0.08, 0.5), (40, 0.15, 2.8), K.mat(K.hexc("#e03131"), 0.5), 0.03)
    days = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
    k0 = 3
    for i, d in enumerate(days):
        f0 = k0 + i * 4
        f1 = k0 + (i + 1) * 4 if i < 6 else None
        t1 = K.text(d, (40, 0.1, 2.8), 0.22, K.mat(K.hexc("#ffffff"), 0.5, emit=0.3), extrude=0)
        t2 = K.text(str(i + 1), (40, 0.12, 2.05), 0.75, K.mat(K.hexc("#212529"), 0.5), extrude=0)
        t3 = K.text("TRAINING", (40, 0.12, 1.3), 0.2, K.mat(K.hexc("#e03131"), 0.5), extrude=0)
        for t in (t1, t2, t3):
            K.vis(t, 1 if i == 0 else f0, f1)
    K.point_light((40, -2.0, 3.0), "#fff0dd", 400, 1.5)
    # the street party is back
    spots = [(-6.0, 5.8, 0), (-4.4, 6.2, 20), (-0.6, 7.0, -10), (4.6, 7.1, 10), (8.4, 6.0, 0),
             (-7.6, -5.9, 180), (-3.2, -6.2, 170), (4.0, -6.0, 190)]
    B.dancers(spots, C.n, seed=8)
    tm = our_team(C.n, shades=True, hats=True, tall=False)
    for i, c in enumerate(tm):
        c.root.location = (-2.4 + i * 1.2, 1.4 + (i % 2) * 0.8, 0)
        c.dance(fw + i * 2, C.n + 10, style=i % 3, beat=10)
    tr = H.trophy(tm[0].arms[1], (0, -0.05, -1.05), s=1.4)
    tr.rotation_euler = (R(180), 0, 0)
    tm[0].key(fw, armR=-178, armRz=-8)
    vt = K.text("VICTORY PARTY!", (1.0, 0.6, 6.4), 0.95, K.mat(K.hexc("#ff3cac"), 0.4, emit=3.0), extrude=0.03)
    B.string_lights((-6, 0.7, 7.4), (8, 0.7, 7.4), n=22, sag=0.8, seed=6)
    for f, (x, z), col in ((fw + 18, (-4, 10), "#ff3cac"), (fw + 32, (5, 11), "#42e8ff"), (fw + 48, (0, 12), "#ffe066")):
        firework((x, 14, z), f, col, seed=f)
    Q.confetti((1, 1, 0.2), fw, C.n, n=60, area=6.0, top=7.0)
    c1 = K.camera(1, fw, (40, -1.9, 2.0), (40, -1.6, 2.0), (40, 0.2, 2.0), lens=30)
    c2 = K.camera(fw, C.n, (-7.2, -5.0, 4.4), (-5.2, -5.0, 4.0), (1.5, 4.0, 3.0), (2.0, 4.0, 2.8), lens=24)
    cams((1, c1), (fw, c2))


def tired_party(n):
    H.emit_board((5.0, 5.3, 1.75), R(-12), "sign_victory.png", 1.7, strength=0.9, frame="#ff3cac")
    for sx in (-0.7, 0.7):
        K.box("vpost", (0.08, 0.08, 1.4), (5.0 + sx, 5.33, 0.7), K.mat(K.hexc("#868e96"), 0.4), 0)
    co = coach((6.0, 6.5, 0), -15, face="sleep")
    for f in range(1, n + 20, 30):
        co.key(f, body=8, headtilt=12, armL=-10, armR=-10, armLz=-25, armRz=-25)
        co.key(f + 15, body=-8, headtilt=-12, armL=-10, armR=-10, armLz=-25, armRz=-25)
    B.party_horn(co, 18)
    d = P.char("tired1", (7.2, 5.9, 0), -30, P.CROWD[5], face="deadpan")
    U.party_hat(d, "#4dabf7")
    d.dance(1, n + 20, style=0, beat=24)
    lz = P.char("tired2", (4.4, 7.0, 0.24), 0, P.CROWD[6], face="sleep")
    lz.root.rotation_euler = (R(-90), 0, R(80))
    U.party_hat(lz, "#ffd43b")


def s33(C):
    street(party=True, f1=C.n)
    tired_party(C.n + 30)
    r = ruby((0.9, 4.25, 0), 90, face="deadpan")
    ball = B.basketball((0, 0, 0))
    tuck(r, ball, "R")
    tuck_walk(r, 1, C.n, (0.9, 4.25), (2.55, 4.35), step=9, side="R")
    K.camera(1, C.n, (5.4, -1.8, 2.3), (3.6, 0.6, 2.9), (4.6, 5.8, 2.0), (2.4, 6.0, 2.9), lens=SEAM_LENS)


def s34(C):
    pb = street(party=True, f1=C.n)
    tired_party(C.n + 80)
    r = ruby((2.55, 4.35, 0), 90, face="deadpan")
    ball = B.basketball((0, 0, 0))
    tuck(r, ball, "R")
    tuck_walk(r, 1, C.n + 4, (2.55, 4.35), (4.6, 4.45), step=9, side="R")
    a, tg = S.fill_pose(pb, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, (3.6, 0.6, 2.9), a, (2.4, 6.0, 2.9), tg, lens=SEAM_LENS)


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
