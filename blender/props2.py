"""Props for the soccer / video-game story."""
import math, random, os
import kit as K
from kit import bpy, box, prim, empty, mat, hexc, text, vis
R = math.radians
TEX = K.TEX

# ------------------------------------------------------------------ characters
BAKER = dict(shirt="#ffffff", pants="#868e96", hair="bald", hair_color="#5a3a1a", hoodie=False)
MAILMAN = dict(shirt="#1c7ed6", pants="#1c3d8f", hair="cap", hair_color="#3b2314", hoodie=False)
FRIEND = dict(shirt="#15aabf", pants="#343a40", hair="boy", hair_color="#2b1a10")
RIVAL = dict(shirt="#e03131", pants="#ffffff", hoodie=False)
RIVAL_HAIR = [("boy", "#1b1b1b"), ("cap", "#3b2314"), ("curly", "#2b1a10"), ("ponytail", "#e8a33d"), ("boy", "#7a3b12")]


def baker_hat(c):
    wm = mat(hexc("#ffffff"), 0.6)
    box(c.name + "_hatb", (0.7, 0.66, 0.16), (0, 0, 0.7), wm, 0.04, c.neck)
    prim("sphere", c.name + "_hatt", (0, 0, 0.95), (0.42, 0.4, 0.3), wm, c.neck, segments=20, ring_count=10)
    box(c.name + "_apron", (0.72, 0.05, 0.85), (0, -0.25, 0.3), mat(hexc("#f1f3f5"), 0.7), 0.03, c.hip)


def mail_bag(c):
    box(c.name + "_bag", (0.6, 0.3, 0.5), (0.45, -0.1, 0.2), mat(hexc("#8b5a2b"), 0.7), 0.06, c.hip)
    box(c.name + "_strap", (0.1, 0.5, 1.1), (0.0, -0.02, 0.55), mat(hexc("#6b4226"), 0.7), 0.02, c.hip).rotation_euler = (0, R(40), 0)


