"""Props for 'In this town, you get paid for being unlucky'."""
import math, random, os
import kit as K
import props2 as Q
from kit import bpy, box, prim, empty, mat, hexc, text, vis
R = math.radians
TEX = K.TEX

# ------------------------------------------------------------------ characters
BUSGUY = dict(shirt="#4dabf7", pants="#343a40", hair="boy", hair_color="#3b2314", tie="#e03131", hoodie=False)
NEIGHBOR = dict(shirt="#ffd43b", pants="#5c3d99", hair="curly", hair_color="#7a3b12")
RICH = dict(shirt="#f8f9fa", pants="#f8f9fa", hair="bald", hair_color="#adb5bd", tie="#fab005", hoodie=False)
FRIEND = dict(shirt="#ffd23f", pants="#343a40", hair="ponytail", hair_color="#e8a33d")
CLERK = dict(shirt="#7048e8", pants="#343a40", hair="girl", hair_color="#1b1b1b", glasses=True, hoodie=False, tie="#ffffff")
SHOP = dict(shirt="#2f9e44", pants="#495057", hair="cap", hair_color="#3b2314", hoodie=False)
MECH = dict(shirt="#1971c2", pants="#1971c2", hair="cap", hair_color="#3b2314", hoodie=False)
CHAUF = dict(shirt="#212529", pants="#212529", hair="cap", hair_color="#1b1b1b", hoodie=False, tie="#ffffff")


def fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    if hasattr(act, "layers") and act.layers:
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
    else:
        out = list(act.fcurves)
    return out


def interp(obj, mode="LINEAR", path=None):
    for fc in fcurves(obj):
        if path is None or fc.data_path == path:
            for k in fc.keyframe_points:
                k.interpolation = mode


def face_to(loc, cam):
    """z-rotation that makes a K.text (default rot faces -y) face the camera position."""
    return math.atan2(cam[0] - loc[0], -(cam[1] - loc[1]))


# ------------------------------------------------------------------ phone (the loop seam lives on its screen)
PH_SW, PH_SH = 0.36, 0.64          # screen is exactly 9:16


def phone(loc, rot=0.0, tex="phone_pay100.png", parent=None, s=1.0, tilt=0.0, glow=1.35):
    r = empty("phone", loc, parent)
    r.rotation_euler = (R(tilt), 0, rot)
    r.scale = (s, s, s)
    box("phb", (PH_SW + 0.06, 0.05, PH_SH + 0.1), (0, 0.0, 0), mat(hexc("#1b1c22"), 0.3), 0.04, r)
    box("phcam", (0.08, 0.02, 0.02), (0, -0.02, PH_SH / 2 + 0.03), mat(hexc("#000000"), 0.3), 0.005, r)
    box("phcase", (PH_SW + 0.08, 0.04, PH_SH + 0.12), (0, 0.02, 0), mat(hexc("#ff6fae"), 0.5), 0.05, r)
    scr = prim("plane", "phscr", (0, -0.027, 0), (PH_SW / 2, PH_SH / 2, 1), Q.emit_img(os.path.join(TEX, tex), glow), r,
               rot=(R(90), 0, 0), size=2)
    return dict(root=r, screen=scr, center=tuple(loc), rot=rot, s=s)


def phone_pose(ph, fill=1.04, lens=30):
    """Camera location so the 9:16 screen covers the whole (9:16) frame (slightly over-filled)."""
    hf = math.atan((18.0 * 9 / 16) / lens)
    sw = PH_SW * ph["s"]
    d = (sw / fill) / (2 * math.tan(hf))
    x, y, z = ph["center"]
    a = ph["rot"]
    nx, ny = math.sin(a), -math.cos(a)
    off = 0.027 * ph["s"]
    return (x + nx * (d + off), y + ny * (d + off), z), (x, y, z)


