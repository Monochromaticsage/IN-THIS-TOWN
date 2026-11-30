"""Extra props/sets for the story videos (built on kit.py)."""
import math, os, random
import kit as K
from kit import box, prim, empty, mat, hexc, text, vis, bpy

WHITE = lambda: mat(hexc("#ffffff"), 0.5)


# ------------------------------------------------------------- characters
def dog(name, loc=(0, 0, 0), rot=0, color="#c98b4a", scale=0.8, ear="#7a4a22"):
    r = empty(name, loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (scale,) * 3
    m = mat(hexc(color), 0.7)
    em = mat(hexc(ear), 0.7)
    body = empty(name + "_b", (0, 0, 0), r)
    box(name + "_body", (0.6, 1.0, 0.55), (0, 0.15, 0.55), m, 0.14, body)
    legs = []
    for i, (x, y) in enumerate(((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.5), (0.2, 0.5))):
        lg = empty(name + f"_lg{i}", (x, y, 0.4), body)
        box(name + "_leg", (0.18, 0.18, 0.4), (0, 0, -0.2), m, 0.05, lg)
        legs.append(lg)
    head = empty(name + "_neck", (0, -0.3, 0.85), body)
    box(name + "_head", (0.66, 0.6, 0.56), (0, 0, 0.22), m, 0.15, head)
    box(name + "_snout", (0.34, 0.2, 0.22), (0, -0.36, 0.1), m, 0.08, head)
    for x in (-0.36, 0.36):
        box(name + "_ear", (0.14, 0.3, 0.42), (x, 0.02, 0.24), em, 0.06, head)
    tail = empty(name + "_tailroot", (0, 0.65, 0.7), body)
    box(name + "_tail", (0.12, 0.12, 0.45), (0, 0, 0.22), m, 0.05, tail)
    tail.rotation_euler = (math.radians(-35), 0, 0)
    prim("plane", name + "_face", (0, -0.305, 0.25), (0.3, 0.28, 1),
         K.img_mat(os.path.join(K.TEX, "dog_happy.png")), head, rot=(math.radians(90), 0, 0), size=2)
    return {"root": r, "body": body, "head": head, "tail": tail, "legs": legs}


def dog_walk(dg, f0, f1, start, end, step=4):
    r = dg["root"]
    d = (end[0] - start[0], end[1] - start[1])
    r.rotation_euler = (0, 0, math.atan2(d[0], -d[1]))
    r.location = (start[0], start[1], r.location.z)
    r.keyframe_insert("location", frame=f0)
    r.location = (end[0], end[1], r.location.z)
    r.keyframe_insert("location", frame=f1)
    K._linear(r)
    f, i = f0, 0
    while f <= f1:
        s = 1 if i % 2 else -1
        for j, lg in enumerate(dg["legs"]):
            lg.rotation_euler = (math.radians(30 * s * (1 if j in (0, 3) else -1)), 0, 0)
            lg.keyframe_insert("rotation_euler", frame=f)
        dg["body"].location = (0, 0, 0.05 if i % 2 else 0)
        dg["body"].keyframe_insert("location", frame=f)
        dg["tail"].rotation_euler = (math.radians(-35), math.radians(30 * s), 0)
        dg["tail"].keyframe_insert("rotation_euler", frame=f)
        f += step
        i += 1


RUBY = dict(shirt="#ff5d8f", pants="#5a4fcf", hair="girl", hair_color="#5a2e14")
COPY = dict(shirt="#ffd23f", pants="#343a40", hair="ponytail", hair_color="#e8a33d")
GRANNY = dict(shirt="#b197fc", pants="#868e96", hair="granny", hair_color="#f1f3f5", glasses=True)
LONGGUY = dict(shirt="#2f9bff", pants="#2b2f3a", hair="curly", hair_color="#4a2a12")
WIFE = dict(shirt="#ff5fa2", pants="#5c3d99", hair="ponytail", hair_color="#7a3b12")
LADY = dict(shirt="#20c997", pants="#495057", hair="girl", hair_color="#1b1b1b")
LAMPMAN = dict(shirt="#ff922b", pants="#364fc7", hair="cap", hair_color="#3b2314")
MAYOR = dict(shirt="#2b2f3a", pants="#2b2f3a", hair="bald", hair_color="#adb5bd", tie="#e03131", hoodie=False)

CROWD = [dict(shirt=c, pants=p, hair=h, hair_color=hc) for c, p, h, hc in [
    ("#ff6b6b", "#1c7ed6", "boy", "#3b2314"), ("#51cf66", "#343a40", "ponytail", "#1b1b1b"),
    ("#fcc419", "#5c3d99", "curly", "#2b1a10"), ("#845ef7", "#495057", "cap", "#3b2314"),
    ("#22b8cf", "#212529", "girl", "#7a3b12"), ("#ff922b", "#1864ab", "boy", "#e8a33d"),
    ("#f06595", "#2b8a3e", "ponytail", "#5a2e14"), ("#94d82d", "#364fc7", "curly", "#4a2a12")]]


def char(name, loc, rot_deg=180, spec=None, **kw):
    d = dict(spec or {})
    d.update(kw)
    return K.Char(name, loc, rot=math.radians(rot_deg), **d)


# ------------------------------------------------------------- town props
def church(x, y, rot=0):
    r = empty("church", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    wm = mat(hexc("#f8f9fa"), 0.6)
    rm = mat(hexc("#c92a2a"), 0.6)
    box("cbody", (6, 9, 6), (0, 3, 3), wm, 0.05, r)
    box("croof", (6.6, 9.4, 0.4), (0, 3, 6.2), rm, 0.05, r)
    box("tower", (2.4, 2.4, 11), (0, -2.2, 5.5), wm, 0.05, r)
    spire = prim("cone", "spire", (0, -2.2, 13.2), (1.7, 1.7, 2.6), rm, r, vertices=4, rot=(0, 0, math.radians(45)))
    box("cross_v", (0.18, 0.18, 1.3), (0, -2.2, 16.4), mat(hexc("#ffd43b"), 0.3, metal=0.6), 0.02, r)
    box("cross_h", (0.8, 0.18, 0.18), (0, -2.2, 16.6), mat(hexc("#ffd43b"), 0.3, metal=0.6), 0.02, r)
    box("bellwin", (1.2, 0.1, 1.6), (0, -3.42, 9.2), mat(hexc("#343a40"), 0.6), 0.1, r)
    box("cdoor", (1.4, 0.12, 2.6), (0, -3.42, 1.3), mat(hexc("#8b5a2b"), 0.6), 0.1, r)
    prim("cyl", "rosewin", (0, -3.43, 5.2), (0.6, 0.6, 0.05), mat(hexc("#74c0fc"), 0.2, emit=0.5), r, rot=(math.radians(90), 0, 0), vertices=24)
    return r


def cafe_table(x, y):
    r = empty("ctable", (x, y, 0))
    m = mat(hexc("#ffffff"), 0.4)
    prim("cyl", "ctop", (0, 0, 1.0), (0.7, 0.7, 0.05), m, r, vertices=28)
    prim("cyl", "cleg", (0, 0, 0.5), (0.07, 0.07, 0.5), mat(hexc("#495057"), 0.4), r, vertices=12)
    return r


def cake(x, y, z):
    r = empty("cake", (x, y, z))
    prim("cyl", "plate", (0, 0, 0), (0.32, 0.32, 0.02), mat(hexc("#ffffff"), 0.3), r, vertices=24)
    box("cake1", (0.36, 0.36, 0.14), (0, 0, 0.09), mat(hexc("#f8c291"), 0.6), 0.03, r)
    box("cream", (0.37, 0.37, 0.05), (0, 0, 0.18), mat(hexc("#ffffff"), 0.5), 0.02, r)
    box("cake2", (0.36, 0.36, 0.12), (0, 0, 0.26), mat(hexc("#ff8fab"), 0.5), 0.03, r)
    prim("sphere", "cherry", (0, 0, 0.38), (0.06, 0.06, 0.06), mat(hexc("#e03131"), 0.2), r, segments=12, ring_count=8)
    return r


def apple_tree(x, y, h=7.5):
    r = empty("atree", (x, y, 0))
    box("atrunk", (0.5, 0.5, h), (0, 0, h / 2), mat(hexc("#8b5a2b"), 0.8), 0.05, r)
    gm = mat(hexc("#37b24d"), 0.8)
    for (bx, by, bz, br) in [(0, 0, h + 0.6, 1.6), (1.0, 0.2, h + 0.1, 1.1), (-1.0, -0.2, h + 0.2, 1.1), (0, 0.4, h + 1.5, 1.0)]:
        o = prim("ico", "acrown", (bx, by, bz), (br, br, br * 0.9), gm, r, subdivisions=3)
    am = mat(hexc("#e03131"), 0.3)
    rnd = random.Random(4)
    for i in range(10):
        a = rnd.uniform(0, 6.28)
        prim("sphere", "apple", (math.cos(a) * 1.4, math.sin(a) * 1.4 - 0.4, h + rnd.uniform(-0.3, 1.2)), (0.14,) * 3, am, r, segments=12, ring_count=8)
    return r


def sign_board(x, y, lines, rot=0, color="#2b2f3a", txt="#ffffff", w=1.6, h=1.3, z=0.0, size=0.2):
    r = empty("sign", (x, y, z))
    r.rotation_euler = (0, 0, rot)
    box("board", (w, 0.08, h), (0, 0, h / 2 + 0.6), mat(hexc(color), 0.7), 0.03, r)
    box("bframe", (w + 0.1, 0.06, h + 0.1), (0, 0.02, h / 2 + 0.6), mat(hexc("#8b5a2b"), 0.7), 0.03, r)
    for lx in (-w / 2 + 0.15, w / 2 - 0.15):
        box("bleg", (0.08, 0.08, 0.7), (lx, 0.05, 0.35), mat(hexc("#8b5a2b"), 0.7), 0.01, r)
    n = len(lines)
    for i, ln in enumerate(lines):
        text(ln, (0, -0.06, 0.6 + h / 2 + (n / 2 - i - 0.5) * size * 1.35), size, mat(hexc(txt), 0.5, emit=0.3), parent=r, extrude=0.005)
    return r


def box_stack(parent, n=5):
    cols = ["#c08a4d", "#d9a066", "#b07a40"]
    for i in range(n):
        b = box("pkg", (0.8, 0.6, 0.45), (0, -0.55, 0.3 + i * 0.47), mat(hexc(cols[i % 3]), 0.8), 0.03, parent)
        b.rotation_euler = (0, 0, math.radians((i % 3 - 1) * 6))
        box("tape", (0.82, 0.08, 0.46), (0, -0.55, 0.3 + i * 0.47), mat(hexc("#e9d8a6"), 0.6), 0, parent)


def bus_stop(x, y, rot=0):
    r = empty("busstop", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    fm = mat(hexc("#495057"), 0.4)
    gl = mat(hexc("#a5d8ff"), 0.1)
    box("bsroof", (3.4, 1.6, 0.12), (0, 0, 2.6), mat(hexc("#1c7ed6"), 0.4), 0.04, r)
    for px in (-1.6, 1.6):
        box("bspost", (0.1, 0.1, 2.6), (px, 0.6, 1.3), fm, 0.01, r)
    box("bsglass", (3.2, 0.05, 1.8), (0, 0.65, 1.4), gl, 0.01, r)
    box("bench", (2.4, 0.5, 0.1), (0, 0.3, 0.55), mat(hexc("#8b5a2b"), 0.7), 0.03, r)
    box("benchb", (2.4, 0.08, 0.4), (0, 0.52, 0.85), mat(hexc("#8b5a2b"), 0.7), 0.02, r)
    box("bpole", (0.1, 0.1, 2.8), (2.2, -0.3, 1.4), fm, 0.01, r)
    box("bsign", (0.8, 0.06, 0.6), (2.2, -0.3, 2.7), mat(hexc("#1c7ed6"), 0.4), 0.05, r)
    text("BUS", (2.2, -0.35, 2.7), 0.28, WHITE(), parent=r, extrude=0)
    return r


def rusty_key(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("key", loc, parent)
    r.scale = (s, s, s)
    m = mat(hexc("#b7652b"), 0.45, metal=0.7)
    prim("torus", "kbow", (0, 0, 0.18), (0.12, 0.12, 0.12), m, r, rot=(math.radians(90), 0, 0), major_radius=1.0, minor_radius=0.3)
    box("kshaft", (0.05, 0.05, 0.45), (0, 0, -0.12), m, 0.01, r)
    box("kbit1", (0.12, 0.05, 0.05), (0.07, 0, -0.3), m, 0.01, r)
    box("kbit2", (0.09, 0.05, 0.05), (0.06, 0, -0.2), m, 0.01, r)
    return r


def shop_interior(dusty=True, w=11, d=8, h=4.4):
    wall = "#c9b79c" if dusty else "#ffe8cc"
    K.room(w, d, h, wall=wall, floor="#9c6b43", back_window=False)
    sm = mat(hexc("#8b5a2b"), 0.8)
    rnd = random.Random(2)
    for sx in (-w / 2 + 0.6,):
        for lvl in range(3):
            box("shelf", (0.5, 4.5, 0.08), (sx, -0.5, 1.0 + lvl * 1.0), sm, 0.01)
            if dusty:
                for k in range(3):
                    b = box("dbox", (0.4, 0.5, 0.4), (sx, -2.2 + k * 1.4 + rnd.uniform(-0.2, 0.2), 1.25 + lvl * 1.0), mat(hexc("#a98467"), 0.9), 0.02)
                    b.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3))
    # front window light from the right
    K.point_light((w / 2 - 1, -2, h - 0.6), "#ffe3b3", 400, 1.2)
    if dusty:
        cm = mat(hexc("#f1f3f5"), 0.9, emit=0.8)
        for i in range(40):
            prim("ico", "dust", (rnd.uniform(-4, 4), rnd.uniform(-3, 2), rnd.uniform(0.5, 3.8)), (0.025,) * 3, cm, subdivisions=1)
        for i in range(3):
            b = box("crate_e", (0.9, 0.9, 0.9), (rnd.uniform(-3, 3), rnd.uniform(-2, 1), 0.45), mat(hexc("#b08968"), 0.9), 0.03)
            b.rotation_euler = (0, 0, rnd.uniform(0, 1))
        b = box("brokenshelf", (2.0, 0.4, 0.08), (2.8, 3.6, 1.2), sm, 0.01)
        b.rotation_euler = (0, math.radians(25), 0)
    return


def neck_machine(x, y, on_frame=None, broken=True):
    """Big retro machine with a chair and a ring hood. Returns dict of parts."""
    r = empty("machine", (x, y, 0))
    body = mat(hexc("#4dabf7"), 0.35, metal=0.3)
    dark = mat(hexc("#343a40"), 0.4)
    chrome = mat(hexc("#dee2e6"), 0.2, metal=0.9)
    box("mbase", (3.2, 1.6, 0.4), (0, 0.3, 0.2), dark, 0.06, r)
    box("mbody", (1.4, 1.2, 3.2), (-1.4, 0.6, 1.9), body, 0.12, r)
    box("mpanel", (1.2, 0.08, 1.2), (-1.4, 0.0, 2.3), dark, 0.05, r)
    lamps = []
    cols = ["#ff6b6b", "#ffd43b", "#69db7c", "#4dabf7", "#ff6b6b", "#ffd43b"]
    for i in range(6):
        lm = bpy.data.materials.new("lamp")
        lm.use_nodes = True
        b = lm.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*hexc(cols[i]), 1)
        b.inputs["Emission Color"].default_value = (*hexc(cols[i]), 1)
        em = b.inputs["Emission Strength"]
        em.default_value = 0.0
        em.keyframe_insert("default_value", frame=0)
        if on_frame is not None:
            for f in range(on_frame, on_frame + 400, 6):
                em.default_value = 6.0 if (f // 6 + i) % 2 else 1.0
                em.keyframe_insert("default_value", frame=f)
        prim("sphere", "mlamp", (-1.85 + (i % 3) * 0.45, -0.05, 2.55 - (i // 3) * 0.45), (0.12, 0.08, 0.12), lm, r, segments=12, ring_count=8)
        lamps.append(lm)
    for i in range(2):
        prim("cyl", "dial", (-1.6 + i * 0.5, -0.05, 1.85), (0.16, 0.16, 0.04), chrome, r, rot=(math.radians(90), 0, 0), vertices=20)
    # chair + hood
    cm = mat(hexc("#e03131"), 0.4)
    box("seat", (1.0, 1.0, 0.2), (0.5, 0.3, 0.9), cm, 0.08, r)
    box("sback", (1.0, 0.2, 1.3), (0.5, 0.75, 1.6), cm, 0.08, r)
    box("spost", (0.2, 0.2, 0.6), (0.5, 0.3, 0.55), chrome, 0.02, r)
    box("arm", (1.4, 0.2, 0.2), (-0.2, 0.75, 3.4), chrome, 0.05, r)
    box("armv", (0.2, 0.2, 1.2), (-0.8, 0.75, 2.9), chrome, 0.05, r)
    hood = empty("hood", (0.5, 0.3, 3.2), r)
    prim("torus", "ring", (0, 0, 0), (0.55, 0.55, 0.55), chrome, hood, major_radius=1.0, minor_radius=0.16)
    box("hoodarm", (0.2, 0.6, 0.2), (0, 0.4, 0.1), chrome, 0.03, hood)
    # pipes
    for i in range(3):
        prim("cyl", "pipe", (-2.25, 0.4 + i * 0.25, 2.0), (0.07, 0.07, 1.6), chrome, r, vertices=12)
    # cable dangling out of the side (loose wire)
    socket = box("socket", (0.3, 0.08, 0.3), (-2.3, 0.6, 0.5), WHITE(), 0.03, r)
    socket.rotation_euler = (0, 0, math.radians(90))
    return {"root": r, "lamps": lamps, "hood": hood}


def out_of_order(parent, loc=(0, 0, 0)):
    r = empty("ooo", loc, parent)
    tape = mat(hexc("#ffd43b"), 0.5)
    for a in (20, -20):
        t = box("tape", (2.2, 0.03, 0.22), (0, 0, 0), tape, 0, r)
        t.rotation_euler = (0, math.radians(a), 0)
    box("oosign", (1.4, 0.04, 0.5), (0, -0.04, 0), WHITE(), 0.02, r)
    text("OUT OF ORDER", (0, -0.08, 0), 0.17, mat(hexc("#e03131"), 0.5), parent=r, extrude=0.003)
    return r


def machine_sign(parent, loc):
    r = empty("msign", loc, parent)
    box("msb", (2.6, 0.08, 0.7), (0, 0, 0), mat(hexc("#ffd43b"), 0.4), 0.05, r)
    text("NECK SHRINKER 3000", (0, -0.06, 0), 0.24, mat(hexc("#212529"), 0.5), parent=r, extrude=0.005)
    return r


def wire_plug(x, y, z, f_plug=None, rot=0):
    """Plug on a cable moving into a wall socket at local origin, along -x."""
    r = empty("wire", (x, y, z))
    r.rotation_euler = (0, 0, rot)
    box("wsock", (0.06, 0.5, 0.5), (0, 0, 0), WHITE(), 0.03, r)
    for yy in (-0.08, 0.08):
        box("hole", (0.07, 0.04, 0.12), (-0.01, yy, 0.0), mat(hexc("#212529"), 0.5), 0, r)
    plug = empty("plug", (0.9, 0, -0.1), r)
    box("plugb", (0.3, 0.28, 0.22), (0, 0, 0), mat(hexc("#212529"), 0.5), 0.05, plug)
    for yy in (-0.08, 0.08):
        box("prong", (0.16, 0.03, 0.08), (-0.2, yy, 0), mat(hexc("#ced4da"), 0.2, metal=0.9), 0, plug)
    box("cable", (1.8, 0.08, 0.08), (1.0, 0, 0), mat(hexc("#212529"), 0.5), 0.03, plug)
    if f_plug:
        plug.keyframe_insert("location", frame=1)
        plug.location = (0.9, 0, -0.1)
        plug.keyframe_insert("location", frame=max(1, f_plug - 8))
        plug.location = (0.2, 0, 0)
        plug.keyframe_insert("location", frame=f_plug)
    return r


def red_button(x, y, z):
    r = empty("btn", (x, y, z))
    box("bpanel", (1.0, 0.7, 0.3), (0, 0, 0), mat(hexc("#495057"), 0.4), 0.05, r)
    cap = prim("cyl", "bcap", (0, 0, 0.2), (0.25, 0.25, 0.1), mat(hexc("#e03131"), 0.2, emit=0.5), r, vertices=24)
    return r, cap


def flash(loc, f, size=3.0, color="#a5f3ff"):
    """Bright pop of light + expanding glowing ring at frame f."""
    l = bpy.data.lights.new("zap", "POINT")
    l.color = hexc(color)
    l.shadow_soft_size = 0.5
    o = K.link(bpy.data.objects.new("zap", l))
    o.location = loc
    for ff, e in ((0, 0), (f - 1, 0), (f, 6000), (f + 3, 2500), (f + 10, 0)):
        l.energy = e
        l.keyframe_insert("energy", frame=max(ff, 0))
    ring = prim("torus", "zring", loc, (0.1, 0.1, 0.1), mat(hexc(color), 0.2, emit=12), major_radius=1.0, minor_radius=0.08)
    ring.rotation_euler = (math.radians(90), 0, 0)
    vis(ring, f, f + 10)
    ring.scale = (0.2,) * 3
    ring.keyframe_insert("scale", frame=f)
    ring.scale = (size,) * 3
    ring.keyframe_insert("scale", frame=f + 10)
    return o


def shop_exterior(x, y, open_roof_f=None, sign="NECK SHOP"):
    """Shop building facing +y (toward the road) with a flat roof made of two hinged panels."""
    r = empty("shopx", (x, y, 0))
    wm = mat(hexc("#ffa94d"), 0.7)
    W, D, H = 7.0, 6.0, 4.5
    box("sxb", (W, D, H), (0, 0, H / 2), wm, 0.05, r)
    box("sxtrim", (W + 0.2, D + 0.2, 0.25), (0, 0, H), WHITE(), 0.03, r)
    box("sxwin", (2.6, 0.1, 1.8), (-1.6, D / 2 + 0.03, 1.8), mat(hexc("#a5d8ff"), 0.1, emit=0.3), 0.03, r)
    box("sxdoor", (1.2, 0.12, 2.3), (1.8, D / 2 + 0.04, 1.15), mat(hexc("#2f9e44"), 0.5), 0.04, r)
    box("sxawn", (W, 1.2, 0.15), (0, D / 2 + 0.6, 3.0), mat(hexc("#e03131"), 0.6), 0.04, r).rotation_euler = (math.radians(-12), 0, 0)
    box("sxsignb", (4.4, 0.12, 0.8), (0, D / 2 + 0.06, 3.8), WHITE(), 0.05, r)
    text(sign, (0, D / 2 + 0.14, 3.8), 0.48, mat(hexc("#e03131"), 0.5), parent=r, rot=(math.radians(90), 0, math.pi), extrude=0.01)
    panels = []
    for side in (-1, 1):
        hinge = empty("hinge", (side * W / 2, 0, H + 0.12), r)
        box("rpanel", (W / 2, D, 0.2), (-side * W / 4, 0, 0), mat(hexc("#868e96"), 0.7), 0.03, hinge)
        panels.append((hinge, side))
        if open_roof_f:
            hinge.rotation_euler = (0, 0, 0)
            hinge.keyframe_insert("rotation_euler", frame=max(1, open_roof_f - 1))
            hinge.rotation_euler = (0, math.radians(-side * 110), 0)
            hinge.keyframe_insert("rotation_euler", frame=open_roof_f + 14)
    return r


def money_stack(x, y, n=6, z=0):
    r = empty("cash", (x, y, z))
    gm = mat(hexc("#69db7c"), 0.6)
    band = mat(hexc("#f1f3f5"), 0.6)
    for i in range(n):
        for j in range(3):
            box("bill", (0.6, 0.3, 0.12), (j * 0.65 - 0.65, 0, 0.06 + i * 0.13), gm, 0.01, r)
            box("band", (0.1, 0.31, 0.125), (j * 0.65 - 0.65, 0, 0.06 + i * 0.13), band, 0, r)
    return r


def money_rain(center, f0, f1, n=60, area=4.0, top=6.0, seed=1):
    rnd = random.Random(seed)
    gm = mat(hexc("#8ce99a"), 0.6, emit=0.2)
    for i in range(n):
        x = center[0] + rnd.uniform(-area, area)
        y = center[1] + rnd.uniform(-area * 0.6, area * 0.6)
        b = box("fbill", (0.4, 0.2, 0.01), (0, 0, 0), gm, 0)
        st = f0 + rnd.randint(0, 20)
        b.location = (x, y, top + rnd.uniform(0, 3))
        b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        b.keyframe_insert("location", frame=st)
        b.keyframe_insert("rotation_euler", frame=st)
        b.location = (x + rnd.uniform(-1, 1), y, center[2] if len(center) > 2 else 0.1)
        b.rotation_euler = (rnd.uniform(3, 9), rnd.uniform(3, 9), rnd.uniform(0, 6))
        b.keyframe_insert("location", frame=f1 + rnd.randint(0, 30))
        b.keyframe_insert("rotation_euler", frame=f1 + rnd.randint(0, 30))


def debris(center, f, n=20, seed=3, color="#e9ecef"):
    rnd = random.Random(seed)
    m = mat(hexc(color), 0.8)
    for i in range(n):
        b = box("deb", (rnd.uniform(0.1, 0.4), rnd.uniform(0.1, 0.4), 0.08), (0, 0, 0), m, 0.01)
        b.location = center
        b.keyframe_insert("location", frame=max(1, f - 1))
        vis(b, f, None)
        b.location = (center[0] + rnd.uniform(-2.5, 2.5), center[1] + rnd.uniform(-2.5, 2.5), center[2] + rnd.uniform(-1, 2.5))
        b.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        b.keyframe_insert("location", frame=f + 14)
        b.keyframe_insert("rotation_euler", frame=f + 14)


def bird(x, y, z, f0, f1, dx=8, seed=0):
    r = empty("bird", (x, y, z))
    m = mat(hexc("#343a40"), 0.6)
    wl = empty("wl", (0, 0, 0), r)
    wr = empty("wr", (0, 0, 0), r)
    box("wing", (0.5, 0.15, 0.04), (-0.25, 0, 0), m, 0.01, wl)
    box("wing", (0.5, 0.15, 0.04), (0.25, 0, 0), m, 0.01, wr)
    r.keyframe_insert("location", frame=f0)
    r.location = (x + dx, y, z + 0.5)
    r.keyframe_insert("location", frame=f1)
    for f in range(f0, f1 + 1, 4):
        a = 30 if (f // 4 + seed) % 2 else -20
        wl.rotation_euler = (0, math.radians(a), 0)
        wr.rotation_euler = (0, math.radians(-a), 0)
        wl.keyframe_insert("rotation_euler", frame=f)
        wr.keyframe_insert("rotation_euler", frame=f)
    return r


def classroom():
    K.room(12, 8, 4.2, wall="#bde0fe", floor="#c98b5a", back_window=True)
    box("chalk", (5, 0.1, 2.0), (-1.5, 3.84, 2.3), mat(hexc("#2b8a3e"), 0.8), 0.03)
    box("chalkframe", (5.2, 0.08, 2.2), (-1.5, 3.86, 2.3), mat(hexc("#8b5a2b"), 0.7), 0.03)
    text("2 + 2 = ?", (-1.5, 3.76, 2.5), 0.45, mat((1, 1, 1), 0.6, emit=0.4), extrude=0)
    K.clock(3.6, 3.82, 3.3, hour=9, minute=10)


def school_desk(x, y, rot=0, color="#ffd8a8"):
    r = empty("desk", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    m = mat(hexc(color), 0.6)
    box("dtop", (1.6, 1.0, 0.1), (0, 0, 1.05), m, 0.03, r)
    for sx in (-0.7, 0.7):
        box("dleg", (0.08, 0.8, 1.0), (sx, 0, 0.5), mat(hexc("#868e96"), 0.4), 0.01, r)
    return r


def notebook(parent=None, loc=(0, 0, 0), color="#4dabf7"):
    r = empty("nb", loc, parent)
    box("nbc", (0.5, 0.36, 0.05), (0, 0, 0), mat(hexc(color), 0.6), 0.01, r)
    box("nbp", (0.46, 0.34, 0.04), (0, 0, 0.02), WHITE(), 0.005, r)
    return r


def cafeteria():
    K.room(12, 8, 4.2, wall="#fff3bf", floor="#dee2e6", back_window=True)
    for i in range(12):
        box("ftile", (12, 0.04, 0.01), (0, -4 + i * 0.7, 0.006), mat(hexc("#ced4da"), 0.6), 0)


def tray_fries(x, y, z, rot=0):
    r = empty("tray", (x, y, z))
    r.rotation_euler = (0, 0, rot)
    box("tray", (1.0, 0.7, 0.05), (0, 0, 0), mat(hexc("#fd7e14"), 0.5), 0.03, r)
    box("fcup", (0.3, 0.22, 0.3), (-0.2, 0, 0.18), mat(hexc("#e03131"), 0.5), 0.03, r)
    rnd = random.Random(8)
    fm = mat(hexc("#ffd43b"), 0.6)
    fries = []
    for i in range(9):
        f_ = box("fry", (0.04, 0.04, 0.32), (-0.2 + rnd.uniform(-0.1, 0.1), rnd.uniform(-0.07, 0.07), 0.38), fm, 0.005, r)
        f_.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0)
        fries.append(f_)
    box("burger_b", (0.3, 0.3, 0.08), (0.25, 0.05, 0.07), mat(hexc("#e0a96d"), 0.6), 0.04, r)
    box("burger_m", (0.31, 0.31, 0.05), (0.25, 0.05, 0.13), mat(hexc("#6b3a1e"), 0.6), 0.02, r)
    box("burger_t", (0.3, 0.3, 0.1), (0.25, 0.05, 0.2), mat(hexc("#e0a96d"), 0.6), 0.05, r)
    return r, fries


def ceiling(h=4.4, w=11, d=8, hole_f=None):
    cm = mat(hexc("#f1f3f5"), 0.8)
    if hole_f is None:
        box("ceil", (w, d, 0.3), (0, 0, h + 0.15), cm, 0)
        return
    # ceiling made of 4 panels around a hole at origin; hole panel disappears at hole_f
    box("ceilL", (w / 2 - 0.5, d, 0.3), (-(w / 4 + 0.25), 0, h + 0.15), cm, 0)
    box("ceilR", (w / 2 - 0.5, d, 0.3), ((w / 4 + 0.25), 0, h + 0.15), cm, 0)
    box("ceilF", (1.0, d / 2 - 0.5, 0.3), (0, -(d / 4 + 0.25), h + 0.15), cm, 0)
    box("ceilB", (1.0, d / 2 - 0.5, 0.3), (0, (d / 4 + 0.25), h + 0.15), cm, 0)
    plug = box("ceilC", (1.0, 1.0, 0.3), (0, 0, h + 0.15), cm, 0)
    vis(plug, None, hole_f)
