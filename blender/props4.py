"""Props for video 4: 'In this town, you control everything (yes, you watching)'."""
import math, random
import kit as K
import props3 as U
from kit import box, prim, empty, mat, hexc, text, vis

bpy = K.bpy
R = math.radians

SCIENTIST = dict(shirt="#f8f9fa", pants="#495057", hair="granny", hair_color="#f1f3f5", glasses=True, hoodie=False,
                 tie="#4dabf7")
NEIGHBOR = U.NEIGHBOR
GARY = U.BUSGUY


# ------------------------------------------------------------------ fourth wall: the viewer's thumb + touch ripple
def thumb(loc, cam, s=1.0):
    """The viewer's giant thumb, tip at loc, nail facing the camera; extends downward."""
    r = empty("thumb", loc)
    r.rotation_euler = (0, 0, U.face_to(loc, cam))
    r.scale = (s,) * 3
    sk = mat(hexc("#f2c49b"), 0.55)
    box("thb", (0.9, 0.8, 3.2), (0, 0, -1.6), sk, 0.38, r)
    box("nail", (0.62, 0.08, 0.72), (0, -0.4, -0.45), mat(hexc("#ffe0e0"), 0.25), 0.2, r)
    box("nailtip", (0.58, 0.085, 0.12), (0, -0.405, -0.14), mat(hexc("#ffffff"), 0.3), 0.05, r)
    box("crease", (0.5, 0.05, 0.04), (0, -0.41, -1.3), mat(hexc("#d9a37a"), 0.6), 0.01, r)
    box("crease2", (0.4, 0.05, 0.04), (0, -0.41, -1.42), mat(hexc("#d9a37a"), 0.6), 0.01, r)
    return r


def ripple(loc, cam, f, n=2, size=0.5, color="#ffffff"):
    m = mat(hexc(color), 0.3, emit=3.0)
    for k in range(n):
        r = empty("ripple", loc)
        r.rotation_euler = (R(90), 0, U.face_to(loc, cam))
        prim("torus", "rip", (0, 0, 0), (1, 1, 1), m, r, major_radius=1.0, minor_radius=0.05)
        f0 = f + k * 4
        r.scale = (0.05,) * 3
        r.keyframe_insert("scale", frame=max(1, f0))
        r.scale = (size * (1 + 0.5 * k),) * 3
        r.keyframe_insert("scale", frame=f0 + 10)
        vis(r, f0, f0 + 11)


# ------------------------------------------------------------------ food / fruit
def sandwich(loc=(0, 0, 0), parent=None, s=1.0):
    r = empty("sandwich", loc, parent)
    r.scale = (s,) * 3
    br = mat(hexc("#eab56e"), 0.7)
    box("brd1", (0.6, 0.5, 0.08), (0, 0, 0), br, 0.04, r)
    box("let", (0.68, 0.58, 0.04), (0, 0, 0.06), mat(hexc("#51cf66"), 0.6), 0.02, r)
    box("tom", (0.5, 0.42, 0.05), (0, 0, 0.1), mat(hexc("#ff4d4d"), 0.4), 0.02, r)
    box("chs", (0.6, 0.5, 0.03), (0.04, 0.02, 0.14), mat(hexc("#ffd43b"), 0.5), 0.01, r).rotation_euler = (0, 0, R(12))
    box("brd2", (0.6, 0.5, 0.08), (0, 0, 0.2), br, 0.04, r)
    return r


def apple(loc, s=1.0):
    r = empty("apple", loc)
    r.scale = (s,) * 3
    prim("sphere", "apb", (0, 0, 0.18), (0.2, 0.2, 0.18), mat(hexc("#e03131"), 0.35), r, segments=14, ring_count=8)
    box("aps", (0.03, 0.03, 0.12), (0, 0, 0.4), mat(hexc("#6b3a1e"), 0.7), 0, r)
    box("apl", (0.12, 0.03, 0.07), (0.06, 0, 0.42), mat(hexc("#40c057"), 0.6), 0.01, r).rotation_euler = (0, R(-30), 0)
    return r


