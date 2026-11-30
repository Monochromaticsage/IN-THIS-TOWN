"""Full LOOP video: 'In this town, you get paid for being unlucky.'
usage: python luck_full.py <shot_id> [--still f1 f2 ...]
Shot sizes are mixed on purpose: a WIDE shot whenever we arrive somewhere (show the surroundings), CLOSE-UPs on
faces and key details, and slow push-ins on punchlines.
Loop seam: the last shot (u43) pushes into Ruby's phone (+$100) until the 9:16 screen covers the frame; the first
shot (u01) starts on the identical screen (the bus guy's phone) and pulls back.
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
import props3 as U
bpy = K.bpy
R = math.radians
Z = 0.18
OUT = os.path.join(K.HERE, "out/luck")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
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


def lin(cam):
    U.interp(cam, "LINEAR")
    U.interp(cam.constraints[0].target, "LINEAR")


def sun(v=None):
    K.SUN_FROM = v or (-7, 9, 11)


SOUTH = (-7, -9, 11)


def street(seed=3, span=(-21, 21), cars=(), skip=(), night=False, clouds=True):
    K.NIGHT = night
    K.world("night" if night else "day"); K.ground()
    K.neighborhood(day=not night, seed=seed, span=span, cars=cars, skip=set(skip), clouds=clouds and not night, lamps_on=night)
    K.NIGHT = False
    if night:
        stars_south()


def stars_south(n=90, seed=3):
    rnd = random.Random(seed)
    m = K.mat((1, 1, 1), 0.5, emit=8)
    for i in range(n):
        K.prim("ico", "star", (rnd.uniform(-90, 90), rnd.uniform(-110, -70), rnd.uniform(8, 60)), (0.14,) * 3, m, subdivisions=1)


def ruby(loc, rot=180, face="happy", **kw):
    return P.char("ruby", loc, rot, P.RUBY, face=face, **kw)


def walkers(items, f1, z=Z):
    """items: (spec, (x0,y0), (x1,y1), face) -> background townsfolk walking."""
    out = []
    for i, (sp, a, b, fc) in enumerate(items):
        c = P.char(f"wk{i}", (a[0], a[1], z), 0, sp, face=fc)
        c.walk(1, f1, a, b, step=8, swing=26)
        out.append(c)
    return out


def glow_hair(c, color="#ffe066", strength=4.0):
    m = K.mat(K.hexc(color), 0.3, emit=strength)
    for o in c.neck.children_recursive:
        nm = o.name
        if "_head" in nm or "_face" in nm or o.type != "MESH":
            continue
        o.data.materials.clear()
        o.data.materials.append(m)


def face_z(root_z, hipz=0.0, scale=1.0):
    return root_z + (0.9 + hipz + 0.88 + 0.04 + 0.33) * scale


def rich_hill():
    """Castle on a hill (left) + mansion with pool (right). Everything faces +y (camera side)."""
    sun()
    K.world("day"); K.ground()
    U.hill(-14, -20, 13, 11, 5)
    U.hill(-30, -26, 12, 10, 7, color="#4cbb40")
    cs, balc = U.castle(-14, -20, 2.9, 1.0, rot=math.pi)
    ms, pc = U.mansion(12, -14, rot=math.pi)
    for i, (x, y) in enumerate(((5.5, -8.5), (18.5, -8.5), (5.0, -3.0), (19.0, -3.5), (24, -12))):
        U.palm(x, y, 5.0 + (i % 2), seed=i)
    gold = K.mat(K.hexc("#fab005"), 0.3, metal=0.7)
    K.box("statueb", (1.2, 1.2, 1.0), (1.0, -6.0, 0.5), K.mat(K.hexc("#f1f3f5"), 0.6), 0.04)
    K.prim("sphere", "statue", (1.0, -6.0, 1.9), (0.6, 0.6, 0.9), gold, segments=16, ring_count=8)
    K.text("$", (1.0, -5.35, 1.95), 0.8, gold, rot=(R(90), 0, math.pi), extrude=0.06)
    K.fence(-26, 30, 1.5)
    fl = [K.mat(K.hexc(c), 0.6) for c in ("#ff4d6d", "#ffd43b", "#f783ac", "#ffffff")]
    rnd = random.Random(4)
    for i in range(70):
        K.prim("ico", "flower", (rnd.uniform(-24, 28), rnd.uniform(0.2, 1.2), 0.15), (0.14,) * 3, fl[i % 4], subdivisions=1)
    K.backdrop()
    for k in range(5):
        K.cloud(-40 + k * 18, -70, 18 + (k % 2) * 4, 1.8, seed=k)
    return cs, balc, pc


# castle balcony in world coords (castle at (-14,-20,2.9) rotated pi)
BALC = (-14.0, -20.0 + 2.1, 2.9 + 6.09)
POOL = (12.0, -14.0 + 6.5, 0.2)


# ===================================================================== SHOTS
# ---- u01: seam. Starts on the phone screen, pulls back to the bus guy; his bus drives off.
def bus_guy_scene(n, phone_tex="phone_pay100.png"):
    sun((9, 4, 11))
    street(seed=3, cars=((-12, 1),))
    g = P.char("busguy", (0, -4.6, Z), 90, U.BUSGUY, face="happy")
    g.key(1, armR=-95, armRz=0, armL=0, armLz=6)
    ph = U.phone((0.86, -3.98, Z + 1.86), rot=R(90), tex=phone_tex)
    b = U.bus(-4.0, -1.75, rot=math.pi, kind="school")
    U.drive(b, 1, n + 2, (-4.0, -1.75, 0), (-4.0 - 0.3 * (n + 1), -1.75, 0))
    P.bus_stop(-1.8, -5.0, rot=math.pi)
    return g, ph


def u01(C):
    g, ph = bus_guy_scene(C.n)
    a, tg = U.phone_pose(ph, SEAM_FILL, SEAM_LENS)
    m = 46
    c = K.camera(1, m, a, (7.2, -2.4, 2.6), tg, (-0.8, -3.6, 1.9), lens=SEAM_LENS)
    U.interp(c, "BEZIER")
    tgt = c.constraints[0].target
    tgt.location = (-1.2, -3.6, 1.9)
    tgt.keyframe_insert("location", frame=C.n)
    c.location = (7.0, -2.3, 2.55)
    c.keyframe_insert("location", frame=C.n)
    g.idle(m, C.n, amp=2)


def u02(C):
    sun((9, 4, 11))
    street(seed=3, cars=((-12, 1),))
    g = P.char("busguy", (0, -4.6, Z), 120, U.BUSGUY, face="happy")
    ph = U.phone((0, 0, 0))
    g.hold(ph["root"], "R")
    g.wave(1, C.n, arm="L")
    g.key(1, armR=-20, armRz=0)
    fh = C.w("hundred")
    for f in range(fh, C.n + 1, 8):
        g.key(f, hipz=0.18)
        g.key(f + 4, hipz=0.0)
    b = U.bus(-26, -1.75, rot=math.pi)
    U.drive(b, 1, C.n + 2, (-23.0, -1.75, 0), (-40.0, -1.75, 0))
    # background gag: a man slips on a banana peel ON PURPOSE and gets paid too
    fs = max(10, fh - 4)
    m = P.char("slipper", (-6.4, -5.5, Z), 90, P.CROWD[5], face="happy")
    m.walk(1, fs, (-6.4, -5.5), (-4.0, -5.5), step=6, swing=30, rot=90)
    K.box("peel", (0.32, 0.18, 0.05), (-3.7, -5.5, Z + 0.03), K.mat(K.hexc("#ffd43b"), 0.5), 0.03)
    m.root.keyframe_insert("rotation_euler", frame=fs)
    m.root.rotation_euler = (R(-85), 0, R(90))
    m.root.keyframe_insert("rotation_euler", frame=fs + 5)
    m.key(fs, z=Z)
    m.key(fs + 3, z=Z + 0.7)
    m.key(fs + 6, z=Z + 0.2)
    m.key(fs + 3, legL=-80, legR=-80, armL=150, armR=150)
    m.face_seq([(0, "happy"), (fs + 6, "wink")])
    cam = (3.6, -1.2, 2.1)
    K.camera(1, C.n, cam, (3.3, -1.5, 2.1), (0, -4.6, 1.9), (-0.2, -4.6, 1.95), lens=26)
    U.cash_pop("+$100", (0.2, -4.6, Z + 3.1), fh, cam, size=0.55)
    U.cash_pop("+$50", (-4.3, -5.5, Z + 1.9), fs + 6, cam, size=0.4)


def u03(C):
    street(seed=5)
    l = P.char("lady", (0, -4.8, Z), 180, P.LADY, face="happy")
    for f in range(1, C.n + 1, 16):
        l.key(f, armL=10, armR=10, armLz=-75, armRz=-75, headx=-14, hipz=0.0)
        l.key(f + 8, armL=20, armR=20, armLz=-82, armRz=-82, headx=-18, hipz=0.05)
    U.dark_cloud(0, -4.8, Z + 4.4, 0.55, seed=2)
    U.rain((0, -4.8, 0), 1, C.n, area=(0.9, 0.45), top=Z + 4.0, bottom=Z + 0.05, n=46)
    U.puddle(0, -4.8, 1.6, 0.9)
    # gag: a guy keeps jumping, trying to get under HER rain cloud
    j = P.char("jumper", (1.35, -5.0, Z), 205, P.CROWD[2], face="determined")
    for f in range(1, C.n + 1, 10):
        j.key(f, hipz=0.0, armL=10, armR=10, armLz=-10, armRz=-10)
        j.key(f + 5, hipz=0.65, armL=170, armR=170, armLz=-15, armRz=-15)
    walkers([(P.CROWD[0], (-7, -5.4), (-3.5, -5.4), "smile")], C.n)
    cam = (4.4, 2.6, 3.4)
    K.camera(1, C.n, cam, (3.8, 1.8, 3.2), (0, -4.8, 2.2), lens=22)
    U.cash_pop("+$500", (-1.2, -4.8, Z + 3.4), C.w("Five"), cam, size=0.6)


def u04(C):
    street(seed=6, skip=((-1, 0),))
    h = K.house(0, -9.5, rot=math.pi, seed=4, color="#ffd8a8", roof="#e8590c")
    ff = C.w("falls")
    h.keyframe_insert("rotation_euler", frame=max(1, ff - 4))
    h.keyframe_insert("scale", frame=ff)
    h.rotation_euler = (R(-7), 0, math.pi)
    h.keyframe_insert("rotation_euler", frame=ff + 4)
    h.scale = (1.05, 1.05, 0.12)
    h.keyframe_insert("scale", frame=ff + 10)
    h.rotation_euler = (R(-2), 0, math.pi)
    h.keyframe_insert("rotation_euler", frame=ff + 12)
    Q.smoke((0, -9.5, 0.8), ff + 6, ff + 40, n=14, color="#ced4da", spread=3.0, rise=2.4, seed=4)
    P.debris((0, -9.0, 1.0), ff + 8, n=24, color="#ffd8a8")
    fm = C.w("million")
    fp = C.w("party")
    for i, (x, sp, sc, fc, hc) in enumerate(((-1.4, P.CROWD[0], 1.0, "shock", "#f06595"), (0.0, P.CROWD[4], 0.75, "shock", "#4dabf7"),
                                              (1.4, P.WIFE, 1.0, "shock", "#51cf66"))):
        c = P.char(f"fam{i}", (x, -5.2, Z), 180, sp, face=fc, scale=sc)
        c.idle(1, ff, amp=3)
        c.face_seq([(0, fc), (fm, "happy")])
        for f in range(fm, fp - 4, 10):
            c.key(f, hipz=0.25, armL=165, armR=165, armLz=-20, armRz=-20)
            c.key(f + 5, hipz=0.0, armL=140, armR=140, armLz=-15, armRz=-15)
        # the party in the rubble: jump onto the flattened house at the cut
        c.key(fp - 1, y=-5.2, z=Z)
        c.key(fp, y=-8.7 + (i % 2) * 0.4, z=0.62)
        U.interp(c.root, "CONSTANT", "location")
        c.dance(fp, C.n + 2, style=i % 2, beat=10)
        K.vis(U.party_hat(c, hc), fp, None)
    before = set(bpy.data.objects.keys())
    Q.confetti((0, -8.6, 0.6), fp, C.n, n=70, area=3.0, top=5.5, seed=6)
    for nm in set(bpy.data.objects.keys()) - before:
        K.vis(bpy.data.objects[nm], fp, None)
    dl = K.point_light((0, -6.5, 4.0), "#ff6bd6", 0, 1.0)
    for f in range(fp, C.n + 1, 5):
        dl.data.energy = 600 if (f // 5) % 2 else 150
        dl.data.color = K.hexc("#ff6bd6") if (f // 10) % 2 else K.hexc("#6bd6ff")
        dl.data.keyframe_insert("energy", frame=f)
        dl.data.keyframe_insert("color", frame=f)
    cam = (5.4, 1.8, 4.2)
    c1 = K.camera(1, fp, cam, (4.8, 1.0, 3.9), (0, -7.0, 2.4), lens=20)
    c2 = K.camera(fp, C.n, (2.0, -3.6, 2.9), (1.7, -4.0, 2.8), (0, -8.6, 2.2), (0, -8.8, 2.3), lens=24)
    cams((1, c1), (fp, c2))
    U.cash_pop("+$1,000,000", (0.3, -4.6, Z + 3.7), fm, cam, size=0.85, f_end=fp)


def u05(C):
    cs, balc, pc = rich_hill()
    for i, (x, y, sp) in enumerate(((-4, -2, U.RICH), (3.5, -1.5, P.CROWD[6]))):
        c = P.char(f"rich{i}", (x, y, 0.04), 180, sp, face="smile")
        c.sunglasses()
        c.idle(1, C.n, amp=3)
    K.camera(1, C.n, (-10.0, 13.0, 4.2), (7.0, 12.0, 3.8), (-14.0, -18.0, 6.5), (10.0, -12.0, 4.0), lens=22)


def u06(C):
    street(seed=7)
    U.dark_cloud(0, -4.8, 7.5, 1.0, seed=5, color="#495057")
    n = P.char("neigh", (0, -4.8, Z), 180, U.NEIGHBOR, face="smile")
    hits = [C.w("hit"), C.w("lightning"), C.w("four"), C.w("times")]
    hits = sorted(set(hits))
    U.bolt((0.3, -4.8, 12.0), (0.0, -4.8, Z + 2.6), hits, seed=3)
    n.face_seq([(0, "smile")] + [(f, "shock") for f in hits[:1]])
    for f in hits:
        n.key(f - 1, hipz=0.0, armL=0, armR=0, armLz=4, armRz=4)
        n.key(f, hipz=0.35, armL=0, armR=0, armLz=-70, armRz=-70)
        n.key(f + 4, hipz=0.0, armL=0, armR=0, armLz=-30, armRz=-30)
    glow_from = hits[-1]
    hair = [o for o in n.neck.children_recursive if o.type == "MESH" and "_head" not in o.name and "_face" not in o.name]
    gm = K.mat(K.hexc("#ffe066"), 0.3, emit=3.0)
    for o in hair:
        dup = o.copy()
        dup.data = o.data.copy()
        dup.data.materials.clear()
        dup.data.materials.append(gm)
        K.link(dup)
        dup.parent = o.parent
        dup.scale = tuple(v * 1.04 for v in o.scale)
        K.vis(dup, glow_from, None)
    U.sparkles((0, -4.8, Z + 2.9), glow_from, C.n, n=8, area=(0.6, 0.3, 0.4), color="#fff3a0")
    K.camera(1, C.n, (1.2, -1.3, 2.6), (1.0, -1.6, 2.6), (0, -4.8, 2.6), lens=24)


def castle_neighbor(n_frames, night=False):
    if night:
        K.NIGHT = True
        K.world("night"); K.ground()
        U.hill(-14, -20, 13, 11, 5, color="#2f6b3a")
        U.castle(-14, -20, 2.9, 1.0, rot=math.pi)
        K.NIGHT = False
        stars_south(120)
        K.moon(-22, -70, 30, 3.5)
        K.point_light((-13.0, -15.5, 11.6), "#9db8ff", 300, 1.0)
    else:
        rich_hill()
    nb = P.char("neigh", (BALC[0], BALC[1] + 0.2, BALC[2]), 180, U.NEIGHBOR, face="happy")
    return nb


def u07(C):
    nb = castle_neighbor(C.n)
    nb.wave(1, C.n, arm="R")
    K.camera(1, C.n, (-8.5, 4.0, 2.4), (-9.5, 3.0, 2.8), (-14, -19, 6.5), (-14, -19, 7.0), lens=24)


def u08(C):
    nb = castle_neighbor(C.n, night=True)
    glow_hair(nb, "#ffe066", 5.0)
    K.point_light((BALC[0], BALC[1] + 0.6, BALC[2] + 3.2), "#ffe066", 260, 0.6)
    U.sparkles((BALC[0], BALC[1] + 0.2, BALC[2] + 2.9), 1, C.n, n=10, area=(0.7, 0.3, 0.5), color="#fff3a0")
    fr = C.w("reading")
    nb.idle(1, fr - 1, amp=2)
    nb.key(1, headtilt=-6)
    nb.key(fr, armL=-72, armR=-72, armLz=16, armRz=16, headx=22, headtilt=0)
    fz = face_z(BALC[2])
    bk = K.empty("book", (BALC[0], BALC[1] + 0.95, fz - 0.62))
    cm = K.mat(K.hexc("#c92a2a"), 0.5)
    pm = K.mat(K.hexc("#fff9db"), 0.6, emit=0.4)
    for sx in (-1, 1):
        K.box("cover", (0.36, 0.03, 0.5), (sx * 0.17, 0, 0), cm, 0.01, bk).rotation_euler = (0, 0, R(-sx * 20))
        K.box("page", (0.33, 0.03, 0.46), (sx * 0.16, -0.025, 0), pm, 0.005, bk).rotation_euler = (0, 0, R(-sx * 20))
    K.vis(bk, fr, None)
    c1 = K.camera(1, fr, (BALC[0] + 0.5, BALC[1] + 3.0, fz + 0.2), (BALC[0] + 0.4, BALC[1] + 2.6, fz + 0.15),
                  (BALC[0], BALC[1] + 0.2, fz + 0.05), lens=35, dof=2.8)
    c2 = K.camera(fr, C.n, (BALC[0] + 0.9, BALC[1] + 3.5, fz + 0.05), (BALC[0] + 0.8, BALC[1] + 3.2, fz),
                  (BALC[0], BALC[1] + 0.5, fz - 0.3), lens=32, dof=3.5)
    cams((1, c1), (fr, c2))


def pool_scene(n, heli_f=None, wet=False):
    rich_hill()
    rm = P.char("rich", (POOL[0] + 4.3, POOL[1] + 2.0, 0.16), 200, U.RICH, face="smile")
    rm.sunglasses()
    gold = K.mat(K.hexc("#fab005"), 0.3, metal=0.7)
    for k in range(5):
        K.prim("ico", "chain", (-0.2 + k * 0.1, -0.25, 0.8 - abs(k - 2) * 0.06), (0.05,) * 3, gold, rm.hip, subdivisions=1)
    return rm


def u09(C):
    rm = pool_scene(C.n)
    rm.key(1, armL=0, armR=0, armLz=-25, armRz=-25)
    rm.idle(1, C.n, amp=2)
    h, rot_, tr = U.helicopter((POOL[0], POOL[1], 11.0), rot=R(20))
    U.spin(rot_, 1, C.n + 2, speed=40)
    U.spin(tr, 1, C.n + 2, axis=1, speed=60)
    h.keyframe_insert("location", frame=1)
    h.location = (POOL[0], POOL[1], 9.5)
    h.keyframe_insert("location", frame=C.n + 2)
    K.camera(1, C.n, (21.0, 6.5, 3.6), (20.0, 5.6, 3.4), (12.0, -9.0, 4.2), (12.0, -9.5, 4.6), lens=20)


def u10(C):
    rm = pool_scene(C.n)
    fp = C.w("pool")
    rm.face_seq([(0, "smile"), (fp, "shock")])
    h, rot_, tr = U.helicopter((POOL[0], POOL[1], 9.5), rot=R(20))
    U.spin(rot_, 1, C.n + 2, speed=40)
    U.spin(tr, 1, C.n + 2, axis=1, speed=60)
    h.keyframe_insert("location", frame=1)
    h.location = (POOL[0], POOL[1], 0.3)
    h.keyframe_insert("location", frame=fp)
    h.keyframe_insert("rotation_euler", frame=fp)
    h.location = (POOL[0], POOL[1], -0.9)
    h.rotation_euler = (R(8), R(-14), R(20))
    h.keyframe_insert("location", frame=fp + 14)
    h.keyframe_insert("rotation_euler", frame=fp + 14)
    U.splash((POOL[0], POOL[1], 0.3), fp, n=60, height=5.0, spread=4.0)
    rm.shock(fp)
    K.camera(1, C.n, (20.5, 5.0, 3.4), (20.0, 4.5, 3.2), (12.0, -8.0, 3.0), (12.0, -8.0, 2.2), lens=22)
    K.shake(bpy.context.scene.camera, fp, fp + 10, 0.06)


def u11(C):
    rm = pool_scene(C.n, wet=True)
    fb = C.w("bought")
    fc = C.w("case")
    rm.face_seq([(0, "happy"), (fc, "wink")])
    rm.key(1, armL=150, armR=150, armLz=-20, armRz=-20)
    rm.key(fb, armL=150, armR=150, armLz=-20, armRz=-20)
    rm.key(fc + 2, armL=-10, armR=-10, armLz=-12, armRz=-12)
    U.swim_ring(rm, fc)
    h, rot_, tr = U.helicopter((POOL[0] - 0.5, POOL[1], -0.9), rot=R(20))
    h.rotation_euler = (R(8), R(-14), R(20))
    h2, r2, t2 = U.helicopter((POOL[0] - 2.5, POOL[1] + 0.5, 15.0), rot=R(-30), color="#fab005")
    U.spin(r2, 1, C.n + 2, speed=40)
    U.spin(t2, 1, C.n + 2, axis=1, speed=60)
    h2.keyframe_insert("location", frame=fb)
    h2.location = (POOL[0] - 2.5, POOL[1] + 0.5, 6.0)
    h2.keyframe_insert("location", frame=fb + 34)
    P.money_rain((POOL[0] + 4.7, POOL[1] + 0.6, 0.2), 1, C.n, n=36, area=1.6, top=3.4, seed=3)
    root = rm.root.location
    d = (math.sin(R(200)), -math.cos(R(200)))
    fz = face_z(0.16)
    cam = (root.x + d[0] * 2.3 + 0.3, root.y + d[1] * 2.3, fz + 0.1)
    c1 = K.camera(1, fb, cam, (cam[0] + 0.1, cam[1] - 0.2, cam[2]), (root.x, root.y, fz - 0.15), lens=32, dof=2.8)
    c2 = K.camera(fb, fc, (23.0, 3.5, 2.6), (22.4, 3.0, 2.7), (14.0, -6.0, 3.6), (14.0, -6.0, 3.9), lens=22)
    cam3 = (root.x + d[0] * 3.0 + 0.3, root.y + d[1] * 3.0, fz - 0.3)
    c3 = K.camera(fc, C.n, cam3, (cam3[0], cam3[1] + 0.2, cam3[2]), (root.x, root.y, fz - 0.6), lens=30, dof=3.0)
    cams((1, c1), (fb, c2), (fc, c3))
    U.cash_pop("+$50,000,000", (root.x + 0.1, root.y + 0.25, fz + 0.62), 2, cam, size=0.13, rise=0.05, f_end=fb)


def ruby_street(seed=8, house=True):
    street(seed=seed, skip=((-1, 0),))
    K.house(0, -9.5, rot=math.pi, seed=9, color="#ffe8cc", roof="#868e96", door="#4dabf7")


def u12(C):
    ruby_street()
    r = ruby((0, -5.0, Z), 180, face="happy")
    r.idle(1, C.n, amp=3)
    r.wave(C.w("Ruby") - 2, C.n, arm="R")
    walkers([(P.CROWD[3], (-8, -5.6), (-5.0, -5.6), "smile")], C.n)
    K.camera(1, C.n, (1.4, 3.0, 3.2), (0.4, -1.6, 2.35), (0, -6.5, 2.3), (0, -5.0, 2.2), lens=28)


def u13(C):
    ruby_street()
    r = ruby((0, -5.0, Z), 180, face="sad")
    r.key(1, headx=10, armL=0, armR=0, armLz=4, armRz=4)
    r.idle(1, C.n, amp=1)
    fz = face_z(Z)
    c = K.camera(1, 5, (0.45, -1.6, fz + 0.1), (0.35, -3.0, fz + 0.05), (0, -5.0, fz - 0.05), lens=40, dof=2.8)
    c.location = (0.3, -3.25, fz + 0.03)
    c.keyframe_insert("location", frame=C.n)


def u14(C):
    ruby_street()
    r = ruby((0, -5.0, Z), 180, face="sly")
    fu = C.w("unlucky")
    fo = C.w("once")
    r.key(1, armL=0, armR=0, armLz=-35, armRz=-35, headtilt=-8)
    r.key(fo, armL=0, armR=0, armLz=-55, armRz=-55, headtilt=10, hipz=0.04)
    U.sparkles((0, -5.0, Z + 1.7), 1, C.n, n=18, area=(1.5, 0.6, 1.2))
    for k in range(3):
        P.bird(-4 + k * 1.5, -6.5 - k, 4.0 + k * 0.5, 1, C.n, dx=6, seed=k)
    # gag: a piano falls from the sky... and misses her by an inch. She doesn't even look.
    pn = U.piano((0.95, -6.6, 18.0), rot=R(15))
    U.fall(pn, max(1, fu - 7), fu, (0.95, -6.6, 18.0), (0.95, -6.6, Z))
    pn.keyframe_insert("scale", frame=fu)
    pn.scale = (1.12, 1.12, 0.8)
    pn.keyframe_insert("scale", frame=fu + 2)
    pn.scale = (1.0, 1.0, 1.0)
    pn.keyframe_insert("scale", frame=fu + 6)
    Q.smoke((0.95, -6.6, 0.4), fu, fu + 30, n=8, color="#ced4da", spread=1.2, rise=1.5, seed=2)
    P.debris((0.95, -6.6, 0.6), fu, n=16, color="#15161a")
    cam = K.camera(1, C.n, (0.9, -1.8, 2.1), (0.7, -2.1, 2.1), (0.2, -5.0, 1.95), lens=28)
    K.shake(cam, fu, fu + 8, 0.06)


def u15(C):
    ruby_street(seed=10)
    P.bus_stop(-1.0, -5.8, rot=math.pi)
    b = U.bus(-2.0, -1.75, rot=math.pi)
    U.drive(b, 1, C.n + 2, (-2.5, -1.75, 0), (-22.0, -1.75, 0))
    r = ruby((3.5, -4.3, Z), -90, face="shock")
    r.run(1, C.n, (3.5, -4.3), (-3.5, -4.3))
    r.key(1, rot=-90)
    for f in range(1, C.n, 5):
        r.key(f, armL=150, armLz=-10)
    K.camera(1, C.n, (4.2, -0.6, 2.4), (2.6, -0.9, 2.3), (1.0, -4.6, 1.5), (-3.0, -4.2, 1.5), lens=22)


def u16(C):
    ruby_street(seed=10)
    P.bus_stop(-1.0, -5.8, rot=math.pi)
    RX = 1.5
    r = ruby((RX, -4.8, Z), 200, face="happy")
    ff = C.w("Finally")
    fh = C.w("hundred")
    r.key(1, armL=0, armR=0, armLz=4, armRz=4, hipz=0)
    r.key(ff, armL=160, armR=160, armLz=-15, armRz=-15, hipz=0.3)
    r.key(ff + 6, armL=150, armR=150, armLz=-10, armRz=-10, hipz=0.0)
    for f in range(fh, C.n + 1, 10):
        r.key(f, hipz=0.25, armL=165, armR=165)
        r.key(f + 5, hipz=0.0, armL=150, armR=150)
    fz = face_z(Z)
    d = (math.sin(R(200)), -math.cos(R(200)))
    cam = (RX + d[0] * 2.6, -4.8 + d[1] * 2.6, fz + 0.2)
    K.camera(1, C.n, cam, (cam[0], cam[1] + 0.25, cam[2] + 0.1), (RX, -4.8, fz), (RX, -4.8, fz + 0.15), lens=30, dof=3.2)
    U.cash_pop("+$100?", (RX + d[0] * 0.4, -4.8 + d[1] * 0.4, fz + 0.95), fh, cam, size=0.2, color="#fcc419", rise=0.1)


def u17(C):
    ruby_street(seed=10)
    P.bus_stop(-1.0, -5.8, rot=math.pi)
    r = ruby((-0.4, -4.3, Z), 180, face="happy")
    lm = U.limo(26.0, -1.75, rot=math.pi)
    stop = int(C.n * 0.6)
    lm.keyframe_insert("location", frame=1)
    lm.location = (0.6, -1.75, 0)
    lm.keyframe_insert("location", frame=stop)
    r.key(1, head=0)
    r.key(stop - 20, head=70)
    r.key(stop, head=0)
    r.face_seq([(0, "happy"), (stop, "shock")])
    ch = P.char("chauf", (2.2, -3.1, Z), 180, U.CHAUF, face="smile")
    K.vis(ch.root, stop + 4, None)
    ch.key(stop + 4, armR=-60, armRz=-30)
    K.camera(1, C.n, (-5.5, 4.5, 3.0), (-5.0, 4.0, 2.8), (6.0, -2.5, 1.4), (0.5, -3.2, 1.4), lens=22)


def u18(C):
    street(seed=11, span=(-35, 35))
    lm = U.limo(10.0, -1.75, rot=math.pi)
    x1 = 10.0 - 0.32 * (C.n + 1)
    U.drive(lm, 1, C.n + 1, (10.0, -1.75, 0), (x1, -1.75, 0))
    r = ruby((0, 0, 0), 0, face="sad")
    r.root.parent = lm
    r.root.location = (-0.6, 0, 0.15)
    fs = C.w("snacks")
    r.key(1, headtilt=6, armL=0, armR=0, armLz=4, armRz=4)
    r.key(fs, armR=0, armRz=4)
    r.key(fs + 5, armR=-132, armRz=-30)
    jb = U.juice_box(r.arms[1], (0.0, -0.14, -0.78))
    K.vis(jb, fs + 3, None)
    sb = U.snack_bag(lm, (-0.6 - 0.62, -0.25, 1.95))
    sb.rotation_euler = (0, 0, math.pi)
    K.vis(sb, fs, None)
    fz = 0.15 + 2.15
    rx0, rx1 = 10.0 + 0.6, x1 + 0.6
    cam0 = (rx0 + 0.35, -1.75 + 2.4, fz + 0.15)
    cam1 = (rx1 + 0.35, -1.75 + 2.4, fz + 0.15)
    c = K.camera(1, C.n + 1, cam0, cam1, (rx0, -1.75, fz), (rx1, -1.75, fz), lens=32, dof=3.0)
    lin(c)
    U.cash_pop("$0", (-0.6 - 0.42, -0.25, fz + 0.5), C.w("Zero"), cam0, size=0.26, color="#fa5252", parent=lm, zrot=0.0, rise=0.15)


def storm_set(night=True):
    street(seed=12, night=night)
    for k, (x, y, s) in enumerate(((-6, -8, 1.6), (4, -6, 1.8), (0, -14, 2.2), (-14, -12, 2.0), (12, -12, 2.0))):
        U.dark_cloud(x, y, 9 + k % 2, s, seed=k, color="#495057")


def u19(C):
    storm_set()
    r = ruby((0, -1.0, 0.04), 180, face="happy")
    for f in range(1, C.n + 1, 18):
        r.key(f, armL=10, armR=10, armLz=-80, armRz=-80, headx=-16)
        r.key(f + 9, armL=25, armR=25, armLz=-85, armRz=-85, headx=-20)
    U.bolt((-9, -16, 14), (-8, -16, 0), [14, 52], seed=2, width=0.25)
    U.rain((0, -1.0, 0), 1, C.n, area=(6, 4), top=7, bottom=0.05, n=40, period=14, seed=5)
    K.point_light((0.0, 3.0, 3.5), "#9db8ff", 900, 2.0)
    K.camera(1, C.n, (1.6, 4.4, 2.5), (1.4, 4.0, 2.45), (0, -1.0, 2.4), (0, -1.0, 2.6), lens=20)


def u20(C):
    street(seed=12)
    fr = C.w("rainbow")
    for k, (x, y, s) in enumerate(((-6, -8, 1.6), (4, -6, 1.8))):
        cl = U.dark_cloud(x, y, 9 + k, s, seed=k, color="#868e96")
        cl.keyframe_insert("location", frame=1)
        cl.location = (x + (-25 if x < 0 else 25), y, 12)
        cl.keyframe_insert("location", frame=fr)
    U.rainbow(0, -40, 24, f_on=fr, grow=14, thick=0.9)
    r = ruby((0, -1.0, 0.04), 0, face="worried")
    r.key(1, headx=-14, armL=0, armR=0, armLz=-30, armRz=-30)
    for k in range(3):
        P.bird(-6 + k * 2, -12 - k, 7.0 + k * 0.5, fr, C.n, dx=8, seed=k)
    K.camera(1, C.n, (1.2, 6.0, 1.4), (1.0, 5.4, 1.5), (0, -10, 5.5), (0, -12, 7.0), lens=20)


def u21(C):
    street(seed=12)
    U.rainbow(0, -40, 24, thick=0.9)
    r = ruby((0, -1.0, 0.04), 180, face="worried")
    r.key(1, headtilt=-8)
    r.key(C.n, headtilt=8)
    fz = face_z(0.04)
    fb = C.w("bird")
    cam = (0.3, 1.2, fz - 0.2)
    K.camera(1, C.n, cam, (0.25, 1.0, fz - 0.2), (0, -1.0, fz + 0.1), lens=36, dof=3.0)
    U.cash_pop("$0", (0.0, -0.85, fz + 0.62), 3, cam, size=0.22, color="#fa5252", rise=0.06, f_end=fb - 2)
    # gag: a little bird lands on her head and sings her a song (she is not impressed)
    bd, beak, wings = U.little_bird((-2.6, -0.6, fz + 1.7), color="#4dabf7")
    bd.rotation_euler = (0, 0, math.pi)
    land = (0.05, -1.0, fz + 0.5)
    bd.keyframe_insert("location", frame=max(1, fb - 9))
    bd.location = land
    bd.keyframe_insert("location", frame=fb)
    for f in range(max(1, fb - 9), fb + 2, 2):
        for k, w in enumerate(wings):
            w.rotation_euler = (0, R((60 if (f // 2) % 2 else -20) * (1 if k else -1)), 0)
            w.keyframe_insert("rotation_euler", frame=f)
    for k, w in enumerate(wings):
        w.rotation_euler = (0, 0, 0)
        w.keyframe_insert("rotation_euler", frame=fb + 3)
    U.sing(beak, fb + 3, C.n)
    U.notes((0.05, -1.25, fz + 0.75), fb + 4, C.n, cam)


def shop_people(face_r="happy"):
    U.lotto_shop()
    sk = P.char("shop", (0.7, 1.45, 0), -56, U.SHOP, face="smile")
    r = ruby((-1.4, -0.05, 0), 124, face=face_r)
    return sk, r


def u22(C):
    sk, r = shop_people()
    r.root.location = (-1.25, -0.45, 0)
    r.root.rotation_euler = (0, 0, R(55))
    sk.root.rotation_euler = (0, 0, R(-35))
    tk = U.ticket((0, 0, 0), rot=(R(90), 0, 0), s=0.32)
    tk.parent = r.arms[1]
    tk.location = (0, -0.22, -0.78)
    r.key(1, armR=-70, armRz=0)
    sk.key(1, armR=-40, armRz=10)
    sk.idle(1, C.n, amp=2)
    K.camera(1, C.n, (-0.3, -3.8, 2.2), (-0.2, -3.4, 2.1), (-0.4, 0.6, 1.6), lens=26)


def u23(C):
    U.lotto_shop()
    r = ruby((0, 0.0, 0), 0, face="shock")
    r.key(1, armL=-62, armR=-62, armLz=24, armRz=24)
    U.ticket((0, -0.82, 1.72), rot=(R(90), 0, 0), s=0.78)
    Q.confetti((0, -0.5, 0.2), 1, C.n, n=70, area=2.0, top=3.6, seed=4)
    fl = K.point_light((0, -1.6, 2.6), "#ffe066", 200, 0.5)
    for f in range(1, C.n + 1, 4):
        fl.data.energy = 120 if (f // 4) % 2 else 420
        fl.data.keyframe_insert("energy", frame=f)
    K.camera(1, C.n, (0.15, -2.35, 1.95), (0.1, -2.1, 1.95), (0, -0.6, 1.9), lens=30, dof=3.5)


def u24(C):
    sk, r = shop_people(face_r="sad")
    r.root.location = (-0.4, -0.6, 0)
    r.root.rotation_euler = (0, 0, 0)
    fp = 4
    r.key(1, armR=0, armRz=4, headx=0)
    r.key(fp + 4, armR=-158, armRz=-38, headx=16)
    P.money_stack(0.4, 0.55, n=5, z=1.22)
    sk.dance(1, C.n, style=0, beat=12)
    sk.root.rotation_euler = (0, 0, 0)
    sk.root.location = (1.0, 1.45, 0)
    cam = (0.4, -3.4, 2.0)
    K.camera(1, C.n, cam, (0.3, -3.1, 2.0), (-0.1, 0.2, 1.75), lens=28)
    U.cash_pop("$0", (-0.35, -0.6, 3.05), C.w("count"), cam, size=0.36, color="#fa5252", rise=0.1)


def u25(C):
    bowl = U.bathroom()
    fr = P.char("friend", (-1.05, 1.75, 0), 25, U.FRIEND, face="happy")
    fd = C.w("dropped")
    ft = C.w("toilet")
    fr.key(1, armR=-70, armRz=-10)
    ph = U.phone((-0.55, 1.15, 1.75), rot=R(25), tex="phone_pay100.png", s=0.6)
    o = ph["root"]
    o.keyframe_insert("location", frame=fd)
    o.keyframe_insert("rotation_euler", frame=fd)
    o.location = (bowl[0] - 0.05, bowl[1] - 0.1, bowl[2] + 0.1)
    o.rotation_euler = (R(160), R(40), R(25))
    o.keyframe_insert("location", frame=ft)
    o.keyframe_insert("rotation_euler", frame=ft)
    o.location = (bowl[0], bowl[1], bowl[2] - 0.5)
    o.keyframe_insert("location", frame=ft + 3)
    K.vis(o, None, ft + 3)
    fr.face_seq([(0, "happy"), (fd + 2, "shock")])
    fr.key(fd, armR=-70, armRz=-10)
    fr.key(fd + 4, armR=-40, armRz=-10, armL=-60, armLz=20)
    U.splash((bowl[0], bowl[1], bowl[2]), ft + 1, n=26, height=1.2, spread=0.6)
    K.camera(1, C.n, (-0.3, -2.6, 2.5), (-0.4, -2.3, 2.45), (-0.4, 2.0, 1.25), lens=24)


def u26(C):
    U.bathroom()
    fr = P.char("friend", (0, 1.3, 0), 0, U.FRIEND, face="happy")
    fr.key(1, armR=-150, armRz=18, armL=0, armLz=-20)
    ph = U.phone((-0.45, 0.65, 2.05), rot=R(8), tex="phone_10k.png", s=0.85)
    m = K.mat(K.hexc("#74c0fc"), 0.1, emit=0.6)
    for k in range(6):
        d = K.prim("sphere", "drip", (-0.45 + (k - 2.5) * 0.08, 0.62, 1.7), (0.03, 0.03, 0.05), m, segments=8, ring_count=6)
        st = 1 + k * 7
        d.keyframe_insert("location", frame=st)
        d.location = (d.location.x, 0.62, 0.2)
        d.keyframe_insert("location", frame=st + 14)
        K.vis(d, st, st + 14)
    U.sparkles((-0.1, 0.8, 2.1), 1, C.n, n=10, area=(0.7, 0.3, 0.6))
    for f in range(1, C.n + 1, 12):
        fr.key(f, hipz=0.05)
        fr.key(f + 6, hipz=0.0)
    K.camera(1, C.n, (-0.05, -1.25, 2.1), (-0.1, -1.05, 2.1), (-0.2, 0.9, 2.05), lens=30, dof=3.5)


def u27(C):
    ruby_street(seed=13)
    pn = U.Pony("pony", (-9.0, -1.4, 0), rot=R(90), color="#f4a261", mane="#e64980")
    U.pony_bling(pn)
    pn.trot(1, C.n + 2, step=5)
    U.drive(pn.root, 1, C.n + 2, (-9.0, -1.4, 0), (5.0, -1.4, 0))
    fr = P.char("friend", (0, 0, 0), 0, U.FRIEND, face="happy")
    fr.root.parent = pn.body
    fr.root.location = (0, 0.1, -0.15)
    fr.key(1, hipz=-0.27, legL=-30, legR=-30, armL=150, armLz=-10, armR=-50)
    fr.wave(1, C.n, arm="L")
    r = ruby((2.4, -4.8, Z), 180, face="shock")
    r.key(1, head=-60)
    r.key(C.n, head=40)
    fq = C.w("richer")
    px = lambda f: -9.0 + 14.0 * (f - 1) / (C.n + 1)
    c1 = K.camera(1, fq, (-1.5, 7.0, 3.0), (-1.0, 6.6, 3.0), (-5.0, -2.4, 1.7), (1.0, -2.6, 1.7), lens=22)
    c2 = K.camera(fq, C.n, (px(fq) + 2.7, 1.0, 2.35), (px(C.n) + 2.7, 1.0, 2.35), (px(fq) + 1.15, -1.4, 2.05),
                  (px(C.n) + 1.15, -1.4, 2.05), lens=30, dof=3.0)
    lin(c2)
    cams((1, c1), (fq, c2))


def u28(C):
    street(seed=14, skip=((-1, -7), (-1, 0), (-1, 7)))
    U.bad_luck_office(0, -12.0, rot=math.pi)
    K.cat("blackcat", (-2.4, -11.4, 0), rot=R(180), color="#212529", face="happy", scale=0.6)
    for x in (-3.5, 3.5):
        K.bush(x, -11.0, 0.9)
    K.box("opath", (2.0, 5.5, 0.03), (0, -8.8, 0.015), K.mat(K.hexc("#d9d2c5"), 0.8), 0.01)
    r = ruby((-3.0, -4.6, Z), 160, face="determined")
    m = int(C.n * 0.35)
    r.walk(1, m, (-3.0, -4.6), (-0.2, -6.2), step=8, swing=26)
    r.walk(m, C.n, (-0.2, -6.2), (0.0, -10.6), step=8, swing=26)
    K.camera(1, C.n, (6.0, 3.0, 3.4), (5.0, 2.0, 3.6), (0, -9.5, 3.0), (0, -10.5, 3.6), lens=20)


def u29(C):
    sc = U.office_interior()
    ck = P.char("clerk", (0.9, 1.5, 0), -20, U.CLERK, face="smile")
    ck.key(1, armL=-50, armR=-50, armLz=20, armRz=20)
    r = ruby((-1.0, -0.5, 0), 20, face="nervous")
    fz = face_z(0)
    fx = -1.0 + math.sin(R(20)) * 0.36
    fy = -0.5 - math.cos(R(20)) * 0.36
    sc.location = (-0.35, 0.35, 2.05)
    sc.rotation_euler = (0, 0, R(55))
    U.laser_sweep(None, 4, C.n, fz - 0.3, fz + 0.32, x=fx, y=fy, w=0.85)
    fl = C.w("laughed")
    ck.face_seq([(0, "smile"), (fl, "happy")])
    for f in range(fl, C.n + 1, 4):
        ck.key(f, headtilt=8 if (f // 4) % 2 else -8, hipz=0.03 if (f // 4) % 2 else 0)
    K.camera(1, C.n, (-0.5, -3.9, 2.25), (-0.45, -3.5, 2.2), (-0.2, 0.3, 1.9), lens=26)


def u30(C):
    U.office_interior()
    ck = P.char("clerk", (0.9, 1.5, 0), -20, U.CLERK, face="happy")
    fn = C.w("Next")
    for f in range(1, fn, 4):
        s = 1 if (f // 4) % 2 else -1
        ck.key(f, headtilt=9 * s, hipz=0.04 if s > 0 else 0, armL=-80 + 6 * s, armR=-30, armLz=30, armRz=10, headx=-8)
    ck.key(fn, armR=-85, armRz=-62, armL=-20, armLz=10, headtilt=0, headx=0, hipz=0)
    ck.face_seq([(0, "happy"), (fn, "sly")])
    fz = face_z(0)
    cam = (-1.25, -1.15, 2.05)
    K.camera(1, C.n, cam, (-1.15, -0.95, 2.05), (-0.2, 1.1, fz - 0.3), lens=27, dof=5.0)
    U.cash_pop("REJECTED", (-0.5, 0.1, 2.3), fn, cam, size=0.16, color="#e03131", rise=0.02)


def u31(C):
    ruby_street(seed=15)
    P.bus_stop(-1.0, -5.8, rot=math.pi)
    r = ruby((1.7, -4.6, Z), 180, face="determined")
    r.key(1, headx=4, armL=0, armR=0, armLz=-8, armRz=-8)
    r.key(C.n, headx=0)
    fz = face_z(Z)
    K.camera(1, C.n, (1.95, -2.4, fz + 0.05), (1.9, -2.75, fz + 0.03), (1.7, -4.6, fz - 0.02), lens=42, dof=2.8)


def old_bus_shake(b, f0, f1, base, amp=1.4):
    for f in range(f0, f1 + 1, 2):
        b.rotation_euler = (R(amp if (f // 2) % 2 else -amp), 0, base)
        b.keyframe_insert("rotation_euler", frame=f)


def u32(C):
    ruby_street(seed=15)
    P.bus_stop(3.0, -5.3, rot=math.pi)
    b = U.bus(-20.0, -1.75, rot=0.0, kind="old")
    stop = int(C.n * 0.42)
    b.keyframe_insert("location", frame=1)
    b.location = (0.0, -1.75, 0)
    b.keyframe_insert("location", frame=stop)
    old_bus_shake(b, 1, C.n, 0.0)
    for k in range(6):
        Q.smoke((-4.6, -0.95, 0.6), 1 + k * 16, C.n + 20, n=3, color="#495057", spread=0.4, rise=1.6, seed=k)
    r = ruby((3.2, -4.7, Z), 180, face="determined")
    fw = stop + 12
    r.key(1, rot=180)
    r.walk(fw, fw + 24, (3.2, -4.7), (3.2, -3.3), step=8, swing=24, rot=0)
    K.vis(r.root, None, fw + 26)
    K.camera(1, C.n, (-7.0, 5.5, 3.8), (-6.0, 5.0, 3.5), (-3.0, -2.5, 1.8), (1.5, -2.5, 1.8), lens=20)


def bus_stopped(n, smoking_until=None, ruby_face="happy", ruby_seq=None):
    sun(SOUTH)
    K.world("day")
    sun()
    K.ground()
    K.neighborhood(seed=16, span=(-21, 21), skip=set())
    b = U.bus(0.0, -1.75, rot=0.0, kind="old")
    old_bus_shake(b, 1, n if smoking_until is None else smoking_until, 0.0, amp=1.0)
    end = n + 30 if smoking_until is None else smoking_until
    Q.smoke((4.7, -1.75, 1.9), 1, end, n=max(4, (end - 1) // 5), color="#343a40", spread=0.6, rise=2.6, seed=3)
    r = ruby((1.38, -1.75 - 1.25 - 0.32, 0.12), 0, face=ruby_face)
    if ruby_seq:
        r.face_seq(ruby_seq)
    return b, r


def u33(C):
    b, r = bus_stopped(C.n)
    r.key(1, armR=0, armRz=4, armL=0)
    K.camera(1, C.n, (8.8, -4.4, 2.4), (8.4, -4.2, 2.35), (3.4, -1.9, 1.9), lens=24)


def u34(C):
    b, r = bus_stopped(C.n, ruby_face="happy")
    fy = C.w("Yes")
    for f in range(fy, C.n + 1, 8):
        r.key(f, armR=165, armRz=-10)
        r.key(f + 4, armR=140, armRz=-5)
    fz = 0.12 + 2.15
    K.camera(1, C.n, (2.1, -5.4, fz + 0.1), (2.0, -5.15, fz + 0.08), (1.38, -3.32, fz), lens=34, dof=3.0)


def u35(C):
    ff = C.w("seconds")
    b, r = bus_stopped(C.n, smoking_until=ff, ruby_face="happy", ruby_seq=[(0, "happy"), (ff + 4, "sad")])
    U.bush_big(8.0, -5.6, 1.0)
    mc = P.char("mech", (8.0, -5.6, Z), 300, U.MECH, face="determined")
    fj = C.w("jumped")
    mc.key(1, x=8.0, y=-5.6, z=-1.6, rot=300)
    mc.key(fj, x=8.0, y=-5.6, z=-1.6)
    mc.key(fj + 6, x=7.0, y=-4.0, z=1.6)
    mc.key(fj + 12, x=5.6, y=-2.6, z=0.04, rot=270)
    w = U.wrench(mc.arms[1], (0, -0.15, -0.8))
    f = fj + 12
    while f < ff:
        mc.key(f, armR=-110, armL=-60, armLz=20, hipz=0.0)
        mc.key(f + 2, armR=-40, armL=-90, armLz=20, hipz=0.05)
        f += 4
    mc.key(ff, armR=160, armRz=-10, armL=0, hipz=0.0)
    mc.face_seq([(0, "determined"), (ff, "happy"), (C.w("Why"), "smile")])
    U.leaves_on(mc)
    fw = C.w("Why")
    mc.key(fw - 1, armR=160, armRz=-10, armL=0, armLz=4, headtilt=0)
    mc.key(fw, rot=57)
    mc.key(fw + 4, armL=0, armR=0, armLz=-62, armRz=-62, headtilt=12)
    sp = K.empty("spd", (5.6, -2.6, 1.4))
    Q.speed_lines(sp, fj + 12, ff, n=8, seed=2)
    fw = C.w("Why")
    c1 = K.camera(1, fw, (12.0, -3.2, 2.9), (11.4, -3.3, 2.8), (5.2, -3.4, 1.5), lens=22)
    c2 = K.camera(fw, C.n, (7.9, -4.3, 2.3), (7.7, -4.15, 2.3), (5.6, -2.6, 2.05), lens=32, dof=3.0)
    cams((1, c1), (fw, c2))


def u36(C):
    U.bedroom_night()
    r = ruby((-1.6, 0.05, 0.22), 0, face="sad")
    Q.sit(r, 1, hipz=-0.27, legs=-65)
    r.key(1, headx=16, armL=-40, armR=-40, armLz=32, armRz=32)
    r.key(C.n, headx=20, armL=-42, armR=-42, armLz=32, armRz=32)
    U.phone((-0.55, 0.9, 0.93), rot=R(15), tex="phone_zero.png", s=0.6, tilt=-90, glow=0.05)
    K.point_light((-1.2, -1.6, 2.4), "#b8c8ff", 160, 1.2)
    fz = face_z(0.22, -0.27)
    K.camera(1, C.n, (-0.9, -3.6, 2.15), (-1.35, -1.55, fz), (-1.6, 0.0, fz - 0.25), (-1.6, 0.0, fz - 0.05), lens=30, dof=4.0)


def u37(C):
    U.bedroom_night()
    r = ruby((-1.6, 0.05, 0.22), 0, face="sad")
    Q.sit(r, 1, hipz=-0.27, legs=-65)
    ph = U.phone((-0.55, 0.9, 0.93), rot=R(15), tex="phone_msg.png", s=0.6, tilt=-90)
    fb = C.w("buzzed")
    scr = ph["screen"]
    K.vis(scr, fb, None)
    dark = K.prim("plane", "dark", (0, -0.026, 0), (U.PH_SW / 2, U.PH_SH / 2, 1), K.mat(K.hexc("#050505"), 0.3), ph["root"],
                  rot=(R(90), 0, 0), size=2)
    K.vis(dark, None, fb)
    U.buzz(ph["root"], fb, C.n, amp=0.015)
    gl = K.point_light((-0.55, 0.9, 1.35), "#7cc4ff", 0, 0.4)
    gl.data.keyframe_insert("energy", frame=fb - 1)
    gl.data.energy = 60
    gl.data.keyframe_insert("energy", frame=fb)
    K.camera(1, C.n, (-0.3, -0.3, 1.75), (-0.32, -0.15, 1.65), (-0.55, 0.9, 0.95), lens=30, dof=3.0)


def u38(C):
    U.bedroom_night()
    r = ruby((-1.6, 0.05, 0.22), 0, face="shock")
    Q.sit(r, 1, hipz=-0.27, legs=-65)
    r.key(1, armL=-75, armR=-75, armLz=26, armRz=26, headx=10)
    ph = U.phone((-1.6, -0.78, 1.55), rot=0.0, tex="phone_msg.png", s=1.0, tilt=-6)
    K.point_light((-1.6, -0.55, 1.9), "#7cc4ff", 80, 0.3)
    K.camera(1, C.n, (-1.6, -2.15, 1.95), (-1.6, -1.95, 1.85), (-1.6, -0.6, 1.72), (-1.6, -0.6, 1.62), lens=30, dof=5.0)


def u39(C):
    U.bedroom_night()
    r = ruby((-1.6, 0.05, 0.22), 0, face="shock")
    Q.sit(r, 1, hipz=-0.27, legs=-65)
    r.key(1, armL=-75, armR=-75, armLz=26, armRz=26, headx=-4)
    U.phone((-1.6, -0.78, 1.55), rot=0.0, tex="phone_msg.png", s=1.0, tilt=-6)
    K.point_light((-1.6, -0.9, 1.9), "#7cc4ff", 160, 0.3)
    fz = face_z(0.22, -0.27)
    c = K.camera(1, 4, (-1.15, -2.8, fz + 0.15), (-1.25, -1.9, fz + 0.1), (-1.6, 0.0, fz), lens=34, dof=3.0)
    c.location = (-1.3, -1.6, fz + 0.08)
    c.keyframe_insert("location", frame=C.n)
    K.shake(c, 4, 12, 0.03)


def u40(C):
    street(seed=8, skip=((-1, 0),), night=True)
    K.NIGHT = True
    K.house(0, -9.5, rot=math.pi, seed=9, color="#ffe8cc", roof="#868e96", door="#4dabf7")
    K.NIGHT = False
    U.money_fountain((-1.3, -10.0, 5.2), 1, C.n + 10, n=90, spread=7, height=7)
    U.money_fountain((0.0, -7.2, 1.2), 4, C.n + 10, n=50, spread=5, height=4, seed=7)
    cam = (2.6, -1.2, 2.6)
    K.point_light((0, -4.0, 6.0), "#ffe9a8", 1500, 2.0)
    K.camera(1, C.n, cam, (2.3, -1.6, 2.7), (-0.4, -9.0, 4.6), (-0.4, -9.0, 5.2), lens=20)
    K.shake(bpy.context.scene.camera, 1, C.n, 0.05)
    U.cash_pop("+$1,000,000,000", (-0.4, -6.5, 7.4), 3, cam, size=0.62, color="#fcc419", rise=0.2)


def bank_set():
    street(seed=17, skip=((-1, -7), (-1, 0), (-1, 7)))
    bk, sh, top = U.bank(0, -12.0, rot=math.pi, steps=6)
    return sh


def u41(C):
    bank_set()
    r = ruby((-3.5, -4.6, Z), 160, face="happy")
    r.run(1, C.n + 4, (-3.5, -4.6), (0.0, -8.0))
    K.camera(1, C.n, (4.8, 2.6, 3.2), (4.3, 2.0, 3.0), (-0.5, -8.0, 2.6), (0, -9.5, 3.0), lens=20)


def step_z(y):
    """Top of the bank step under world y (steps rise toward -y)."""
    i = int(round((-8.5 - y) / 0.6))
    i = max(-1, min(5, i))
    return (i + 1) * 0.22 if i >= 0 else 0.0


def u42(C):
    sun((9, 6, 11))
    bank_set()
    sun()
    r = ruby((0, -7.6, 0.04), 0, face="happy")
    ft = int(C.n * 0.35)
    ys = [-7.6, -8.2, -8.8]
    for k, y in enumerate(ys):
        f = 1 + k * (ft // len(ys))
        r.key(f, y=y, z=step_z(y))
        s = 1 if k % 2 == 0 else -1
        r.key(f, armL=50 * s, armR=-50 * s, legL=-45 * s, legR=45 * s)
    r.key(ft, y=-9.0, z=step_z(-9.0), legL=-10, legR=30)
    r.face_seq([(0, "happy"), (ft, "shock")])
    U.dizzy_stars(r, ft + 7, C.n)
    rt = r.root
    rt.rotation_euler = (0, 0, 0)
    rt.keyframe_insert("rotation_euler", frame=ft)
    rt.rotation_euler = (R(68), 0, 0)
    rt.keyframe_insert("rotation_euler", frame=ft + 7)
    r.key(ft + 7, y=-9.2, z=step_z(-9.2) + 0.2, armL=150, armR=150, armLz=-20, armRz=-20, legL=10, legR=10)
    ph = U.phone((0, 0, 0), s=0.6)
    r.hold(ph["root"], "R")
    K.camera(1, C.n, (7.4, -9.0, 2.3), (7.2, -9.4, 2.2), (0, -9.0, 1.4), (0, -10.0, 1.0), lens=24)
    K.shake(bpy.context.scene.camera, ft + 7, ft + 14, 0.05)


def ruby_on_steps(n):
    bank_set()
    r = ruby((0.0, -9.6, 0.06), 180, face="sly")
    Q.sit(r, 1, hipz=-0.27, legs=-70)
    r.key(1, armR=-95, armRz=0, armL=-30, armLz=10, headtilt=-6, headx=-4)
    ph = U.phone((-0.5, -8.74, 1.62), rot=math.pi, tex="phone_pay100.png")
    m = K.mat(K.hexc("#ff8787"), 0.5)
    K.box("bandaid", (0.18, 0.02, 0.06), (0.14, -0.31, 0.5), m, 0.01, r.neck).rotation_euler = (0, R(30), 0)
    return r, ph


def u43(C):
    r, ph = ruby_on_steps(C.n)
    U.dizzy_stars(r, 1, C.n)
    b, tg = U.phone_pose(ph, SEAM_FILL, SEAM_LENS)
    K.camera(1, C.n, (1.1, -4.6, 2.5), b, (-0.3, -9.2, 1.65), tg, lens=SEAM_LENS)


# ===================================================================== main
if __name__ == "__main__":
    sid = sys.argv[1]
    C = Ctx(sid)
    s = K.reset(samples=6)
    globals()[sid](C)
    for cu in bpy.data.curves:          # every 3D sign/caption in bold (default font draws "1" like "I")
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
