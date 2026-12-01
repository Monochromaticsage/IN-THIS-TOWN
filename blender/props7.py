"""Props and sets for video 7 (everybody goes out partying except me): basketball, hoops, courts, the old gym,
the championship arena, the party street, the DJ booth, the mascot with abs, dogs in party hats."""
import math, os, random
import kit as K
import props as P
import props2 as Q
import props3 as U
import props5 as S
import props6 as H
from kit import box, prim, empty, mat, hexc, text, vis, bpy

R = math.radians
TEX = K.TEX

# our team (PARTY ANIMALS, purple) and the champions (GOLDVALE, gold)
TEAM = [dict(shirt="#7048e8", pants="#7048e8", hair=h, hair_color=hc, shoes="#ffffff", hoodie=False)
        for h, hc in (("boy", "#3b2314"), ("curly", "#2b1a10"), ("cap", "#3b2314"), ("ponytail", "#1b1b1b"), ("boy", "#e8a33d"))]
GOLD = [dict(shirt="#fcc419", pants="#fcc419", hair=h, hair_color=hc, shoes="#212529", hoodie=False)
        for h, hc in (("bald", "#adb5bd"), ("boy", "#1b1b1b"), ("curly", "#2b1a10"), ("ponytail", "#7a3b12"), ("cap", "#1b1b1b"))]
COACH = dict(shirt="#1c7ed6", pants="#1c7ed6", hair="bald", hair_color="#adb5bd", shoes="#ffffff", hoodie=True)
DJ = dict(shirt="#212529", pants="#343a40", hair="cap", hair_color="#e64980", shoes="#ffffff", hoodie=True)
JANITOR = dict(shirt="#5c940d", pants="#495057", hair="cap", hair_color="#868e96", shoes="#343a40", hoodie=False)
RUBY_KIT = dict(shirt="#ff5d8f", pants="#5a4fcf", hair="girl", hair_color="#5a2e14")


def jersey(c, num, color="#ffffff"):
    """Number on the back and front of a jersey."""
    m = mat(hexc(color), 0.5)
    t = text(str(num), (0, -0.235, 0.45), 0.34, m, parent=c.hip, extrude=0.005)
    t2 = text(str(num), (0, 0.235, 0.45), 0.34, m, parent=c.hip, extrude=0.005)
    t2.rotation_euler = (R(90), 0, R(180))
    return t


def whistle(c):
    box(c.name + "_wcord", (0.5, 0.48, 0.03), (0, 0, 0.86), mat(hexc("#e03131"), 0.5), 0.01, c.hip)
    box(c.name + "_whis", (0.12, 0.08, 0.08), (0.05, -0.27, 0.62), mat(hexc("#ced4da"), 0.3, metal=0.7), 0.02, c.hip)


def captain_band(c, color="#ffd43b"):
    box(c.name + "_cband", (0.46, 0.46, 0.14), (0, 0, -0.14), mat(hexc(color), 0.5), 0.02, c.arms[0])


def scarf(c, color="#e03131"):
    m = mat(hexc(color), 0.7)
    box(c.name + "_scarf", (0.78, 0.66, 0.18), (0, 0, 0.9), m, 0.06, c.hip)
    box(c.name + "_scarft", (0.18, 0.08, 0.5), (0.2, -0.33, 0.62), m, 0.03, c.hip)


def beanie(c, color="#e03131"):
    m = mat(hexc(color), 0.7)
    box(c.name + "_bean", (0.72, 0.66, 0.3), (0, 0, 0.68), m, 0.1, c.neck)
    prim("ico", c.name + "_beanb", (0, 0, 0.88), (0.1,) * 3, mat(hexc("#ffffff"), 0.8), c.neck, subdivisions=1)


def abs_pack(c, color="#e6a700"):
    m = mat(hexc(color), 0.5)
    for i in range(3):
        for sx in (-0.11, 0.11):
            box(c.name + "_ab", (0.18, 0.06, 0.17), (sx, -0.24, 0.2 + i * 0.2), m, 0.04, c.hip)
    for sx in (-0.2, 0.2):
        box(c.name + "_pec", (0.34, 0.06, 0.2), (sx, -0.24, 0.74), m, 0.05, c.hip)


def eagle_head(c):
    """Mascot head over the character's own head: big gold ball, orange beak, googly eyes."""
    hm = mat(hexc("#fcc419"), 0.5)
    r = empty(c.name + "_ehead", (0, 0, 0.34), c.neck)
    prim("sphere", c.name + "_eh", (0, 0, 0.05), (0.58, 0.55, 0.55), hm, r, segments=20, ring_count=12)
    prim("cone", c.name + "_ebk", (0, -0.62, -0.02), (0.16, 0.16, 0.34), mat(hexc("#f76707"), 0.4), r,
         rot=(R(90), 0, 0), vertices=12)
    for sx in (-0.2, 0.2):
        prim("sphere", c.name + "_eye", (sx, -0.46, 0.2), (0.14,) * 3, mat(hexc("#ffffff"), 0.3), r, segments=12, ring_count=8)
        prim("sphere", c.name + "_pup", (sx, -0.58, 0.2), (0.06,) * 3, mat(hexc("#111111"), 0.3), r, segments=10, ring_count=6)
    for sx in (-0.14, 0.0, 0.14):
        f = box(c.name + "_crest", (0.08, 0.3, 0.3), (sx, 0.05, 0.62), mat(hexc("#e8590c"), 0.5), 0.03, r)
        f.rotation_euler = (R(-20), 0, 0)
    c.head.hide_render = True
    for o in c._faces.values():
        o.hide_render = True
    return r


