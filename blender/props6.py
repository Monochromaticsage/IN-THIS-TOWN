"""Props and sets for video 6: 'In this town, saying huss is forbidden'."""
import math, os, random
import kit as K
import props as P
import props2 as Q
import props3 as U
import props5 as S
from kit import box, prim, empty, mat, hexc, text, vis

bpy = K.bpy
R = math.radians
TEX = K.TEX

SHADOW = "#1b1726"
BOWL = "#7048e8"
MOM = dict(shirt="#f8f9fa", pants="#495057", hair="ponytail", hair_color="#7a3b12", hoodie=False)
STRONG = dict(shirt="#e03131", pants="#343a40", hair="boy", hair_color="#3b2314", hoodie=False)
SUE = dict(shirt="#51cf66", pants="#212529", hair="ponytail", hair_color="#e8a33d", hoodie=False)
GUS = dict(shirt="#845ef7", pants="#343a40", hair="curly", hair_color="#2b1a10")
BRO = dict(shirt="#4dabf7", pants="#1c7ed6", hair="boy", hair_color="#6b3a1e")
GUSMOM = dict(shirt="#f783ac", pants="#5c3d99", hair="granny", hair_color="#868e96")
LIFTER = dict(shirt="#fab005", pants="#343a40", hair="bald", hair_color="#3b2314", hoodie=False)


def emit_board(loc, rot, tex, W, H=None, strength=1.0, frame="#343a40", depth=0.08):
    """Flat emissive picture (any aspect) facing local -y, with a thin frame."""
    from PIL import Image
    if H is None:
        im = Image.open(os.path.join(TEX, tex))
        H = W * im.height / im.width
    r = empty("eboard", loc)
    r.rotation_euler = (0, 0, rot)
    if frame:
        box("ebf", (W + 0.12, depth, H + 0.12), (0, depth / 2 + 0.005, 0), mat(hexc(frame), 0.5), 0.02, r)
    prim("plane", "ebp", (0, -0.006, 0), (W / 2, H / 2, 1), Q.emit_img(os.path.join(TEX, tex), strength), r,
         rot=(R(90), 0, 0), size=2)
    return r


def black_mat():
    m = bpy.data.materials.get("pureblack")
    if m:
        return m
    m = bpy.data.materials.new("pureblack")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0, 0, 0, 1)
    e.inputs["Strength"].default_value = 0.0
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def blackout(cam, spans, eyes=None):
    """Black card in front of the camera for each (f_off, f_on) span. eyes: list of (f0, f1, (x, y)) glowing eye pairs
    drawn on the card (x, y in card units, about -0.1..0.1)."""
    card = prim("plane", "blackcard", (0, 0, -0.25), (1, 1, 1), black_mat(), cam)
    card.hide_render = False
    card.keyframe_insert("hide_render", frame=0)
    card.hide_render = True
    card.keyframe_insert("hide_render", frame=0)
    for f0, f1 in spans:
        card.hide_render = False
        card.keyframe_insert("hide_render", frame=f0)
        card.hide_render = True
        card.keyframe_insert("hide_render", frame=f1)
    em = mat(hexc("#fff59d"), 0.3, emit=10)
    for f0, f1, (x, y) in (eyes or []):
        r = empty("ceyes", (x, y, -0.24), cam)
        for sx in (-0.012, 0.012):
            prim("sphere", "ceye", (sx, 0, 0), (0.008, 0.005, 0.001), em, r, segments=12, ring_count=8)
        r.scale = (1, 0.05, 1)
        r.keyframe_insert("scale", frame=f0)
        r.scale = (1, 1, 1)
        r.keyframe_insert("scale", frame=f0 + 4)
        vis(r, f0, f1)
    return card


# ------------------------------------------------------------------ the Husser
def husser(name, loc, rot=0, s=2.0, bowling=False, eyes_on=1):
    """Giant blocky shadow man with glowing eyes. Returns the Char (extra: c.eyes)."""
    sh = BOWL if bowling else SHADOW
    c = K.Char(name, loc, rot=R(rot), scale=s, shirt=sh, pants=SHADOW, skin=SHADOW, shoes=SHADOW, hair="bald",
               hair_color=SHADOW, hoodie=False, face="deadpan")
    for o in c._faces.values():
        o.hide_render = True
    em = mat(hexc("#fff59d"), 0.3, emit=9)
    er = empty(name + "_eyes", (0, -0.31, 0.4), c.neck)
    for sx in (-0.15, 0.15):
        prim("sphere", name + "_eye", (sx, 0, 0), (0.1, 0.03, 0.065), em, er, segments=14, ring_count=8)
    if eyes_on and eyes_on > 1:
        er.scale = (1, 1, 0.05)
        er.keyframe_insert("scale", frame=eyes_on)
        er.scale = (1, 1, 1)
        er.keyframe_insert("scale", frame=eyes_on + 5)
    c.eyes = er
    dk = mat(hexc("#2b2540"), 0.9)
    rnd = random.Random(hash(name) % 100)
    for i in range(7):
        a = i * 2 * math.pi / 7
        prim("ico", name + "_wisp", (math.cos(a) * 0.5, math.sin(a) * 0.35, 0.08 + rnd.uniform(0, 0.12)),
             (0.22,) * 3, dk, c.root, subdivisions=2)
    if bowling:
        bowling_shirt(c, own=True)
    return c


