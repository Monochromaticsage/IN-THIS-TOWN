"""Props for video 5: 'In this town, the letter S is banned'."""
import math, os, random
import kit as K
import props as P
import props2 as Q
import props3 as U
from kit import box, prim, empty, mat, hexc, text, vis

bpy = K.bpy
R = math.radians
TEX = K.TEX

TEACHER = dict(shirt="#e8590c", pants="#495057", hair="girl", hair_color="#7a3b12", glasses=True)
COP = dict(shirt="#1c3d8f", pants="#1c3d8f", hair="cap", hair_color="#3b2314", hoodie=False, tie="#212529")
ROBBER = dict(shirt="#343a40", pants="#212529", hair="cap", hair_color="#111111", hoodie=False)
VENDOR = dict(shirt="#ffffff", pants="#f06595", hair="cap", hair_color="#5a2e14", hoodie=False)
MAYOR = P.MAYOR
FRIEND = U.FRIEND


def recolor(c, suffixes, color):
    m = mat(hexc(color), 0.5)
    for o in [c.root] + list(c.root.children_recursive):
        if any(o.name.startswith(c.name + s) for s in suffixes) and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(m)


def cop(name, loc, rot=180, face="determined"):
    c = P.char(name, loc, rot, COP, face=face)
    recolor(c, ("_cap", "_brim"), "#1c3d8f")
    box(name + "_badge", (0.16, 0.03, 0.18), (0.22, -0.245, 0.72), mat(hexc("#fab005"), 0.3, metal=0.6), 0.02, c.hip)
    return c


def robber(name, loc, rot=180, face="sly"):
    c = P.char(name, loc, rot, ROBBER, face=face)
    recolor(c, ("_cap", "_brim"), "#111111")
    wm = mat(hexc("#f8f9fa"), 0.6)
    for z in (0.18, 0.42, 0.66):
        box(name + "_stripe", (0.92, 0.48, 0.09), (0, 0, z), wm, 0.02, c.hip)
    box(name + "_mask", (0.68, 0.05, 0.13), (0, -0.31, 0.43), mat(hexc("#111111"), 0.4), 0.03, c.neck)
    return c


def vendor(name, loc, rot=180, face="happy"):
    c = P.char(name, loc, rot, VENDOR, face=face)
    recolor(c, ("_cap", "_brim"), "#f06595")
    return c


# ------------------------------------------------------------------ speech bubbles (every T-H line is shown)
def bubble(lines, loc, cam, f_on, f_off=None, size=0.22, color="#ffffff", txt="#212529", tail=-1, zrot=None):
    """Comic speech bubble facing the camera. lines: list of strings. tail: -1 left / +1 right / 0 none."""
    r = empty("bubble", loc)
    r.rotation_euler = (0, 0, U.face_to(loc, cam) if zrot is None else zrot)
    w = max(len(l) for l in lines) * size * 0.72 + size * 1.4
    h = len(lines) * size * 1.3 + size * 0.9
    bev = min(w, h) * 0.32
    box("bub", (w, 0.06, h), (0, 0.0, 0), mat(hexc(color), 0.5, emit=0.6), bev, r, seg=5)
    box("bubo", (w + 0.07, 0.04, h + 0.07), (0, 0.035, 0), mat(hexc("#212529"), 0.5), bev, r, seg=5)
    if tail:
        t = prim("cone", "bubt", (tail * w * 0.22, 0.0, -h / 2 - size * 0.35), (size * 0.38, 0.03, size * 0.6),
                 mat(hexc(color), 0.5, emit=0.6), r, rot=(0, R(180 + tail * 25), 0), vertices=3)
    tm = mat(hexc(txt), 0.5)
    n = len(lines)
    for i, ln in enumerate(lines):
        t = text(ln, (0, -0.04, (n / 2 - i - 0.5) * size * 1.3 - size * 0.36), size, tm, parent=r, extrude=0.01)
        t.data.font = U.bold_font()
    r.scale = (0.01,) * 3
    r.keyframe_insert("scale", frame=max(1, f_on - 1))
    r.scale = (1.15,) * 3
    r.keyframe_insert("scale", frame=f_on + 3)
    r.scale = (1.0,) * 3
    r.keyframe_insert("scale", frame=f_on + 6)
    vis(r, f_on, f_off)
    return r


