"""Full LOOP video 4: 'In this town, you control everything (yes, you watching).'
usage: python ctrl_full.py <shot_id> [--build | --still f1 f2 ...]
Shot sizes are mixed: WIDE when we arrive somewhere, CLOSE-UPs on faces/details, push-ins on punchlines.
Loop seam: c36 ends on the exact close-up of Ruby (same set, same pose, same face, same camera) that c01 starts on.
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
import props3 as U
import props4 as V
from mathutils import Vector, Quaternion, Euler, Matrix
bpy = K.bpy
R = math.radians
Z = 0.18
OUT = os.path.join(K.HERE, "out/ctrl")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))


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


def sun(v=None):
    K.SUN_FROM = v or (-7, 9, 11)


NORTH_OPEN = ((1, -7), (1, 0), (1, 7))


def street(seed=3, span=(-21, 21), cars=(), skip=(), clouds_south=True):
    K.world("day"); K.ground()
    K.neighborhood(day=True, seed=seed, span=span, cars=cars, skip=set(skip), clouds=False)
    if clouds_south:
        for k in range(6):
            K.cloud(-36 + k * 14, -70 - (k % 2) * 12, 15 + (k % 3) * 4, 1.6 + (k % 2) * 0.4, seed=k + 2)


def ruby(loc, rot=180, face="smile", **kw):
    return P.char("ruby", loc, rot, P.RUBY, face=face, **kw)


def talk(c, C, moods=((0, "happy", "smile"),), f1=None):
    """Mouth flaps on each word. moods: [(from_frame, open_face, closed_face)]."""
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
        if f1 and fs > f1:
            break
        _, op, cl = mood(fs)
        seq.append((fs, op))
        seq.append((max(fs + 2, fe - 1), cl))
    seq.sort(key=lambda x: x[0])
    ded = {}
    for f, e in seq:
        ded[f] = e
    c.face_seq(sorted(ded.items()))


def pop(txt, loc, f, cam, size=0.3, color="#40c057", f_end=None, rise=0.25):
    return U.cash_pop(txt, loc, f, cam, size=size, color=color, rise=rise, f_end=f_end)


def look_q(loc, tgt):
    return (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")


def cam_point(loc, tgt, d, u=0.0, v=0.0, lens=35):
    """World point at distance d in front of a camera (loc->tgt), u/v = fraction of half-width/half-height."""
    q = look_q(loc, tgt)
    hv = math.atan(18.0 / lens)                       # vertical half-angle (sensor fit = height for 9:16)
    hh = math.atan(math.tan(hv) * 9 / 16)
    p = Vector((math.tan(hh) * d * u, math.tan(hv) * d * v, -d))
    return tuple(Vector(loc) + q @ p)


def roll_cam(c, keys):
    """Replace the track-to constraint by keyed rotation with roll. keys: [(frame, roll_deg)] (static camera)."""
    con = c.constraints[0]
    loc, tgt = Vector(c.location), Vector(con.target.location)
    c.constraints.remove(con)
    q0 = look_q(loc, tgt)
    for f, deg in keys:
        c.rotation_euler = (q0 @ Quaternion((0, 0, 1), R(deg))).to_euler()
        c.keyframe_insert("rotation_euler", frame=f)


def ease_in(o, path="location"):
    for fc in U.fcurves(o):
        if fc.data_path == path and len(fc.keyframe_points):
            fc.keyframe_points[0].interpolation = "QUAD"
            fc.keyframe_points[0].easing = "EASE_IN"


def thumb_up(c, f_on=None, f_off=None, arm="R"):
    a = c.arms[1 if arm == "R" else 0]
    t = K.box(c.name + "_thumb", (0.13, 0.22, 0.14), (0, -0.27, -0.7), K.mat(K.hexc(K.SKIN), 0.6), 0.04, a)
    if f_on or f_off:
        K.vis(t, f_on, f_off)
    return t


def backflip(c, f0, dur, com0, com1, h=2.2, facing=math.pi):
    """Full backward flip around the body centre (root is at the feet)."""
    for k in range(0, dur + 1, 2):
        u = k / dur
        th = -2 * math.pi * u
        com = Vector(com0).lerp(Vector(com1), u)
        com.z += 4 * h * u * (1 - u)
        m = Euler((th, 0, facing)).to_matrix()
        feet = com - m @ Vector((0, 0, 1.45))
        c.root.location = feet
        c.root.rotation_euler = (th, 0, facing)
        c.root.keyframe_insert("location", frame=f0 + k)
        c.root.keyframe_insert("rotation_euler", frame=f0 + k)
    U.interp(c.root, "LINEAR")


def free_at(child_world_matrix, name="free"):
    e = K.empty(name)
    e.matrix_world = child_world_matrix
    return e


# ------------------------------------------------------------------ the seam set (Ruby's street, static)
RUBY_POS = (0.0, -4.4, Z)
SEAM_CAM = (0.12, -2.0, 2.32)
SEAM_TGT = (0.0, -4.4, 2.05)
SEAM_LENS = 38
POSE0 = dict(armL=0, armR=0, armLz=4, armRz=4, legL=0, legR=0, hipz=0, body=0, lean=0, head=0, headx=0, headtilt=0)


def seam_set(face="smile"):
    sun()
    street(seed=7)
    r = ruby(RUBY_POS, 180, face=face)
    r.key(1, **POSE0)
    return r


def close_cam(n, a=None, b=None, ta=None, tb=None, lens=SEAM_LENS):
    return K.camera(1, n, a or SEAM_CAM, b or a or SEAM_CAM, ta or SEAM_TGT, tb or ta or SEAM_TGT, lens=lens)


# ===================================================================== SHOTS
def c01(C):
    r = seam_set()
    talk(r, C)
    r.key(C.n, armL=6, armR=-6, armLz=8, armRz=8, headtilt=-5, hipz=0.01)
    close_cam(C.n, SEAM_CAM, (0.3, -1.45, 2.42), SEAM_TGT, (0.0, -4.4, 2.0))


def c02(C):
    r = seam_set()
    talk(r, C)
    fy = C.w("You")
    r.key(fy, armR=0, armRz=4)
    r.key(fy + 5, armR=-92, armRz=-28, headtilt=6)
    r.key(C.w("holding"), armR=-88, armRz=-16, headtilt=-4, hipz=0.03)
    r.key(C.n, armR=-90, armRz=-17, headtilt=0)
    close_cam(C.n, (0.9, 0.4, 2.2), (0.18, -1.85, 2.25), (0, -4.4, 1.95), (0, -4.4, 2.05), lens=34)


def c03(C):
    r = seam_set()
    talk(r, C, moods=((0, "happy", "smile"), (C.w("way"), "wink", "wink")))
    thumb_up(r, 1)
    r.key(1, armR=-60, armRz=0)
    r.key(8, armR=-118, armRz=-10, headtilt=8)
    r.key(C.n, armR=-122, armRz=-12, headtilt=10)
    cam = SEAM_CAM
    th = V.thumb(cam_point(cam, SEAM_TGT, 0.8, 0.25, -1.6, SEAM_LENS), cam, s=0.1)
    th.keyframe_insert("location", frame=1)
    th.location = cam_point(cam, SEAM_TGT, 0.8, 0.25, -0.45, SEAM_LENS)
    th.keyframe_insert("location", frame=10)
    th.location = cam_point(cam, SEAM_TGT, 0.8, 0.22, -0.42, SEAM_LENS)
    th.keyframe_insert("location", frame=C.n)
    close_cam(C.n)


def c04(C):
    r = seam_set()
    talk(r, C)
    cam, tgt, lens = (0.2, -0.9, 2.3), (0, -4.4, 1.75), 30
    fo = C.w("once")
    r.key(1, armR=0, armRz=4, armL=0)
    r.key(C.w("Tap"), armR=-95, armRz=-8, headtilt=5)
    r.key(fo, armR=-95, armRz=-8)
    r.key(fo + 3, armR=-80, armRz=-8)
    r.key(fo + 7, armR=-95, armRz=-8)
    r.key(C.n, armR=-30, armRz=4, headtilt=0)
    p0 = cam_point(cam, tgt, 0.9, 0.3, -1.7, lens)
    p1 = cam_point(cam, tgt, 0.9, 0.3, -0.35, lens)
    p2 = cam_point(cam, tgt, 1.05, 0.3, -0.35, lens)
    th = V.thumb(p0, cam, s=0.12)
    ft = max(fo + 12, C.n - 16)
    th.keyframe_insert("location", frame=max(1, ft - 14))
    th.location = p1
    th.keyframe_insert("location", frame=ft - 3)
    th.location = p2
    th.keyframe_insert("location", frame=ft)
    th.location = p1
    th.keyframe_insert("location", frame=ft + 3)
    th.location = p0
    th.keyframe_insert("location", frame=C.n + 6)
    V.ripple(cam_point(cam, tgt, 1.04, 0.3, -0.3, lens), cam, ft, n=2, size=0.12)
    K.camera(1, C.n, cam, (0.25, -1.05, 2.28), tgt, lens=lens)


def c05(C):
    sun()
    street(seed=7)
    r = ruby(RUBY_POS, 180, face="shock")
    sw_hand = V.sandwich((0, -0.05, -0.9), r.arms[1], s=0.8)
    r.key(1, armR=-70, armRz=0, armL=0)
    f0 = 3
    dur = 22
    r.key(f0, legL=0, legR=0, hipz=0, armL=0, armR=-70)
    r.key(f0 + 6, legL=-70, legR=-70, armL=-150, armR=-150, armLz=10, armRz=10, hipz=0.05)
    r.key(f0 + dur - 4, legL=-70, legR=-70)
    r.key(f0 + dur, legL=0, legR=0, armL=0, armR=0, armLz=50, armRz=50, hipz=-0.2)
    r.key(f0 + dur + 6, armLz=4, armRz=4, hipz=0)
    backflip(r, f0, dur, (0, -4.4, Z + 1.45), (0, -4.4, Z + 1.45), h=2.0)
    r.root.keyframe_insert("location", frame=C.n)
    r.root.keyframe_insert("rotation_euler", frame=C.n)
    K.vis(sw_hand, None, f0 + 4)
    sw = V.sandwich((0.3, -3.9, 2.1), s=0.8)
    sw.keyframe_insert("location", frame=f0 + 4)
    sw.location = (0.2, -4.3, 9.5)
    sw.keyframe_insert("location", frame=C.n)
    sw.rotation_euler = (0, 0, 0)
    sw.keyframe_insert("rotation_euler", frame=f0 + 4)
    sw.rotation_euler = (R(500), R(200), 0)
    sw.keyframe_insert("rotation_euler", frame=C.n)
    K.vis(sw, f0 + 4, None)
    r.face_seq([(0, "shock"), (f0 + dur + 4, "shock"), (C.w("backflip"), "nervous")])
    U.dizzy_stars(r, f0 + dur + 4, C.n, z=1.0)
    K.camera(1, C.n, (3.4, 4.6, 2.0), (3.0, 4.2, 2.05), (0.0, -4.4, 2.3), (0, -4.4, 2.1), lens=24)


def c06(C):
    sun()
    street(seed=7)
    r = ruby(RUBY_POS, 180, face="deadpan")
    r.key(1, armL=0, armR=0, armLz=6, armRz=6)
    fs = C.w("sandwich")
    fh = fs + 6
    sw = V.sandwich((0.05, -4.42, 7.5), s=0.8)
    sw.rotation_euler = (R(40), R(20), 0)
    sw.keyframe_insert("rotation_euler", frame=fs - 10)
    sw.keyframe_insert("location", frame=fs - 10)
    sw.location = (0.0, -4.4, Z + 0.9 + 0.88 + 0.04 + 0.76)
    sw.rotation_euler = (0, 0, R(8))
    sw.keyframe_insert("location", frame=fh)
    sw.keyframe_insert("rotation_euler", frame=fh)
    ease_in(sw)
    r.key(fh, hipz=0)
    r.key(fh + 2, hipz=-0.08)
    r.key(fh + 6, hipz=0)
    r.face_seq([(0, "deadpan"), (fh, "shock"), (fh + 8, "deadpan")])
    V.ripple((0, -4.4, Z + 2.9), (0.2, -1.2, 2.4), fh, n=1, size=0.3, color="#ffd43b")
    close_cam(C.n, (0.25, -1.6, 2.45), (0.12, -2.2, 2.42), (0, -4.4, 2.15), (0, -4.4, 2.25), lens=34)


# ---- tilt: the town slides into the lake (lake at image LEFT = +x when looking -y)
LAKE_X = 9.5


def lake_street(n, sliding=True, f0=1, f1=40, ruby_slide=True):
    sun()
    K.world("day"); K.ground()
    K.road(98)
    V.lake(LAKE_X, 90, -40, 40, z=0.24)
    V.foam_lines(LAKE_X + 1, 40, -20, 10, 1, n + 30, n=26)
    objs = []
    for i, x in enumerate((-21, -14, -7, 0, 7)):
        h = K.house(x, -9.5, rot=math.pi, seed=i + 7, floors=1 + (i % 3 == 0))
        t = K.tree(x + 3.4, -6.46, 0.95, seed=i)
        objs += [(h, 1.0), (t, 1.2)]
        if i % 2 == 0:
            objs.append((K.lamp(x + 3.5, -5.0), 1.3))
    objs.append((K.car(-3.0, -2.55, 0, "#1c7ed6"), 1.5))
    objs.append((K.car(4.5, 2.55, math.pi, "#e03131"), 1.4))
    for k in range(5):
        K.cloud(-36 + k * 16, -72, 16 + (k % 2) * 4, 1.7, seed=k)
    K.backdrop()
    r = ruby((1.5, -4.4, Z), 180, face="scream")
    return objs, r


def slide_all(objs, f0, f1, seed=1):
    rnd = random.Random(seed)
    for o, spd in objs:
        p = o.location.copy()
        d = (LAKE_X + 2.5 + rnd.uniform(0, 7) - p.x) * min(1.0, spd)
        st = f0 + rnd.randint(0, 6)
        o.keyframe_insert("location", frame=st)
        o.keyframe_insert("rotation_euler", frame=st)
        x1 = p.x + d
        o.location = (x1, p.y + rnd.uniform(-1, 1), p.z - (1.4 if x1 > LAKE_X else 0))
        e = o.rotation_euler
        o.rotation_euler = (e.x + rnd.uniform(-0.15, 0.15), e.y - rnd.uniform(0.1, 0.35), e.z + rnd.uniform(-0.3, 0.3))
        o.keyframe_insert("location", frame=f1 + rnd.randint(-4, 8))
        o.keyframe_insert("rotation_euler", frame=f1)
        ease_in(o)
        if x1 > LAKE_X:
            u = math.sqrt(max(0.0, min(1.0, (LAKE_X - p.x) / max(d, 0.1))))
            U.splash((LAKE_X + 1.5, p.y, 0.3), int(st + u * (f1 - st)) + 2, n=14, seed=rnd.randint(0, 99), height=3.0,
                     spread=2.0)


def c07(C):
    sun()
    street(seed=7)
    r = ruby(RUBY_POS, 180, face="smile")
    talk(r, C, moods=((0, "happy", "smile"), (C.w("Tilt"), "happy", "sly")))
    ft = C.w("tiny")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(ft - 4, armR=-20, armRz=4)
    r.key(ft, armR=-100, armRz=-12, headtilt=10, headx=-4)
    r.key(C.w("left") + 6, armR=-100, armRz=-14, headtilt=-12, body=-8)
    r.key(C.n, armR=-96, armRz=-14, headtilt=-14, body=-10)
    c = K.camera(1, C.n, (0.7, -0.6, 2.1), (0.4, -1.4, 2.15), (0, -4.4, 1.7), (0, -4.4, 1.85), lens=30)
    fl = C.w("left")
    roll_cam(c, [(1, 0), (fl, 0), (C.n, -6)])
    c.keyframe_insert("location", frame=C.n)


def c08(C):
    objs, r = lake_street(C.n)
    ft = 6
    slide_all(objs, ft, ft + 34)
    r.key(1, armL=150, armR=150, armLz=-20, armRz=-20)
    for k in range(1, C.n, 6):
        r.key(k, armLz=-20 + (10 if (k // 6) % 2 else -10))
    r.root.keyframe_insert("location", frame=ft)
    r.root.location = (11.8, -4.0, -0.9)
    r.root.keyframe_insert("location", frame=ft + 30)
    ease_in(r.root)
    U.splash((LAKE_X + 1.6, -4.4, 0.3), ft + 22, n=24, height=3.5, spread=2.5)
    c = K.camera(1, C.n, (6.0, 10.0, 6.0), (6.0, 10.0, 6.0), (13.0, -5.0, 0.5), lens=22)
    roll_cam(c, [(1, -6), (ft + 2, -14), (ft + 10, -20), (C.n, -19)])
    K.shake(c, 1, 20, 0.06)


def flooded(n, seed=2):
    """Everything is in the lake now: half-sunk houses, floating car, tree tops."""
    sun()
    K.world("day"); K.ground()
    V.lake(-90, 90, -60, 40, z=0.24)
    V.foam_lines(-25, 25, -18, 6, 1, n + 30, n=40, seed=seed)
    rnd = random.Random(seed)
    for i, x in enumerate((-16, -8, 1, 9, 17)):
        h = K.house(x, -13 + rnd.uniform(-1, 1), rot=math.pi + rnd.uniform(-0.4, 0.4), seed=i + 3)
        h.location.z = -1.4 - rnd.uniform(0, 0.6)
        h.rotation_euler = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.15, 0.15), h.rotation_euler.z)
        U.buzz(h, 1, n, amp=0.03)
    for x in (-12, -4, 5, 13):
        t = K.tree(x, -9 + rnd.uniform(-1, 1), 1.0, seed=int(x) + 20)
        t.location.z = -1.6
    c1 = K.car(-6.5, -6.0, R(30), "#1c7ed6")
    c1.location.z = -0.35
    c1.rotation_euler = (R(8), R(-6), R(30))
    for k in range(5):
        K.cloud(-36 + k * 16, -72, 16 + (k % 2) * 4, 1.7, seed=k)
    K.backdrop()


def surfer(x0, x1, y, f0, f1, spin_f=None):
    wv = V.wave((x0, y, -0.4), length=8.0)
    tb = V.kitchen_table((x0, y - 0.1, 1.05))
    tb.rotation_euler = (R(4), R(-8), 0)
    nb = P.char("neighbor", (x0, y - 0.1, 1.11), 90, V.NEIGHBOR, face="happy")
    nb.key(f0, armL=0, armR=0, armLz=80, armRz=80, hipz=-0.18, legL=-22, legR=22, lean=8, head=-60)
    for f in range(f0, f1, 10):
        nb.key(f, armLz=80 + (8 if (f // 10) % 2 else -8), armRz=80 - (8 if (f // 10) % 2 else -8))
    for o in (wv, tb, nb.root):
        U.drive(o, f0, f1, (x0, o.location.y, o.location.z), (x1, o.location.y, o.location.z))
    for f in range(f0, f1, 12):
        tb.rotation_euler = (R(4 if (f // 12) % 2 else -3), R(-8 if (f // 12) % 2 else 4), 0)
        tb.keyframe_insert("rotation_euler", frame=f)
    if spin_f:
        nb.root.keyframe_insert("rotation_euler", frame=spin_f)
        nb.root.rotation_euler = (0, 0, R(90 + 360))
        nb.root.keyframe_insert("rotation_euler", frame=spin_f + 14)
        nb.key(spin_f, hipz=-0.18)
        nb.key(spin_f + 7, hipz=0.4)
        nb.key(spin_f + 14, hipz=-0.18)
    return nb


def c09(C):
    flooded(C.n)
    nb = surfer(9.0, -5.0, -6.5, 1, C.n + 10)
    nb.face_seq([(0, "happy"), (C.w("kitchen"), "wink")])
    U.splash((9.0, -6.5, 0.3), 2, n=10, height=2.0, spread=1.5)
    K.camera(1, C.n, (2.2, 1.2, 2.3), (-1.0, 0.8, 2.4), (5.5, -6.5, 1.8), (-2.5, -6.5, 2.0), lens=30)


def c10(C):
    flooded(C.n, seed=4)
    r = ruby((0.0, -4.4, -1.12), 180, face="deadpan")
    U.swim_ring(r, 1)
    r.key(1, armL=-20, armR=-20, armLz=70, armRz=70, legL=-30, legR=-20)
    for f in range(1, C.n + 12, 12):
        r.key(f, z=-1.12 + (0.05 if (f // 12) % 2 else -0.04))
    V.sandwich((0.03, 0.0, 0.76), r.neck, s=0.8).rotation_euler = (0, 0, R(8))
    surfer(-9.0, 9.0, -11.0, 1, C.n, spin_f=C.w("pretty"))
    r.face_seq([(0, "deadpan"), (C.w("pretty"), "smile"), (C.w("good") + 4, "deadpan")])
    close_cam(C.n, (0.5, -0.9, 1.55), (0.4, -1.3, 1.5), (0, -4.4, 0.95), (0, -4.4, 1.0), lens=32)


# ---- the cat in the tree
TREE_X, TREE_Y = -0.9, -6.4
CAT_POS = (TREE_X + 2.25, TREE_Y + 0.2, 4.02)
YARD_RUBY = (1.2, -4.3, Z)


def big_tree(x, y):
    r = K.empty("btree", (x, y, 0))
    K.box("btrunk", (0.55, 0.55, 5.0), (0, 0, 2.5), K.mat(K.hexc("#8b5a2b"), 0.8), 0.06, r)
    br = K.box("bbranch", (2.6, 0.32, 0.3), (1.2, 0.2, 3.75), K.mat(K.hexc("#8b5a2b"), 0.8), 0.06, r)
    br.rotation_euler = (0, R(-6), 0)
    gm = K.mat(K.hexc("#3fbf3f"), 0.8)
    rnd = random.Random(5)
    for (bx, by, bz, rr) in [(0, 0, 5.6, 1.8), (1.0, 0.4, 5.0, 1.2), (-1.1, 0.2, 5.1, 1.3), (0.3, -0.8, 6.4, 1.1),
                             (-0.5, 0.6, 6.6, 1.2), (0.2, 0.9, 5.2, 1.1)]:
        o = K.prim("ico", "bcrown", (bx, by, bz), (rr, rr, rr * 0.92), gm, r, subdivisions=4)
        dm = o.modifiers.new("fluff", "DISPLACE")
        dm.texture = K._fluff_tex()
        dm.strength = 0.14
    return r


def cat_yard(seed=11):
    sun()
    street(seed=seed, skip=((-1, 0),))
    K.house(0, -10.5, rot=math.pi, seed=4, floors=2)
    big_tree(TREE_X, TREE_Y)
    ct = K.cat("treecat", CAT_POS, math.pi, "#f29b38", "happy", 0.62)
    return ct


def c11(C):
    ct = cat_yard()
    K.tail_wag(ct, 1, C.n, 14)
    r = ruby(YARD_RUBY, 180, face="smile")
    talk(r, C, moods=((0, "happy", "smile"), (C.w("help"), "worried", "worried")))
    fc = C.w("cat")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4)
    r.key(C.w("help"), armL=-40, armR=-40, armLz=-30, armRz=-30, headtilt=8)
    r.key(fc - 2, armL=-30, armR=-20, armLz=-20, armRz=4)
    r.key(fc + 5, armR=-160, armRz=-30, armL=0, armLz=4, headx=-22, head=12)
    r.key(C.n, armR=-160, armRz=-30, headx=-24, head=14)
    c = K.camera(1, fc, (2.0, 0.2, 1.9), (1.8, -0.2, 2.0), (1.0, -4.3, 2.0), (1.0, -4.3, 2.1), lens=28)
    tg = c.constraints[0].target
    c.location = (2.3, -0.6, 2.7)
    c.keyframe_insert("location", frame=C.n)
    tg.location = (1.2, -6.0, 3.9)
    tg.keyframe_insert("location", frame=C.n)


def c12(C):
    ct = cat_yard()
    r = ruby(YARD_RUBY, 180, face="worried")
    talk(r, C, moods=((0, "nervous", "worried"),))
    r.key(1, armL=-30, armR=-30, armLz=-10, armRz=-10)
    r.key(8, armL=-78, armR=-78, armLz=-40, armRz=-40, headtilt=10, headx=-6)
    for f in range(8, C.n, 8):
        r.key(f, hipz=0.02 if (f // 8) % 2 else 0.0)
    K.camera(1, C.n, (1.4, -1.8, 2.32), (1.35, -2.0, 2.32), (1.2, -4.3, 2.05), lens=SEAM_LENS)


def c13(C):
    ct = cat_yard()
    r = ruby(YARD_RUBY, 180, face="scream")
    r.key(1, armL=-40, armR=-40, armLz=-30, armRz=-30)
    r.key(6, armL=-165, armR=-165, armLz=-38, armRz=-38, headx=10)
    for f in range(6, C.n, 6):
        r.key(f, hipz=0.06 if (f // 6) % 2 else 0.0, body=6 if (f // 6) % 2 else -6)
    rnd = random.Random(13)
    fa, fc, fm = C.w("apples"), C.w("cats"), C.w("Mostly")
    for i in range(22):
        a = V.apple((0, 0, 0), s=1.1)
        g = (rnd.uniform(-5, 6.5), rnd.uniform(-8, -2.3), Z if rnd.random() < 0.7 else 0.02)
        V.drop_bounce(a, fa - 6 + rnd.randint(0, 22), (g[0], g[1], 12), g, dur=12, h=0.5, spin=rnd.uniform(3, 8))
    cols = ["#f29b38", "#adb5bd", "#343a40", "#ffffff", "#e8a33d", "#868e96", "#ffd8a8"]
    for i in range(16):
        f0 = (fc if i < 6 else fm) - 6 + rnd.randint(0, 18)
        g = (rnd.uniform(-5.5, 6.5), rnd.uniform(-8.5, -2.4), Z)
        if abs(g[0] - YARD_RUBY[0]) < 1.0 and abs(g[1] - YARD_RUBY[1]) < 1.0:
            g = (g[0] + 2.0, g[1], Z)
        ct2 = K.cat(f"rcat{i}", (0, 0, 0), math.pi + rnd.uniform(-0.6, 0.6), cols[i % len(cols)],
                    "happy" if i % 3 else "guilty", 0.5)
        V.drop_bounce(ct2["root"], f0, (g[0], g[1], 13), g, dur=13, h=0.35)
    hc = K.cat("headcat", (0, 0, 0), math.pi, "#adb5bd", "guilty", 0.42)
    hz = YARD_RUBY[2] + 0.9 + 0.88 + 0.04 + 0.73
    fl = C.n - 22
    V.drop_bounce(hc["root"], fl, (YARD_RUBY[0], YARD_RUBY[1], 14), (YARD_RUBY[0], YARD_RUBY[1], hz), dur=13, h=0.15)
    r.key(fl + 13, hipz=-0.1)
    r.key(fl + 17, hipz=0.0)
    r.face_seq([(0, "scream"), (fl + 13, "deadpan")])
    c = K.camera(1, C.n, (0.8, 5.0, 3.3), (0.8, 4.7, 3.3), (0.8, -4.6, 2.6), lens=22)
    K.shake(c, C.w("Gently"), C.n - 4, 0.09)


def cats_on_ground(seed=13, n=14):
    rnd = random.Random(seed)
    cols = ["#f29b38", "#adb5bd", "#343a40", "#ffffff", "#e8a33d", "#868e96", "#ffd8a8"]
    for i in range(n):
        g = (rnd.uniform(-5.5, 6.5), rnd.uniform(-8.5, -2.4), Z)
        if abs(g[0] - YARD_RUBY[0]) < 1.0 and abs(g[1] - YARD_RUBY[1]) < 1.0:
            continue
        K.cat(f"gcat{i}", g, math.pi + rnd.uniform(-0.6, 0.6), cols[i % len(cols)], "happy" if i % 3 else "guilty", 0.5)
    for i in range(16):
        V.apple((rnd.uniform(-5, 6.5), rnd.uniform(-8, -2.3), Z), s=1.1)


def c14(C):
    ct = cat_yard()
    K.tail_wag(ct, 1, C.n, 10)
    cats_on_ground()
    r = ruby(YARD_RUBY, 180, face="deadpan")
    r.key(1, armL=0, armR=0, armLz=6, armRz=6)
    hc = K.cat("headcat", (0, 0, 0), 0, "#adb5bd", "guilty", 0.42)
    hc["root"].parent = r.neck
    hc["root"].location = (0, 0.05, 0.72)
    hc["root"].rotation_euler = (0, 0, 0)
    fo = C.w("Of")
    cp = Vector(CAT_POS)
    c1 = K.camera(1, fo, (cp.x + 0.4, cp.y + 2.6, cp.z + 0.55), (cp.x + 0.25, cp.y + 2.0, cp.z + 0.5),
                  (cp.x, cp.y, cp.z + 0.4), lens=34)
    c2 = K.camera(fo, C.n, (1.35, -1.75, 2.5), (1.3, -1.95, 2.5), (1.2, -4.3, 2.25), lens=SEAM_LENS)
    cams((1, c1), (fo, c2))


# ---- "what's that behind you?"
def c15(C):
    r = seam_set(face="shock")
    r.face_seq([(0, "shock"), (C.w("What"), "scream")])
    r.key(1, armR=0, armRz=4)
    r.key(C.w("What"), armR=-92, armRz=-4, headx=-4)
    for f in range(C.w("What") + 2, C.n, 3):
        r.key(f, armRz=-4 + (3 if (f // 3) % 2 else -3))
    sl = bpy.data.lights.get("sun")
    if sl:
        sl.energy = 5.0
        sl.keyframe_insert("energy", frame=1)
        sl.energy = 2.6
        sl.keyframe_insert("energy", frame=C.n)
    close_cam(C.n, (0.4, -0.7, 2.3), (0.08, -3.0, 2.38), (0, -4.4, 2.1), (0, -4.4, 2.32), lens=34)


def c16(C):
    r = seam_set(face="deadpan")
    r.face_seq([(0, "deadpan")])
    r.key(1, armR=-92, armRz=-4)
    r.key(C.w("not"), armR=-92, armRz=-4, head=0)
    r.key(C.w("room"), armR=-96, armRz=-26, head=-14, headtilt=-8, body=-6)
    r.key(C.n, armR=-96, armRz=-28, head=-16, headtilt=-10, body=-7)
    sl = bpy.data.lights.get("sun")
    if sl:
        sl.energy = 2.6
    close_cam(C.n, SEAM_CAM, (0.1, -2.45, 2.3), SEAM_TGT, lens=SEAM_LENS)


# ---- dinosaur eats the school bus
DINO = dict(x=6.48, y=-1.75, s=1.25, rot=-math.pi / 2)     # profile view: faces -x (image right), bites the bus' back end
BITE = (40, 40, 0)
UP = (-5, -20, -15)
GRIP = (0, -1.3, -0.25)
GRIP_UP = 105                                                 # counter-rotation so the bus sticks out ~horizontally


def dino_pose(d, f, pose, jaw=None):
    a, b, c = pose
    d["body"].rotation_euler = (R(a), 0, 0)
    d["neck"].rotation_euler = (R(b), 0, 0)
    d["head"].rotation_euler = (R(c), 0, 0)
    for o in (d["body"], d["neck"], d["head"]):
        o.keyframe_insert("rotation_euler", frame=f)
    d["tail"].rotation_euler = (R(-a * 0.6), 0, 0)
    d["tail"].keyframe_insert("rotation_euler", frame=f)
    if jaw is not None:
        d["jaw"].rotation_euler = (R(jaw), 0, 0)
        d["jaw"].keyframe_insert("rotation_euler", frame=f)


def dino_bus(f_bite, f_up, x=None, y=None):
    """Road bus + dino; at f_bite the bus is handed to a grip in the dino's mouth. Returns (dino, road_bus, mouth_bus)."""
    x = DINO["x"] if x is None else x
    y = DINO["y"] if y is None else y
    bus_road = U.bus(x - 7.48, y, rot=math.pi, kind="school")
    d = V.dino((x, y, 0), rot=DINO["rot"], s=DINO["s"])
    grip = K.empty("grip", GRIP, d["head"])
    grip.rotation_euler = (0, 0, 0)
    grip.keyframe_insert("rotation_euler", frame=f_bite)
    grip.rotation_euler = (R(GRIP_UP), 0, 0)
    grip.keyframe_insert("rotation_euler", frame=f_up)
    dino_pose(d, f_bite - 4, BITE, jaw=42)
    dino_pose(d, f_bite, BITE, jaw=4)
    dino_pose(d, f_up, UP, jaw=6)
    sc = bpy.context.scene
    sc.frame_set(f_bite)
    bpy.context.view_layer.update()
    bm = U.bus(0, 0, rot=0, kind="school")
    bm.parent = grip
    bm.matrix_parent_inverse = Matrix.Identity(4)
    bm.matrix_basis = grip.matrix_world.inverted() @ bus_road.matrix_world
    sc.frame_set(1)
    if f_bite <= 0:                       # already eaten before the shot starts
        for o in [bus_road] + list(bus_road.children_recursive):
            o.hide_render = True
    else:
        K.vis(bus_road, None, f_bite)
        K.vis(bm, f_bite, None)
    return d, bus_road, bm