def buzz(o, f0, f1, amp=0.02):
    base = o.location.copy()
    for f in range(f0, f1, 2):
        o.location = (base.x + (amp if (f // 2) % 2 else -amp), base.y, base.z)
        o.keyframe_insert("location", frame=f)
    o.location = base
    o.keyframe_insert("location", frame=f1)


# ------------------------------------------------------------------ money text pops
_FONT = []


def bold_font():
    if not _FONT:
        _FONT.append(bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Black.otf", check_existing=True))
    return _FONT[0]


def cash_pop(txt, loc, f, cam, size=0.6, color="#40c057", rise=0.5, f_end=None, outline="#ffffff", parent=None, zrot=None):
    r = empty("pop", loc, parent)
    r.rotation_euler = (0, 0, face_to(loc, cam) if zrot is None else zrot)
    em = mat(hexc(color), 0.4, emit=1.6)
    t = text(txt, (0, 0, 0), size, em, extrude=0.04, parent=r)
    t2 = text(txt, (0, 0.03, 0), size * 1.0, mat(hexc(outline), 0.5, emit=0.6), extrude=0.0, parent=r)
    t2.scale = (1.06, 1.12, 1.0)
    fnt = bold_font()
    for o in (t, t2):
        o.data.font = fnt
        o.data.bevel_depth = 0.006 if o is t else 0.0
    t2.data.offset = size * 0.04
    r.scale = (0.01,) * 3
    r.keyframe_insert("scale", frame=max(1, f - 1))
    r.scale = (1.25,) * 3
    r.keyframe_insert("scale", frame=f + 4)
    r.scale = (1.0,) * 3
    r.keyframe_insert("scale", frame=f + 8)
    r.keyframe_insert("location", frame=f)
    r.location = (loc[0], loc[1], loc[2] + rise)
    r.keyframe_insert("location", frame=f + 60)
    vis(r, f, f_end)
    return r


def sparkles(center, f0, f1, n=14, area=(1.4, 0.6, 1.4), seed=3, color="#fff3a0", size=0.12):
    rnd = random.Random(seed)
    m = mat(hexc(color), 0.3, emit=6)
    for i in range(n):
        p = (center[0] + rnd.uniform(-area[0], area[0]), center[1] + rnd.uniform(-area[1], area[1]),
             center[2] + rnd.uniform(-area[2], area[2]))
        r = empty("spark", p)
        box("sp1", (size, size * 0.18, size * 0.18), (0, 0, 0), m, 0, r)
        box("sp2", (size * 0.18, size * 0.18, size), (0, 0, 0), m, 0, r)
        ph = rnd.randint(0, 12)
        for f in range(f0 - ph, f1 + 12, 12):
            r.scale = (0.05,) * 3
            r.keyframe_insert("scale", frame=f)
            r.scale = (1.0,) * 3
            r.keyframe_insert("scale", frame=f + 6)
        r.rotation_euler = (0, 0, 0)
        r.keyframe_insert("rotation_euler", frame=f0)
        r.rotation_euler = (0, R(90), 0)
        r.keyframe_insert("rotation_euler", frame=f1)


# ------------------------------------------------------------------ weather
def dark_cloud(x, y, z, s=1.0, seed=0, color="#5c6370"):
    rnd = random.Random(seed)
    m = mat(hexc(color), 0.9)
    r = empty("dcloud", (x, y, z))
    r.scale = (s, s, s)
    for i in range(6):
        prim("ico", "dpuff", (i * 0.9 - 2.2, rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.5) + (0.35 if 1 <= i <= 4 else 0)),
             (0.95 if 1 <= i <= 4 else 0.7,) * 3, m, r, subdivisions=2)
    return r


def rain(center, f0, f1, area=(1.6, 1.0), top=4.0, bottom=0.2, n=40, period=10, seed=2, color="#a5d8ff"):
    """Looping falling streaks (top keys linear, bottom keys constant so drops never fly back up on screen)."""
    rnd = random.Random(seed)
    m = mat(hexc(color), 0.2, emit=0.8)
    for i in range(n):
        x = center[0] + rnd.uniform(-area[0], area[0])
        y = center[1] + rnd.uniform(-area[1], area[1])
        d = box("drop", (0.025, 0.025, 0.35), (0, 0, 0), m, 0)
        off = rnd.randint(0, period - 1)
        f = f0 - period - off
        while f <= f1 + period:
            d.location = (x, y, top)
            d.keyframe_insert("location", frame=f)
            d.location = (x, y, bottom)
            d.keyframe_insert("location", frame=f + period - 1)
            f += period
        for fc in fcurves(d):
            for j, k in enumerate(fc.keyframe_points):
                k.interpolation = "LINEAR" if j % 2 == 0 else "CONSTANT"


def bolt(top, bottom, f_list, seed=1, color="#fff9c4", width=0.12, dur=3):
    """Zig-zag lightning from top to bottom, visible for `dur` frames at every frame in f_list."""
    rnd = random.Random(seed)
    m = mat(hexc(color), 0.2, emit=25)
    r = empty("bolt", (0, 0, 0))
    pts = [top]
    n = 7
    for i in range(1, n):
        t = i / n
        pts.append((top[0] + (bottom[0] - top[0]) * t + rnd.uniform(-0.5, 0.5),
                    top[1] + (bottom[1] - top[1]) * t, top[2] + (bottom[2] - top[2]) * t))
    pts.append(bottom)
    for a, b in zip(pts, pts[1:]):
        mx = [(a[i] + b[i]) / 2 for i in range(3)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        ln = math.hypot(dx, dz)
        o = box("bseg", (width, width, ln + width), (0, 0, 0), m, 0, r)
        o.location = mx
        o.rotation_euler = (0, math.atan2(dx, dz), 0)
    objs = [r] + list(r.children)
    for ob in objs:
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=0)
        for f in f_list:
            ob.hide_render = False
            ob.keyframe_insert("hide_render", frame=f)
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=f + dur)
    l = bpy.data.lights.new("bl", "POINT")
    l.color = hexc(color)
    l.shadow_soft_size = 1.0
    lo = K.link(bpy.data.objects.new("bl", l))
    lo.location = (bottom[0], bottom[1] + 1.0, bottom[2] + 2.0)
    l.energy = 0
    l.keyframe_insert("energy", frame=0)
    for f in f_list:
        l.energy = 0
        l.keyframe_insert("energy", frame=max(0, f - 1))
        l.energy = 9000
        l.keyframe_insert("energy", frame=f)
        l.energy = 0
        l.keyframe_insert("energy", frame=f + dur + 1)
    return r


def rainbow(cx, cy, radius=14.0, rot=0.0, f_on=None, grow=12, thick=0.55):
    cols = ["#ff4d4d", "#ff9f40", "#ffe14d", "#5ad65a", "#4dabf7", "#845ef7"]
    r = empty("rainbow", (cx, cy, -1.0))
    r.rotation_euler = (0, 0, rot)
    for i, c in enumerate(cols):
        rr = radius - i * thick
        prim("torus", "rb", (0, 0, 0), (1, 1, 1), mat(hexc(c), 0.5, emit=1.4), r, rot=(R(90), 0, 0),
             major_radius=rr, minor_radius=thick * 0.5, major_segments=96, minor_segments=8)
    if f_on:
        r.scale = (0.001,) * 3
        r.keyframe_insert("scale", frame=f_on)
        r.scale = (1,) * 3
        r.keyframe_insert("scale", frame=f_on + grow)
    return r


def puddle(x, y, w=1.6, d=1.0):
    return prim("cyl", "puddle", (x, y, 0.2), (w / 2, d / 2, 0.01), mat(hexc("#74c0fc"), 0.05, emit=0.2), vertices=24)


# ------------------------------------------------------------------ vehicles
def wheels(r, xs, half_w, rad=0.5, z=None):
    wm = mat(hexc("#222222"), 0.6)
    hub = mat(hexc("#ced4da"), 0.3, metal=0.5)
    for wx in xs:
        for wy in (-half_w, half_w):
            prim("cyl", "wheel", (wx, wy, rad if z is None else z), (rad, rad, 0.16), wm, r, rot=(R(90), 0, 0), vertices=24)
            prim("cyl", "hub", (wx, wy * 1.03, rad if z is None else z), (rad * 0.45, rad * 0.45, 0.17), hub, r,
                 rot=(R(90), 0, 0), vertices=16)


def bus(x, y, rot=0.0, kind="school"):
    """Bus along local +x (front at +x). Door on the local -y side."""
    r = empty("bus", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    rnd = random.Random(5)
    L, Wd, Hh = 8.0, 2.5, 2.6
    if kind == "school":
        body = mat(hexc("#ffc21a"), 0.4)
        trim = mat(hexc("#212529"), 0.5)
    else:
        body = mat(hexc("#b8693a"), 0.85)
        trim = mat(hexc("#5c3b28"), 0.8)
    box("bbody", (L, Wd, Hh), (0, 0, 0.45 + Hh / 2), body, 0.25, r)
    box("bnose", (1.4, Wd - 0.1, 1.2), (L / 2 + 0.55, 0, 1.05), body, 0.2, r)
    gl = mat(hexc("#9fdcff"), 0.1, emit=0.25)
    for sy in (-1, 1):
        for i in range(6):
            wx = -L / 2 + 0.9 + i * 1.12
            if kind == "old" and i == 2 and sy < 0:
                g2 = mat(hexc("#d0ebff"), 0.6)
                box("bwin", (0.9, 0.06, 0.8), (wx, sy * Wd / 2, 2.25), g2, 0.03, r)
                for k in range(3):
                    box("crack", (0.8, 0.07, 0.02), (wx, sy * (Wd / 2 + 0.005), 2.25), trim, 0, r).rotation_euler = (R(90 * 0), R(30 + k * 50), 0)
            else:
                box("bwin", (0.9, 0.06, 0.8), (wx, sy * Wd / 2, 2.25), gl, 0.03, r)
        box("bstripe", (L, 0.05, 0.12), (0, sy * (Wd / 2 + 0.01), 1.55), trim, 0, r)
        box("bstripe2", (L, 0.05, 0.12), (0, sy * (Wd / 2 + 0.01), 1.25), trim, 0, r)
    box("bwind", (0.06, Wd - 0.3, 0.9), (L / 2 + 0.01, 0, 2.2), gl, 0.03, r)
    box("bdoor", (0.9, 0.07, 1.9), (L / 2 - 0.8, -Wd / 2 - 0.01, 1.4), gl, 0.03, r)
    box("bbump", (0.2, Wd, 0.25), (L / 2 + 1.25, 0, 0.6), trim, 0.05, r)
    box("bbumpb", (0.2, Wd, 0.25), (-L / 2 - 0.05, 0, 0.6), trim, 0.05, r)
    for sy in (-0.8, 0.8):
        box("bhl", (0.06, 0.32, 0.22), (L / 2 + 1.26, sy, 1.15), mat(hexc("#fff3bf"), 0.3, emit=1.5), 0.03, r)
    wheels(r, (-L / 2 + 1.4, L / 2 - 0.4), Wd / 2, 0.55)
    if kind == "school":
        for sy in (-1, 1):
            text("SCHOOL BUS", (-0.4, sy * (Wd / 2 + 0.03), 1.4 - 0.0), 0.36, trim, parent=r,
                 rot=(R(90), 0, 0 if sy < 0 else math.pi), extrude=0.005)
        text("SCHOOL BUS", (L / 2 + 0.02, 0, 2.85), 0.3, trim, parent=r, rot=(R(90), 0, R(90)), extrude=0.005)
    else:
        cols = ["#8d6e63", "#6d4c41", "#a1887f", "#bf360c", "#795548", "#c0ca33"]
        for i in range(14):
            sy = rnd.choice((-1, 1))
            pw, ph = rnd.uniform(0.4, 1.0), rnd.uniform(0.3, 0.7)
            box("patch", (pw, 0.04, ph), (rnd.uniform(-L / 2 + 0.5, L / 2 - 0.5), sy * (Wd / 2 + 0.02), rnd.uniform(0.8, 1.6)),
                mat(hexc(rnd.choice(cols)), 0.9), 0.02, r).rotation_euler = (0, rnd.uniform(-0.3, 0.3), 0)
        box("pipe", (0.9, 0.16, 0.16), (-L / 2 - 0.3, 0.8, 0.55), mat(hexc("#495057"), 0.5, metal=0.4), 0.03, r)
        for sy in (-1, 1):
            text("BUS 1", (-0.6, sy * (Wd / 2 + 0.03), 3.15 - 0.0), 0.3, mat(hexc("#ffe8cc"), 0.7), parent=r,
                 rot=(R(90), 0, 0 if sy < 0 else math.pi), extrude=0.005)
        box("bdent", (1.2, 0.1, 0.5), (1.0, -Wd / 2 - 0.02, 0.9), mat(hexc("#8a4b26"), 0.9), 0.1, r).rotation_euler = (0, 0, R(4))
    return r


def drive(o, f0, f1, a, b, rot=None):
    o.location = a
    o.keyframe_insert("location", frame=f0)
    o.location = b
    o.keyframe_insert("location", frame=f1)
    interp(o, "LINEAR", "location")


def limo(x, y, rot=0.0, color="#f8f9fa", sunroof=True):
    """Long car along local +x. Sunroof gap centred at local x=-0.6 so a character can pop out."""
    r = empty("limo", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    body = mat(hexc(color), 0.2, metal=0.2)
    gl = mat(hexc("#2b3a4a"), 0.1)
    L = 7.4
    box("lbody", (L, 1.9, 0.8), (0, 0, 0.72), body, 0.22, r)
    if sunroof:
        box("lcab1", (2.6, 1.75, 0.66), (1.6, 0, 1.38), body, 0.18, r)
        box("lcab2", (2.4, 1.75, 0.66), (-2.4, 0, 1.38), body, 0.18, r)
        for sy in (-1, 1):
            box("lrail", (1.4, 0.18, 0.66), (-0.6, sy * 0.79, 1.38), body, 0.05, r)
        for cx, w in ((1.6, 2.65), (-2.4, 2.45)):
            box("lwin", (w, 1.8, 0.4), (cx, 0, 1.4), gl, 0.12, r)
    else:
        box("lcab", (5.6, 1.75, 0.66), (-0.2, 0, 1.38), body, 0.18, r)
        box("lwin", (5.65, 1.8, 0.4), (-0.2, 0, 1.4), gl, 0.12, r)
    chrome = mat(hexc("#dee2e6"), 0.15, metal=0.9)
    box("lgrill", (0.06, 1.2, 0.3), (L / 2 + 0.01, 0, 0.75), chrome, 0.02, r)
    for sy in (-0.65, 0.65):
        box("lhl", (0.05, 0.3, 0.14), (L / 2 + 0.02, sy, 0.85), mat(hexc("#fff3bf"), 0.3, emit=1.5), 0.02, r)
    box("lstripe", (L, 1.92, 0.06), (0, 0, 0.62), chrome, 0, r)
    wheels(r, (-L / 2 + 1.1, L / 2 - 1.1), 0.88, 0.38)
    return r


def helicopter(loc, rot=0.0, color="#e03131"):
    r = empty("heli", loc)
    r.rotation_euler = (0, 0, rot)
    body = mat(hexc(color), 0.3)
    gl = mat(hexc("#9fdcff"), 0.1, emit=0.3)
    prim("sphere", "hbody", (0, 0, 1.2), (1.6, 1.0, 0.95), body, r, segments=24, ring_count=12)
    prim("sphere", "hglass", (0.75, 0, 1.35), (0.95, 0.85, 0.7), gl, r, segments=24, ring_count=12)
    box("htail", (3.2, 0.3, 0.3), (-2.6, 0, 1.45), body, 0.1, r)
    box("hfin", (0.5, 0.08, 0.8), (-4.1, 0, 1.8), body, 0.05, r)
    sk = mat(hexc("#343a40"), 0.4)
    for sy in (-0.75, 0.75):
        box("hskid", (2.6, 0.1, 0.1), (0, sy, 0.15), sk, 0.03, r)
        for sx in (-0.6, 0.6):
            box("hstrut", (0.08, 0.08, 0.5), (sx, sy * 0.9, 0.4), sk, 0.01, r)
    text("$", (0, -1.0, 1.2), 0.9, mat(hexc("#ffd43b"), 0.4, emit=0.4), parent=r, extrude=0.03)
    rotor = empty("rotor", (0, 0, 2.25), r)
    box("hmast", (0.15, 0.15, 0.3), (0, 0, -0.1), sk, 0.02, rotor)
    for a in (0, 90):
        box("blade", (6.0, 0.3, 0.05), (0, 0, 0.05), sk, 0.02, rotor).rotation_euler = (0, 0, R(a))
    trot = empty("trot", (-4.15, 0.1, 1.85), r)
    box("tblade", (0.06, 0.05, 1.0), (0, 0, 0), sk, 0.01, trot)
    return r, rotor, trot


def spin(o, f0, f1, axis=2, speed=50):
    e = list(o.rotation_euler)
    o.keyframe_insert("rotation_euler", frame=f0)
    e[axis] += R(speed * (f1 - f0))
    o.rotation_euler = e
    o.keyframe_insert("rotation_euler", frame=f1)
    interp(o, "LINEAR", "rotation_euler")


def splash(center, f, n=40, seed=4, height=4.0, spread=3.0):
    rnd = random.Random(seed)
    ms = [mat(hexc(c), 0.1, emit=0.5) for c in ("#a5d8ff", "#e7f5ff", "#74c0fc")]
    for i in range(n):
        d = prim("ico", "drop", center, (0.12,) * 3, ms[i % 3], subdivisions=1)
        d.keyframe_insert("location", frame=max(1, f - 1))
        vis(d, f, f + 22)
        a = rnd.uniform(0, 6.28)
        rr = rnd.uniform(0.3, spread)
        top = (center[0] + math.cos(a) * rr * 0.6, center[1] + math.sin(a) * rr * 0.6, center[2] + rnd.uniform(height * 0.5, height))
        d.location = top
        d.keyframe_insert("location", frame=f + 8)
        d.location = (center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr, center[2] - 0.2)
        d.keyframe_insert("location", frame=f + 20)
    ring = prim("torus", "sring", (center[0], center[1], center[2] + 0.05), (0.3, 0.3, 0.3), ms[1], major_radius=1.0,
                minor_radius=0.12)
    vis(ring, f, f + 18)
    ring.keyframe_insert("scale", frame=f)
    ring.scale = (spread * 1.2, spread * 1.2, 0.3)
    ring.keyframe_insert("scale", frame=f + 16)


# ------------------------------------------------------------------ rich places
def hill(x, y, rx=14, ry=10, h=5, color="#57c84a"):
    return prim("sphere", "hill", (x, y, -h * 0.35), (rx, ry, h), K.grass_mat(color), segments=32, ring_count=16)


def castle(x, y, z=0.0, s=1.0, rot=0.0):
    """Castle facing local -y. Returns root + the balcony position (local)."""
    r = empty("castle", (x, y, z))
    r.rotation_euler = (0, 0, rot)
    r.scale = (s, s, s)
    st = mat(hexc("#ced4da"), 0.8)
    st2 = mat(hexc("#adb5bd"), 0.8)
    roof = mat(hexc("#7048e8"), 0.5)
    box("cwall", (9, 7, 4.5), (0, 0, 2.25), st, 0.05, r)
    for i in range(10):
        box("cren", (0.5, 0.5, 0.5), (-4.3 + i * 0.95, -3.5, 4.75), st2, 0.03, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            prim("cyl", "ctower", (sx * 4.5, sy * 3.5, 3.5), (1.2, 1.2, 3.5), st2, r, vertices=24)
            prim("cone", "croof", (sx * 4.5, sy * 3.5, 8.4), (1.5, 1.5, 1.4), roof, r, vertices=24)
            box("cflagp", (0.06, 0.06, 1.2), (sx * 4.5, sy * 3.5, 10.2), mat(hexc("#495057"), 0.5), 0, r)
            box("cflag", (0.7, 0.04, 0.42), (sx * 4.5 + 0.38, sy * 3.5, 10.55), mat(hexc("#ffd43b"), 0.5), 0.01, r)
    box("ckeep", (4.5, 4.0, 8.5), (0, 0.5, 4.25), st, 0.05, r)
    prim("cone", "ckroof", (0, 0.5, 10.0), (3.4, 3.4, 2.0), roof, r, vertices=4, rot=(0, 0, R(45)))
    box("cgate", (2.0, 0.2, 2.8), (0, -3.55, 1.4), mat(hexc("#6b4226"), 0.7), 0.05, r)
    prim("cyl", "carch", (0, -3.55, 2.8), (1.0, 1.0, 0.1), mat(hexc("#6b4226"), 0.7), r, rot=(R(90), 0, 0), vertices=24)
    box("cbalc", (2.2, 1.0, 0.18), (0, -1.95, 6.0), st2, 0.03, r)
    box("cbalr", (2.2, 0.1, 0.6), (0, -2.42, 6.35), st2, 0.03, r)
    box("cbwin", (1.2, 0.1, 1.7), (0, -1.48, 6.9), mat(hexc("#ffd27a"), 0.3, emit=1.5), 0.04, r)
    for sx in (-2.8, 2.8):
        box("cwin", (0.6, 0.1, 1.0), (sx, -3.55, 3.2), mat(hexc("#343a40"), 0.5), 0.02, r)
    return r, (0, -2.1, 6.1)


def palm(x, y, h=5.0, seed=0):
    rnd = random.Random(seed)
    r = empty("palm", (x, y, 0))
    tm = mat(hexc("#a47148"), 0.8)
    lean = rnd.uniform(-0.15, 0.15)
    for i in range(8):
        box("ptr", (0.4 - i * 0.02, 0.4 - i * 0.02, h / 8 + 0.05), (lean * i * 0.5, 0, h / 16 + i * h / 8), tm, 0.05, r)
    lm = mat(hexc("#2fbf4a"), 0.7)
    top = (lean * 4, 0, h)
    for k in range(7):
        a = k / 7 * 6.28 + rnd.uniform(0, 0.3)
        lf = box("leaf", (2.2, 0.5, 0.06), (1.1, 0, 0), lm, 0.03)
        lf.parent = r
        lf.location = top
        lf.rotation_euler = (0, R(25), a)
    prim("ico", "coco", (top[0], 0.2, h - 0.2), (0.22,) * 3, mat(hexc("#6b4226"), 0.7), r, subdivisions=2)
    return r


def mansion(x, y, rot=0.0):
    """Big white mansion facing local -y, with a pool in front (pool centre returned, local)."""
    r = empty("mansion", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    wm = mat(hexc("#f8f9fa"), 0.6)
    gold = mat(hexc("#fab005"), 0.3, metal=0.6)
    gl = mat(hexc("#a5d8ff"), 0.1, emit=0.3)
    box("mbody", (16, 7, 7.5), (0, 3.5, 3.75), wm, 0.05, r)
    box("mwing", (6, 6, 5), (-9.5, 3.5, 2.5), wm, 0.05, r)
    box("mwing2", (6, 6, 5), (9.5, 3.5, 2.5), wm, 0.05, r)
    box("mroof", (16.6, 7.6, 0.5), (0, 3.5, 7.7), gold, 0.05, r)
    for sx in (-1, 1):
        box("mwroof", (6.4, 6.4, 0.4), (sx * 9.5, 3.5, 5.15), gold, 0.05, r)
    for i in range(6):
        prim("cyl", "mcol", (-5 + i * 2, -0.4, 3.4), (0.3, 0.3, 3.4), wm, r, vertices=20)
    box("mporch", (12.5, 1.5, 0.4), (0, -0.4, 6.9), wm, 0.05, r)
    for fl in range(2):
        for i in range(5):
            box("mwin", (1.2, 0.1, 1.6), (-6 + i * 3, -0.03, 2.0 + fl * 3.3), gl, 0.03, r)
    for sx in (-1, 1):
        for i in range(2):
            box("mwwin", (1.2, 0.1, 1.6), (sx * (8.0 + i * 3), 0.47, 2.2), gl, 0.03, r)
    box("mdoor", (2.0, 0.1, 2.8), (0, -0.04, 1.4), gold, 0.05, r)
    text("$", (0, -0.5, 7.0), 1.0, gold, parent=r, extrude=0.05)
    # pool
    pc = (0, -6.5, 0)
    box("pdeck", (14, 7, 0.16), (0, -6.5, 0.08), mat(hexc("#f1e3c8"), 0.7), 0.02, r)
    box("pwater", (9, 4.2, 0.1), (0, -6.5, 0.15), mat(hexc("#22b8cf"), 0.05, emit=0.45), 0.0, r)
    tile = mat(hexc("#e7f5ff"), 0.4)
    for sy in (-1, 1):
        box("prim", (9.4, 0.25, 0.22), (0, -6.5 + sy * 2.2, 0.11), tile, 0.02, r)
    for sx in (-1, 1):
        box("prim", (0.25, 4.6, 0.22), (sx * 4.6, -6.5, 0.11), tile, 0.02, r)
    for sx in (-5.9, 5.9):
        box("lounger", (0.8, 1.9, 0.3), (sx, -6.5, 0.4), mat(hexc("#ff8787"), 0.6), 0.05, r)
        box("loungerb", (0.8, 0.5, 0.6), (sx, -5.7, 0.7), mat(hexc("#ff8787"), 0.6), 0.05, r).rotation_euler = (R(-30), 0, 0)
    return r, pc


# ------------------------------------------------------------------ buildings (all face local -y)
def bad_luck_office(x, y, rot=0.0):
    r = empty("office", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    wm = mat(hexc("#868e96"), 0.8)
    box("obody", (11, 6, 6.5), (0, 3, 3.25), wm, 0.05, r)
    box("otrim", (11.4, 6.4, 0.4), (0, 3, 6.6), mat(hexc("#495057"), 0.7), 0.04, r)
    box("osignb", (8.6, 0.2, 1.2), (0, -0.12, 5.4), mat(hexc("#212529"), 0.6), 0.05, r)
    text("BAD LUCK OFFICE", (0, -0.25, 5.4), 0.62, mat(hexc("#ffd43b"), 0.4, emit=0.8), parent=r, extrude=0.02)
    box("odoor", (1.6, 0.12, 2.6), (0, -0.05, 1.3), mat(hexc("#343a40"), 0.5), 0.04, r)
    text("13", (0, -0.14, 2.25), 0.4, mat(hexc("#ffffff"), 0.5), parent=r, extrude=0.01)
    gl = mat(hexc("#a5d8ff"), 0.1, emit=0.2)
    for sx in (-3.6, -2.0, 2.0, 3.6):
        for z in (1.6, 3.7):
            box("owin", (1.0, 0.1, 1.2), (sx, -0.04, z), gl, 0.03, r)
    crk = mat(hexc("#212529"), 0.5)
    for k in range(3):
        box("ocrack", (0.9, 0.12, 0.03), (3.6, -0.1, 3.7), crk, 0, r).rotation_euler = (0, R(20 + k * 55), 0)
    # ladder leaning over the door
    lad = empty("ladder", (1.3, -0.9, 0), r)
    lad.rotation_euler = (R(-12), 0, R(0))
    lm = mat(hexc("#c08a4d"), 0.7)
    for sx in (-0.4, 0.4):
        box("lrail", (0.1, 0.1, 4.0), (sx, 0, 2.0), lm, 0.01, lad)
    for i in range(9):
        box("lrung", (0.8, 0.08, 0.08), (0, 0, 0.4 + i * 0.42), lm, 0.01, lad)
    lad.rotation_euler = (0, R(-14), 0)
    # steps
    box("ostep", (4, 1.0, 0.25), (0, -0.6, 0.12), mat(hexc("#ced4da"), 0.7), 0.03, r)
    return r


def office_interior(scan_on=None):
    K.world("indoor")
    K.room(w=10, d=8, h=4, wall="#e9ecef", floor="#868e96", back_window=False)
    box("desk", (3.2, 1.2, 0.12), (0, 0.6, 1.05), mat(hexc("#495057"), 0.5), 0.03)
    box("deskf", (3.2, 0.1, 1.0), (0, 0.05, 0.5), mat(hexc("#343a40"), 0.5), 0.02)
    mon = empty("monitor", (-0.9, 0.9, 1.1))
    mon.rotation_euler = (0, 0, R(25))
    box("monb", (1.25, 0.08, 0.82), (0, 0, 0.62), mat(hexc("#212529"), 0.4), 0.03, mon)
    prim("plane", "mons", (0, -0.045, 0.62), (0.58, 0.36, 1), Q.emit_img(os.path.join(TEX, "scan.png"), 1.4), mon,
         rot=(R(90), 0, 0), size=2)
    box("monst", (0.1, 0.1, 0.3), (0, 0.05, 0.15), mat(hexc("#212529"), 0.4), 0.01, mon)
    for i, (x, c) in enumerate(((-3.8, "#adb5bd"), (-3.0, "#ced4da"), (3.6, "#adb5bd"))):
        box("cab", (0.8, 0.7, 1.9), (x, 3.4, 0.95), mat(hexc(c), 0.5), 0.03)
        for k in range(3):
            box("drawer", (0.6, 0.05, 0.04), (x, 3.03, 0.5 + k * 0.6), mat(hexc("#495057"), 0.5), 0.01)
    K.clock(2.2, 3.82, 3.0, hour=1, minute=13, color="#212529")
    P = __import__("props")
    P.sign_board(-1.5, 3.7, ["BAD LUCK", "PAYS!"], color="#e03131", w=1.8, h=1.1, z=1.0, size=0.26)
    prim("cyl", "plantpot", (3.9, 1.5, 0.3), (0.3, 0.3, 0.3), mat(hexc("#e8590c"), 0.6), vertices=16)
    prim("ico", "plant", (3.9, 1.5, 1.0), (0.55, 0.55, 0.6), mat(hexc("#2f9e44"), 0.7), subdivisions=2)
    # face scanner on an arm
    sc = empty("scanner", (0.9, 0.2, 1.8))
    box("scb", (0.5, 0.35, 0.3), (0, 0, 0), mat(hexc("#212529"), 0.4), 0.06, sc)
    box("sclens", (0.3, 0.05, 0.15), (0, -0.19, 0), mat(hexc("#ff6b6b"), 0.2, emit=4), 0.02, sc)
    box("scarm", (0.08, 0.08, 0.8), (0, 0.1, -0.5), mat(hexc("#495057"), 0.4), 0.01, sc)
    return sc


def laser_sweep(origin, f0, f1, z0, z1, x=0.0, y=-1.0, w=0.9, color="#ff3b3b"):
    """A thin red scan line sweeping up and down a face, plus a beam fan from the scanner."""
    m = mat(hexc(color), 0.2, emit=8)
    ln = box("scanline", (w, 0.02, 0.025), (0, 0, 0), m, 0)
    ln.location = (x, y, z0)
    vis(ln, f0, f1)
    f = f0
    up = True
    while f <= f1:
        ln.location = (x, y, z1 if up else z0)
        ln.keyframe_insert("location", frame=f)
        f += 8
        up = not up
    return ln


def bank(x, y, rot=0.0, steps=6):
    """Bank facing local -y with a flight of steps in front (top step at local y=-0.2)."""
    r = empty("bank", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    wm = mat(hexc("#f1f3f5"), 0.6)
    gold = mat(hexc("#fab005"), 0.3, metal=0.6)
    sh = 0.22
    for i in range(steps):
        box("bstep", (12 - i * 0.2, 0.6, sh), (0, -0.5 - (steps - 1 - i) * 0.6, sh / 2 + i * sh), wm, 0.02, r)
    top = steps * sh
    box("bbody", (13, 6, 7), (0, 3.0, top + 3.5), wm, 0.05, r)
    for i in range(6):
        prim("cyl", "bcol", (-5 + i * 2, -0.1, top + 3.0), (0.32, 0.32, 3.0), wm, r, vertices=20)
    box("bped", (12.6, 1.5, 1.0), (0, -0.1, top + 6.5), wm, 0.05, r)
    text("BANK", (0, -0.9, top + 6.5), 0.9, gold, parent=r, extrude=0.04)
    box("bdoor", (2.0, 0.1, 3.0), (0, -0.02, top + 1.5), gold, 0.04, r)
    for sx in (-3, 3):
        box("bwin", (1.2, 0.1, 2.0), (sx, -0.03, top + 1.8), mat(hexc("#a5d8ff"), 0.1, emit=0.3), 0.03, r)
    return r, sh, top


def money_fountain(origin, f0, f1, n=80, seed=3, spread=5.0, height=6.0):
    rnd = random.Random(seed)
    gm = mat(hexc("#8ce99a"), 0.6, emit=0.35)
    for i in range(n):
        b = box("mbill", (0.45, 0.22, 0.01), (0, 0, 0), gm, 0)
        st = f0 + int(i * (f1 - f0) / n)
        b.location = origin
        b.keyframe_insert("location", frame=max(1, st - 1))
        vis(b, st, None)
        a = rnd.uniform(0, 6.28)
        rr = rnd.uniform(1.0, spread)
        b.location = (origin[0] + math.cos(a) * rr * 0.5, origin[1] + math.sin(a) * rr * 0.5, origin[2] + rnd.uniform(height * 0.5, height))
        b.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        b.keyframe_insert("location", frame=st + 10)
        b.keyframe_insert("rotation_euler", frame=st + 10)
        b.location = (origin[0] + math.cos(a) * rr, origin[1] + math.sin(a) * rr, 0.1)
        b.rotation_euler = (rnd.uniform(6, 12), rnd.uniform(6, 12), rnd.uniform(0, 6))
        b.keyframe_insert("location", frame=st + 40)
        b.keyframe_insert("rotation_euler", frame=st + 40)


# ------------------------------------------------------------------ interiors
def lotto_shop():
    K.world("indoor")
    K.room(w=10, d=8, h=4, wall="#ffe8cc", floor="#a0683c", back_window=False)
    box("counter", (4.4, 1.0, 1.15), (0, 0.6, 0.57), mat(hexc("#e03131"), 0.5), 0.04)
    box("ctop", (4.6, 1.2, 0.08), (0, 0.6, 1.18), mat(hexc("#f8f9fa"), 0.4), 0.02)
    box("reg", (0.7, 0.5, 0.4), (1.4, 0.7, 1.42), mat(hexc("#343a40"), 0.4), 0.04)
    box("regs", (0.5, 0.05, 0.25), (1.4, 0.44, 1.55), mat(hexc("#69db7c"), 0.2, emit=1.2), 0.01)
    rnd = random.Random(3)
    cols = ["#ff6b6b", "#ffd43b", "#4dabf7", "#51cf66", "#cc5de8", "#ff922b"]
    for lvl in range(4):
        box("shelf", (6.0, 0.6, 0.08), (0, 3.6, 0.6 + lvl * 0.75), mat(hexc("#8b5a2b"), 0.7), 0.01)
        for k in range(14):
            box("snack", (0.32, 0.25, rnd.uniform(0.3, 0.55)), (-2.8 + k * 0.42, 3.55, 0.85 + lvl * 0.75),
                mat(hexc(rnd.choice(cols)), 0.6), 0.03)
    box("lsign", (3.6, 0.1, 0.8), (0, 3.83, 3.55), mat(hexc("#212529"), 0.5), 0.04)
    text("LOTTERY", (0, 3.76, 3.55), 0.55, mat(hexc("#ffd43b"), 0.4, emit=1.5), extrude=0.01)
    for sx in (-4.3, 4.3):
        for k in range(6):
            prim("sphere", "bulb", (sx * 0.85 + (k - 2.5) * 0.25 * 0, 3.75, 3.55), (0.06,) * 3, mat(hexc("#fff3bf"), 0.3, emit=5),
                 segments=8, ring_count=6) if False else None
    K.point_light((0, 1.5, 3.2), "#fff0dd", 300, 1.0)


def ticket(loc, rot=(R(90), 0, 0), s=1.0, parent=None):
    r = empty("ticket", loc, parent)
    r.rotation_euler = rot
    r.scale = (s, s, s)
    prim("plane", "tk", (0, 0, 0), (0.5, 0.26, 1), Q.emit_img(os.path.join(TEX, "ticket.png"), 0.9), r, size=2)
    box("tkback", (1.0, 0.52, 0.01), (0, 0, -0.008), mat(hexc("#ffffff"), 0.5), 0, r)
    return r


def bathroom():
    K.world("indoor")
    K.room(w=8, d=7, h=4, wall="#c5f6fa", floor="#e9ecef", back_window=False)
    tm = mat(hexc("#99e9f2"), 0.4)
    for i in range(16):
        box("tilel", (0.03, 0.02, 4), (-3.75 + i * 0.5, 3.33, 2), tm, 0)
    for k in range(8):
        box("tileh", (8, 0.02, 0.03), (0, 3.33, 0.5 * k), tm, 0)
    wh = mat(hexc("#ffffff"), 0.25)
    t = empty("toilet", (0, 2.5, 0))
    prim("cyl", "tbase", (0, 0, 0.25), (0.35, 0.45, 0.25), wh, t, vertices=24)
    prim("cyl", "tbowl", (0, -0.05, 0.6), (0.48, 0.58, 0.14), wh, t, vertices=24)
    prim("cyl", "twater", (0, -0.05, 0.72), (0.38, 0.47, 0.02), mat(hexc("#4dabf7"), 0.05, emit=0.4), t, vertices=24)
    prim("torus", "tseat", (0, -0.05, 0.75), (0.45, 0.55, 0.5), wh, t, major_radius=1.0, minor_radius=0.12)
    box("ttank", (0.9, 0.45, 0.9), (0, 0.45, 1.1), wh, 0.08, t)
    box("tlid", (0.95, 0.5, 0.08), (0, 0.45, 1.58), wh, 0.03, t)
    box("sink", (1.0, 0.7, 0.25), (2.4, 2.9, 1.0), wh, 0.08)
    box("sinkp", (0.25, 0.25, 0.9), (2.4, 3.0, 0.45), wh, 0.04)
    box("mirror", (1.2, 0.06, 1.0), (2.4, 3.3, 2.1), mat(hexc("#e7f5ff"), 0.05, emit=0.4), 0.04)
    box("towel", (0.7, 0.06, 1.0), (-2.4, 3.3, 1.7), mat(hexc("#ff8fab"), 0.9), 0.05)
    box("rug", (1.6, 1.0, 0.02), (0, 1.3, 0.01), mat(hexc("#ffd43b"), 0.9), 0.0)
    return (0, 2.45, 0.74)


def bedroom_night():
    K.world("night")
    K.room(w=10, d=8, h=4, wall="#5f3dc4", floor="#7a4f2e", back_window=False)
    fr = mat(hexc("#ffffff"), 0.5)
    box("bwf", (2.2, 0.36, 1.8), (2.4, 3.95, 2.3), fr, 0.03)
    box("bwg", (1.9, 0.4, 1.5), (2.4, 3.95, 2.3), mat(hexc("#1b2a5e"), 0.2, emit=0.6), 0.02)
    prim("ico", "bmoon", (2.8, 3.7, 2.6), (0.25,) * 3, mat(hexc("#fff6d5"), 0.5, emit=4), subdivisions=3)
    bf = mat(hexc("#e0c3fc"), 0.7)
    box("bedf", (2.4, 3.6, 0.5), (-1.6, 1.6, 0.25), mat(hexc("#8b5a2b"), 0.6), 0.04)
    box("bedm", (2.3, 3.5, 0.3), (-1.6, 1.6, 0.62), mat(hexc("#ffffff"), 0.8), 0.08)
    box("bedb", (2.35, 2.3, 0.14), (-1.6, 1.0, 0.82), bf, 0.06)
    box("bedp", (1.2, 0.6, 0.25), (-1.6, 3.0, 0.88), mat(hexc("#ffc9e3"), 0.8), 0.1)
    box("bedh", (2.5, 0.2, 1.4), (-1.6, 3.5, 0.7), mat(hexc("#8b5a2b"), 0.6), 0.04)
    box("nstand", (0.8, 0.7, 0.7), (0.3, 3.2, 0.35), mat(hexc("#8b5a2b"), 0.6), 0.04)
    prim("cone", "nlamp", (0.3, 3.2, 1.1), (0.25, 0.25, 0.3), mat(hexc("#ffe066"), 0.5, emit=2.5), vertices=16)
    K.point_light((0.3, 2.9, 1.4), "#ffcf70", 70, 0.3)
    K.point_light((2.4, 2.8, 2.3), "#7b9cff", 120, 1.0)
    K.frame_pic(-3.6, 3.83, 2.6, 1.0, 1.2, "#ff8fab")
    box("brug", (3.0, 2.0, 0.02), (0.5, -0.2, 0.01), mat(hexc("#ffd43b"), 0.9), 0.0)
    for i, c in enumerate(("#ff6b6b", "#4dabf7", "#51cf66")):
        prim("ico", "plush", (-2.4 + i * 0.3, 3.1, 1.0), (0.18,) * 3, mat(hexc(c), 0.8), subdivisions=2)


# ------------------------------------------------------------------ pony
class Pony:
    def __init__(self, name, loc, rot=0.0, color="#f4a261", mane="#e76f51", s=1.0):
        """Pony facing local -y (like characters)."""
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, rot)
        self.root.scale = (s, s, s)
        bm = mat(hexc(color), 0.7)
        mm = mat(hexc(mane), 0.8)
        self.body = empty(name + "_b", (0, 0, 1.0), self.root)
        box("pbody", (0.9, 1.9, 0.8), (0, 0, 0), bm, 0.2, self.body)
        self.legs = []
        for sx in (-0.3, 0.3):
            for sy in (-0.7, 0.7):
                lg = empty("pleg", (sx, sy, -0.2), self.body)
                box("plegm", (0.24, 0.24, 0.85), (0, 0, -0.4), bm, 0.06, lg)
                box("phoof", (0.26, 0.28, 0.14), (0, 0, -0.82), mat(hexc("#343a40"), 0.5), 0.03, lg)
                self.legs.append(lg)
        self.neck = empty(name + "_n", (0, -0.8, 0.3), self.body)
        box("pneck", (0.5, 0.5, 0.9), (0, -0.1, 0.35), bm, 0.12, self.neck).rotation_euler = (R(-25), 0, 0)
        box("phead", (0.5, 0.9, 0.5), (0, -0.45, 0.85), bm, 0.14, self.neck)
        for sx in (-0.15, 0.15):
            box("pear", (0.12, 0.08, 0.25), (sx, -0.15, 1.18), bm, 0.03, self.neck)
            prim("sphere", "peye", (sx * 1.7, -0.6, 0.95), (0.06,) * 3, mat(hexc("#111111"), 0.3), self.neck, segments=8, ring_count=6)
        for k in range(5):
            box("pmane", (0.14, 0.2, 0.25), (0, 0.0 + k * 0.12, 1.05 - k * 0.18), mm, 0.04, self.neck)
        self.tail = empty(name + "_t", (0, 0.95, 0.2), self.body)
        box("ptail", (0.18, 0.18, 0.8), (0, 0.15, -0.35), mm, 0.06, self.tail).rotation_euler = (R(-25), 0, 0)
        box("psaddle", (0.95, 0.7, 0.12), (0, 0.05, 0.42), mat(hexc("#c92a2a"), 0.6), 0.04, self.body)

    def trot(self, f0, f1, step=5):
        f = f0
        i = 0
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            for k, lg in enumerate(self.legs):
                lg.rotation_euler = (R(28 * s * (1 if k in (0, 3) else -1)), 0, 0)
                lg.keyframe_insert("rotation_euler", frame=f)
            self.body.location = (0, 0, 1.0 + (0.06 if i % 2 else 0))
            self.body.keyframe_insert("location", frame=f)
            self.tail.rotation_euler = (R(10 * s), 0, 0)
            self.tail.keyframe_insert("rotation_euler", frame=f)
            f += step
            i += 1


def wrench(parent=None, loc=(0, 0, 0)):
    r = empty("wrench", loc, parent)
    m = mat(hexc("#adb5bd"), 0.2, metal=0.8)
    box("wh", (0.08, 0.08, 0.6), (0, 0, 0), m, 0.02, r)
    box("wj", (0.22, 0.08, 0.12), (0, 0, 0.32), m, 0.02, r)
    return r


def bush_big(x, y, s=1.0):
    gm = mat(hexc("#2f9e44"), 0.8)
    r = empty("bushb", (x, y, 0))
    for (bx, by, bz, br) in ((0, 0, 0.6, 0.8), (0.7, 0.1, 0.5, 0.6), (-0.7, 0, 0.5, 0.65), (0.2, -0.1, 1.0, 0.55)):
        prim("ico", "bb", (bx * s, by * s, bz * s), (br * s,) * 3, gm, r, subdivisions=3)
    return r


# ------------------------------------------------------------------ comedy props
def piano(loc, rot=0.0):
    r = empty("piano", loc)
    r.rotation_euler = (0, 0, rot)
    blk = mat(hexc("#15161a"), 0.25)
    wh = mat(hexc("#ffffff"), 0.4)
    box("pbody", (1.7, 1.0, 0.45), (0, 0.1, 1.05), blk, 0.08, r)
    box("plid", (1.7, 1.0, 0.06), (0, 0.35, 1.5), blk, 0.03, r).rotation_euler = (R(-28), 0, 0)
    box("pkeys", (1.3, 0.26, 0.06), (0, -0.48, 0.96), wh, 0.01, r)
    for i in range(9):
        if i % 3 != 2:
            box("pblk", (0.06, 0.15, 0.05), (-0.58 + i * 0.145, -0.53, 1.01), blk, 0.005, r)
    for sx in (-0.7, 0.7):
        box("pleg", (0.12, 0.12, 0.85), (sx, -0.25, 0.42), blk, 0.02, r)
    box("pleg3", (0.12, 0.12, 0.85), (0, 0.5, 0.42), blk, 0.02, r)
    return r


def fall(o, f_start, f_hit, top, ground):
    o.location = top
    o.keyframe_insert("location", frame=f_start)
    o.location = ground
    o.keyframe_insert("location", frame=f_hit)
    interp(o, "LINEAR", "location")


def party_hat(c, color="#f06595"):
    r = empty(c.name + "_phat", (0.08, 0, 0.98), c.neck)
    h = prim("cone", c.name + "_phatc", (0, 0, 0.16), (0.2, 0.2, 0.32), mat(hexc(color), 0.5), r, vertices=16)
    prim("ico", c.name + "_pbob", (0, 0, 0.5), (0.07,) * 3, mat(hexc("#ffd43b"), 0.5), r, subdivisions=1)
    r.rotation_euler = (0, R(14), 0)
    return r


def juice_box(parent=None, loc=(0, 0, 0)):
    r = empty("juice", loc, parent)
    box("jb", (0.2, 0.14, 0.3), (0, 0, 0), mat(hexc("#ff922b"), 0.5), 0.02, r)
    box("jl", (0.21, 0.15, 0.1), (0, 0, 0.02), mat(hexc("#51cf66"), 0.5), 0.0, r)
    box("straw", (0.03, 0.03, 0.3), (0.05, 0, 0.27), mat(hexc("#ffffff"), 0.5), 0.0, r).rotation_euler = (0, R(-20), 0)
    return r


def snack_bag(parent=None, loc=(0, 0, 0)):
    r = empty("snack", loc, parent)
    box("sb", (0.34, 0.12, 0.45), (0, 0, 0), mat(hexc("#e03131"), 0.35), 0.06, r)
    box("sbl", (0.2, 0.13, 0.15), (0, 0, 0.02), mat(hexc("#ffd43b"), 0.4), 0.02, r)
    return r


def little_bird(loc, color="#4dabf7", parent=None):
    r = empty("lbird", loc, parent)
    bm = mat(hexc(color), 0.5)
    prim("sphere", "lbb", (0, 0, 0.1), (0.13, 0.17, 0.12), bm, r, segments=12, ring_count=8)
    prim("sphere", "lbh", (0, -0.13, 0.22), (0.09,) * 3, bm, r, segments=12, ring_count=8)
    beak = empty("beak", (0, -0.21, 0.22), r)
    box("bk1", (0.05, 0.08, 0.025), (0, -0.03, 0.012), mat(hexc("#ff922b"), 0.5), 0.005, beak)
    lo = box("bk2", (0.05, 0.08, 0.025), (0, -0.03, -0.012), mat(hexc("#ff922b"), 0.5), 0.005, beak)
    for sx in (-0.045, 0.045):
        prim("sphere", "lbe", (sx, -0.2, 0.25), (0.018,) * 3, mat(hexc("#111111"), 0.3), r, segments=8, ring_count=6)
    wings = []
    for sx in (-1, 1):
        w = empty("lbw", (sx * 0.12, 0, 0.12), r)
        box("lbwm", (0.04, 0.16, 0.09), (sx * 0.02, 0, 0), bm, 0.01, w)
        wings.append(w)
    box("lbt", (0.06, 0.12, 0.03), (0, 0.18, 0.12), bm, 0.01, r).rotation_euler = (R(-25), 0, 0)
    return r, beak, wings


def sing(beak, f0, f1, step=4):
    for f in range(f0, f1, step):
        beak.scale = (1, 1, 1.0 if (f // step) % 2 else 2.6)
        beak.keyframe_insert("scale", frame=f)


def notes(origin, f0, f1, cam, every=7, seed=2):
    import random as _r
    rnd = _r.Random(seed)
    m = mat(hexc("#212529"), 0.4, emit=0.3)
    for f in range(f0, f1, every):
        r = empty("note", origin)
        r.rotation_euler = (0, 0, face_to(origin, cam))
        prim("sphere", "nh", (0, 0, 0), (0.06, 0.045, 0.05), m, r, segments=10, ring_count=6)
        box("ns", (0.015, 0.015, 0.18), (0.05, 0, 0.09), m, 0, r)
        box("nf", (0.07, 0.015, 0.02), (0.08, 0, 0.17), m, 0, r).rotation_euler = (0, R(-20), 0)
        r.keyframe_insert("location", frame=f)
        r.location = (origin[0] + rnd.uniform(-0.3, 0.3), origin[1], origin[2] + 0.7)
        r.keyframe_insert("location", frame=f + 16)
        vis(r, f, f + 16)


def dizzy_stars(c, f0, f1, n=4, color="#ffd43b", radius=0.42, z=0.95):
    """Little stars circling above a character's head."""
    ring = empty(c.name + "_dizzy", (0, 0, z), c.neck)
    m = mat(hexc(color), 0.3, emit=3.0)
    for i in range(n):
        a = i / n * 6.283
        st = empty("dstar", (math.cos(a) * radius, math.sin(a) * radius, 0), ring)
        box("ds1", (0.14, 0.04, 0.04), (0, 0, 0), m, 0.01, st).rotation_euler = (0, 0, R(45))
        box("ds2", (0.14, 0.04, 0.04), (0, 0, 0), m, 0.01, st).rotation_euler = (0, 0, R(-45))
        box("ds3", (0.04, 0.04, 0.14), (0, 0, 0), m, 0.01, st)
    vis(ring, f0, None)
    spin(ring, f0, f1 + 5, axis=2, speed=14)
    return ring


def leaves_on(c, n=9, seed=4):
    import random as _r
    rnd = _r.Random(seed)
    lm = mat(hexc("#2f9e44"), 0.7)
    for i in range(n):
        lf = box("leafy", (0.18, 0.04, 0.1), (0, 0, 0), lm, 0.02, c.neck if i < 6 else c.hip)
        lf.location = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0.85 + rnd.uniform(0, 0.1)) if i < 6 else \
            (rnd.choice((-0.45, 0.45)), rnd.uniform(-0.2, 0.2), 0.9)
        lf.rotation_euler = (rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 3))


def swim_ring(c, f_on, color="#ffd43b"):
    r = prim("torus", c.name + "_ring", (0, 0, 0.35), (0.62, 0.48, 0.6), mat(hexc(color), 0.35), c.hip,
             major_radius=1.0, minor_radius=0.28)
    r.scale = (0.01,) * 3
    r.keyframe_insert("scale", frame=max(1, f_on - 1))
    r.scale = (0.66, 0.5, 0.62)
    r.keyframe_insert("scale", frame=f_on + 4)
    return r


def pony_bling(pn):
    blk = mat(hexc("#111111"), 0.15)
    for sx in (-0.27, 0.27):
        box("psg", (0.05, 0.24, 0.14), (sx, -0.6, 0.97), blk, 0.02, pn.neck)
    box("psgb", (0.6, 0.05, 0.05), (0, -0.74, 1.03), blk, 0.01, pn.neck)
    gold = mat(hexc("#fab005"), 0.25, metal=0.7)
    ch = prim("torus", "pchain", (0, -0.05, 0.3), (0.34, 0.34, 0.34), gold, pn.neck, rot=(R(60), 0, 0),
              major_radius=1.0, minor_radius=0.1)
    text("$", (0, -0.42, 0.05), 0.22, gold, parent=pn.neck, extrude=0.02, rot=(R(90), 0, 0))