def bowling_shirt(c, own=False, label="TEAM HUSS"):
    if not own:
        S.recolor(c, ("_torso", "_sleeve", "_hood", "_cuffL", "_hem", "_pocket"), BOWL)
    wm = mat(hexc("#ffffff"), 0.5)
    box(c.name + "_bstripe", (0.12, 0.47, 0.92), (0.3, 0, 0.45), wm, 0.02, c.hip)
    box(c.name + "_bcol", (0.6, 0.05, 0.12), (0, -0.235, 0.86), wm, 0.02, c.hip)
    t = text(label, (-0.08, -0.25, 0.5), 0.1, mat(hexc("#ffd43b"), 0.4, emit=0.3), parent=c.hip, extrude=0.005)
    t.data.font = U.bold_font()


def goggles(c, on_eyes=False):
    z = 0.38 if on_eyes else 0.62
    box(c.name + "_gband", (0.7, 0.66, 0.08), (0, 0.0, z), mat(hexc("#343a40"), 0.5), 0.02, c.neck)
    for sx in (-0.15, 0.15):
        prim("cyl", c.name + "_glens", (sx, -0.33, z), (0.12, 0.12, 0.05), mat(hexc("#66d9e8"), 0.1, emit=0.4),
             c.neck, rot=(R(90), 0, 0), vertices=16)


def headband(c, color="#fa5252"):
    box(c.name + "_hband", (0.7, 0.64, 0.1), (0, 0.0, 0.6), mat(hexc(color), 0.5), 0.02, c.neck)


def headset(c):
    m = mat(hexc("#212529"), 0.4)
    box(c.name + "_hsb", (0.78, 0.12, 0.08), (0, 0, 0.84), m, 0.03, c.neck)
    for sx in (-0.37, 0.37):
        box(c.name + "_hsc", (0.12, 0.26, 0.3), (sx, 0, 0.36), m, 0.04, c.neck)
        box(c.name + "_hss", (0.06, 0.06, 0.4), (sx, 0, 0.62), m, 0.01, c.neck)
    prim("sphere", c.name + "_hsmic", (0.25, -0.32, 0.18), (0.04,) * 3, mat(hexc("#e03131"), 0.4, emit=1), c.neck,
         segments=8, ring_count=6)


def muscles(c):
    sk = mat(hexc(K.SKIN), 0.6)
    for i, a in enumerate(c.arms):
        box(c.name + "_bicep", (0.5, 0.5, 0.36), (0, 0, -0.32), sk, 0.1, a)