# ------------------------------------------------------------------ the seam poster (9:16, emissive)
def poster_board(loc, rot=0.0, tex="poster_nos.png", W=3.6, posts=True):
    H = W * 16 / 9
    r = empty("board", loc)
    r.rotation_euler = (0, 0, rot)
    fm = mat(hexc("#495057"), 0.4, metal=0.4)
    box("bframe", (W + 0.3, 0.2, H + 0.3), (0, 0.12, 0), fm, 0.05, r)
    if posts:
        for sx in (-W * 0.35, W * 0.35):
            box("bpost", (0.22, 0.22, loc[2] - H / 2), (sx, 0.2, -H / 2 - (loc[2] - H / 2) / 2), fm, 0.03, r)
    scr = prim("plane", "poster", (0, -0.011, 0), (W / 2, H / 2, 1), Q.emit_img(os.path.join(TEX, tex), 1.0), r,
               rot=(R(90), 0, 0), size=2)
    return dict(root=r, center=tuple(loc), rot=rot, W=W, H=H, screen=scr)


def fill_pose(pb, fill=1.04, lens=30, off=0.011):
    hf = math.atan((18.0 * 9 / 16) / lens)
    d = (pb["W"] / fill) / (2 * math.tan(hf))
    x, y, z = pb["center"]
    a = pb["rot"]
    nx, ny = math.sin(a), -math.cos(a)
    return (x + nx * (d + off), y + ny * (d + off), z), (x, y, z)


def screen(loc, rot=0.0, tex="tv_mayor.png", W=4.0, frame="#212529"):
    H = W * 9 / 16
    r = empty("bigscreen", loc)
    r.rotation_euler = (0, 0, rot)
    box("scrf", (W + 0.25, 0.25, H + 0.25), (0, 0.13, 0), mat(hexc(frame), 0.4), 0.05, r)
    prim("plane", "scr", (0, -0.011, 0), (W / 2, H / 2, 1), Q.emit_img(os.path.join(TEX, tex), 1.3), r,
         rot=(R(90), 0, 0), size=2)
    return r


# ------------------------------------------------------------------ town square
HALL = (0.0, 13.0)
POSTER = (-7.2, 7.6, 4.3)


def plaza(seed=5):
    st = mat(hexc("#e9ecef"), 0.8)
    box("plaza", (44, 26, 0.1), (0, 4, 0.05), st, 0)
    lm = mat(hexc("#ced4da"), 0.8)
    for i in range(-22, 23, 2):
        box("pl", (0.04, 26, 0.01), (i, 4, 0.105), lm, 0)
    for j in range(-9, 18, 2):
        box("pl", (44, 0.04, 0.01), (0, j, 0.105), lm, 0)
    rnd = random.Random(seed)
    for x in (-16, 16):
        for y in (-2, 5):
            K.tree(x, y, 1.1, seed=rnd.randint(0, 9))
    for x in (-11, 11):
        K.lamp(x, 3.0)
    for i, (x, rot) in enumerate(((-18.5, -math.pi / 2), (18.5, math.pi / 2))):
        for k, y in enumerate((-4, 3, 10)):
            K.house(x, y, rot=rot, seed=seed + i * 3 + k, floors=2 if k % 2 else 1)
    for x in (-5, 5):
        box("bench", (2.0, 0.6, 0.12), (x, 1.5, 0.55), mat(hexc("#8b5a2b"), 0.6), 0.03)
        for sx in (-0.8, 0.8):
            box("benchl", (0.1, 0.5, 0.5), (x + sx, 1.5, 0.25), mat(hexc("#495057"), 0.4), 0.01)