def c17(C):
    sun()
    street(seed=9, skip=NORTH_OPEN)
    fl = C.w("looked")
    fapp = fl + 5
    fb = C.w("ate")
    d, br, bm = dino_bus(fb + 2, fb + 22)
    K.vis(d["root"], fapp, None)
    dino_pose(d, 1, BITE, jaw=40)
    V.chomp(d, fb + 24, C.n, step=7, open_deg=18)
    for a in d["arms"]:
        for f in range(fapp, C.n, 6):
            a.rotation_euler = (R(-50 + (25 if (f // 6) % 2 else -10)), 0, 0)
            a.keyframe_insert("rotation_euler", frame=f)
    r = ruby((1.2, 6.0, Z), 180, face="determined")
    r.key(1, armR=-92, armRz=-4, armL=0)
    r.key(fl, armR=-92, armRz=-4)
    r.key(fl + 6, armR=-150, armL=-150, armLz=-25, armRz=-25, hipz=0.1)
    for f in range(fl + 6, C.n, 6):
        r.key(f, hipz=0.1 if (f // 6) % 2 else 0.0, armLz=-25 + (12 if (f // 6) % 2 else 0))
    r.key(C.w("dinosaur"), head=0)
    r.key(C.w("dinosaur") + 6, head=150, body=20)
    r.face_seq([(0, "determined"), (fl, "shock"), (C.w("dinosaur"), "scream")])
    c = K.camera(1, C.n, (3.6, 14.5, 2.6), (3.8, 14.8, 2.8), (1.6, -2.0, 4.2), (1.8, -2.0, 5.6), lens=19)
    tg = c.constraints[0].target
    for f, p in ((fl, (1.6, -2.0, 4.2)), (fl + 4, (-14.0, 6.0, 3.0)), (fapp + 3, (-14.0, 6.0, 3.0)), (fapp + 9, (1.6, -2.0, 4.4))):
        tg.location = p
        tg.keyframe_insert("location", frame=f)
    K.shake(c, fb, fb + 8, 0.08)


def c18(C):
    sun()
    street(seed=9, skip=NORTH_OPEN)
    d, br, bm = dino_bus(-30, -10)
    V.chomp(d, 1, C.n, step=9, open_deg=12)
    g = P.char("gary", (0, 0, 0), 0, V.GARY, face="happy")
    g.root.parent = bm
    g.root.location = (0.6, 0.0, 3.06)
    g.root.rotation_euler = (0, 0, 0)
    g.key(1, armR=0, armL=0, armLz=6, armRz=6)
    fw = C.w("waved", 0)
    fg = C.w("Gary", 0)
    g.face_seq([(0, "nervous"), (fg, "happy")])
    g.wave(fw, C.n + 6, arm="R")
    K.camera(1, C.n, (2.0, 8.4, 9.4), (1.8, 7.8, 9.6), (2.8, -1.75, 9.8), (2.6, -1.75, 10.0), lens=30)


# ---- the battery at the top of YOUR screen
BATT = (1.0, -15.0, 19.5)
BATT_S = 2.8
LADDER_BASE = (0.6, -5.6, 0.18)


def ladder_geom():
    top = Vector((LADDER_BASE[0], BATT[1] + 0.3, BATT[2] - 0.6 * BATT_S - 0.2))
    base = Vector(LADDER_BASE)
    d = top - base
    lean = math.degrees(math.atan2(-d.y, d.z))
    return base, top, lean, d.length


def c19(C):
    sun()
    street(seed=12, skip=NORTH_OPEN)
    cam = (3.8, 9.5, 1.6)
    bt = V.battery(BATT, cam, s=BATT_S)
    V.blink(bt["fills"][0], 1, C.n, 10)
    base, top, lean, L = ladder_geom()
    V.ladder(tuple(base), base.z + L, rot=0, lean=lean, w=0.8)
    nb = P.char("neighbor", tuple(base), 0, V.NEIGHBOR, face="determined")
    nb.root.rotation_euler = (R(lean), 0, 0)
    nb.root.keyframe_insert("rotation_euler", frame=1)
    up = Vector((0, -math.sin(R(lean)), math.cos(R(lean))))
    off = Vector((0, 0.45 * math.cos(R(lean)), 0.45 * math.sin(R(lean))))
    for f in range(1, C.n + 1, 2):
        u = 0.02 + 0.55 * (f / C.n)
        p = base + up * (u * L) + off
        nb.root.location = p
        nb.root.keyframe_insert("location", frame=f)
    U.interp(nb.root, "LINEAR", "location")
    for f in range(1, C.n + 6, 6):
        s_ = 1 if (f // 6) % 2 else -1
        nb.key(f, armL=-150 - 25 * s_, armR=-150 + 25 * s_, armLz=-8, armRz=-8, legL=-35 - 25 * s_, legR=-35 + 25 * s_)
    K.camera(1, C.n, cam, (3.6, 9.2, 1.7), (0.6, -8.0, 7.0), (0.6, -8.0, 7.6), lens=24)


def c20(C):
    sun()
    street(seed=12)
    cam = (3.2, -5.2, BATT[2] + 0.4)
    bt = V.battery(BATT, cam, s=BATT_S)
    V.blink(bt["fills"][0], 1, C.n, 10)
    base, top, lean, L = ladder_geom()
    V.ladder(tuple(base), base.z + L, rot=0, lean=lean, w=0.8)
    tz = BATT[2] + 0.6 * BATT_S
    nb = P.char("neighbor", (BATT[0] + 0.5, BATT[1], tz), 180, V.NEIGHBOR, face="scream")
    nb.key(1, armL=-125, armR=-125, armLz=-48, armRz=-48, headx=-8, legL=0, legR=0)
    for f in range(1, C.n, 5):
        nb.key(f, hipz=0.04 if (f // 5) % 2 else 0.0)
    nb.face_seq([(0, "scream"), (C.w("How"), "shock"), (C.w("battery"), "scream")])
    K.camera(1, C.n, cam, (cam[0] - 0.2, cam[1] - 0.4, cam[2]), (BATT[0] + 0.5, BATT[1], tz + 0.1),
             (BATT[0] + 0.5, BATT[1], tz + 0.3), lens=30)


def c21(C):
    r = seam_set(face="shock")
    cam = (0.1, -1.9, 1.85)
    bt = V.battery((0.8, -16.0, 10.8), cam, s=2.4)
    V.blink(bt["fills"][0], 1, C.n, 10)
    talk(r, C, moods=((0, "shock", "shock"), (C.w("battery"), "scream", "scream")))
    fr = C.w("run")
    r.key(1, **POSE0)
    r.key(fr, armL=-20, armR=-20, armLz=0, armRz=0)
    r.key(fr + 6, armL=-150, armR=-150, armLz=-42, armRz=-42, headx=-6)
    r.key(C.n, armL=-152, armR=-152, armLz=-44, armRz=-44, headx=-8, hipz=0.04)
    K.camera(1, C.n, cam, (0.08, -2.2, 1.9), (0, -4.4, 2.45), (0, -4.4, 2.5), lens=32)


def run_circle(c, center, rad, f0, f1, period=40, phase=0.0, cw=1, step=5):
    prev = None
    for f in range(f0, f1 + 1, 2):
        a = phase + cw * 2 * math.pi * (f - f0) / period
        x, y = center[0] + rad * math.cos(a), center[1] + rad * math.sin(a)
        dx, dy = -math.sin(a) * cw, math.cos(a) * cw
        rot = math.degrees(math.atan2(dx, -dy))
        if prev is not None:
            while rot - prev > 180:
                rot -= 360
            while rot - prev < -180:
                rot += 360
        prev = rot
        c.key(f, x=x, y=y, rot=rot)
    U.interp(c.root, "LINEAR")
    i = 0
    for f in range(f0, f1 + 1, step):
        s_ = 1 if i % 2 == 0 else -1
        c.key(f, armL=150, armR=150, armLz=-20 + 15 * s_, armRz=-20 - 15 * s_, legL=-45 * s_, legR=45 * s_,
              hipz=0.08 if i % 2 else 0.0)
        i += 1


def c22(C):
    sun()
    street(seed=12, skip=NORTH_OPEN)
    cam = (0.0, 9.5, 5.2)
    bt = V.battery((0.0, -18.0, 14.0), cam, s=3.0)
    V.blink(bt["fills"][0], 1, C.n, 8)
    rnd = random.Random(22)
    for i in range(8):
        c = P.char(f"pan{i}", (0, 0, Z), 0, P.CROWD[i], face="scream")
        ctr = (rnd.uniform(-7, 7), rnd.uniform(-5.0, 4.5))
        run_circle(c, ctr, rnd.uniform(1.0, 2.2), 1, C.n + 4, period=rnd.randint(30, 44), phase=rnd.uniform(0, 6),
                   cw=rnd.choice((-1, 1)))
    r = ruby((0.3, -1.0, Z), 180, face="scream")
    run_circle(r, (0.3, -1.0), 0.9, 1, C.n + 4, period=26, cw=1, step=4)
    K.camera(1, C.n, cam, (0.0, 9.0, 5.0), (0, -4.5, 2.4), lens=22)
    K.shake(bpy.context.scene.camera, 1, C.n, 0.03)


def c23(C):
    sun()
    street(seed=12)
    cam = (1.6, 4.2, 2.3)
    rnd = random.Random(23)
    xs = (-3.2, -0.6, 2.2)
    for i, x in enumerate(xs):
        c = P.char(f"chg{i}", (x, -9.0, Z), 180, P.CROWD[i + 2], face="scream")
        f0 = 1 + i * 6
        c.walk(f0, C.n, (x, -9.0 + i), (x + rnd.uniform(-0.6, 0.6), -2.6 + i * 0.3), step=5, swing=40, rot=180)
        ch = V.charger(c.arms[1], (0, 0.0, -1.05), s=1.1)
        for f in range(f0, C.n + 6, 5):
            c.key(f, armR=-170, armRz=-5)
        c.face_seq([(0, "scream"), (C.w("cords"), "determined")])
    V.cord([(-8, -0.5), (-4, 0.8), (-1, -0.2), (3, 0.6), (6, -1.2), (8.5, -3.6)], z=0.07)
    V.cord([(-7, 1.8), (-2, 2.6), (4.5, 1.6)], z=0.07, color="#fab005")
    fh = C.w("hamster")
    hw = V.hamster_wheel((-3.6, -4.6, Z), rot=R(90), radius=0.85)
    K.vis(hw["root"], fh - 6, None)
    hm = V.hamster((0, 0, hw["base_z"] + 0.03), hw["root"], s=1.0)
    U.spin(hw["wheel"], fh - 6, C.n + 4, axis=0, speed=-30)
    for f in range(fh - 6, C.n + 4, 3):
        hm.location.z = hw["base_z"] + (0.08 if (f // 3) % 2 else 0.03)
        hm.keyframe_insert("location", frame=f)
    K.box("hcable", (0.08, 0.08, 30), (-3.6, -4.6 - 0.9, Z + 15.4), K.mat(K.hexc("#ff922b"), 0.5), 0.02)
    K.camera(1, C.n, cam, (1.4, 3.6, 2.2), (-0.4, -4.6, 1.8), (-1.2, -4.6, 1.6), lens=26)


def c24(C):
    sun()
    street(seed=12)
    hw = V.hamster_wheel((-3.6, -4.6, Z), rot=R(90), radius=0.85)
    U.spin(hw["wheel"], 1, 30, axis=0, speed=-10)
    hm = V.hamster((-2.4, -4.3, Z + 0.32), s=1.0, tired=True)
    hm.rotation_euler = (0, R(180), R(-60))
    for f in range(1, C.n, 10):
        hm.location.z = Z + 0.32 + (0.015 if (f // 10) % 2 else 0.0)
        hm.keyframe_insert("location", frame=f)
    V.sign_on_stick((-1.65, -4.75, Z), ["I QUIT"], rot=R(180) + R(20), size=0.2, w=0.9, h=0.36)
    K.box("hcable", (0.08, 0.08, 30), (-3.6, -4.6 - 0.9, Z + 15.4), K.mat(K.hexc("#ff922b"), 0.5), 0.02)
    fs = C.w("four")
    pop("4 SEC", (-2.15, -4.3, Z + 1.25), fs, (-1.9, -1.2, 1.3), size=0.2, color="#fa5252")
    K.camera(1, C.n, (-1.9, -1.2, 1.35), (-1.95, -1.5, 1.3), (-2.15, -4.5, 0.75), lens=30)


def c25(C):
    r = seam_set(face="worried")
    U.party_hat(r)
    gift = K.empty("gift", (0.0, -3.95, 1.5))
    K.box("gbox", (0.42, 0.36, 0.36), (0, 0, 0), K.mat(K.hexc("#4dabf7"), 0.5), 0.04, gift)
    rib = K.mat(K.hexc("#ffd43b"), 0.4)
    K.box("grib1", (0.44, 0.38, 0.07), (0, 0, 0), rib, 0.01, gift).rotation_euler = (0, R(90), 0)
    K.box("grib2", (0.07, 0.38, 0.38), (0, 0, 0), rib, 0.01, gift)
    K.prim("ico", "gbow", (0, 0, 0.21), (0.1, 0.1, 0.06), rib, gift, subdivisions=1)
    talk(r, C, moods=((0, "nervous", "worried"), (C.w("birthday"), "happy", "worried")))
    r.key(1, armL=-62, armR=-62, armLz=-30, armRz=-30)
    for f in range(1, C.n, 10):
        r.key(f, hipz=0.02 if (f // 10) % 2 else 0.0, headtilt=8 if (f // 10) % 2 else 4)
    close_cam(C.n, (0.2, -0.9, 2.2), (0.12, -2.15, 2.3), (0, -4.4, 2.0), (0, -4.4, 2.08), lens=SEAM_LENS)


# ---- the lab
def c26(C):
    sun()
    street(seed=15, skip=((-1, 0),))
    V.lab(0.0, -14.0, rot=math.pi)
    r = ruby((5.8, -4.6, Z), 180, face="determined")
    fs = C.w("smartest")
    r.walk(1, C.n, (5.8, -4.6), (1.6, -10.4), step=8, swing=30)
    r.face_seq([(0, "determined")])
    for k, x in enumerate((-5.5, 6.0)):
        K.bush(x, -10.6, 1.1)
    c1 = K.camera(1, fs, (5.8, 3.0, 2.6), (5.2, 2.2, 2.7), (0.6, -12.0, 3.0), (0.9, -12.0, 3.0), lens=22)
    c2 = K.camera(fs, C.n, (-1.25, -6.8, 1.45), (-1.45, -8.7, 1.3), (-1.55, -10.9, 1.2), lens=40)
    cams((1, c1), (fs, c2))


def scientist(loc=(0.0, 1.0, 0.0), rot=0):
    s = P.char("sci", loc, rot, V.SCIENTIST, face="sly")
    return s


def c27(C):
    L = V.lab_interior()
    s = scientist()
    fo = C.w("opened")
    s.key(1, armR=0, armL=0, armLz=4, armRz=4)
    s.key(max(2, fo - 6), armR=-55, armRz=-10, headx=12)
    s.key(fo + 6, armR=-40, armRz=-10, headx=14)
    s.face_seq([(0, "sly"), (fo + 4, "evil")])
    dr = L["drawer"]
    dr.keyframe_insert("location", frame=fo)
    dr.location = (0, -1.1, 0.8)
    dr.keyframe_insert("location", frame=fo + 8)
    pl = K.point_light((0, -0.7, 1.4), "#fff1a8", 0, 0.4)
    ld = pl.data if hasattr(pl, "data") else None
    if ld:
        ld.energy = 0
        ld.keyframe_insert("energy", frame=fo)
        ld.energy = 260
        ld.keyframe_insert("energy", frame=fo + 8)
    U.sparkles((0, -0.8, 1.3), fo + 6, C.n + 10, n=10, area=(0.5, 0.3, 0.3))
    r = ruby((1.5, -1.6, 0), 200, face="shock")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4, headx=8)
    K.camera(1, C.n, (-2.2, -3.6, 2.5), (-2.0, -3.3, 2.45), (0.3, 0.1, 1.35), lens=26)


def c28(C):
    L = V.lab_interior()
    dr = L["drawer"]
    dr.location = (0, -1.1, 0.8)
    L["glow"].scale = (0.6, 0.6, 1)
    rm = V.remote((0, -0.22, 0.17), dr, s=0.8, rot=(R(-90), 0, 0))
    pl = K.point_light((0, -1.5, 2.2), "#fff1a8", 90, 0.6)
    U.sparkles((0, -1.3, 1.15), 1, C.n + 10, n=14, area=(0.45, 0.4, 0.2), size=0.06)
    fv = C.w("viewer")
    K.camera(1, C.n, (0.45, -2.8, 2.45), (0.03, -1.95, 1.75), (0, -1.25, 0.98), (0, -1.18, 0.98), lens=40)


def c29(C):
    L = V.lab_interior()
    dr = L["drawer"]
    dr.location = (0, -1.1, 0.8)
    s = scientist()
    s.key(1, armL=0, armR=0, armLz=4, armRz=4)
    s.face_seq([(0, "nervous")])
    r = ruby((0.6, -1.9, 0), 0, face="evil")
    rm = V.remote((0, 0, 0), s=0.55)
    r.hold(rm["root"], "R")
    rm["root"].rotation_euler = (R(180), 0, 0)
    r.key(1, armR=-105, armRz=-26, armL=0, armLz=4)
    talk(r, C, moods=((0, "evil", "sly"),))
    for f in range(1, C.n, 6):
        r.key(f, hipz=0.03 if (f // 6) % 2 else 0.0)
    red = K.point_light((0.6, -3.0, 1.0), "#ff2b2b", 0, 1.0)
    red.data.energy = 0
    red.data.keyframe_insert("energy", frame=1)
    red.data.energy = 900
    red.data.keyframe_insert("energy", frame=14)
    ff = C.w("fun")
    fl = K.point_light((0.6, -4.0, 3.0), "#ffffff", 0, 1.5)
    for f, e in ((ff - 1, 0), (ff, 2500), (ff + 2, 0), (ff + 4, 1800), (ff + 6, 0)):
        fl.data.energy = e
        fl.data.keyframe_insert("energy", frame=f)
    K.camera(1, C.n, (0.75, -4.6, 1.85), (0.65, -3.4, 2.15), (0.6, -1.9, 2.0), (0.6, -1.9, 2.2), lens=32)


# ---- clicking the viewer
def ruby_remote(r, dead=False):
    rm = V.remote((0, 0, 0), s=0.5, dead=dead)
    r.hold(rm["root"], "R")
    rm["root"].location = (0, 0.0, -0.95)
    rm["root"].rotation_euler = (R(180), 0, 0)
    return rm


def click(r, f, cam, flash=True):
    r.key(f - 3, armR=-90, armRz=-32)
    r.key(f, armR=-84, armRz=-32)
    r.key(f + 3, armR=-90, armRz=-32)
    if flash:
        V.ripple(cam_point(cam, SEAM_TGT, 0.6, 0.12, -0.15, SEAM_LENS), cam, f, n=2, size=0.08, color="#ff8787")


def aim(r, f0=1):
    r.key(f0, armR=-90, armRz=-32, armL=0, armLz=4)


def two_line_pop(l1, l2, f, color, cam=SEAM_CAM, tgt=SEAM_TGT, v=0.82, size=0.09):
    pop(l1, cam_point(cam, tgt, 1.5, 0, v, SEAM_LENS), f, cam, size=size, color=color, rise=0.03)
    pop(l2, cam_point(cam, tgt, 1.5, 0, v - 0.16, SEAM_LENS), f + 3, cam, size=size * 1.25, color=color, rise=0.03)


def c30(C):
    r = seam_set(face="sly")
    ruby_remote(r)
    aim(r)
    fc = C.w("Click")
    click(r, fc, SEAM_CAM)
    fm = C.w("manually")
    two_line_pop("BREATHING:", "MANUAL", fm, "#1c7ed6")
    seq = [(0, "sly"), (fc + 4, "smile")]
    f = fm + 10
    k = 0
    while f < C.n:
        seq.append((f, "puff" if k % 2 == 0 else "smile"))
        r.key(f, armL=0, armLz=30 if k % 2 == 0 else 4, hipz=0.06 if k % 2 == 0 else 0.0)
        f += 14
        k += 1
    r.face_seq(seq)
    close_cam(C.n, SEAM_CAM, (0.14, -2.15, 2.31), SEAM_TGT)


def c31(C):
    r = seam_set(face="sly")
    ruby_remote(r)
    aim(r)
    fc = C.w("Click")
    click(r, fc, SEAM_CAM)
    ft = C.w("tongue")
    two_line_pop("TONGUE:", "ON", ft, "#e64980")
    r.face_seq([(0, "sly"), (fc + 4, "smile"), (ft, "tongue")])
    r.key(ft, headtilt=0)
    r.key(ft + 6, headtilt=12)
    r.key(C.n, headtilt=10)
    close_cam(C.n, SEAM_CAM, (0.1, -2.15, 2.31), SEAM_TGT)


def c32(C):
    r = seam_set(face="sly")
    ruby_remote(r)
    aim(r)
    fc = C.w("Click")
    click(r, fc, SEAM_CAM)
    fd = C.w("don't")
    r.key(fd - 4, armL=0, armLz=4)
    r.key(fd + 2, armL=-150, armLz=-20)
    for f in range(fd + 2, C.n, 5):
        r.key(f, armLz=-20 + (16 if (f // 5) % 2 else -6))
    talk(r, C, moods=((0, "happy", "smile"), (fd, "determined", "determined"), (C.w("giraffe"), "sly", "sly")))
    close_cam(C.n, SEAM_CAM, (0.18, -1.85, 2.3), SEAM_TGT, (0, -4.4, 2.1))


def c33(C):
    r = seam_set(face="deadpan")
    r.face_seq([(0, "deadpan")])
    ruby_remote(r)
    r.key(1, armR=-30, armRz=4)
    gx = -1.7
    g = V.giraffe((-9.0, -7.6, 0), rot=math.pi)
    fh = C.w("He")
    fi = C.w("hi")
    g["root"].keyframe_insert("location", frame=1)
    g["root"].location = (gx, -7.6, 0)
    g["root"].keyframe_insert("location", frame=max(10, fh - 6))
    for f, a in ((1, -12), (fh - 4, -12), (fh + 6, 38), (fi, 38), (fi + 4, 48), (fi + 8, 34), (fi + 12, 44), (C.n, 40)):
        g["neck"].rotation_euler = (R(a), 0, 0)
        g["neck"].keyframe_insert("rotation_euler", frame=f)
    for f, a in ((1, 0), (fh + 6, -20), (C.n, -20)):
        g["head"].rotation_euler = (R(a), 0, 0)
        g["head"].keyframe_insert("rotation_euler", frame=f)
    r.key(fh, head=0)
    r.key(fh + 8, head=-28, headtilt=-6)
    r.key(fi + 6, head=0, headtilt=0)
    K.camera(1, C.n, (0.9, 3.4, 2.9), (0.8, 3.0, 2.9), (-0.9, -5.0, 3.2), (-0.9, -5.0, 3.3), lens=24)


def c34(C):
    r = seam_set(face="sly")
    r.key(1, armR=-88, armRz=-14)
    rm = V.remote((0.02, -3.52, 1.95), s=0.5, rot=(R(-18), 0, math.pi))
    tb = K.box("thumbbtn", (0.07, 0.09, 0.07), (0.0, -3.42, 1.72), K.mat(K.hexc(K.SKIN), 0.6), 0.03)
    tb.keyframe_insert("location", frame=1)
    tb.location = (0.0, -3.46, 1.79)
    tb.keyframe_insert("location", frame=C.n)
    talk(r, C, moods=((0, "sly", "sly"),))
    U.sparkles((0.02, -3.45, 1.78), C.w("follow"), C.n + 10, n=6, area=(0.1, 0.02, 0.05), size=0.03)
    K.camera(1, C.n, (0.15, -2.75, 2.12), (0.08, -2.95, 2.02), (0.02, -3.5, 1.82), lens=55, dof=2.8)


def c35(C):
    r = seam_set(face="sly")
    rm = ruby_remote(r, dead=True)
    aim(r)
    fc1, fc2 = C.w("Click", 0), C.w("Click", 1)
    click(r, fc1, SEAM_CAM, flash=False)
    click(r, fc2, SEAM_CAM, flash=False)
    click(r, fc2 + 6, SEAM_CAM, flash=False)
    fo = C.w("Oh")
    r.key(fo, armR=-90, armRz=-32, headx=0)
    r.key(fo + 6, armR=-128, armRz=-34, headx=18, headtilt=6)
    ft = C.w("too")
    r.key(ft, armR=-128, armRz=-34, headx=16)
    r.key(ft + 6, armR=-70, armRz=-10, headx=0, headtilt=0)
    r.face_seq([(0, "sly"), (fc2, "nervous"), (fo, "shock"), (ft + 4, "deadpan")])
    bt = V.battery(cam_point(SEAM_CAM, SEAM_TGT, 1.6, -0.3, 0.8, SEAM_LENS), SEAM_CAM, s=0.08,
                   levels=((1, 0.04, "0%"),))
    K.vis(bt["root"], fo + 6, None)
    V.blink(bt["fills"][0], fo + 6, C.n, 6)
    close_cam(C.n, SEAM_CAM, (0.1, -2.2, 2.3), SEAM_TGT)


def c36(C):
    r = seam_set(face="deadpan")
    rm = ruby_remote(r, dead=True)
    ft = 6
    r.key(1, armR=-70, armRz=-10, armL=0, armLz=4)
    r.key(ft, armR=-175, armRz=-10)
    r.key(ft + 6, armR=-40, armRz=0)
    K.vis(rm["root"], None, ft)
    rf = V.remote((-0.55, -4.1, 2.9), s=0.5, dead=True)["root"]
    rf.keyframe_insert("location", frame=ft)
    rf.location = (0.8, -8.5, 6.5)
    rf.keyframe_insert("location", frame=ft + 18)
    rf.rotation_euler = (0, 0, 0)
    rf.keyframe_insert("rotation_euler", frame=ft)
    rf.rotation_euler = (R(720), R(200), 0)
    rf.keyframe_insert("rotation_euler", frame=ft + 18)
    K.vis(rf, ft, ft + 19)
    ff = C.w("Fine")
    fw = C.w("win")
    r.key(ff, armL=-20, armR=-30, armLz=0, armRz=0)
    r.key(ff + 6, armL=-80, armR=-80, armLz=-55, armRz=-55, headtilt=-8, head=-10)
    r.key(fw, armL=-80, armR=-80, armLz=-55, armRz=-55, headtilt=-8, head=-10)
    end = C.n - 8
    r.key(end, **POSE0)
    r.key(C.n, **POSE0)
    talk(r, C, moods=((0, "deadpan", "deadpan"), (fw, "smile", "smile")))
    close_cam(C.n, (0.45, -0.85, 2.42), SEAM_CAM, (0.0, -4.4, 2.0), SEAM_TGT)


# ===================================================================== main
if __name__ == "__main__":
    sid = sys.argv[1]
    C = Ctx(sid)
    s = K.reset(samples=6)
    globals()[sid](C)
    for cu in bpy.data.curves:          # every 3D sign/caption in bold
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