# ------------------------------------------------------------------ small props
def pickle_jar(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("jar", loc, parent)
    r.scale = (s,) * 3
    g = mat(hexc("#b2f2bb"), 0.15)
    prim("cyl", "jarg", (0, 0, 0), (0.2, 0.2, 0.26), g, r, vertices=20)
    for i in range(4):
        prim("cyl", "pickle", (-0.09 + i * 0.06, -0.12, -0.02), (0.035, 0.035, 0.2), mat(hexc("#5c940d"), 0.6), r,
             vertices=8)
    lid = prim("cyl", "jarlid", (0, 0, 0.29), (0.215, 0.215, 0.05), mat(hexc("#e03131"), 0.4, metal=0.3), r,
               vertices=20)
    box("jarlab", (0.3, 0.02, 0.16), (0, -0.2, 0.02), mat(hexc("#fff3bf"), 0.6), 0.01, r)
    return r, lid


def mailbox(x, y, rot=0.0):
    r = empty("mailbox", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    box("mbpost", (0.14, 0.14, 1.3), (0, 0, 0.65), mat(hexc("#8b5a2b"), 0.7), 0.02, r)
    bm = mat(hexc("#4dabf7"), 0.4)
    box("mbbox", (0.5, 0.9, 0.45), (0, 0, 1.5), bm, 0.15, r)
    box("mbin", (0.4, 0.05, 0.35), (0, -0.44, 1.5), mat(hexc("#111111"), 0.9), 0.05, r)
    flag = empty("mbflagp", (0.27, 0.1, 1.45), r)
    box("mbflag", (0.04, 0.06, 0.4), (0, 0, 0.2), mat(hexc("#e03131"), 0.5), 0.01, flag)
    box("mbflag2", (0.04, 0.22, 0.14), (0, 0.1, 0.34), mat(hexc("#e03131"), 0.5), 0.01, flag)
    door = empty("mbdoorp", (0, -0.46, 1.28), r)
    box("mbdoor", (0.5, 0.04, 0.44), (0, 0, 0.22), bm, 0.03, door)
    return r, door, flag


def moth(loc, f0, f1, seed=1):
    rnd = random.Random(seed)
    r = empty("moth", loc)
    m = mat(hexc("#ced4da"), 0.8)
    for sx in (-1, 1):
        w = box("mw", (0.12, 0.02, 0.09), (sx * 0.07, 0, 0), m, 0.01, r)
    r.keyframe_insert("location", frame=f0)
    x, y, z = loc
    for k in range(1, 6):
        r.location = (x + rnd.uniform(-0.3, 0.3) + k * 0.12, y - k * 0.1, z + k * 0.25)
        r.keyframe_insert("location", frame=f0 + k * 6)
    for f in range(f0, f1, 2):
        r.scale = (1, 1, 1) if (f // 2) % 2 else (0.3, 1, 1)
        r.keyframe_insert("scale", frame=f)
    vis(r, f0, f1)
    return r


def sneaker(loc, rot=0.0, color="#fa5252"):
    r = empty("sneaker", loc)
    r.rotation_euler = (0, 0, rot)
    box("snk_b", (0.32, 0.6, 0.2), (0, 0, 0.12), mat(hexc(color), 0.5), 0.07, r)
    box("snk_s", (0.34, 0.62, 0.07), (0, 0, 0.035), mat(hexc("#f8f9fa"), 0.6), 0.03, r)
    box("snk_t", (0.26, 0.22, 0.16), (0, 0.16, 0.26), mat(hexc(color), 0.5), 0.05, r)
    for z in (0.18, 0.24):
        box("snk_l", (0.22, 0.04, 0.02), (0, -0.05 - (z - 0.18) * 1.5, z), mat(hexc("#ffffff"), 0.5), 0.005, r)
    return r


def walkie(parent=None, loc=(0, 0, 0), s=1.0, rot=(0, 0, 0), on=None):
    """Walkie-talkie standing up, speaker facing local -y. on=[(f0, f1), ...] makes the light/screen glow."""
    r = empty("walkie", loc, parent)
    r.scale = (s,) * 3
    r.rotation_euler = rot
    box("wk_b", (0.26, 0.12, 0.5), (0, 0, 0.25), mat(hexc("#212529"), 0.5), 0.04, r)
    box("wk_g", (0.2, 0.02, 0.2), (0, -0.06, 0.18), mat(hexc("#fab005"), 0.5), 0.02, r)
    for z in (0.12, 0.16, 0.2, 0.24):
        box("wk_gl", (0.18, 0.025, 0.012), (0, -0.07, z), mat(hexc("#495057"), 0.5), 0.0, r)
    box("wk_a", (0.04, 0.04, 0.34), (0.08, 0, 0.66), mat(hexc("#343a40"), 0.5), 0.01, r)
    scr = box("wk_s", (0.16, 0.02, 0.08), (0, -0.065, 0.39), mat(hexc("#2b8a3e"), 0.4), 0.01, r)
    led_off = mat(hexc("#5c1a1a"), 0.4)
    led_on = mat(hexc("#ff3b3b"), 0.3, emit=12)
    scr_on = mat(hexc("#b2f2bb"), 0.3, emit=4)
    led = prim("sphere", "wk_led", (-0.08, -0.04, 0.46), (0.025,) * 3, led_off, r, segments=8, ring_count=6)
    if on:
        led2 = prim("sphere", "wk_led2", (-0.08, -0.042, 0.46), (0.03,) * 3, led_on, r, segments=8, ring_count=6)
        scr2 = box("wk_s2", (0.16, 0.025, 0.08), (0, -0.066, 0.39), scr_on, 0.01, r)
        for o in (led2, scr2):
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=0)
            for f0, f1 in on:
                for f in range(f0, f1, 4):
                    o.hide_render = ((f - f0) // 4) % 3 == 2 and o is led2
                    o.keyframe_insert("hide_render", frame=f)
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=f1)
    return r


def machine(loc, rot=0.0, s=1.0, f0=1, f1=200, on=True):
    """Mom's half-built invention: base, copper coil, dials, antenna bulb."""
    r = empty("machine", loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (s,) * 3
    base = mat(hexc("#5c7cfa"), 0.4, metal=0.3)
    box("mc_base", (1.4, 1.0, 0.9), (0, 0, 0.45), base, 0.06, r)
    for i in range(4):
        box("mc_strip", (0.24, 0.02, 0.1), (-0.5 + i * 0.33, -0.51, 0.1), mat(hexc("#fab005" if i % 2 else "#212529"), 0.5), 0, r)
    cu = mat(hexc("#e8590c"), 0.3, metal=0.8)
    for k in range(7):
        prim("cyl", "mc_coil", (0, 0, 1.0 + k * 0.13), (0.34 - k * 0.025, 0.34 - k * 0.025, 0.05), cu, r, vertices=20)
    prim("cyl", "mc_core", (0, 0, 1.4), (0.12, 0.12, 0.5), mat(hexc("#adb5bd"), 0.3, metal=0.7), r, vertices=12)
    box("mc_ant", (0.04, 0.04, 0.6), (0, 0, 2.15), mat(hexc("#495057"), 0.4), 0, r)
    bulb = prim("sphere", "mc_bulb", (0, 0, 2.5), (0.1,) * 3, mat(hexc("#ff6b6b"), 0.3, emit=3 if on else 0.3), r,
                segments=12, ring_count=8)
    for i, c in enumerate(("#51cf66", "#fab005", "#4dabf7")):
        prim("cyl", "mc_dial", (-0.45 + i * 0.3, -0.51, 0.6), (0.1, 0.1, 0.03),
             mat(hexc(c), 0.3, emit=3 if on else 0.2), r, rot=(R(90), 0, 0), vertices=16)
    for sx in (-0.62, 0.62):
        prim("cyl", "mc_tube", (sx, 0.2, 1.2), (0.08, 0.08, 0.45), mat(hexc("#8ce99a"), 0.1, emit=2.5 if on else 0.2), r,
             vertices=12)
    if on:
        for f in range(f0, f1 + 1, 12):
            bulb.scale = (0.1, 0.1, 0.1)
            bulb.keyframe_insert("scale", frame=f)
            bulb.scale = (0.06, 0.06, 0.06)
            bulb.keyframe_insert("scale", frame=f + 6)
    return r


def plate(loc, food=True, parent=None):
    r = empty("plate", loc, parent)
    prim("cyl", "plt", (0, 0, 0), (0.32, 0.32, 0.03), mat(hexc("#f8f9fa"), 0.4), r, vertices=20)
    if food:
        prim("sphere", "pfood", (0.05, 0, 0.07), (0.14, 0.12, 0.07), mat(hexc("#e8590c"), 0.6), r, segments=10, ring_count=6)
        prim("sphere", "pfood2", (-0.1, 0.04, 0.06), (0.09, 0.09, 0.06), mat(hexc("#51cf66"), 0.6), r, segments=10,
             ring_count=6)
    return r


def barbell(loc, parent=None, rot=(0, 0, 0), plates_col="#212529", w=1.9, plate_r=0.32):
    r = empty("barbell", loc, parent)
    r.rotation_euler = rot
    prim("cyl", "bbar", (0, 0, 0), (0.03, 0.03, w / 2), mat(hexc("#ced4da"), 0.2, metal=0.9), r, rot=(0, R(90), 0),
         vertices=10)
    for sx in (-1, 1):
        for k in range(2):
            prim("cyl", "bplate", (sx * (w / 2 - 0.12 - k * 0.09), 0, 0), (plate_r - k * 0.06, plate_r - k * 0.06, 0.04),
                 mat(hexc(plates_col), 0.5), r, rot=(0, R(90), 0), vertices=20)
    return r


def dumbbell(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = empty("dumbbell", loc, parent)
    r.rotation_euler = rot
    prim("cyl", "dbar", (0, 0, 0), (0.025, 0.025, 0.18), mat(hexc("#ced4da"), 0.2, metal=0.9), r, rot=(0, R(90), 0),
         vertices=8)
    for sx in (-0.16, 0.16):
        box("dbw", (0.1, 0.18, 0.18), (sx, 0, 0), mat(hexc("#343a40"), 0.5), 0.03, r)
    return r


def hammer(parent=None, loc=(0, 0, 0)):
    r = empty("hammer", loc, parent)
    box("hmh", (0.06, 0.06, 0.45), (0, 0, 0), mat(hexc("#8b5a2b"), 0.6), 0.01, r)
    box("hmk", (0.1, 0.32, 0.1), (0, -0.04, -0.25), mat(hexc("#868e96"), 0.3, metal=0.8), 0.02, r)
    return r


def trophy(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("trophy", loc, parent)
    r.scale = (s,) * 3
    g = mat(hexc("#fcc419"), 0.25, metal=0.9)
    box("trb", (0.3, 0.3, 0.12), (0, 0, 0.06), mat(hexc("#212529"), 0.5), 0.02, r)
    prim("cyl", "trs", (0, 0, 0.22), (0.05, 0.05, 0.12), g, r, vertices=10)
    prim("cone", "trc", (0, 0, 0.52), (0.2, 0.2, 0.2), g, r, rot=(R(180), 0, 0), vertices=16)
    for sx in (-0.22, 0.22):
        prim("torus", "trh", (sx, 0, 0.55), (0.6, 0.6, 0.6), g, r, rot=(R(90), 0, 0), major_radius=0.1,
             minor_radius=0.025)
    return r


def bowling_ball(loc, parent=None, color="#f03e3e", r_=0.22):
    b = prim("sphere", "bball", loc, (r_,) * 3, mat(hexc(color), 0.15), parent, segments=20, ring_count=12)
    for k, (dx, dz) in enumerate(((-0.06, 0.12), (0.06, 0.12), (0, 0.04))):
        prim("sphere", "bhole", (dx / r_, -0.95, dz / r_), (0.13, 0.08, 0.13), mat(hexc("#111111"), 0.5), b, segments=8,
             ring_count=6)
    return b


def pin(loc, parent=None):
    r = empty("pin", loc, parent)
    wm = mat(hexc("#f8f9fa"), 0.25)
    prim("sphere", "pinb", (0, 0, 0.17), (0.11, 0.11, 0.2), wm, r, segments=14, ring_count=10)
    prim("cyl", "pinn", (0, 0, 0.42), (0.05, 0.05, 0.08), wm, r, vertices=12)
    prim("sphere", "pinh", (0, 0, 0.53), (0.07, 0.07, 0.08), wm, r, segments=12, ring_count=8)
    for z in (0.4, 0.45):
        prim("cyl", "pins", (0, 0, z), (0.055, 0.055, 0.012), mat(hexc("#e03131"), 0.4), r, vertices=12)
    return r


def pin_rack(cx, cy, parent=None, scatter_f=None, seed=2):
    pins = []
    rnd = random.Random(seed)
    k = 0
    for row in range(4):
        for i in range(row + 1):
            x = cx + (i - row / 2) * 0.3
            y = cy + row * 0.26
            p = pin((x, y, 0.06), parent)
            if scatter_f:
                p.keyframe_insert("location", frame=scatter_f)
                p.keyframe_insert("rotation_euler", frame=scatter_f)
                p.location = (x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(0.3, 1.5), 0.06 + rnd.uniform(0.3, 1.2))
                p.rotation_euler = (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-2, 2))
                p.keyframe_insert("location", frame=scatter_f + 5)
                p.keyframe_insert("rotation_euler", frame=scatter_f + 5)
                p.location = (p.location.x, p.location.y + 0.2, 0.15)
                p.rotation_euler = (R(90) * rnd.choice((-1, 1)), 0, rnd.uniform(-2, 2))
                p.keyframe_insert("location", frame=scatter_f + 11)
                p.keyframe_insert("rotation_euler", frame=scatter_f + 11)
            pins.append(p)
            k += 1
    return pins


def gaming_chair(loc, rot=0.0):
    r = empty("gchair", loc)
    r.rotation_euler = (0, 0, rot)
    dk = mat(hexc("#212529"), 0.4)
    pu = mat(hexc("#9c36b5"), 0.4)
    for i in range(5):
        a = i * 2 * math.pi / 5
        b = box("gcleg", (0.08, 0.5, 0.06), (math.sin(a) * 0.25, -math.cos(a) * 0.25, 0.1), dk, 0.01, r)
        b.rotation_euler = (0, 0, a)
    prim("cyl", "gcpole", (0, 0, 0.35), (0.05, 0.05, 0.25), mat(hexc("#adb5bd"), 0.3, metal=0.7), r, vertices=10)
    top = empty("gctop", (0, 0, 0.6), r)
    box("gcseat", (0.8, 0.8, 0.16), (0, 0, 0.0), dk, 0.06, top)
    box("gcback", (0.76, 0.16, 1.2), (0, 0.38, 0.65), dk, 0.08, top)
    box("gcbst", (0.3, 0.17, 1.1), (0, 0.38, 0.65), pu, 0.05, top)
    box("gchead", (0.5, 0.18, 0.24), (0, 0.36, 1.38), pu, 0.06, top)
    for sx in (-0.42, 0.42):
        box("gcarm", (0.08, 0.5, 0.06), (sx, 0, 0.32), dk, 0.02, top)
    return r, top


def gaming_desk(x, y, rot=0.0, tex="game_boss.png"):
    r = empty("gdesk", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    dk = mat(hexc("#212529"), 0.4)
    box("gdtop", (2.0, 0.9, 0.08), (0, 0, 1.0), dk, 0.02, r)
    for sx in (-0.9, 0.9):
        box("gdleg", (0.08, 0.8, 1.0), (sx, 0, 0.5), dk, 0.01, r)
    box("gdled", (2.0, 0.02, 0.04), (0, -0.45, 0.96), mat(hexc("#cc5de8"), 0.3, emit=6), 0, r)
    mon = empty("gdmon", (0, 0.2, 1.05), r)
    box("gdms", (0.1, 0.1, 0.35), (0, 0.05, 0.17), dk, 0.01, mon)
    box("gdmf", (1.3, 0.06, 0.76), (0, 0.0, 0.7), dk, 0.02, mon)
    prim("plane", "gdscr", (0, -0.035, 0.7), (0.6, 0.35, 1), Q.emit_img(os.path.join(TEX, tex), 1.2), mon,
         rot=(R(90), 0, 0), size=2)
    box("gdkb", (0.8, 0.26, 0.04), (0, -0.2, 1.06), mat(hexc("#343a40"), 0.4), 0.01, r)
    for i in range(8):
        box("gdkey", (0.07, 0.2, 0.02), (-0.33 + i * 0.095, -0.2, 1.085), mat(hexc("#cc5de8" if i % 2 else "#4dabf7"), 0.3, emit=2), 0, r)
    box("gdmouse", (0.1, 0.16, 0.05), (0.6, -0.2, 1.07), mat(hexc("#343a40"), 0.4), 0.02, r)
    return r


# ------------------------------------------------------------------ sets
def ceiling(w, d, h, color="#f1f3f5", x=0.0, y=0.0):
    box("ceil", (w + 0.4, d + 0.4, 0.12), (x, y, h + 0.06), mat(hexc(color), 0.8), 0)


def race_track(stands_crowd=36, f1=200, cheer_f=1, seed=3):
    """Track along x (runners run toward +x), finish line at x=6. Stands behind the track at y=+6 (crowd faces -y)."""
    K.SUN_FROM = (-7, -9, 11)
    K.world("day")
    K.ground()
    tm = mat(hexc("#e8590c"), 0.8)
    box("track", (120, 9, 0.06), (0, 0, 0.03), tm, 0)
    wm = mat(hexc("#ffffff"), 0.6)
    for y in (-4.2, -2.4, -0.8, 0.8, 2.4, 4.2):
        box("lane", (120, 0.06, 0.01), (0, y, 0.065), wm, 0)
    for i in range(16):
        for j in range(2):
            col = "#ffffff" if (i + j) % 2 else "#212529"
            box("chk", (0.25, 0.53, 0.01), (6.0 + j * 0.25, -4.2 + i * 0.525 + 0.26, 0.07), mat(hexc(col), 0.6), 0)
    for y in (-4.6, 4.6):
        box("fpost", (0.14, 0.14, 1.6), (6.12, y, 0.8), mat(hexc("#f8f9fa"), 0.5), 0.02)
    Q.stands(0, 6.5, 0, rows=4, length=30, crowd=stands_crowd, f0=1, f1=f1, seed=seed, cheer_f=cheer_f, ctl=False,
             faces=("happy", "smile", "shock"))
    box("infield", (120, 30, 0.04), (0, -19.5, 0.02), K.grass_mat("#69db4c"), 0)
    K.backdrop()
    for k in range(5):
        K.cloud(-30 + k * 15, 70, 16 + (k % 3) * 3, 1.5, seed=k)


def finish_tape(f_break=None, x=6.12, y0=-4.6, y1=4.6, z=1.25):
    m = mat(hexc("#e03131"), 0.5)
    halves = []
    for k, (ya, yb) in enumerate(((y0, (y0 + y1) / 2), ((y0 + y1) / 2, y1))):
        piv = empty("tapepiv", (x, ya if k == 0 else yb, z))
        L = abs(yb - ya)
        box("tape", (0.03, L, 0.06), (0, L / 2 if k == 0 else -L / 2, 0), m, 0, piv)
        if f_break:
            piv.keyframe_insert("rotation_euler", frame=f_break)
            piv.rotation_euler = (0, R(70), R(-60 if k == 0 else 60))
            piv.keyframe_insert("rotation_euler", frame=f_break + 6)
        halves.append(piv)
    return halves


def void_hole(loc, r_=2.2, rot=0.0):
    """A black 'nothing' hole standing on the track, with the Husser's eyes above it."""
    o = empty("void", loc)
    o.rotation_euler = (0, 0, rot)
    prim("cyl", "voidd", (0, 0, r_), (r_, r_, 0.02), black_mat(), o, rot=(R(90), 0, 0), vertices=40)
    rim = prim("torus", "voidr", (0, -0.02, r_), (1, 1, 1), mat(hexc("#5f3dc4"), 0.4, emit=3), o, rot=(R(90), 0, 0),
               major_radius=r_, minor_radius=0.06)
    em = mat(hexc("#fff59d"), 0.3, emit=9)
    for sx in (-0.35, 0.35):
        prim("sphere", "veye", (sx, -0.05, r_ * 1.25), (0.22, 0.05, 0.14), em, o, segments=12, ring_count=8)
    return o


def stage_room():
    K.world("night")
    fm = mat(hexc("#1c1a33"), 0.6)
    box("sfloor", (30, 30, 0.1), (0, 0, -0.05), fm, 0)
    box("stage", (12, 6, 0.1), (0, 2.5, 0.05), mat(hexc("#2b2550"), 0.4), 0.02)
    box("stedge", (12, 0.06, 0.06), (0, -0.52, 0.12), mat(hexc("#cc5de8"), 0.3, emit=6), 0)
    box("sback", (30, 0.3, 12), (0, 7.5, 6), mat(hexc("#141226"), 0.8), 0)
    for x in (-9, -6, 6, 9):
        box("neon", (0.1, 0.1, 6), (x, 7.3, 4), mat(hexc("#22b8cf" if x < 0 else "#f06595"), 0.3, emit=6), 0)
    t = text("GRAND FINAL", (0, 7.3, 9.0), 1.0, mat(hexc("#ffd43b"), 0.3, emit=3), extrude=0.05)
    t.data.font = U.bold_font()
    S.screen((0, 7.2, 5.8), 0.0, "game_boss.png", W=8.0)
    for x, c in ((-5, "#cc5de8"), (5, "#22b8cf"), (0, "#ffffff")):
        K.spot((x, -3, 8), (0, 2.5, 1.5), c, 1600, 30)
    K.point_light((0, -6, 5), "#9775fa", 400, 3)


def hallway():
    K.world("indoor")
    wm = mat(hexc("#d0ebff"), 0.85)
    box("hfloor", (12, 8, 0.2), (0, 0, -0.1), mat(hexc("#c98b5a"), 0.6), 0)
    for i in range(12):
        box("plank", (0.04, 8, 0.01), (-5.5 + i, 0, 0.005), mat(hexc("#a8713f"), 0.6), 0)
    box("hwall", (12, 0.3, 4.2), (0, 2.2, 2.1), wm, 0)
    box("hwallL", (0.3, 8, 4.2), (-4.0, -1.8, 2.1), wm, 0)
    box("hbase", (12, 0.34, 0.22), (0, 2.03, 0.11), mat(hexc("#ffffff"), 0.5), 0)
    ceiling(12, 8, 4.2)
    dm = mat(hexc("#8b5a2b"), 0.6)
    box("door", (1.3, 0.12, 2.5), (0, 2.02, 1.25), dm, 0.03)
    box("doorfr", (1.5, 0.08, 2.65), (0, 2.08, 1.32), mat(hexc("#ffffff"), 0.5), 0.02)
    prim("sphere", "knob", (0.48, 1.92, 1.2), (0.07,) * 3, mat(hexc("#fab005"), 0.3, metal=0.8), segments=10, ring_count=8)
    box("dsign", (0.9, 0.04, 0.55), (0, 1.94, 1.95), mat(hexc("#fff3bf"), 0.6), 0.02)
    for i, (ln, col, sz) in enumerate((("GUS'S ROOM", "#212529", 0.13), ("KEEP OUT!", "#e03131", 0.13))):
        t = text(ln, (0, 1.91, 2.02 - i * 0.2), sz, mat(hexc(col), 0.5), extrude=0.005)
        t.data.font = U.bold_font()
    K.frame_pic(-2.2, 2.04, 2.4, 0.9, 0.7, "#ff8fab")
    K.point_light((0, -1.0, 3.6), "#fff0dd", 400, 1.5)


def plate_tower(x, y, n=12, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        plate((x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), 0.04 + i * 0.13), food=True)


def gym():
    K.world("indoor")
    box("gfloor", (16, 12, 0.2), (0, 0, -0.1), mat(hexc("#343a40"), 0.9), 0)
    wm = mat(hexc("#e9ecef"), 0.85)
    box("gwallB", (16, 0.3, 4.6), (0, 5.0, 2.3), wm, 0)
    box("gwallL", (0.3, 12, 4.6), (-7.0, 0, 2.3), wm, 0)
    box("gwallR", (0.3, 12, 4.6), (7.0, 0, 2.3), wm, 0)
    box("gstripe", (16, 0.32, 0.3), (0, 4.98, 1.2), mat(hexc("#e03131"), 0.5), 0)
    ceiling(16, 12, 4.6)
    box("gmirror", (6, 0.05, 2.0), (-2.5, 4.83, 2.2), mat(hexc("#c5e3f6"), 0.05, metal=0.6), 0.02)
    emit_board((3.6, 4.82, 2.6), 0.0, "sign_gym.png", 1.8)
    emit_board((-6.83, 1.0, 2.6), R(-90), "sign_nohuss.png", 1.5)
    t = text("IRON TOWN GYM", (3.6, 4.82, 3.85), 0.35, mat(hexc("#212529"), 0.5), extrude=0.01)
    t.data.font = U.bold_font()
    for x in (-5.5, 5.4):
        box("rack", (1.6, 0.6, 0.1), (x, 4.4, 0.9), mat(hexc("#495057"), 0.4, metal=0.5), 0.02)
        box("rack2", (1.6, 0.6, 0.1), (x, 4.4, 0.4), mat(hexc("#495057"), 0.4, metal=0.5), 0.02)
        for i in range(5):
            dumbbell(None, (x - 0.6 + i * 0.3, 4.4, 1.03), (0, 0, R(90)))
    for (x, y) in ((-4.5, 1.5), (4.8, 1.0)):
        box("bench", (0.5, 1.6, 0.12), (x, y, 0.55), mat(hexc("#212529"), 0.5), 0.04)
        box("benchl", (0.1, 0.1, 0.5), (x, y, 0.25), mat(hexc("#868e96"), 0.4), 0.01)
    K.point_light((0, 0, 4.2), "#ffffff", 700, 2)
    K.point_light((-4, -3, 3.8), "#fff0dd", 300, 2)


def bedroom(board=True, ribbons=True, night=True):
    K.world("night" if night else "indoor")
    K.room(w=10, d=8, h=4, wall="#9775fa", floor="#7a4f2e", back_window=False)
    ceiling(10, 8, 4.0, "#e5dbff")
    fr = mat(hexc("#ffffff"), 0.5)
    box("bwf", (1.5, 0.36, 1.6), (3.9, 3.95, 2.4), fr, 0.03)
    box("bwg", (1.25, 0.4, 1.35), (3.9, 3.95, 2.4), mat(hexc("#1b2a5e"), 0.2, emit=0.6), 0.02)
    bf = mat(hexc("#ffc9e3"), 0.7)
    box("bedf", (2.4, 3.6, 0.5), (-3.4, 1.7, 0.25), mat(hexc("#8b5a2b"), 0.6), 0.04)
    box("bedm", (2.3, 3.5, 0.3), (-3.4, 1.7, 0.62), mat(hexc("#ffffff"), 0.8), 0.08)
    box("bedb", (2.35, 2.2, 0.14), (-3.4, 1.0, 0.82), bf, 0.06)
    box("bedp", (1.2, 0.6, 0.25), (-3.4, 3.05, 0.88), mat(hexc("#fff0f6"), 0.8), 0.1)
    box("bedh", (2.5, 0.2, 1.4), (-3.4, 3.6, 0.7), mat(hexc("#8b5a2b"), 0.6), 0.04)
    box("nstand", (0.8, 0.7, 0.7), (-1.6, 3.2, 0.35), mat(hexc("#8b5a2b"), 0.6), 0.04)
    prim("cone", "nlamp", (-1.75, 3.35, 1.0), (0.2, 0.2, 0.25), mat(hexc("#ffe066"), 0.5, emit=2.5), vertices=16)
    K.point_light((-1.6, 2.6, 1.6), "#ffcf70", 90 if night else 40, 0.3)
    K.point_light((3.9, 2.8, 2.4), "#7b9cff", 90, 1.0)
    K.point_light((0.5, -1.0, 3.5), "#fff0dd", 160 if night else 400, 1.5)
    box("brug", (3.0, 2.0, 0.02), (0.5, 0.2, 0.01), mat(hexc("#ffd43b"), 0.9), 0.0)
    if board:
        emit_board((1.2, 3.83, 2.3), 0.0, "detective_board.png", 3.0, strength=0.9, frame="#7a4f2e")
    if ribbons:
        emit_board((4.83, 0.6, 2.2), R(-90), "ribbons_wall.png", 2.8, strength=0.9, frame="#ffffff")


def garage(night=False, door_open=False):
    K.world("night" if night else "indoor")
    W, D, H = 10, 9, 5.2
    box("gfl", (W, D, 0.2), (0, 0, -0.1), mat(hexc("#adb5bd"), 0.9), 0)
    for i in range(-4, 5, 2):
        box("gfj", (0.03, D, 0.01), (i, 0, 0.005), mat(hexc("#868e96"), 0.9), 0)
    wm = mat(hexc("#dee2e6"), 0.85)
    box("gwB", (W, 0.3, H), (0, D / 2, H / 2), wm, 0)
    box("gwL", (0.3, D, H), (-W / 2, 0, H / 2), wm, 0)
    box("gwR", (0.3, D, H), (W / 2, 0, H / 2), wm, 0)
    ceiling(W, D, H, "#ced4da")
    dm = mat(hexc("#f1f3f5"), 0.6)
    for k in range(9):
        box("rolldoor", (4.6, 0.12, 0.38), (1.4, D / 2 - 0.2, 0.25 + k * 0.4), dm, 0.04)
    box("pegboard", (3.0, 0.05, 1.6), (-W / 2 + 0.2, 0.5, 2.4), mat(hexc("#d9a066"), 0.8), 0).rotation_euler = (0, 0, R(90))
    box("wbench", (1.0, 3.4, 0.12), (-W / 2 + 0.7, 0.5, 1.1), mat(hexc("#8b5a2b"), 0.6), 0.03)
    for sy in (-1.0, 2.0):
        box("wbl", (0.9, 0.12, 1.1), (-W / 2 + 0.7, sy, 0.55), mat(hexc("#495057"), 0.5), 0.02)
    for i, c in enumerate(("#e03131", "#fab005", "#1c7ed6", "#2b8a3e")):
        box("tool", (0.06, 0.08, 0.5), (-W / 2 + 0.25, -0.6 + i * 0.6, 2.5), mat(hexc(c), 0.4), 0.02)
    for k in range(3):
        box("shelf", (2.6, 0.6, 0.06), (-2.4, D / 2 - 0.45, 1.0 + k * 1.0), mat(hexc("#868e96"), 0.5), 0.01)
        for j in range(3):
            box("sbox", (0.6, 0.45, 0.5), (-3.3 + j * 0.85, D / 2 - 0.45, 1.3 + k * 1.0),
                mat(hexc(("#d9a066", "#c08552", "#e8b878")[(j + k) % 3]), 0.8), 0.03)
    trophy(None, (-2.4, D / 2 - 0.45, 3.04), s=0.8)
    if night:
        K.point_light((0.5, -0.5, 4.6), "#ffe8a3", 120, 0.5)
        K.point_light((-2.0, -3.5, 3.0), "#5c7cfa", 80, 2.0)
    else:
        K.point_light((0.5, -0.5, 4.6), "#fff0dd", 650, 1.5)
        K.point_light((-3.0, -3.0, 3.2), "#ffd8a8", 250, 2.0)
    bulb = prim("sphere", "gbulb", (0.5, -0.5, 4.95), (0.1,) * 3, mat(hexc("#fff3bf"), 0.3, emit=3))


def bowling_alley(board="bowl_finals.png", lanes=(-2.2, 0.0, 2.2), scatter=None):
    """Lanes run along +y from y=0 to y=15. Approach and seats at y<0. scatter: {lane_x: frame} for pins flying."""
    K.world("night")
    box("bfloor", (24, 30, 0.1), (0, 2, -0.05), mat(hexc("#2b2550"), 0.8), 0)
    rnd = random.Random(5)
    for i in range(60):
        c = ("#f06595", "#22b8cf", "#ffd43b")[i % 3]
        box("carp", (0.3, 0.06, 0.005), (rnd.uniform(-11, 11), rnd.uniform(-10, -1), 0.003), mat(hexc(c), 0.6, emit=0.6),
            0).rotation_euler = (0, 0, rnd.uniform(0, 3))
    wood = mat(hexc("#e8b878"), 0.18)
    gut = mat(hexc("#868e96"), 0.4, metal=0.5)
    for x in lanes:
        box("lane", (1.6, 16, 0.06), (x, 7.5, 0.03), wood, 0)
        for j in range(8):
            box("lanes", (0.02, 16, 0.005), (x - 0.7 + j * 0.2, 7.5, 0.062), mat(hexc("#d9a066"), 0.2), 0)
        for sx in (-1, 1):
            box("gutter", (0.3, 16, 0.03), (x + sx * 0.95, 7.5, 0.0), gut, 0.01)
        for k in range(5):
            prim("cone", "arrow", (x - 0.4 + k * 0.2, 3.5, 0.065), (0.05, 0.08, 0.005), mat(hexc("#c92a2a"), 0.4), None,
                 rot=(0, 0, R(180)), vertices=3)
        pin_rack(x, 14.0, scatter_f=(scatter or {}).get(x))
    for sx in (-3.4, -1.1, 1.1, 3.4):
        box("divider", (0.2, 16, 0.25), (sx, 7.5, 0.12), mat(hexc("#495057"), 0.4), 0.02)
    box("pindeck", (24, 0.3, 6), (0, 16.0, 3.0), mat(hexc("#141226"), 0.8), 0)
    box("hood", (8, 1.2, 1.2), (0, 15.0, 2.2), mat(hexc("#212529"), 0.5), 0.05)
    for x in lanes:
        box("hoodn", (1.5, 0.05, 0.1), (x, 14.38, 1.75), mat(hexc("#f06595"), 0.3, emit=6), 0)
    emit_board((0, 15.6, 4.3), 0.0, "bowl_banner.png", 4.8, strength=1.4, frame=None)
    S.screen((0, 0.3, 5.5), 0.0, board, W=3.6)
    box("sbpole", (0.12, 0.12, 1.2), (0, 0.4, 6.6), mat(hexc("#212529"), 0.5), 0)
    for x in (-11.8, 11.8):
        box("bwall", (0.3, 30, 7), (x, 2, 3.5), mat(hexc("#221d40"), 0.8), 0)
        for z in (1.5, 2.5):
            box("bneon", (0.06, 30, 0.08), (x * 0.985, 2, z), mat(hexc("#22b8cf" if z < 2 else "#f06595"), 0.3, emit=6), 0)
    ceiling(24, 30, 7, "#141226", y=2)
    box("ballret", (0.6, 2.4, 0.7), (-1.1, -1.6, 0.35), mat(hexc("#343a40"), 0.4), 0.08)
    for k, c in enumerate(("#f03e3e", "#4c6ef5", "#40c057")):
        bowling_ball((-1.1, -2.4 + k * 0.5, 0.92), color=c, r_=0.2)
    for x in (-4.5, 4.5):
        box("seat", (2.8, 0.8, 0.5), (x, -4.0, 0.25), mat(hexc("#cc5de8"), 0.5), 0.1)
        box("seatb", (2.8, 0.2, 0.8), (x, -3.7, 0.7), mat(hexc("#cc5de8"), 0.5), 0.08)
    K.point_light((0, -3, 6.2), "#e5dbff", 1600, 3)
    K.point_light((0, -7, 3.5), "#fff0dd", 900, 3)
    K.point_light((0, 8, 6.0), "#fff0dd", 900, 3)
    K.point_light((0, 13.5, 2.5), "#ffffff", 300, 1)