def town_square(seed=5, poster="poster_nos.png", night=False, clouds=True):
    K.SUN_FROM = (-7, -9, 11)
    K.world("night" if night else "day")
    K.ground()
    plaza(seed)
    K.town_hall(*HALL)
    pb = poster_board(POSTER, 0.0, poster) if poster else None
    K.backdrop()
    if clouds and not night:
        for k in range(6):
            K.cloud(-36 + k * 14, 72 + (k % 2) * 12, 15 + (k % 3) * 4, 1.6 + (k % 2) * 0.4, seed=k + 3)
    return pb


# ------------------------------------------------------------------ gags
def cage(loc, s=1.0):
    r = empty("cage", loc)
    r.scale = (s,) * 3
    m = mat(hexc("#495057"), 0.3, metal=0.7)
    for z in (0.05, 2.9):
        for (cx, cy, sx, sy) in ((0, -0.8, 1.7, 0.1), (0, 0.8, 1.7, 0.1), (-0.8, 0, 0.1, 1.7), (0.8, 0, 0.1, 1.7)):
            box("cbar", (sx, sy, 0.1), (cx, cy, z), m, 0.02, r)
    for i in range(5):
        for side in (-0.8, 0.8):
            x = -0.8 + i * 0.4
            prim("cyl", "cv", (x, side, 1.47), (0.04, 0.04, 1.45), m, r, vertices=8)
            prim("cyl", "cv", (side, x, 1.47), (0.04, 0.04, 1.45), m, r, vertices=8)
    box("ctop", (1.7, 1.7, 0.08), (0, 0, 2.95), m, 0.02, r)
    return r