def mascot(name, loc, rot=0):
    c = P.char(name, loc, rot, dict(shirt="#fcc419", pants="#fcc419", hair="bald", hair_color="#fcc419",
                                    skin="#fcc419", shoes="#f76707", hoodie=False), face="happy")
    abs_pack(c)
    H.muscles(c)
    eagle_head(c)
    return c


def zzz(c, f0, f1, cam, every=14, rise=1.2, z=0.9):
    """Z letters drifting up from a sleeper's head (parented to the neck)."""
    m = mat(hexc("#4dabf7"), 0.4, emit=1.2)
    k = 0
    for f in range(f0, f1, every):
        t = text("Z", (0.3, 0, z), 0.22 + 0.06 * (k % 3), m, parent=c.neck, extrude=0.02)
        t.rotation_euler = (R(90), 0, U.face_to(c.root.location, cam) - c.root.rotation_euler.z)
        t.keyframe_insert("location", frame=f)
        t.location = (0.55, -0.1, z + rise)
        t.keyframe_insert("location", frame=f + 30)
        vis(t, f, f + 30)
        k += 1


# ------------------------------------------------------------------ basketball
def basketball(loc=(0, 0, 0), r=0.25, parent=None):
    root = empty("bball", loc, parent)
    prim("sphere", "bb", (0, 0, 0), (r, r, r), mat(hexc("#f76707"), 0.6), root, segments=24, ring_count=14)
    lm = mat(hexc("#1b1b1b"), 0.6)
    for rot in ((0, 0, 0), (R(90), 0, 0), (0, R(90), 0)):
        prim("torus", "bbl", (0, 0, 0), (r * 1.004,) * 3, lm, root, rot=rot, major_radius=1.0, minor_radius=0.05,
             major_segments=32, minor_segments=6)
    return root


def keyloc(o, pairs, interp=None):
    for f, p in pairs:
        o.location = p
        o.keyframe_insert("location", frame=f)
    if interp:
        for fc in U.fcurves(o):
            for k in fc.keyframe_points:
                k.interpolation = interp


def spin_ball(ball, f0, f1, turns=2.0, axis=0):
    e = list(ball.rotation_euler)
    ball.keyframe_insert("rotation_euler", frame=f0)
    e[axis] += turns * 2 * math.pi
    ball.rotation_euler = e
    ball.keyframe_insert("rotation_euler", frame=f1)
    U.interp(ball, "LINEAR", "rotation_euler")


def arc(p0, p1, h, f0, f1, step=1):
    """Parabolic path from p0 to p1 peaking h above the higher end; returns [(frame, (x,y,z)), ...]."""
    out = []
    n = max(1, f1 - f0)
    top = max(p0[2], p1[2]) + h
    # solve z(t) = a t^2 + b t + c with z(0)=p0z, z(1)=p1z, max=top
    z0, z1 = p0[2], p1[2]
    # pick peak t from the heights
    s0, s1 = math.sqrt(max(top - z0, 1e-6)), math.sqrt(max(top - z1, 1e-6))
    tp = s0 / (s0 + s1)
    a = -(top - z0) / (tp * tp)
    for i in range(0, n + 1, step):
        t = i / n
        z = top + a * (t - tp) ** 2 if t <= tp else top - (top - z1) / ((1 - tp) ** 2) * (t - tp) ** 2
        out.append((f0 + i, (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z)))
    return out