# ------------------------------------------------------------------ materials
def emit_img(path, strength=1.4, alpha=False):
    m = bpy.data.materials.new("emit_" + os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = strength
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(t.outputs["Alpha"], mx.inputs["Fac"])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    else:
        nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


# ------------------------------------------------------------------ TV + game
TV_W = 2.4
TV_H = TV_W * 9 / 16
TV_Z = 1.55          # screen centre height


def tv(x, y, rot=0, phase0=0, f0=1, f1=200, cabinet=True, w=TV_W, z=TV_Z):
    """TV facing -y (local). phase0 = 'seam frame' offset so two shots can show the same picture:
    the car sprite sways with (frame + phase0). Returns dict(root, center)."""
    h = w * 9 / 16
    r = empty("tv", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    blk = mat(hexc("#15161a"), 0.35)
    box("tvbody", (w + 0.16, 0.14, h + 0.16), (0, 0.08, z), blk, 0.03, r)
    if cabinet:
        box("tvcab", (w * 1.05, 0.7, 0.7), (0, 0.15, 0.35), mat(hexc("#8b5a2b"), 0.6), 0.04, r)
        box("tvstand", (0.5, 0.25, z - h / 2 - 0.68), (0, 0.1, 0.7 + (z - h / 2 - 0.7) / 2), blk, 0.02, r)
    scr = prim("plane", "screen", (0, -0.002, z), (w / 2, h / 2, 1), emit_img(os.path.join(TEX, "game_bg.png"), 1.25), r,
               rot=(R(90), 0, 0), size=2)
    car = prim("plane", "gcar", (0, -0.01, z - h * 0.22), (w * 0.16, w * 0.16 * 380 / 600, 1),
               emit_img(os.path.join(TEX, "game_car.png"), 1.25, alpha=True), r, rot=(R(90), 0, 0), size=2)
    for f in range(f0, f1 + 1, 2):
        ph = (f + phase0) / 24.0
        car.location = (w * 0.035 * math.sin(ph * 2.6), -0.01, z - h * 0.22 + 0.004 * math.sin(ph * 17))
        car.keyframe_insert("location", frame=f)
    gl = K.point_light((0, -1.2, z), "#7cc4ff", 160, 0.8)
    gl.parent = r
    gl.location = (0, -1.2, z)
    return dict(root=r, center=(x, y, z), rot=rot, w=w, h=h)


def screen_pose(tvd, frac=0.94, lens=30):
    """Camera location that makes the screen height fill `frac` of the (portrait) frame."""
    vf = 2 * math.atan(18.0 / lens)
    d = (tvd["h"] * frac / 2) / math.tan(vf / 2)
    x, y, z = tvd["center"]
    a = tvd["rot"]
    fx, fy = math.sin(a), -math.cos(a)      # local -y rotated
    return (x + fx * (d + 0.002), y + fy * (d + 0.002), z), (x, y, z)


def controller(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty("ctl", loc, parent)
    dk = mat(hexc("#2b2d33"), 0.4)
    box("ctlb", (0.62 * s, 0.26 * s, 0.12 * s), (0, 0, 0), dk, 0.05, r)
    for sx in (-1, 1):
        box("ctlg", (0.2 * s, 0.24 * s, 0.24 * s), (sx * 0.26 * s, 0.02, -0.08 * s), dk, 0.06, r)
    cols = ["#40c057", "#fa5252", "#4dabf7", "#fcc419"]
    for i, (bx, bz) in enumerate(((0.16, 0.03), (0.21, -0.01), (0.11, -0.01), (0.16, -0.05))):
        prim("sphere", "ctlbtn", (bx * s, -0.14 * s, bz * s + 0.02), (0.025 * s,) * 3, mat(hexc(cols[i]), 0.3, emit=0.3), r,
             segments=8, ring_count=6)
    for sx in (-0.15, 0.04):
        prim("cyl", "stick", (sx * s, -0.14 * s, 0.0), (0.04 * s, 0.04 * s, 0.03 * s), mat(hexc("#111111"), 0.5), r,
             rot=(R(90), 0, 0), vertices=10)
    return r


def game_pose(c, f0, f1, jitter=True, ctl=True, up=0.0):
    """Both arms forward holding a controller in front of the belly."""
    if ctl:
        controller(c.hip, (0, -0.74, 0.5 + up))
    f = f0
    i = 0
    while f <= f1:
        j = (3 if i % 2 else -3) if jitter else 0
        c.key(f, armL=-58 - up * 40 + j, armR=-58 - up * 40 - j, armLz=22, armRz=22)
        f += 3
        i += 1


def sit(c, f=1, hipz=-0.27, legs=-90):
    c.key(f, hipz=hipz, legL=legs, legR=legs)


def couch_tv_room(wall="#ffe3c7", couch="#4cc9f0", floor="#c98b5a", rug="#ff8fab", tv_y=3.0, phase0=0, f0=1, f1=200,
                  lamp=True, window=True):
    """Living room: TV on back wall facing -y, couch at y=-1.0 facing the TV (characters rot=180)."""
    K.world("indoor")
    K.room(w=10, d=8, h=4, wall=wall, floor=floor, back_window=False)
    if window:
        fr = mat(hexc("#ffffff"), 0.5)
        box("lwf", (0.36, 2.0, 1.7), (-4.85, 0.6, 2.1), fr, 0.03)
        box("lwg", (0.4, 1.7, 1.4), (-4.85, 0.6, 2.1), mat(hexc("#9fdcff"), 0.1, emit=1.0), 0.02)
    t = tv(0, tv_y, 0, phase0=phase0, f0=f0, f1=f1)
    K.couch(0, -1.0, math.pi, couch)
    box("rug", (4.4, 2.8, 0.02), (0, 1.0, 0.01), mat(hexc(rug), 0.9), 0.0)
    if lamp:
        prim("cyl", "lampp", (3.6, 2.6, 0.9), (0.06, 0.06, 0.9), mat(hexc("#495057"), 0.5), vertices=10)
        prim("cone", "lamps", (3.6, 2.6, 1.95), (0.4, 0.4, 0.4), mat(hexc("#fff3bf"), 0.5, emit=1.0), vertices=20)
    K.frame_pic(-2.6, 3.83, 2.6, 1.0, 0.8)
    K.frame_pic(2.6, 3.83, 2.8, 0.8, 1.0, "#74c0fc")
    return t


# ------------------------------------------------------------------ soccer
def soccer_ball(loc=(0, 0, 0), r=0.22, parent=None):
    root = empty("ball", loc, parent)
    prim("ico", "ballw", (0, 0, 0), (r, r, r), mat(hexc("#ffffff"), 0.4), root, subdivisions=3)
    bm = mat(hexc("#111111"), 0.4)
    ph = (1 + 5 ** 0.5) / 2
    verts = [(-1, ph, 0), (1, ph, 0), (-1, -ph, 0), (1, -ph, 0), (0, -1, ph), (0, 1, ph), (0, -1, -ph), (0, 1, -ph),
             (ph, 0, -1), (ph, 0, 1), (-ph, 0, -1), (-ph, 0, 1)]
    for v in verts:
        n = math.sqrt(sum(a * a for a in v))
        u = [a / n for a in v]
        p = prim("sphere", "patch", tuple(a * r * 0.93 for a in u), (r * 0.3, r * 0.3, r * 0.12), bm, root, segments=10, ring_count=6)
        p.rotation_mode = "QUATERNION"
        from mathutils import Vector
        p.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(u))
    return root


def ball_path(ball, keys, spin=720):
    """keys: [(frame,(x,y,z)), ...]; ball spins along the way."""
    keys = sorted(keys)
    for f, loc in keys:
        ball.location = loc
        ball.keyframe_insert("location", frame=f)
    f0, f1 = keys[0][0], keys[-1][0]
    ball.rotation_euler = (0, 0, 0)
    ball.keyframe_insert("rotation_euler", frame=f0)
    ball.rotation_euler = (R(spin), R(spin * 0.3), 0)
    ball.keyframe_insert("rotation_euler", frame=max(f1, f0 + 1))
    K._linear(ball)


def kick(c, f, leg="R", amt=-75, wind=30):
    k = "legR" if leg == "R" else "legL"
    c.key(f - 5, **{k: wind})
    c.key(f, **{k: amt})
    c.key(f + 6, **{k: 0})


def field(cx=0, cy=0, L=40, W=26):
    g1 = K.grass_mat("#4ec23a")
    g2 = K.grass_mat("#45b232")
    n = 10
    for i in range(n):
        box("stripe", (L / n, W, 0.05), (cx - L / 2 + (i + 0.5) * L / n, cy, 0.0), g1 if i % 2 else g2, 0)
    wm = mat(hexc("#ffffff"), 0.5, emit=0.15)
    t = 0.12
    box("lineT", (L, t, 0.01), (cx, cy + W / 2, 0.03), wm, 0)
    box("lineB", (L, t, 0.01), (cx, cy - W / 2, 0.03), wm, 0)
    box("lineL", (t, W, 0.01), (cx - L / 2, cy, 0.03), wm, 0)
    box("lineR", (t, W, 0.01), (cx + L / 2, cy, 0.03), wm, 0)
    box("lineC", (t, W, 0.01), (cx, cy, 0.03), wm, 0)
    prim("torus", "circle", (cx, cy, 0.03), (1, 1, 0.02), wm, major_radius=4.0, minor_radius=0.07)
    for s in (-1, 1):
        x = cx + s * (L / 2 - 4)
        box("pen1", (t, 12, 0.01), (x, cy, 0.03), wm, 0)
        box("pen2", (4, t, 0.01), (x + s * 2, cy + 6, 0.03), wm, 0)
        box("pen3", (4, t, 0.01), (x + s * 2, cy - 6, 0.03), wm, 0)
        goal(cx + s * L / 2, cy, rot=(0 if s > 0 else math.pi))


def goal(x, y, rot=0, w=6.0, h=2.4, d=1.8):
    """Goal mouth faces -x local (towards field centre when rot=0 at +x end)."""
    r = empty("goal", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    pm = mat(hexc("#ffffff"), 0.35, emit=0.2)
    for sy in (-1, 1):
        prim("cyl", "post", (0, sy * w / 2, h / 2), (0.08, 0.08, h / 2), pm, r, vertices=12)
        prim("cyl", "bpost", (d, sy * w / 2, h * 0.4), (0.05, 0.05, h * 0.4), pm, r, vertices=8)
    prim("cyl", "bar", (0, 0, h), (0.08, 0.08, w / 2), pm, r, rot=(R(90), 0, 0), vertices=12)
    nm = mat(hexc("#f1f3f5"), 0.6)
    for nm_name, loc, sc, rt in (("netB", (d, 0, h * 0.4), (w / 2, h * 0.4, 1), (R(90), 0, R(90))),
                                 ("netT", (d / 2, 0, h * 0.9), (d / 2 + 0.1, w / 2, 1), (0, R(-14), 0))):
        p = prim("plane", nm_name, loc, sc, nm, r, rot=rt, size=2)
        sub = p.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 4; sub.render_levels = 4
        wf = p.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.02
    for sy in (-1, 1):
        p = prim("plane", "netS", (d / 2, sy * w / 2, h * 0.45), (d / 2, h * 0.45, 1), nm, r, rot=(R(90), 0, 0), size=2)
        sub = p.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = 3; sub.render_levels = 3
        wf = p.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.02
    return r


def stands(x, y, rot=0, rows=4, length=24, crowd=0, f0=1, f1=200, seed=1, cheer_f=None, ctl=True, faces=("smile",)):
    """Stepped bleachers; crowd faces -y local (toward field when rot=0 and field at -y)."""
    r = empty("stands", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    cm = mat(hexc("#ced4da"), 0.8)
    seat = [mat(hexc(c), 0.6) for c in ("#4dabf7", "#ffd43b", "#ff6b6b")]
    for i in range(rows):
        box("step", (length, 1.4, 0.6 * (i + 1)), (0, i * 1.4, 0.3 * (i + 1)), cm, 0.03, r)
        box("seatln", (length, 0.5, 0.12), (0, i * 1.4 - 0.2, 0.6 * (i + 1) + 0.06), seat[i % 3], 0.03, r)
    people = []
    rnd = random.Random(seed)
    if crowd:
        from props import CROWD, char
        for k in range(crowd):
            row = k % rows
            col = k // rows
            per = max(1, crowd // rows)
            lx = -length / 2 + 1.2 + (col + 0.5 * (row % 2)) * (length - 2.4) / max(per, 1)
            c = char(f"fan{seed}_{k}", (0, 0, 0), 0, CROWD[(k + seed) % 8], face=rnd.choice(faces), scale=0.9)
            c.root.parent = r
            c.root.location = (lx, row * 1.4 - 0.05, 0.6 * (row + 1) + 0.12)
            c.key(1, hipz=-0.27, legL=-90, legR=-90)
            if ctl:
                game_pose(c, f0, f1, jitter=True)
            if cheer_f:
                o = rnd.randint(0, 4)
                for f in range(cheer_f, f1 + 1, 10):
                    c.key(f + o, armL=170, armR=170, armLz=-15, armRz=-15, hipz=0.3, legL=0, legR=0)
                    c.key(f + o + 5, armL=155, armR=155, armLz=-8, armRz=-8, hipz=0.05, legL=0, legR=0)
            people.append(c)
    return r, people


def scoreboard(x, y, z, frames_scores, rot=0, w=6.0):
    """frames_scores: [(frame, 'US', 'THEM'), ...]; text switches at each frame."""
    r = empty("score", (x, y, z))
    r.rotation_euler = (0, 0, rot)
    box("sbb", (w, 0.3, 2.6), (0, 0, 0), mat(hexc("#1b1d22"), 0.5), 0.05, r)
    box("sbf", (w + 0.2, 0.25, 2.8), (0, 0.06, 0), mat(hexc("#495057"), 0.5), 0.05, r)
    for sx in (-1, 1):
        box("sbleg", (0.25, 0.25, z), (sx * w * 0.35, 0.1, -z / 2), mat(hexc("#495057"), 0.5), 0.02, r)
    lm = mat(hexc("#ffffff"), 0.4, emit=1.2)
    text("US", (-w * 0.27, -0.17, 0.75), 0.5, lm, parent=r, extrude=0)
    text("NEXT DOOR", (w * 0.27, -0.17, 0.75), 0.42, lm, parent=r, extrude=0)
    ym = mat(hexc("#ffd43b"), 0.4, emit=2.0)
    for i, (f, a, b) in enumerate(frames_scores):
        fe = frames_scores[i + 1][0] if i + 1 < len(frames_scores) else None
        t = text(f"{a}   -   {b}", (0, -0.17, -0.45), 1.2, ym, parent=r, extrude=0)
        vis(t, f, fe)
    return r


def cone(x, y, color="#ff922b"):
    prim("cone", "cone", (x, y, 0.3), (0.25, 0.25, 0.3), mat(hexc(color), 0.5), vertices=16)
    box("conebase", (0.45, 0.45, 0.05), (x, y, 0.025), mat(hexc(color), 0.5), 0.01)


def confetti(center, f0, f1, n=80, area=5.0, top=7.0, seed=2):
    rnd = random.Random(seed)
    cols = [mat(hexc(c), 0.5, emit=0.4) for c in ("#ff6b6b", "#ffd43b", "#4dabf7", "#51cf66", "#cc5de8", "#ffffff")]
    for i in range(n):
        x = center[0] + rnd.uniform(-area, area)
        y = center[1] + rnd.uniform(-area * 0.6, area * 0.6)
        b = box("conf", (0.16, 0.08, 0.01), (0, 0, 0), cols[i % len(cols)], 0)
        st = f0 + rnd.randint(0, 10)
        b.location = (x, y, top + rnd.uniform(0, 2))
        b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        b.keyframe_insert("location", frame=st)
        b.keyframe_insert("rotation_euler", frame=st)
        b.location = (x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), center[2] + rnd.uniform(0, 1.5))
        b.rotation_euler = (rnd.uniform(4, 12), rnd.uniform(4, 12), rnd.uniform(0, 6))
        b.keyframe_insert("location", frame=f1 + rnd.randint(10, 40))
        b.keyframe_insert("rotation_euler", frame=f1 + rnd.randint(10, 40))
        K._linear(b)


def tears(c, f0, f1, every=5):
    m = mat(hexc("#74c0fc"), 0.1, emit=0.6)
    k = 0
    for f in range(f0, f1, every):
        for sx in (-0.17, 0.17):
            d = prim("sphere", "tear", (sx, -0.33, 0.28), (0.05, 0.05, 0.07), m, c.neck, segments=8, ring_count=6)
            d.keyframe_insert("location", frame=f)
            d.location = (sx * 1.6, -0.55, -0.6)
            d.keyframe_insert("location", frame=f + 10)
            vis(d, f, f + 11)
        k += 1


def smoke(loc, f0, f1, n=10, seed=3, color="#495057", spread=0.5, rise=3.0):
    rnd = random.Random(seed)
    m = mat(hexc(color), 0.9)
    for i in range(n):
        st = f0 + int(i * (f1 - f0) / n)
        p = prim("ico", "smoke", loc, (0.15, 0.15, 0.15), m, subdivisions=2)
        p.keyframe_insert("location", frame=st)
        p.keyframe_insert("scale", frame=st)
        p.location = (loc[0] + rnd.uniform(-spread, spread), loc[1] + rnd.uniform(-spread, spread) * 0.5, loc[2] + rise)
        p.scale = (0.7,) * 3
        p.keyframe_insert("location", frame=st + 30)
        p.keyframe_insert("scale", frame=st + 30)
        vis(p, st, st + 31)


def bread(x, y, z, burnt=False, parent=None):
    m = mat(hexc("#2b1d14" if burnt else "#d9963b"), 0.7)
    b = prim("sphere", "loaf", (x, y, z), (0.32, 0.18, 0.14), m, parent, segments=16, ring_count=10)
    return b


def bakery(burnt_f=None, oven_x=2.8):
    K.world("indoor")
    K.room(w=10, d=8, h=4, wall="#ffe8cc", floor="#e9c46a", back_window=False)
    wood = mat(hexc("#a0683c"), 0.6)
    box("counter", (5.0, 1.2, 1.1), (-1.6, 0.4, 0.55), wood, 0.05)
    box("countertop", (5.2, 1.3, 0.1), (-1.6, 0.4, 1.12), mat(hexc("#f8f9fa"), 0.4), 0.03)
    for i, z in enumerate((1.2, 2.0, 2.8)):
        box("shelf", (3.4, 0.5, 0.08), (-2.8, 3.6, z), wood, 0.02)
        for k in range(4):
            bread(-4.0 + k * 0.8, 3.55, z + 0.15)
    # oven on the right
    ov = empty("oven", (oven_x, 3.2, 0))
    box("ovbody", (2.2, 1.2, 2.4), (0, 0, 1.2), mat(hexc("#adb5bd"), 0.35, metal=0.4), 0.06, ov)
    win = box("ovwin", (1.4, 0.06, 0.9), (0, -0.62, 1.2), mat(hexc("#ff8c1a"), 0.3, emit=2.5), 0.03, ov)
    box("ovhandle", (1.4, 0.1, 0.08), (0, -0.66, 1.8), mat(hexc("#343a40"), 0.4), 0.02, ov)
    for k in range(3):
        bread(-0.4 + k * 0.4, -0.55, 1.12, burnt=True, parent=ov)
    if burnt_f is not None:
        smoke((oven_x, 2.5, 2.2), burnt_f, burnt_f + 200, n=14, color="#343a40", spread=0.7, rise=2.5)
    K.text("BAKERY", (-2.8, 3.8, 3.55), 0.45, mat(hexc("#e8590c"), 0.5), rot=(R(90), 0, 0))
    return ov


def armchair(x, y, rot=0, color="#c2255c"):
    m = mat(hexc(color), 0.8)
    r = empty("armchair", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    box("acb", (1.5, 1.2, 0.6), (0, 0, 0.35), m, 0.12, r)
    box("acback", (1.5, 0.35, 1.3), (0, 0.45, 1.0), m, 0.14, r)
    for sx in (-1, 1):
        box("acarm", (0.3, 1.2, 0.8), (sx * 0.75, 0, 0.6), m, 0.12, r)
    return r


def envelope(loc=(0, 0, 0), parent=None, s=1.0):
    r = empty("env", loc, parent)
    box("envb", (0.5 * s, 0.02, 0.32 * s), (0, 0, 0), mat(hexc("#fff9db"), 0.6), 0.01, r)
    box("envs", (0.5 * s, 0.025, 0.05 * s), (0, -0.002, 0.06 * s), mat(hexc("#e03131"), 0.5), 0.0, r)
    return r


def letters_wind(f0, f1, n=10, y=-4.8, seed=4, x0=-8, x1=8):
    rnd = random.Random(seed)
    for i in range(n):
        e = envelope((x0 - rnd.uniform(0, 4), y + rnd.uniform(-1, 1), 0.4 + rnd.uniform(0, 1.5)))
        st = f0 + rnd.randint(0, 10)
        e.keyframe_insert("location", frame=st)
        e.keyframe_insert("rotation_euler", frame=st)
        e.location = (x1 + rnd.uniform(0, 4), y + rnd.uniform(-1.5, 1.5), 0.5 + rnd.uniform(0, 2.5))
        e.rotation_euler = (rnd.uniform(2, 8), rnd.uniform(2, 8), rnd.uniform(2, 8))
        e.keyframe_insert("location", frame=f1 + rnd.randint(0, 20))
        e.keyframe_insert("rotation_euler", frame=f1 + rnd.randint(0, 20))
        K._linear(e)


def letter_sheet(loc, rot=(R(90), 0, 0), s=1.0, parent=None):
    p = prim("plane", "letter", loc, (0.45 * s, 0.6 * s, 1), K.img_mat(os.path.join(TEX, "letter.png")), parent, rot=rot, size=2)
    return p


def playground(x, y):
    r = empty("playground", (x, y, 0))
    pm = mat(hexc("#e03131"), 0.4, metal=0.3)
    for sx in (-1.6, 1.6):
        for sy in (-0.6, 0.6):
            p = prim("cyl", "swp", (sx, sy * 0.6, 1.3), (0.07, 0.07, 1.35), pm, r, vertices=10)
            p.rotation_euler = (R(-20 if sy < 0 else 20), 0, 0)
    prim("cyl", "swtop", (0, 0, 2.55), (0.08, 0.08, 1.75), pm, r, rot=(0, R(90), 0), vertices=10)
    for sx in (-0.7, 0.7):
        box("swseat", (0.7, 0.3, 0.06), (sx, 0, 0.6), mat(hexc("#ffd43b"), 0.5), 0.02, r)
        for cx in (-0.3, 0.3):
            prim("cyl", "chain", (sx + cx, 0, 1.58), (0.015, 0.015, 0.97), mat(hexc("#868e96"), 0.4, metal=0.6), r, vertices=6)
    sl = empty("slide", (4.0, 0, 0), r)
    sm = mat(hexc("#4dabf7"), 0.4)
    box("sltower", (1.2, 1.2, 2.0), (0, 0, 1.0), mat(hexc("#ffd43b"), 0.5), 0.05, sl)
    b = box("slramp", (0.9, 3.6, 0.1), (0, -2.2, 1.0), sm, 0.03, sl)
    b.rotation_euler = (R(-30), 0, 0)
    box("sand", (3.0, 3.0, 0.15), (-4.5, 0.5, 0.08), mat(hexc("#f4d58d"), 0.9), 0.05, r)
    return r


def brick_wall(x, y, w=6, h=3, rot=0):
    r = empty("wall", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    box("brick", (w, 0.5, h), (0, 0, h / 2), mat(hexc("#c0583c"), 0.85), 0.03, r)
    lm = mat(hexc("#e9b7a3"), 0.9)
    for i in range(1, int(h / 0.3)):
        box("mortar", (w, 0.52, 0.03), (0, 0, i * 0.3), lm, 0, r)
    prim("torus", "target", (0, -0.27, 1.4), (1, 1, 1), mat(hexc("#ffffff"), 0.6), r, rot=(R(90), 0, 0),
         major_radius=0.5, minor_radius=0.04)
    return r


def speed_lines(parent, f0, f1, n=8, seed=1):
    rnd = random.Random(seed)
    m = mat(hexc("#ffffff"), 0.5, emit=1.0)
    for i in range(n):
        b = box("spd", (rnd.uniform(0.8, 1.8), 0.03, 0.03), (rnd.uniform(1.0, 2.0), 0, rnd.uniform(0.3, 2.0)), m, 0, parent)
        vis(b, f0, f1)