def money_bag(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("mbag", loc, parent)
    r.scale = (s,) * 3
    bm = mat(hexc("#e9e3c9"), 0.8)
    prim("sphere", "mb", (0, 0, 0), (0.32, 0.28, 0.34), bm, r, segments=14, ring_count=8)
    box("mbn", (0.16, 0.16, 0.14), (0, 0, 0.36), bm, 0.04, r)
    box("mbt", (0.2, 0.2, 0.04), (0, 0, 0.3), mat(hexc("#8b5a2b"), 0.6), 0.01, r)
    t = text("$", (0, -0.29, -0.12), 0.32, mat(hexc("#2f9e44"), 0.4), parent=r, extrude=0.02)
    return r


def ice_cream_kiosk(x, y, rot=0.0):
    """Front (counter) on local -y."""
    r = empty("kiosk", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    pk = mat(hexc("#ffdeeb"), 0.6)
    wh = mat(hexc("#ffffff"), 0.5)
    box("kbody", (4.0, 2.4, 1.2), (0, 0, 0.6), pk, 0.06, r)
    box("kcounter", (4.2, 0.6, 0.12), (0, -1.1, 1.26), wh, 0.03, r)
    box("kback", (4.0, 0.2, 2.6), (0, 1.1, 2.5), pk, 0.05, r)
    for sx in (-1.9, 1.9):
        box("kpost", (0.14, 0.14, 2.6), (sx, -1.0, 2.5), wh, 0.02, r)
    for i in range(8):
        col = "#f06595" if i % 2 == 0 else "#ffffff"
        b = box("kawn", (0.55, 2.8, 0.1), (-1.93 + i * 0.55, -0.4, 3.9), mat(hexc(col), 0.5), 0.02, r)
        b.rotation_euler = (R(-12), 0, 0)
    cone = empty("kcone", (0, 0.2, 4.4), r)
    prim("cone", "kcn", (0, 0, 0.6), (0.6, 0.6, 1.2), mat(hexc("#e8a33d"), 0.6), cone, rot=(R(180), 0, 0), vertices=16)
    for i, c in enumerate(("#ff8fab", "#fff3bf", "#8b5a2b")):
        prim("sphere", "ksc", (0, 0, 1.3 + i * 0.55), (0.62,) * 3, mat(hexc(c), 0.5), cone, segments=16, ring_count=10)
    t = text("ICE CREAM", (0, -1.42, 3.95), 0.38, mat(hexc("#c2255c"), 0.5), parent=r, extrude=0.02)
    t.rotation_euler = (R(78), 0, 0)
    for i, c in enumerate(("#ff8fab", "#fff3bf", "#8b5a2b", "#b2f2bb")):
        box("ktub", (0.5, 0.4, 0.2), (-1.2 + i * 0.75, -0.6, 1.3), mat(hexc(c), 0.5), 0.04, r)
    return r


def sock_cone(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("sockcone", loc, parent)
    r.scale = (s,) * 3
    prim("cone", "scn", (0, 0, 0), (0.12, 0.12, 0.3), mat(hexc("#e8a33d"), 0.6), r, rot=(R(180), 0, 0), vertices=12)
    sm = mat(hexc("#f8f9fa"), 0.8)
    box("sock1", (0.14, 0.14, 0.36), (0, 0, 0.42), sm, 0.05, r)
    box("sock2", (0.14, 0.3, 0.14), (0, -0.1, 0.62), sm, 0.05, r)
    for z in (0.3, 0.38):
        box("sockst", (0.15, 0.15, 0.03), (0, 0, z), mat(hexc("#e03131"), 0.5), 0.01, r)
    return r


def robot(loc, rot=0.0, s=1.0):
    """Grey robot facing local -y. Returns dict(root, head, arms, eyes)."""
    r = empty("robot", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    g = mat(hexc("#adb5bd"), 0.3, metal=0.5)
    dk = mat(hexc("#495057"), 0.4)
    box("rbody", (1.0, 0.7, 1.1), (0, 0, 1.25), g, 0.08, r)
    box("rpanel", (0.5, 0.04, 0.4), (0, -0.36, 1.35), dk, 0.03, r)
    for i, c in enumerate(("#fa5252", "#51cf66", "#fab005")):
        prim("sphere", "rbt", (-0.14 + i * 0.14, -0.39, 1.35), (0.04,) * 3, mat(hexc(c), 0.3, emit=3), r, segments=8,
             ring_count=6)
    for sx in (-0.25, 0.25):
        box("rleg", (0.28, 0.3, 0.7), (sx, 0, 0.35), dk, 0.04, r)
    arms = []
    for sx in (-0.62, 0.62):
        a = empty("rarm", (sx, 0, 1.7), r)
        box("rarmb", (0.22, 0.22, 0.8), (0, 0, -0.4), g, 0.05, a)
        box("rclaw", (0.28, 0.24, 0.16), (0, 0, -0.85), dk, 0.04, a)
        arms.append(a)
    head = empty("rhead", (0, 0, 1.85), r)
    box("rhd", (0.8, 0.7, 0.6), (0, 0, 0.3), g, 0.08, head)
    eyes = []
    for sx in (-0.18, 0.18):
        prim("sphere", "reyew", (sx, -0.34, 0.36), (0.12, 0.05, 0.12), mat(hexc("#ffffff"), 0.3, emit=0.6), head,
             segments=12, ring_count=8)
        eyes.append(prim("sphere", "reyep", (sx, -0.38, 0.36), (0.05, 0.03, 0.05), mat(hexc("#212529"), 0.3), head,
                         segments=8, ring_count=6))
    box("rmouth", (0.36, 0.04, 0.1), (0, -0.36, 0.14), dk, 0.02, head)
    box("rant", (0.04, 0.04, 0.3), (0, 0, 0.75), dk, 0.0, head)
    prim("sphere", "rantb", (0, 0, 0.92), (0.07,) * 3, mat(hexc("#fa5252"), 0.3, emit=4), head, segments=8, ring_count=6)
    return dict(root=r, head=head, arms=arms)


def news_podium(x, y, rot=0.0, label="MAYOR"):
    r = empty("npod", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    pm = mat(hexc("#1c3d8f"), 0.5)
    box("np", (1.4, 0.8, 1.25), (0, 0, 0.62), pm, 0.05, r)
    box("npt", (1.6, 1.0, 0.1), (0, 0, 1.28), pm, 0.03, r)
    t = text(label, (0, -0.42, 0.75), 0.24, mat(hexc("#ffffff"), 0.4, emit=0.4), parent=r, extrude=0.01)
    t.data.font = U.bold_font()
    for i, c in enumerate(("#212529", "#e03131", "#212529")):
        mic = empty("mic", (-0.3 + i * 0.3, -0.3, 1.33), r)
        box("micst", (0.03, 0.03, 0.3), (0, 0, 0.15), mat(hexc("#495057"), 0.4), 0, mic).rotation_euler = (R(-20), 0, 0)
        prim("sphere", "micb", (0, -0.06, 0.32), (0.06, 0.06, 0.08), mat(hexc(c), 0.4), mic, segments=8, ring_count=6)
    return r


def curtain(x, y, z_top=4.0, w=3.0, rot=0.0, gap=0.0, color="#c92a2a"):
    """Pleated stage curtain along local x. gap = opening in the middle (m)."""
    r = empty("curtain", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    m = mat(hexc(color), 0.7)
    n = int(w / 0.24)
    for i in range(n):
        px = -w / 2 + (i + 0.5) * w / n
        if abs(px) < gap / 2:
            continue
        prim("cyl", "pleat", (px, (i % 2) * 0.06, z_top / 2), (0.14, 0.14, z_top / 2), m, r, vertices=10)
    box("crod", (w + 0.3, 0.08, 0.08), (0, 0, z_top + 0.05), mat(hexc("#fab005"), 0.3, metal=0.7), 0.01, r)
    return r


def mirror_frame(x, y, z=1.4, w=1.3, h=2.4, rot=0.0):
    r = empty("mirror", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    gm = mat(hexc("#fab005"), 0.3, metal=0.7)
    for (cx, cz, sx, sz) in ((0, z + h / 2, w + 0.2, 0.12), (0, z - h / 2, w + 0.2, 0.12),
                             (-w / 2, z, 0.12, h), (w / 2, z, 0.12, h)):
        box("mfr", (sx, 0.12, sz), (cx, 0, cz), gm, 0.03, r)
    return r


def snake(loc, rot=0.0, s=1.0, color="#51cf66"):
    r = empty("snake", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    m = mat(hexc(color), 0.5)
    for i in range(12):
        a = i * 0.6
        prim("sphere", "snk", (math.sin(a) * 0.18, i * 0.13 - 0.8, 0.0), (0.09,) * 3, m, r, segments=10, ring_count=6)
    hd = prim("sphere", "snkh", (0, -0.92, 0.02), (0.12, 0.15, 0.09), m, r, segments=12, ring_count=8)
    for sx in (-0.05, 0.05):
        prim("sphere", "snke", (sx, -1.02, 0.08), (0.025,) * 3, mat(hexc("#111111"), 0.3), r, segments=8, ring_count=6)
    box("snkt", (0.02, 0.12, 0.01), (0, -1.12, 0.0), mat(hexc("#e03131"), 0.4), 0, r)
    return r


def tumbleweed(loc, s=1.0):
    r = empty("tumble", loc)
    o = prim("ico", "tw", (0, 0, 0), (0.6 * s,) * 3, mat(hexc("#a47148"), 0.9), r, subdivisions=2)
    wf = o.modifiers.new("wf", "WIREFRAME")
    wf.thickness = 0.05
    o2 = prim("ico", "tw2", (0, 0, 0), (0.45 * s,) * 3, mat(hexc("#8d5a35"), 0.9), r, subdivisions=1)
    wf2 = o2.modifiers.new("wf", "WIREFRAME")
    wf2.thickness = 0.04
    o2.rotation_euler = (0.5, 0.3, 0.2)
    return r


def pizza_slice(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("pizza", loc, parent)
    r.scale = (s,) * 3
    pz = prim("cone", "pz", (0, 0, 0), (0.3, 0.3, 0.03), mat(hexc("#ffd43b"), 0.6), r, vertices=3)
    pz.rotation_euler = (R(90), 0, 0)
    box("pzc", (0.5, 0.08, 0.08), (0, 0.0, 0.16), mat(hexc("#d08c4f"), 0.7), 0.03, r)
    for (px, pzz) in ((-0.06, 0.05), (0.07, 0.02), (0.0, -0.08)):
        prim("cyl", "pep", (px, -0.03, pzz), (0.045, 0.045, 0.01), mat(hexc("#e03131"), 0.5), r,
             rot=(R(90), 0, 0), vertices=10)
    return r


def pencil(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("pencil", loc, parent)
    r.scale = (s,) * 3
    prim("cyl", "pnb", (0, 0, 0), (0.06, 0.06, 0.5), mat(hexc("#fab005"), 0.5), r, vertices=6)
    prim("cone", "pnt", (0, 0, 0.6), (0.06, 0.06, 0.1), mat(hexc("#e9c79a"), 0.6), r, vertices=6)
    box("pne", (0.12, 0.12, 0.12), (0, 0, -0.55), mat(hexc("#ff8fab"), 0.6), 0.02, r)
    return r


def protest_sign(parent=None, loc=(0, 0, 0), lines=("FREE THE $",), color="#ffffff", txt="#e03131", s=1.0):
    r = empty("psign", loc, parent)
    r.scale = (s,) * 3
    box("pst", (0.06, 0.06, 1.2), (0, 0, 0), mat(hexc("#8b5a2b"), 0.7), 0.01, r)
    w = max(len(l) for l in lines) * 0.16 + 0.3
    box("psb", (w, 0.04, 0.32 * len(lines) + 0.2), (0, 0, 0.75), mat(hexc(color), 0.6), 0.02, r)
    tm = mat(hexc(txt), 0.5)
    n = len(lines)
    for i, ln in enumerate(lines):
        t = text(ln, (0, -0.03, 0.75 + (n / 2 - i - 0.5) * 0.32 - 0.08), 0.22, tm, parent=r, extrude=0.005)
        t.data.font = U.bold_font()
    return r


def flashlight(parent=None, loc=(0, 0, 0)):
    r = empty("flash", loc, parent)
    box("flb", (0.12, 0.12, 0.36), (0, 0, 0), mat(hexc("#343a40"), 0.4), 0.03, r)
    box("flh", (0.18, 0.18, 0.1), (0, 0, -0.22), mat(hexc("#fff3bf"), 0.3, emit=6), 0.03, r)
    return r


def falling_banner(loc, f_drop, tex="poster_nop.png", W=3.2):
    """A NO P poster that unrolls downward from its top edge at f_drop."""
    pb = poster_board(loc, 0.0, tex, W=W, posts=False)
    r = pb["root"]
    top = loc[2] + pb["H"] / 2
    piv = empty("bannerpiv", (loc[0], loc[1], top))
    r.parent = piv
    r.location = (0, 0, -pb["H"] / 2)
    piv.scale = (1, 1, 0.02)
    piv.keyframe_insert("scale", frame=f_drop)
    piv.scale = (1, 1, 1.08)
    piv.keyframe_insert("scale", frame=f_drop + 6)
    piv.scale = (1, 1, 1.0)
    piv.keyframe_insert("scale", frame=f_drop + 10)
    vis(piv, f_drop, None)
    return pb