def drop_bounce(o, f0, top, ground, dur=10, h=0.5, spin=0.0):
    """Fall from top to ground (accelerating) then one small bounce. Hidden before f0."""
    o.location = top
    o.keyframe_insert("location", frame=f0)
    o.location = ground
    o.keyframe_insert("location", frame=f0 + dur)
    o.location = (ground[0], ground[1], ground[2] + h)
    o.keyframe_insert("location", frame=f0 + dur + 4)
    o.location = ground
    o.keyframe_insert("location", frame=f0 + dur + 8)
    for fc in U.fcurves(o):
        if fc.data_path == "location":
            kp = fc.keyframe_points
            if len(kp) >= 2:
                kp[0].interpolation = "QUAD"
                kp[0].easing = "EASE_IN"
    if spin:
        o.rotation_euler = (0, 0, 0)
        o.keyframe_insert("rotation_euler", frame=f0)
        o.rotation_euler = (spin, spin * 0.6, 0)
        o.keyframe_insert("rotation_euler", frame=f0 + dur)
    vis(o, f0, None)


# ------------------------------------------------------------------ lake + surfing
def water_mat(color="#36a3f2"):
    return mat(hexc(color), 0.06, emit=0.12)


def lake(x0, x1, y0, y1, z=0.06):
    box("lake", (x1 - x0, y1 - y0, 0.12), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.06), water_mat(), 0)
    box("shore", (1.2, y1 - y0, 0.08), (x0 - 0.3, (y0 + y1) / 2, 0.03), mat(hexc("#ffe8a3"), 0.9), 0.02)


def foam_lines(x0, x1, y0, y1, f0, f1, n=14, seed=3, z=0.07):
    rnd = random.Random(seed)
    m = mat(hexc("#e7f5ff"), 0.3, emit=0.6)
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        b = box("foam", (rnd.uniform(0.8, 1.8), 0.12, 0.03), (x, y, z), m, 0.02)
        b.keyframe_insert("location", frame=f0)
        b.location = (x + rnd.uniform(0.6, 1.6), y, z)
        b.keyframe_insert("location", frame=f1)


def kitchen_table(loc=(0, 0, 0), parent=None, color="#c0763a"):
    r = empty("ktable", loc, parent)
    m = mat(hexc(color), 0.6)
    box("kttop", (1.9, 1.0, 0.12), (0, 0, 0.0), m, 0.04, r)
    for sx in (-0.8, 0.8):
        for sy in (-0.38, 0.38):
            box("ktleg", (0.12, 0.12, 0.8), (sx, sy, -0.44), m, 0.02, r)
    return r


def wave(loc, length=9.0, rot=0.0):
    r = empty("wave", loc)
    r.rotation_euler = (0, 0, rot)
    prim("sphere", "wv", (0, 0, -0.1), (length / 2, 1.9, 1.45), water_mat("#1c7ed6"), r, segments=24, ring_count=12)
    prim("sphere", "wvf", (0, 0.55, 1.05), (length / 2 * 0.85, 0.32, 0.22), mat(hexc("#f1f8ff"), 0.4, emit=0.4), r,
         segments=20, ring_count=8)
    for i in range(7):
        prim("ico", "wvd", (-length / 2 * 0.8 + i * length / 7, 0.7, 1.2 + (i % 2) * 0.12), (0.18,) * 3,
             mat(hexc("#ffffff"), 0.4, emit=0.5), r, subdivisions=1)
    return r