def dribble(c, ball, f0, f1, side="R", period=10, floor=0.27, hand_z=1.05, fwd=-0.55, x=None):
    """Bounce the ball under one hand (character must not move). Ball is world-space."""
    import mathutils
    rot = c.root.rotation_euler.z
    sx = (0.75 if side == "R" else -0.75) if x is None else x
    loc = c.root.location
    s = c.root.scale[0]

    def w(lx, ly, lz):
        v = mathutils.Matrix.Rotation(rot, 3, "Z") @ mathutils.Vector((lx * s, ly * s, 0))
        return (loc.x + v.x, loc.y + v.y, lz)
    arm, armz = ("armR", "armRz") if side == "R" else ("armL", "armLz")
    f = f0
    while f < f1:
        ball.location = w(sx, fwd, hand_z * s)
        ball.keyframe_insert("location", frame=f)
        ball.location = w(sx, fwd - 0.05, floor)
        ball.keyframe_insert("location", frame=f + period // 2)
        c.key(f, **{arm: -40, armz: -8})
        c.key(f + period // 2, **{arm: -20, armz: -8})
        f += period
    ball.location = w(sx, fwd, hand_z * s)
    ball.keyframe_insert("location", frame=f)
    c.key(f, **{arm: -40, armz: -8})
    for fc in U.fcurves(ball):
        if fc.data_path == "location" and fc.array_index == 2:
            for k in fc.keyframe_points:
                k.interpolation = "QUAD"
                k.easing = "EASE_IN" if abs(k.co[1] - hand_z * s) < 1e-3 else "EASE_OUT"


def hoop(loc, rot=0.0, rim_z=3.6, old=False):
    """Backboard facing local -y; the rim sticks out 0.5 toward -y. Returns dict(root, net, rim)."""
    r = empty("hoop", (loc[0], loc[1], 0))
    r.rotation_euler = (0, 0, rot)
    pm = mat(hexc("#868e96" if old else "#495057"), 0.5, metal=0.4)
    box("hpole", (0.24, 0.24, rim_z + 0.6), (0, 1.0, (rim_z + 0.6) / 2), pm, 0.03, r)
    box("harm", (0.16, 1.0, 0.16), (0, 0.5, rim_z + 0.45), pm, 0.02, r)
    bw = mat(hexc("#dee2e6" if old else "#ffffff"), 0.35)
    box("hboard", (1.9, 0.08, 1.15), (0, 0, rim_z + 0.45), bw, 0.02, r)
    rm = mat(hexc("#e03131"), 0.45)
    for (x, z, sx, sz) in ((0, rim_z + 0.1, 0.62, 0.05), (0, rim_z + 0.5, 0.62, 0.05),
                           (-0.29, rim_z + 0.3, 0.05, 0.45), (0.29, rim_z + 0.3, 0.05, 0.45)):
        box("hsq", (sx, 0.02, sz), (x, -0.045, z), rm, 0, r)
    box("hbt", (1.94, 0.1, 0.06), (0, 0, rim_z + 1.02), rm, 0.01, r)
    box("hbb", (1.94, 0.1, 0.06), (0, 0, rim_z - 0.12), rm, 0.01, r)
    om = mat(hexc("#f76707"), 0.35, metal=0.3)
    prim("torus", "hrim", (0, -0.5, rim_z), (0.42, 0.42, 0.42), om, r, major_radius=1.0, minor_radius=0.07,
         major_segments=32, minor_segments=8)
    box("hbr", (0.1, 0.12, 0.06), (0, -0.08, rim_z), om, 0, r)
    net = empty("hnet", (0, -0.5, rim_z), r)
    nm = mat(hexc("#ffffff"), 0.6, emit=0.2 if old else 0.0)
    th = math.atan((0.42 - 0.27) / 0.55)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        st = empty("hns", (0.42 * math.cos(a), 0.42 * math.sin(a), 0), net)
        st.rotation_euler = (0, th, a)
        box("hn", (0.022, 0.022, 0.57), (0, 0, -0.285), nm, 0, st)
    prim("torus", "hnb", (0, 0, -0.53), (0.27, 0.27, 0.27), nm, net, major_radius=1.0, minor_radius=0.06,
         major_segments=24, minor_segments=4)
    rim = (loc[0] + 0.5 * math.sin(rot), loc[1] - 0.5 * math.cos(rot), rim_z)
    return dict(root=r, net=net, rim=rim)


def swish(hp, f, amt=1.35):
    n = hp["net"]
    for ff, s in ((f - 1, 1.0), (f + 2, amt), (f + 5, 0.9), (f + 8, 1.08), (f + 11, 1.0)):
        n.scale = (1 - (s - 1) * 0.4, 1 - (s - 1) * 0.4, s)
        n.keyframe_insert("scale", frame=ff)


def court(cx=0.0, cy=0.0, L=24.0, Wd=13.0, paint="#7048e8", floor="#d9a066", apron=5.0):
    """Court along x. Hoops go at x = cx +/- L/2 (call hoop() yourself)."""
    box("cfloor", (L + 2 * apron, Wd + 2 * apron, 0.2), (cx, cy, -0.1), mat(hexc(floor), 0.4), 0)
    pk = mat(hexc("#c98d50"), 0.5)
    for i in range(int(-(Wd / 2 + apron)), int(Wd / 2 + apron) + 1):
        box("plank", (L + 2 * apron, 0.025, 0.004), (cx, cy + i * 1.0, 0.002), pk, 0)
    lm = mat(hexc("#ffffff"), 0.5)
    t = 0.09
    for sy in (-1, 1):
        box("cside", (L, t, 0.01), (cx, cy + sy * Wd / 2, 0.006), lm, 0)
    for sx in (-1, 1):
        box("cbase", (t, Wd, 0.01), (cx + sx * L / 2, cy, 0.006), lm, 0)
        box("ckey", (5.6, 4.6, 0.006), (cx + sx * (L / 2 - 2.8), cy, 0.004), mat(hexc(paint), 0.5), 0)
        prim("torus", "cft", (cx + sx * (L / 2 - 5.6), cy, 0.008), (1.8, 1.8, 0.2), lm, major_radius=1.0,
             minor_radius=0.03, major_segments=48, minor_segments=4)
    box("cmid", (t, Wd, 0.01), (cx, cy, 0.006), lm, 0)
    prim("cyl", "cdot", (cx, cy, 0.005), (1.9, 1.9, 0.004), mat(hexc(paint), 0.5), vertices=48)
    prim("torus", "ccirc", (cx, cy, 0.008), (1.9, 1.9, 0.2), lm, major_radius=1.0, minor_radius=0.03,
         major_segments=48, minor_segments=4)


def bench(x, y, L=4.0, rot=0.0, color="#8b5a2b"):
    r = empty("bench", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    box("bseat", (L, 0.6, 0.12), (0, 0, 0.55), mat(hexc(color), 0.6), 0.03, r)
    for sx in (-L / 2 + 0.25, L / 2 - 0.25):
        box("bleg", (0.12, 0.5, 0.5), (sx, 0, 0.25), mat(hexc("#495057"), 0.4), 0.01, r)
    return r


def score_board(loc, rot=0.0, states=((1, "2", "118", "4:00"),), home="HOME", away="AWAY", w=6.6, hang=0.0,
                strength=2.4):
    r = empty("sboard", loc)
    r.rotation_euler = (0, 0, rot)
    box("sbb", (w, 0.4, 2.6), (0, 0, 0), mat(hexc("#15171c"), 0.5), 0.06, r)
    box("sbf", (w + 0.2, 0.35, 2.8), (0, 0.06, 0), mat(hexc("#495057"), 0.4, metal=0.4), 0.06, r)
    if hang:
        for sx in (-w * 0.35, w * 0.35):
            box("sbc", (0.05, 0.05, hang), (sx, 0.06, 1.4 + hang / 2), mat(hexc("#212529"), 0.4), 0, r)
    wm = mat(hexc("#ffffff"), 0.4, emit=strength * 0.7)
    ym = mat(hexc("#ffd43b"), 0.4, emit=strength)
    rm = mat(hexc("#ff6b6b"), 0.4, emit=strength)
    text(home, (-w * 0.27, -0.21, 0.8), 0.27, wm, parent=r, extrude=0)
    text(away, (w * 0.27, -0.21, 0.8), 0.27, wm, parent=r, extrude=0)
    for i, (f, a, b, clk) in enumerate(states):
        fe = states[i + 1][0] if i + 1 < len(states) else None
        for s_, x, m, sz, z in ((a, -w * 0.27, ym, 1.0, -0.3), (b, w * 0.27, ym, 1.0, -0.3), (clk, 0, rm, 0.5, -0.25)):
            t = text(s_, (x, -0.21, z), sz, m, parent=r, extrude=0)
            vis(t, f, fe)
    return r


def string_lights(p0, p1, n=14, sag=0.6, seed=1, f0=1, f1=200):
    rnd = random.Random(seed)
    cols = ["#ff3cac", "#42e8ff", "#ffe066", "#7cff6b", "#b197fc", "#ff922b"]
    wm = mat(hexc("#212529"), 0.5)
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
        pts.append((x, y, z))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        w = box("slw", (L, 0.025, 0.025), (0, 0, 0), wm, 0)
        w.location = mid
        w.rotation_euler = (0, -math.atan2(dz, math.hypot(dx, dy)), math.atan2(dy, dx))
        bm = mat(hexc(cols[(i + seed) % len(cols)]), 0.3, emit=4.0)
        prim("ico", "slb", (mid[0], mid[1], mid[2] - 0.1), (0.09, 0.09, 0.12), bm, subdivisions=1)


def flicker_light(loc, f0, f1, energy=260, seed=3, off_frames=(), color="#fff1c4"):
    """Hanging bulb on a cord with a flickering point light."""
    rnd = random.Random(seed)
    box("cord", (0.03, 0.03, 1.2), (loc[0], loc[1], loc[2] + 0.75), mat(hexc("#212529"), 0.5), 0)
    m = bpy.data.materials.new("flickbulb")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hexc(color), 1)
    b.inputs["Emission Color"].default_value = (*hexc(color), 1)
    prim("cone", "shade", (loc[0], loc[1], loc[2] + 0.12), (0.32, 0.32, 0.16), mat(hexc("#495057"), 0.5, metal=0.4), vertices=16)
    prim("sphere", "bulb", loc, (0.12, 0.12, 0.15), m, segments=12, ring_count=8)
    pl = K.point_light((loc[0], loc[1], loc[2] - 0.2), color, energy, 0.15)
    em = b.inputs["Emission Strength"]
    f = f0
    while f <= f1:
        on = rnd.random() > 0.18 and not any(a <= f < b_ for a, b_ in off_frames)
        lvl = 1.0 if on else rnd.choice([0.3, 0.5])
        em.default_value = 6.0 * lvl
        em.keyframe_insert("default_value", frame=f)
        pl.data.energy = energy * lvl
        pl.data.keyframe_insert("energy", frame=f)
        f += rnd.choice([2, 3, 5, 8, 12])
    for fc in U.fcurves(m.node_tree):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    for fc in U.fcurves(pl.data):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    return pl


# ------------------------------------------------------------------ sets
def home_gym(score=((1, "2", "118", "1:12"),), days=True):
    """Our team's school gym: court along x, small bleachers at the back (y=+7.8), the DAYS SINCE sign."""
    K.world("indoor")
    court(0, 0, 24, 13, paint="#7048e8")
    wm = mat(hexc("#ffe8cc"), 0.85)
    box("hgB", (36, 0.3, 9), (0, 13.2, 4.5), wm, 0)
    box("hgL", (0.3, 30, 9), (-16, 0, 4.5), wm, 0)
    box("hgR", (0.3, 30, 9), (16, 0, 4.5), wm, 0)
    box("hgstripe", (36, 0.32, 0.6), (0, 13.0, 2.6), mat(hexc("#7048e8"), 0.5), 0)
    H.ceiling(36, 30, 9, "#6c7a89")
    Q.stands(0, 8.4, 0, rows=3, length=20, crowd=0)
    hp1 = hoop((12.0, 0), R(-90))
    hp2 = hoop((-12.0, 0), R(90))
    if days:
        H.emit_board((-6.5, 13.0, 5.6), 0.0, "sign_days.png", 4.2, strength=0.9, frame="#7048e8")
    t = text("HOME OF THE PARTY ANIMALS", (5.5, 13.0, 6.6), 0.55, mat(hexc("#7048e8"), 0.5), extrude=0.02)
    t.data.font = U.bold_font()
    sb = score_board((5.5, 13.0, 4.6), 0.0, score, home="PARTY ANIMALS", away="VISITORS")
    for x in (-8, 0, 8):
        for y in (-4, 4):
            K.point_light((x, y, 5.6), "#fff6e8", 420, 2.5)
    return hp1, hp2


def arena(crowd=40, f1=200, cheer_f=None, faces=("smile",), score=((1, "61", "62", "0:10"),), seed=4, laugh_f=None):
    """Championship arena: court along x, packed stands behind (y=+8.6, crowd faces -y), hanging scoreboard,
    banners, team bench + DJ spot in front of the stands. Returns (hoopL, hoopR, fans)."""
    K.world("indoor")
    court(0, 0, 24, 13, paint="#1c7ed6", floor="#e0a96d")
    dm = mat(hexc("#1b2a5e"), 0.8)
    box("aB", (40, 0.3, 14), (0, 15.4, 7), dm, 0)
    box("aL", (0.3, 34, 14), (-18, 0, 7), dm, 0)
    box("aR", (0.3, 34, 14), (18, 0, 7), dm, 0)
    H.ceiling(40, 34, 14, "#14183a")
    st, fans = Q.stands(0, 8.6, 0, rows=4, length=30, crowd=crowd, f0=1, f1=f1, seed=seed, cheer_f=cheer_f,
                        ctl=False, faces=faces)
    for c in fans:
        if laugh_f:
            o = random.Random(hash(c.name) % 997).randint(0, 4)
            for f in range(laugh_f, f1 + 1, 8):
                c.key(f + o, lean=18, headx=-12, hipz=-0.27, armL=-30, armR=-30, armLz=-20, armRz=-20)
                c.key(f + o + 4, lean=4, headx=-2, hipz=-0.22, armL=-20, armR=-20, armLz=-20, armRz=-20)
    hpL = hoop((-12.0, 0), R(90))
    hpR = hoop((12.0, 0), R(-90))
    H.emit_board((0, 15.2, 10.4), 0.0, "banner_final.png", 9.0, strength=0.9, frame="#fcc419")
    H.emit_board((-11.5, 15.2, 10.4), 0.0, "banner_gold.png", 6.0, strength=0.8, frame="#212529")
    sb = score_board((0, 4.0, 8.2), 0.0, score, home="PARTY ANIMALS", away="GOLDVALE", hang=4.0)
    sb2 = score_board((0, 4.6, 8.2), math.pi, score, home="PARTY ANIMALS", away="GOLDVALE")
    for x in (-10, -3.5, 3.5, 10):
        for y in (-5, 3):
            K.point_light((x, y, 12.5), "#fff6e8", 1300, 3.0)
    K.point_light((0, 10, 9), "#9db8ff", 900, 4.0)
    return hpL, hpR, fans


def old_gym(f1=200, hole=True, sky="#1b2a5e", light_at=(0.0, 2.6, 4.6), flick_from=1, energy=450, ambient=220):
    """Small run-down gym at night. Hoop on the back wall at y=+5.6 facing -y (rim at (0, 5.1, 3.6))."""
    K.world("night")
    box("ogfloor", (16, 14, 0.2), (0, 0, -0.1), mat(hexc("#a5743f"), 0.6), 0)
    pk = mat(hexc("#8d5f30"), 0.6)
    for i in range(-7, 8):
        box("ogplank", (16, 0.03, 0.004), (0, i, 0.002), pk, 0)
    box("ogkey", (4.6, 5.6, 0.006), (0, 3.2, 0.004), mat(hexc("#9b7b5a"), 0.7), 0)
    lm = mat(hexc("#e9ecef"), 0.7)
    box("ogline", (16, 0.08, 0.01), (0, -0.6, 0.006), lm, 0)
    wm = mat(hexc("#a9bdb3"), 0.9)
    box("ogB", (16, 0.3, 6), (0, 6.2, 3), wm, 0)
    box("ogL", (0.3, 14, 6), (-7.0, 0, 3), wm, 0)
    box("ogR", (0.3, 14, 6), (7.0, 0, 3), wm, 0)
    box("ogF", (16, 0.3, 6), (0, -7.0, 3), wm, 0)
    rnd = random.Random(9)
    stain = mat(hexc("#6f8079"), 0.95)
    for i in range(14):
        box("ogstain", (rnd.uniform(0.5, 1.6), 0.02, rnd.uniform(0.3, 1.2)),
            (rnd.uniform(-6.5, 6.5), 6.04, rnd.uniform(0.6, 5.4)), stain, 0.02)
    box("ogtrim", (16, 0.32, 0.4), (0, 6.02, 1.0), mat(hexc("#5c7cfa"), 0.8), 0)
    if hole:
        # ceiling with a jagged hole above centre court (rain / snow fall through it)
        cm = mat(hexc("#6b5b4d"), 0.9)
        box("ogc1", (16, 5.2, 0.15), (0, 4.4, 6.05), cm, 0)
        box("ogc2", (16, 5.2, 0.15), (0, -4.8, 6.05), cm, 0)
        box("ogc3", (6.0, 4.4, 0.15), (-5.0, -0.2, 6.05), cm, 0)
        box("ogc4", (6.0, 4.4, 0.15), (5.0, -0.2, 6.05), cm, 0)
        for k in range(8):
            box("ogcj", (rnd.uniform(0.4, 1.0), rnd.uniform(0.4, 1.0), 0.15),
                (rnd.uniform(-2, 2), rnd.choice((-2.2, 1.8)), 6.05), cm, 0)
        box("ogsky", (6, 6, 0.1), (0, -0.2, 7.5), mat(hexc(sky), 0.9, emit=1.0), 0)
    else:
        H.ceiling(16, 14, 6, "#6b5b4d")
    hp = hoop((0, 5.6), 0.0, old=True)
    H.emit_board((-4.2, 6.03, 4.2), 0.0, "sign_oldgym.png", 2.4, strength=0.6, frame="#495057")
    # junk: old bleacher, crates, mop bucket, cobweb
    for i in range(2):
        box("ogbl", (4.0, 0.9, 0.5 * (i + 1)), (4.6, 4.6 - i * 0.9, 0.25 * (i + 1)), mat(hexc("#7a5230"), 0.7), 0.03)
    K.crate(-5.6, 4.8, 0.8)
    K.crate(-5.0, 5.3, 0.6)
    prim("cyl", "bucket", (-5.6, 2.8, 0.3), (0.3, 0.3, 0.3), mat(hexc("#fab005"), 0.5), vertices=16)
    box("mop", (0.06, 0.06, 1.8), (-5.4, 2.9, 1.0), mat(hexc("#8b5a2b"), 0.6), 0.01).rotation_euler = (R(10), R(-12), 0)
    bench(-3.6, 3.6, 3.0, 0.0, "#7a5230")
    flicker_light(light_at, flick_from, f1 + 10, energy=energy)
    K.point_light((0, -4, 4.5), "#7b8cff", ambient, 3.0)
    K.point_light((-3.5, -3.0, 4.0), "#8ea2ff", ambient * 0.8, 3.0)
    if hole:
        K.spot((0, -0.2, 7.3), (0, 0.3, 0), "#a9bbff", 1400, 55)
    return hp


def party_street(seed=6, f1=200, party=True, dancers=True, poster=True, lights=True, win="#ff5cc8"):
    """Night street (road along x, houses at y=+/-9.5) with party lights in every house and the seam poster."""
    K.NIGHT = True
    K.WIN = win if party else None
    K.world("night")
    K.ground(color="#2f7a3a")
    K.neighborhood(day=False, seed=seed, span=(-26, 26), lamps_on=True, clouds=False)
    K.NIGHT = False
    K.WIN = None
    K.moon(-30, 80, 34, 3.5)
    K.stars(110, seed=3)
    pb = S.poster_board(POSTER, 0.0, "poster_party.png", W=POSTER_W) if poster else None
    if party and lights:
        cols = ["#ff3cac", "#42e8ff", "#b197fc", "#ffe066"]
        k = 0
        for x in range(-26, 27, 7):
            for side in (-1, 1):
                K.point_light((x, side * 6.4, 2.2), cols[k % 4], 260, 1.2)
                k += 1
            string_lights((x - 2.6, 8.2, 3.2), (x + 2.6, 8.2, 3.2), n=10, sag=0.5, seed=k)
            string_lights((x - 2.6, -8.2, 3.2), (x + 2.6, -8.2, 3.2), n=10, sag=0.5, seed=k + 3)
    return pb


POSTER = (1.9, 6.0, 3.25)
POSTER_W = 2.4


def dancers(spots, f1, seed=2, hats=True):
    rnd = random.Random(seed)
    out = []
    for i, (x, y, rot) in enumerate(spots):
        c = P.char(f"dancer{seed}_{i}", (x, y, 0), rot, P.CROWD[(i + seed) % 8], face=rnd.choice(["happy", "tongue", "wink"]))
        if hats:
            U.party_hat(c, rnd.choice(["#f06595", "#4dabf7", "#ffd43b", "#51cf66"]))
        c.dance(1 + rnd.randint(0, 6), f1 + 10, style=rnd.randint(0, 2), beat=rnd.choice([10, 12]))
        out.append(c)
    return out


def dj_booth(loc, rot=0.0, f0=1, f1=200, sign="DJ COACH"):
    """Table with two spinning turntables, speakers and a glowing front. Front faces local -y; DJ stands at +y."""
    r = empty("djb", loc)
    r.rotation_euler = (0, 0, rot)
    box("djt", (2.4, 0.9, 1.1), (0, 0, 0.55), mat(hexc("#212529"), 0.4), 0.05, r)
    box("djf", (2.3, 0.05, 0.7), (0, -0.46, 0.6), mat(hexc("#ff3cac"), 0.4, emit=2.5), 0.02, r)
    t = text(sign, (0, -0.5, 0.6), 0.28, mat(hexc("#ffffff"), 0.4, emit=1.5), parent=r, extrude=0)
    t.data.font = U.bold_font()
    for sx in (-0.6, 0.6):
        tt = prim("cyl", "djdisc", (sx, 0, 1.13), (0.34, 0.34, 0.03), mat(hexc("#111111"), 0.3), r, vertices=24)
        prim("cyl", "djlab", (0, 0, 1.2), (0.3, 0.3, 1.0), mat(hexc("#ffd43b"), 0.4), tt, vertices=16)
        tt.keyframe_insert("rotation_euler", frame=f0)
        tt.rotation_euler = (0, 0, R(360 * (f1 - f0) / 18))
        tt.keyframe_insert("rotation_euler", frame=f1)
        U.interp(tt, "LINEAR", "rotation_euler")
    for sx in (-1.7, 1.7):
        box("djsp", (0.8, 0.7, 1.8), (sx, 0.1, 0.9), mat(hexc("#343a40"), 0.4), 0.05, r)
        for z in (0.6, 1.35):
            prim("cyl", "djcone", (sx, -0.27, z), (0.26 if z < 1 else 0.17, 0.26 if z < 1 else 0.17, 0.03),
                 mat(hexc("#111111"), 0.3), r, rot=(R(90), 0, 0), vertices=20)
    return r


def pillow(loc, rot=0.0, color="#ffffff", parent=None):
    o = box("pillow", (0.8, 0.5, 0.22), (0, 0, 0), mat(hexc(color), 0.85), 0.1, parent)
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    return o


def teddy(loc, rot=0.0, s=1.0):
    r = empty("teddy", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    m = mat(hexc("#c98b4a"), 0.8)
    prim("sphere", "tdb", (0, 0, 0.22), (0.2, 0.17, 0.24), m, r, segments=14, ring_count=8)
    prim("sphere", "tdh", (0, 0, 0.55), (0.17,) * 3, m, r, segments=14, ring_count=8)
    for sx in (-0.13, 0.13):
        prim("sphere", "tde", (sx, 0, 0.7), (0.07,) * 3, m, r, segments=10, ring_count=6)
        prim("sphere", "tdeye", (sx * 0.5, -0.15, 0.58), (0.025,) * 3, mat(hexc("#111111"), 0.3), r, segments=8, ring_count=6)
    prim("sphere", "tdn", (0, -0.16, 0.52), (0.06, 0.04, 0.045), mat(hexc("#f1c38e"), 0.8), r, segments=10, ring_count=6)
    return r


def cupcake(loc, candle=True, f_out=None):
    r = empty("cupcake", loc)
    prim("cone", "ccw", (0, 0, 0.09), (0.15, 0.15, 0.18), mat(hexc("#4dabf7"), 0.5), r, rot=(R(180), 0, 0), vertices=16)
    prim("sphere", "ccf", (0, 0, 0.2), (0.17, 0.17, 0.12), mat(hexc("#ffc9e3"), 0.6), r, segments=16, ring_count=8)
    prim("ico", "cch", (0, 0, 0.32), (0.04,) * 3, mat(hexc("#e03131"), 0.4), r, subdivisions=1)
    if candle:
        box("ccc", (0.03, 0.03, 0.18), (0.07, 0, 0.36), mat(hexc("#ffffff"), 0.5), 0, r)
        fl = prim("sphere", "ccfl", (0.07, 0, 0.49), (0.025, 0.025, 0.05), mat(hexc("#ffd43b"), 0.3, emit=6), r,
                  segments=8, ring_count=6)
        if f_out:
            vis(fl, None, f_out)
    return r


def balloon(loc, color="#f06595", f_deflate=None, f1=None, string=1.0):
    r = empty("balloon", loc)
    prim("sphere", "bln", (0, 0, 0), (0.3, 0.3, 0.38), mat(hexc(color), 0.25), r, segments=16, ring_count=10)
    box("blnk", (0.06, 0.06, 0.06), (0, 0, -0.4), mat(hexc(color), 0.3), 0.01, r)
    box("blns", (0.012, 0.012, string), (0, 0, -0.43 - string / 2), mat(hexc("#ffffff"), 0.5), 0, r)
    if f_deflate:
        r.keyframe_insert("scale", frame=f_deflate)
        r.scale = (0.55, 0.55, 0.45)
        r.keyframe_insert("scale", frame=f1)
        r.keyframe_insert("rotation_euler", frame=f_deflate)
        r.rotation_euler = (R(35), 0, 0)
        r.keyframe_insert("rotation_euler", frame=f1)
    return r


def snowman(loc, rot=0.0, s=1.0):
    r = empty("snowman", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    m = mat(hexc("#f8f9fa"), 0.8)
    for z, rr in ((0.35, 0.38), (0.9, 0.28), (1.32, 0.2)):
        prim("sphere", "snb", (0, 0, z), (rr,) * 3, m, r, segments=16, ring_count=10)
    prim("cone", "snn", (0, -0.24, 1.32), (0.05, 0.05, 0.18), mat(hexc("#f76707"), 0.5), r, rot=(R(90), 0, 0), vertices=10)
    for sx in (-0.08, 0.08):
        prim("sphere", "sne", (sx, -0.18, 1.4), (0.03,) * 3, mat(hexc("#111111"), 0.3), r, segments=8, ring_count=6)
    return r


def snow(center, f0, f1, area=(2.5, 2.0), top=6.0, n=60, seed=5):
    """Slow drifting snowflakes (looping, never fly back up on screen)."""
    rnd = random.Random(seed)
    m = mat(hexc("#ffffff"), 0.5, emit=1.0)
    period = 40
    for i in range(n):
        x = center[0] + rnd.uniform(-area[0], area[0])
        y = center[1] + rnd.uniform(-area[1], area[1])
        d = prim("ico", "flake", (x, y, top), (0.035,) * 3, m, subdivisions=1)
        off = rnd.randint(0, period - 1)
        f = f0 - period - off
        while f <= f1 + period:
            d.location = (x, y, top)
            d.keyframe_insert("location", frame=f)
            d.location = (x + rnd.uniform(-0.3, 0.3), y, 0.05)
            d.keyframe_insert("location", frame=f + period - 1)
            f += period
        for fc in U.fcurves(d):
            for j, k in enumerate(fc.keyframe_points):
                k.interpolation = "LINEAR" if j % 2 == 0 else "CONSTANT"


def party_horn(c, f_blow, arm="R"):
    """Party blower in the mouth that unrolls when blown."""
    r = empty(c.name + "_horn", (0.05, -0.34, 0.2), c.neck)
    r.rotation_euler = (R(-18), 0, R(40))
    box(c.name + "_hmp", (0.06, 0.12, 0.06), (0, -0.04, 0), mat(hexc("#ffffff"), 0.5), 0.01, r)
    tube = empty(c.name + "_htube", (0, -0.1, 0), r)
    box(c.name + "_ht", (0.12, 0.7, 0.03), (0, -0.35, 0), mat(hexc("#e64980"), 0.4), 0.01, tube)
    for f, s in ((f_blow - 1, 0.08), (f_blow + 3, 1.0), (f_blow + 14, 1.0), (f_blow + 18, 0.08)):
        tube.scale = (1, s, 1)
        tube.keyframe_insert("scale", frame=f)
    return r


def foam(center, f0, f1, n=26, seed=3, area=(2.6, 1.6), top=1.3):
    """Foam blobs that swell up out of the pool."""
    rnd = random.Random(seed)
    m = mat(hexc("#ffffff"), 0.7, emit=0.15)
    for i in range(n):
        x = center[0] + rnd.uniform(-area[0], area[0])
        y = center[1] + rnd.uniform(-area[1], area[1])
        z = center[2] + rnd.uniform(0.0, top)
        s = rnd.uniform(0.35, 0.7)
        b = prim("ico", "foam", (x, y, z), (s,) * 3, m, subdivisions=2)
        st = f0 + int(i * (f1 - f0) / n * 0.6)
        b.scale = (0.01,) * 3
        b.keyframe_insert("scale", frame=st)
        b.scale = (s,) * 3
        b.keyframe_insert("scale", frame=st + 10)


def pool(cx, cy, w=6.0, d=3.6):
    tm = mat(hexc("#f1f3f5"), 0.5)
    box("ptile", (w + 1.2, d + 1.2, 0.2), (cx, cy, 0.1), tm, 0.03)
    box("pwater", (w, d, 0.22), (cx, cy, 0.12), mat(hexc("#22b8cf"), 0.05, emit=0.6), 0.02)
    for sx in (-w / 2 - 0.3, w / 2 + 0.3):
        prim("cyl", "pladder", (sx, cy - d / 2 - 0.2, 0.7), (0.04, 0.04, 0.5), mat(hexc("#ced4da"), 0.3, metal=0.7), vertices=8)
    K.point_light((cx, cy, 0.6), "#3bc9db", 160, 2.0)


def dog_hat(dg, color="#f06595"):
    h = dg["head"]
    prim("cone", "dhat", (0.12, 0.05, 0.62), (0.13, 0.13, 0.26), mat(hexc(color), 0.5), h, rot=(0, R(18), 0), vertices=14)


def dog_shades(dg):
    g = mat(hexc("#111111"), 0.15)
    box("dsh", (0.6, 0.04, 0.12), (0, -0.31, 0.32), g, 0.02, dg["head"])


def dog_band(dg, color="#fa5252"):
    box("dband", (0.7, 0.64, 0.1), (0, 0, 0.45), mat(hexc(color), 0.5), 0.02, dg["head"])


def dog_bop(dg, f0, f1, beat=8, amp=14, jump=0.0):
    i = 0
    for f in range(f0, f1 + 1, beat):
        s = 1 if i % 2 else -1
        dg["head"].rotation_euler = (R(amp * (1 if s > 0 else 0)), 0, R(10 * s))
        dg["head"].keyframe_insert("rotation_euler", frame=f)
        dg["tail"].rotation_euler = (R(-35), R(35 * s), 0)
        dg["tail"].keyframe_insert("rotation_euler", frame=f)
        dg["body"].location = (0, 0, jump if s > 0 else 0)
        dg["body"].keyframe_insert("location", frame=f)
        i += 1


def headphones(loc, rot=0.0):
    r = empty("hphones", loc)
    r.rotation_euler = (0, 0, rot)
    m = mat(hexc("#212529"), 0.4)
    box("hpb", (0.8, 0.12, 0.08), (0, 0, 0.5), m, 0.03, r)
    for sx in (-0.38, 0.38):
        box("hpc", (0.14, 0.3, 0.32), (sx, 0, 0.05), mat(hexc("#e64980"), 0.4), 0.05, r)
        box("hps", (0.06, 0.06, 0.45), (sx, 0, 0.3), m, 0.01, r)
    return r