# ------------------------------------------------------------------ dinosaur
def dino(loc, rot=0.0, s=1.0, color="#40c057"):
    """Blocky T-rex facing local -y. Returns dict(root, body, neck, head, jaw, arms, tail, legs)."""
    r = empty("dino", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    g = mat(hexc(color), 0.6)
    bel = mat(hexc("#d8f5a2"), 0.6)
    dk = mat(hexc("#2b8a3e"), 0.6)
    wh = mat(hexc("#ffffff"), 0.4)
    blk = mat(hexc("#111111"), 0.3)
    body = empty("dbody", (0, 0, 3.4), r)
    box("dtorso", (2.4, 3.6, 2.6), (0, 0.3, 0), g, 0.55, body)
    box("dbelly", (1.8, 0.1, 1.9), (0, -1.5, -0.3), bel, 0.3, body)
    for i in range(5):
        prim("cone", "dspk", (0, 1.5 - i * 0.65, 1.35), (0.28, 0.28, 0.4), dk, body, vertices=4)
    legs = []
    for x in (-0.95, 0.95):
        lg = empty("dleg", (x, 0.6, -0.7), body)
        box("dthigh", (1.0, 1.5, 1.6), (0, 0, -0.5), g, 0.3, lg)
        box("dshin", (0.75, 0.75, 1.4), (0, 0.15, -1.7), g, 0.2, lg)
        box("dfoot", (0.95, 1.5, 0.42), (0, -0.3, -2.45), g, 0.15, lg)
        for tx in (-0.3, 0.0, 0.3):
            prim("cone", "dclaw", (tx, -1.1, -2.5), (0.1, 0.1, 0.18), wh, lg, vertices=6, rot=(R(-90), 0, 0))
        legs.append(lg)
    tail = empty("dtail", (0, 2.0, 0.1), body)
    t = tail
    for i in range(4):
        sz = 1.7 - i * 0.36
        box("dtl", (sz, 1.4, sz * 0.8), (0, 0.6, 0), g, 0.25, t)
        t = empty("dtl_j", (0, 1.25, -0.12), t)
        t.rotation_euler = (R(-6), 0, 0)
    arms = []
    for x in (-1.05, 1.05):
        a = empty("darm", (x, -1.3, 0.3), body)
        box("darmb", (0.3, 0.3, 0.7), (0, -0.1, -0.3), g, 0.1, a)
        box("dhand", (0.32, 0.36, 0.22), (0, -0.25, -0.65), g, 0.08, a)
        a.rotation_euler = (R(-50), 0, 0)
        arms.append(a)
    neck = empty("dneck", (0, -1.2, 1.0), body)
    box("dnk", (1.5, 1.5, 1.7), (0, -0.25, 0.6), g, 0.4, neck)
    head = empty("dhead", (0, -0.5, 1.5), neck)
    box("dskull", (1.9, 2.7, 1.25), (0, -1.0, 0.35), g, 0.38, head)
    box("dbrow", (1.95, 0.5, 0.25), (0, -0.35, 1.0), dk, 0.1, head)
    for sx in (-1, 1):
        prim("sphere", "deyew", (sx * 0.72, -0.55, 0.78), (0.3, 0.3, 0.3), wh, head, segments=14, ring_count=8)
        prim("sphere", "deyep", (sx * 0.86, -0.72, 0.8), (0.14, 0.14, 0.14), blk, head, segments=10, ring_count=6)
        prim("sphere", "dnost", (sx * 0.3, -2.33, 0.75), (0.08, 0.05, 0.06), blk, head, segments=8, ring_count=6)
    for i in range(7):
        for sx in (-1, 1):
            prim("cone", "dtooth", (sx * 0.78, -2.15 + i * 0.27, -0.33), (0.1, 0.1, 0.2), wh, head, vertices=6,
                 rot=(R(180), 0, 0))
    jaw = empty("djaw", (0, 0.1, -0.2), head)
    box("djawb", (1.75, 2.45, 0.5), (0, -1.1, -0.35), g, 0.2, jaw)
    box("dtongue", (1.1, 1.8, 0.1), (0, -1.0, -0.06), mat(hexc("#ff6b8b"), 0.4), 0.05, jaw)
    for i in range(6):
        for sx in (-1, 1):
            prim("cone", "dtoothb", (sx * 0.7, -2.0 + i * 0.28, -0.02), (0.09, 0.09, 0.18), wh, jaw, vertices=6)
    return dict(root=r, body=body, neck=neck, head=head, jaw=jaw, arms=arms, tail=tail, legs=legs)


def chomp(d, f0, f1, step=8, open_deg=38):
    for f in range(f0, f1, step):
        d["jaw"].rotation_euler = (R(open_deg if (f - f0) // step % 2 == 0 else 6), 0, 0)
        d["jaw"].keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ battery icon (the top of YOUR screen)
def battery(loc, cam=None, rot=None, levels=((1, 0.06, "3%"),), s=1.0, D=0.4):
    """Phone-style battery icon facing the camera. levels: [(frame, fill 0..1, label)]: changes over time."""
    r = empty("batt", loc)
    r.rotation_euler = (0, 0, rot if rot is not None else U.face_to(loc, cam))
    r.scale = (s,) * 3
    W, H, T = 2.4, 1.2, 0.16
    wm = mat(hexc("#ffffff"), 0.4, emit=0.9)
    box("bt_t", (W, D, T), (0, 0, H / 2 - T / 2), wm, 0.05, r)
    box("bt_b", (W, D, T), (0, 0, -H / 2 + T / 2), wm, 0.05, r)
    box("bt_l", (T, D, H), (-W / 2 + T / 2, 0, 0), wm, 0.05, r)
    box("bt_r", (T, D, H), (W / 2 - T / 2, 0, 0), wm, 0.05, r)
    box("bt_n", (0.2, D, 0.5), (W / 2 + 0.1, 0, 0), wm, 0.05, r)
    fills = []
    inner = W - 2 * T - 0.16
    for k, (f, lv, lab) in enumerate(levels):
        col = "#fa5252" if lv < 0.2 else "#51cf66"
        fw = max(0.08, inner * lv)
        fl = box("bt_f", (fw, D * 0.7, H - 2 * T - 0.16), (-W / 2 + T + 0.08 + fw / 2, 0, 0),
                 mat(hexc(col), 0.4, emit=2.2), 0.03, r)
        tx = text(lab, (-W / 2 - 1.05, 0, -0.32), 0.75, mat(hexc("#ffffff"), 0.4, emit=0.9), parent=r, extrude=0.06)
        tx.data.font = U.bold_font()
        f_off = levels[k + 1][0] if k + 1 < len(levels) else None
        vis(fl, f if k else None, f_off)
        vis(tx, f if k else None, f_off)
        fills.append(fl)
    return dict(root=r, fills=fills, top_z=H / 2)


def blink(o, f0, f1, period=8):
    """Toggle render visibility on/off (for the low-battery bar)."""
    objs = [o] + list(o.children_recursive)
    for ob in objs:
        for f in range(f0, f1, period):
            ob.hide_render = ((f - f0) // period) % 2 == 1
            ob.keyframe_insert("hide_render", frame=f)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=f1)


def ladder(base, top_z, rot=0.0, lean=8.0, w=0.7):
    r = empty("ladder", base)
    r.rotation_euler = (R(lean), 0, rot)
    m = mat(hexc("#d08c4f"), 0.7)
    h = top_z - base[2]
    for x in (-w / 2, w / 2):
        box("lrail", (0.09, 0.09, h), (x, 0, h / 2), m, 0.01, r)
    for i in range(int(h / 0.42)):
        box("lrung", (w, 0.07, 0.07), (0, 0, 0.3 + i * 0.42), m, 0.01, r)
    return r


# ------------------------------------------------------------------ panic gear
def charger(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("charger", loc, parent)
    r.scale = (s,) * 3
    wm = mat(hexc("#f8f9fa"), 0.4)
    box("chb", (0.42, 0.3, 0.42), (0, 0, 0), wm, 0.06, r)
    for x in (-0.09, 0.09):
        box("prong", (0.05, 0.03, 0.18), (x, 0, 0.29), mat(hexc("#ced4da"), 0.3, metal=0.6), 0, r)
    box("cable", (0.06, 0.06, 1.3), (0, 0, -0.86), wm, 0.01, r)
    return r


def cord(points, z=0.21, color="#ff922b"):
    m = mat(hexc(color), 0.5)
    for (ax, ay), (bx, by) in zip(points[:-1], points[1:]):
        L = math.hypot(bx - ax, by - ay)
        b = box("cord", (L + 0.08, 0.09, 0.09), ((ax + bx) / 2, (ay + by) / 2, z), m, 0.03)
        b.rotation_euler = (0, 0, math.atan2(by - ay, bx - ax))
    ex, ey = points[-1]
    box("cplug", (0.5, 0.36, 0.3), (ex, ey, z + 0.1), m, 0.06)


def hamster(loc=(0, 0, 0), parent=None, s=1.0, tired=False):
    """Hamster facing local -y. tired: X eyes + tongue out."""
    r = empty("hamster", loc, parent)
    r.scale = (s,) * 3
    o = mat(hexc("#f4a259"), 0.7)
    w = mat(hexc("#fff4e6"), 0.7)
    blk = mat(hexc("#111111"), 0.3)
    pk = mat(hexc("#ff8fab"), 0.5)
    prim("sphere", "hb", (0, 0, 0.22), (0.26, 0.34, 0.22), o, r, segments=16, ring_count=10)
    prim("sphere", "hbel", (0, -0.1, 0.16), (0.2, 0.24, 0.15), w, r, segments=14, ring_count=8)
    prim("sphere", "hh", (0, -0.3, 0.3), (0.18, 0.17, 0.16), o, r, segments=14, ring_count=8)
    for sx in (-1, 1):
        if tired:
            for ang in (45, -45):
                box("hx", (0.09, 0.02, 0.02), (sx * 0.1, -0.455, 0.37), blk, 0.0, r).rotation_euler = (0, R(ang), 0)
        else:
            prim("sphere", "he", (sx * 0.1, -0.44, 0.36), (0.035,) * 3, blk, r, segments=8, ring_count=6)
        prim("sphere", "hear", (sx * 0.12, -0.24, 0.46), (0.07, 0.03, 0.07), pk, r, segments=10, ring_count=6)
        prim("sphere", "hchk", (sx * 0.12, -0.38, 0.26), (0.08, 0.07, 0.07), w, r, segments=10, ring_count=6)
        for fy in (-0.18, 0.18):
            prim("sphere", "hft", (sx * 0.14, fy, 0.03), (0.05, 0.07, 0.03), pk, r, segments=8, ring_count=6)
    prim("sphere", "hn", (0, -0.47, 0.31), (0.03,) * 3, pk, r, segments=8, ring_count=6)
    if tired:
        box("htng", (0.06, 0.03, 0.09), (0.03, -0.46, 0.2), pk, 0.02, r)
    return r


def hamster_wheel(loc, rot=0.0, radius=0.9):
    """Wheel turning about local x (seen as a circle from +-x). Returns dict(root, wheel, base_z)."""
    r = empty("hwheel", loc)
    r.rotation_euler = (0, 0, rot)
    st = mat(hexc("#adb5bd"), 0.3, metal=0.6)
    rim = mat(hexc("#4dabf7"), 0.35)
    hz = radius + 0.25
    for x in (-0.5, 0.5):
        box("hstand", (0.1, 0.1, hz), (x, 0, hz / 2), st, 0.02, r)
    box("hbase", (1.3, 0.9, 0.1), (0, 0, 0.05), st, 0.03, r)
    wh = empty("hwh", (0, 0, hz), r)
    for x in (-0.35, 0.35):
        prim("torus", "hrim", (x, 0, 0), (radius,) * 3, rim, wh, rot=(0, R(90), 0), major_radius=1.0, minor_radius=0.05)
    for i in range(18):
        a = i / 18 * 6.283
        prim("cyl", "hrung", (0, math.cos(a) * radius, math.sin(a) * radius), (0.025, 0.025, 0.36), st, wh,
             rot=(0, R(90), 0), vertices=6)
    box("haxle", (0.8, 0.06, 0.06), (0, 0, 0), st, 0.01, wh)
    return dict(root=r, wheel=wh, base_z=hz - radius)


def sign_on_stick(loc, lines, rot=0.0, color="#ffffff", txt="#212529", w=0.8, h=0.45, size=0.16):
    r = empty("signstick", loc)
    r.rotation_euler = (0, 0, rot)
    box("ss_stick", (0.04, 0.04, 0.5), (0, 0.02, 0.25), mat(hexc("#8b5a2b"), 0.7), 0.01, r)
    box("ss_board", (w, 0.03, h), (0, 0, 0.5 + h / 2), mat(hexc(color), 0.6), 0.02, r)
    tm = mat(hexc(txt), 0.5)
    for i, ln in enumerate(lines):
        t = text(ln, (0, -0.02, 0.5 + h / 2 + (len(lines) - 1) * size * 0.6 - i * size * 1.2 - size * 0.35), size, tm,
                 parent=r, extrude=0.005)
        t.data.font = U.bold_font()
    return r


# ------------------------------------------------------------------ lab
def lab(x, y, rot=0.0):
    """Science lab, front door on local -y."""
    r = empty("lab", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    wh = mat(hexc("#f1f3f5"), 0.5)
    trim = mat(hexc("#4dabf7"), 0.35)
    gl = mat(hexc("#a5d8ff"), 0.1, emit=0.5)
    box("lbody", (9, 6, 4.4), (0, 0, 2.2), wh, 0.12, r)
    box("lstripe", (9.05, 6.05, 0.3), (0, 0, 4.1), trim, 0.04, r)
    prim("sphere", "ldome", (2.2, 0.6, 4.4), (2.3, 2.3, 2.3), mat(hexc("#ced4da"), 0.25, metal=0.6), r, segments=24,
         ring_count=12)
    box("lslot", (0.7, 0.2, 2.4), (2.2, -1.25, 5.6), mat(hexc("#343a40"), 0.5), 0.05, r).rotation_euler = (R(-35), 0, 0)
    tel = prim("cyl", "ltel", (2.2, -1.7, 6.3), (0.25, 0.25, 1.4), mat(hexc("#495057"), 0.3, metal=0.5), r,
               rot=(R(-55), 0, 0), vertices=16)
    box("ldoor", (2.0, 0.08, 2.6), (-1.5, -3.02, 1.3), gl, 0.04, r)
    box("ldoorline", (0.06, 0.1, 2.6), (-1.5, -3.04, 1.3), trim, 0.0, r)
    for wx in (-3.6, 1.0, 3.4):
        for wz in (1.6, 3.2):
            if wx == 1.0 and wz == 1.6:
                continue
            box("lwin", (1.4, 0.08, 1.0), (wx, -3.02, wz), gl, 0.04, r)
    box("lsignb", (5.4, 0.2, 1.0), (-1.0, -3.12, 5.0), mat(hexc("#1c7ed6"), 0.4), 0.08, r)
    t = text("SCIENCE LAB", (-1.0, -3.25, 4.72), 0.62, mat(hexc("#ffffff"), 0.4, emit=0.8), parent=r, extrude=0.03)
    t.data.font = U.bold_font()
    # the gag sign by the door
    sb = box("lsmall", (2.6, 0.12, 1.15), (1.55, -3.1, 1.25), mat(hexc("#fff3bf"), 0.6), 0.04, r)
    for i, (ln, sz, col) in enumerate((("SMARTEST", 0.26, "#212529"), ("SCIENTIST IN TOWN", 0.2, "#212529"),
                                       ("(ONLY SCIENTIST IN TOWN)", 0.13, "#e03131"))):
        tt = text(ln, (1.55, -3.18, 1.55 - i * 0.33), sz, mat(hexc(col), 0.5), parent=r, extrude=0.005)
        tt.data.font = U.bold_font()
    dish = prim("cone", "ldish", (-3.2, 0.5, 5.2), (0.9, 0.9, 0.35), mat(hexc("#f8f9fa"), 0.4), r,
                rot=(R(-120), 0, R(20)), vertices=24)
    box("ldishp", (0.12, 0.12, 0.9), (-3.2, 0.5, 4.75), mat(hexc("#adb5bd"), 0.4, metal=0.5), 0.02, r)
    lights = []
    for i, (lx, col) in enumerate(((-4.2, "#ff6b6b"), (-2.8, "#51cf66"), (0.4, "#ffd43b"), (4.2, "#cc5de8"))):
        lights.append(prim("sphere", "llight", (lx, -3.0, 4.6), (0.14,) * 3, mat(hexc(col), 0.3, emit=5), r,
                           segments=10, ring_count=6))
    return r


def lab_interior(w=10, d=7, h=4.2):
    """Lab room: back wall at y=+d/2, desk with a secret drawer at the origin. Camera side is -y."""
    K.world("indoor")
    wall = mat(hexc("#e7f5ff"), 0.7)
    flo = mat(hexc("#dee2e6"), 0.6)
    box("lfloor", (w, d, 0.1), (0, 0, -0.05), flo, 0)
    box("lwallb", (w, 0.2, h), (0, d / 2, h / 2), wall, 0)
    for sx in (-1, 1):
        box("lwalls", (0.2, d, h), (sx * w / 2, 0, h / 2), wall, 0)
    for i in range(-4, 5):
        box("ltile", (0.03, d, 0.005), (i * 1.0, 0, 0.002), mat(hexc("#ced4da"), 0.6), 0)
    # shelves with glowing beakers
    sh = mat(hexc("#a0683c"), 0.6)
    cols = ["#69db7c", "#ff8787", "#74c0fc", "#ffd43b", "#da77f2", "#63e6be"]
    rnd = random.Random(2)
    for zz in (1.6, 2.5, 3.4):
        box("lshelf", (3.6, 0.5, 0.1), (-2.9, d / 2 - 0.3, zz), sh, 0.02)
        for k in range(5):
            c = cols[rnd.randint(0, 5)]
            hh = rnd.uniform(0.3, 0.55)
            prim("cyl", "beaker", (-4.4 + k * 0.72, d / 2 - 0.3, zz + 0.05 + hh / 2), (0.16, 0.16, hh / 2),
                 mat(hexc(c), 0.2, emit=1.4), vertices=14)
    # chalkboard
    box("lboard", (3.6, 0.1, 2.0), (2.6, d / 2 - 0.12, 2.5), mat(hexc("#2b4a3a"), 0.8), 0.04)
    chalk = mat(hexc("#f8f9fa"), 0.6, emit=0.3)
    for i, (ln, sz) in enumerate((("E = mc²", 0.36), ("VIEWER = ?", 0.32), ("2 + 2 = FISH", 0.24))):
        tt = text(ln, (2.6, d / 2 - 0.18, 3.05 - i * 0.55), sz, chalk, extrude=0.002)
    # desk + drawer (drawer slides toward -y)
    dk = mat(hexc("#8d5a35"), 0.55)
    box("dtop", (2.6, 1.3, 0.12), (0, 0, 1.0), dk, 0.03)
    for sx in (-1.2, 1.2):
        box("dside", (0.12, 1.2, 0.94), (sx, 0, 0.47), dk, 0.02)
    box("dback", (2.4, 0.08, 0.94), (0, 0.6, 0.47), dk, 0.02)
    drawer = empty("drawer", (0, 0, 0.8))
    box("drbox", (1.2, 1.1, 0.24), (0, 0.0, 0), mat(hexc("#6f4524"), 0.6), 0.02, drawer)
    box("drfront", (1.3, 0.08, 0.3), (0, -0.6, 0.0), dk, 0.02, drawer)
    prim("sphere", "drknob", (0, -0.67, 0.0), (0.06,) * 3, mat(hexc("#fab005"), 0.3, metal=0.7), drawer,
         segments=10, ring_count=6)
    glow = box("drglow", (1.05, 0.95, 0.02), (0, 0.0, 0.0), mat(hexc("#fff3bf"), 0.3, emit=6), 0, drawer)
    # computer + bubbling flask on the desk
    box("lmon", (1.0, 0.1, 0.7), (-0.7, 0.35, 1.5), mat(hexc("#212529"), 0.4), 0.04)
    box("lmons", (0.9, 0.02, 0.6), (-0.7, 0.29, 1.5), mat(hexc("#63e6be"), 0.3, emit=1.5), 0.0)
    prim("sphere", "flask", (0.85, 0.3, 1.25), (0.2, 0.2, 0.2), mat(hexc("#ff8787"), 0.15, emit=1.5), segments=14,
         ring_count=8)
    return dict(drawer=drawer, glow=glow)


def remote(loc=(0, 0, 0), parent=None, s=1.0, rot=(0, 0, 0), dead=False):
    """Viewer Control remote, long axis local z, buttons face local -y. Returns dict(root, led, follow)."""
    r = empty("remote", loc, parent)
    r.rotation_euler = rot
    r.scale = (s,) * 3
    box("rb", (0.42, 0.16, 1.15), (0, 0, 0), mat(hexc("#212529"), 0.35), 0.07, r)
    box("rlab", (0.36, 0.02, 0.2), (0, -0.081, 0.42), mat(hexc("#fab005"), 0.4, emit=0.4), 0.02, r)
    for i, ln in enumerate(("VIEWER", "CONTROL")):
        t = text(ln, (0, -0.093, 0.455 - i * 0.075), 0.062, mat(hexc("#212529"), 0.5), parent=r, extrude=0.002)
        t.data.font = U.bold_font()
    labels = (("BREATHE", "#4dabf7"), ("TONGUE", "#ff8787"), ("GIRAFFE", "#f783ac"))
    for i, (ln, col) in enumerate(labels):
        z = 0.2 - i * 0.2
        box("rbtn", (0.16, 0.05, 0.1), (-0.08, -0.09, z), mat(hexc(col), 0.3, emit=0.6), 0.03, r)
        t = text(ln, (0.11, -0.093, z - 0.02), 0.042, mat(hexc("#f8f9fa"), 0.5), parent=r, extrude=0.002)
        t.data.font = U.bold_font()
    fb = box("rfollow", (0.3, 0.06, 0.15), (0, -0.095, -0.37), mat(hexc("#fa5252"), 0.3, emit=0.9), 0.05, r)
    t = text("FOLLOW", (0, -0.13, -0.395), 0.055, mat(hexc("#ffffff"), 0.4, emit=0.6), parent=r, extrude=0.002)
    t.data.font = U.bold_font()
    lm = mat(hexc("#495057"), 0.4) if dead else mat(hexc("#51cf66"), 0.3, emit=5)
    led = prim("sphere", "rled", (0, 0, 0.6), (0.05,) * 3, lm, r, segments=10, ring_count=6)
    return dict(root=r, led=led, follow=fb)


# ------------------------------------------------------------------ pink giraffe
def giraffe(loc, rot=0.0, s=1.0):
    """Pink giraffe facing local -y. Returns dict(root, neck, head)."""
    r = empty("giraffe", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    pk = mat(hexc("#ff8cc6"), 0.6)
    sp = mat(hexc("#e64980"), 0.6)
    hf = mat(hexc("#5c3d2e"), 0.6)
    lt = mat(hexc("#ffd6ec"), 0.6)
    blk = mat(hexc("#111111"), 0.3)
    box("gbody", (1.3, 2.4, 1.2), (0, 0.2, 2.7), pk, 0.3, r)
    for sx in (-0.4, 0.4):
        for sy in (-0.7, 1.1):
            box("gleg", (0.3, 0.3, 2.2), (sx, sy, 1.1), pk, 0.08, r)
            box("ghoof", (0.33, 0.33, 0.2), (sx, sy, 0.1), hf, 0.04, r)
    rnd = random.Random(3)
    for i in range(10):
        sx = rnd.choice((-1, 1))
        box("gspot", (0.03, rnd.uniform(0.3, 0.5), rnd.uniform(0.25, 0.4)),
            (sx * 0.66, rnd.uniform(-0.8, 1.2), rnd.uniform(2.4, 3.1)), sp, 0.04, r)
    box("gtail", (0.1, 0.1, 0.9), (0, 1.45, 2.6), pk, 0.02, r).rotation_euler = (R(-20), 0, 0)
    neck = empty("gneck", (0, -0.8, 3.0), r)
    box("gnk", (0.5, 0.55, 3.0), (0, 0, 1.5), pk, 0.12, neck)
    for i in range(4):
        box("gnspot", (0.52, 0.2, 0.25), (0, -0.05, 0.6 + i * 0.65), sp, 0.04, neck)
    box("gmane", (0.12, 0.2, 2.8), (0, 0.3, 1.55), sp, 0.04, neck)
    neck.rotation_euler = (R(-12), 0, 0)
    head = empty("ghead", (0, 0, 3.0), neck)
    box("ghd", (0.6, 1.0, 0.6), (0, -0.25, 0.2), pk, 0.18, head)
    box("gsnout", (0.5, 0.4, 0.42), (0, -0.75, 0.1), lt, 0.14, head)
    for sx in (-1, 1):
        prim("sphere", "geye", (sx * 0.24, -0.45, 0.38), (0.09, 0.07, 0.11), blk, head, segments=10, ring_count=6)
        box("glash", (0.1, 0.02, 0.03), (sx * 0.26, -0.53, 0.5), blk, 0.0, head).rotation_euler = (0, R(sx * 20), 0)
        box("gear", (0.3, 0.1, 0.14), (sx * 0.42, -0.05, 0.42), pk, 0.04, head).rotation_euler = (0, R(sx * 25), 0)
        prim("cyl", "goss", (sx * 0.15, 0.05, 0.62), (0.05, 0.05, 0.16), pk, head, vertices=8)
        prim("sphere", "gossb", (sx * 0.15, 0.05, 0.8), (0.08,) * 3, sp, head, segments=8, ring_count=6)
        prim("sphere", "gnos", (sx * 0.1, -0.96, 0.18), (0.035,) * 3, sp, head, segments=8, ring_count=6)
    # tiny top hat
    hat = empty("ghat", (0.0, 0.1, 0.92), head)
    prim("cyl", "ghatb", (0, 0, 0), (0.2, 0.2, 0.02), blk, hat, vertices=16)
    prim("cyl", "ghatt", (0, 0, 0.13), (0.13, 0.13, 0.13), blk, hat, vertices=16)
    box("ghatr", (0.27, 0.27, 0.04), (0, 0, 0.04), mat(hexc("#e64980"), 0.4), 0.0, hat)
    hat.rotation_euler = (0, R(12), 0)
    return dict(root=r, neck=neck, head=head)
