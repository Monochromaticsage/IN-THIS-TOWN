"""Blocky-town 3D kit for 'In this town' videos (Blender 5.x, bpy module).

Everything is built from code: characters, town, props, meter bubbles, camera.
Character faces front = -Y. Up = +Z. 1 unit ~ 1 m.
"""
import bpy, bmesh, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FPS = 24
SUN_FROM = (-7, 9, 11)   # sun position direction (camera usually at +y looking -y)
NIGHT = False
WIN = None   # override window glow colour, e.g. "#5cc8ff" for TV light

# ---------------------------------------------------------------- scene setup

def reset(res=(576, 1024), samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = FPS
    s.eevee.taa_render_samples = samples
    try:
        s.eevee.use_shadows = True
    except Exception:
        pass
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.view_settings.exposure = 0.0
    s.render.image_settings.file_format = "PNG"
    s.render.film_transparent = False
    for k, v in (("shadow_resolution_scale", 0.5), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
        try:
            setattr(s.eevee, k, v)
        except Exception:
            pass
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
    _MATS.clear()
    return s


_MATS = {}


def mat(color, rough=0.55, emit=0.0, name=None, metal=0.0):
    key = (tuple(round(c, 3) for c in color), rough, emit, metal)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or "m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*color[:3], 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = c
    _MATS[key] = m
    return m


def img_mat(path, emit=0.0):
    m = bpy.data.materials.new(os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.interpolation = "Linear"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.6
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def hexc(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in srgb)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def box(name, size, center=(0, 0, 0), material=None, bevel=0.06, parent=None, seg=3):
    """Box mesh whose geometry is offset by center relative to object origin."""
    sx, sy, sz = (size[0] / 2, size[1] / 2, size[2] / 2)
    cx, cy, cz = center
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * size[0] + cx
        v.co.y = v.co.y * size[1] + cy
        v.co.z = v.co.z * size[2] + cz
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    if material:
        o.data.materials.append(material)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL")
        md.width = min(bevel, min(size) * 0.45)
        md.segments = seg
        md.limit_method = "NONE"
        md.harden_normals = False
        for p in me.polygons:
            p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def prim(kind, name, loc=(0, 0, 0), scale=(1, 1, 1), material=None, parent=None, rot=(0, 0, 0), **kw):
    fn = {"sphere": bpy.ops.mesh.primitive_uv_sphere_add, "ico": bpy.ops.mesh.primitive_ico_sphere_add,
          "cyl": bpy.ops.mesh.primitive_cylinder_add, "cone": bpy.ops.mesh.primitive_cone_add,
          "plane": bpy.ops.mesh.primitive_plane_add, "torus": bpy.ops.mesh.primitive_torus_add}[kind]
    fn(location=loc, rotation=rot, **kw)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if material:
        o.data.materials.append(material)
    if kind in ("sphere", "ico", "cyl", "cone", "torus"):
        for p in o.data.polygons:
            p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    if parent:
        o.parent = parent
    return o


def text(body, loc=(0, 0, 0), size=0.5, material=None, rot=(math.radians(90), 0, 0), extrude=0.02, parent=None, align="CENTER"):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    o = link(bpy.data.objects.new("txt", cu))
    o.location = loc
    o.rotation_euler = rot
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def vis(o, f_on=None, f_off=None):
    """Keyframe render visibility: visible in [f_on, f_off)."""
    objs = [o] + list(o.children_recursive)
    for ob in objs:
        if f_on is not None and f_on > 0:
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=0)
            ob.hide_render = False
            ob.keyframe_insert("hide_render", frame=f_on)
        if f_off is not None:
            ob.hide_render = False
            if f_on is None or f_on <= 0:
                ob.keyframe_insert("hide_render", frame=0)
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=f_off)


# ---------------------------------------------------------------- world / light

def world(kind="day"):
    s = bpy.context.scene
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    out = nt.nodes["World Output"]
    lp = nt.nodes.new("ShaderNodeLightPath")
    fill = nt.nodes.new("ShaderNodeBackground")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(fill.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    fill.inputs["Color"].default_value = (*hexc({"day": "#fff3e3", "night": "#3b4a8a", "indoor": "#fff3e6"}[kind]), 1)
    fill.inputs["Strength"].default_value = {"day": 0.38, "night": 0.35, "indoor": 0.8}[kind]
    if kind == "day":
        # wispy clouds
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 2.2
        nz.inputs["Detail"].default_value = 6
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 4.0)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.56
        cr.color_ramp.elements[1].position = 0.72
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        hz = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(sep.outputs["Z"], hz.inputs["Value"])
        hz.inputs["From Min"].default_value = 0.5
        hz.inputs["From Max"].default_value = 0.62
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(cr.outputs["Color"], mul.inputs[0])
        nt.links.new(hz.outputs["Result"], mul.inputs[1])
        mix = nt.nodes.new("ShaderNodeMixRGB")
        nt.links.new(mul.outputs[0], mix.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["Color1"])
        mix.inputs["Color2"].default_value = (1, 1, 1, 1)
        nt.links.new(mix.outputs["Color"], bg.inputs["Color"])
        ramp.color_ramp.elements[0].position = 0.5
        ramp.color_ramp.elements[0].color = (*hexc("#74c3ff"), 1)
        ramp.color_ramp.elements[1].position = 0.62
        ramp.color_ramp.elements[1].color = (*hexc("#1662e0"), 1)
        bg.inputs["Strength"].default_value = 1.0
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = 5.0
        sun.color = hexc("#fff4e0")
        sun.angle = math.radians(4)
        so = link(bpy.data.objects.new("sun", sun))
        so.rotation_euler = (Vector((0, 0, 0)) - Vector(SUN_FROM)).to_track_quat("-Z", "Y").to_euler()
    elif kind == "night":
        ramp.color_ramp.elements[0].position = 0.5
        ramp.color_ramp.elements[0].color = (*hexc("#1b2a5e"), 1)
        ramp.color_ramp.elements[1].position = 0.8
        ramp.color_ramp.elements[1].color = (*hexc("#070b24"), 1)
        bg.inputs["Strength"].default_value = 0.9
        moon = bpy.data.lights.new("moon", "SUN")
        moon.energy = 0.9
        moon.color = hexc("#9db8ff")
        moon.angle = math.radians(3)
        mo = link(bpy.data.objects.new("moon", moon))
        mo.rotation_euler = (math.radians(55), 0, math.radians(-30))
    elif kind == "indoor":
        ramp.color_ramp.elements[0].color = (*hexc("#fff3e6"), 1)
        ramp.color_ramp.elements[1].color = (*hexc("#fff3e6"), 1)
        bg.inputs["Strength"].default_value = 0.9
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = 2.2
        sun.angle = math.radians(8)
        so = link(bpy.data.objects.new("sun", sun))
        so.rotation_euler = (math.radians(40), math.radians(15), math.radians(25))
    return w


def point_light(loc, color="#ffd27a", energy=200, radius=0.3):
    l = bpy.data.lights.new("pl", "POINT")
    l.energy = energy
    l.color = hexc(color)
    l.shadow_soft_size = radius
    o = link(bpy.data.objects.new("pl", l))
    o.location = loc
    return o


def spot(loc, target, color="#ff40c0", energy=800, angle=35):
    l = bpy.data.lights.new("sp", "SPOT")
    l.energy = energy
    l.color = hexc(color)
    l.spot_size = math.radians(angle)
    l.spot_blend = 0.5
    o = link(bpy.data.objects.new("sp", l))
    o.location = loc
    look_at(o, target)
    return o


def look_at(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- camera

def camera(f0, f1, a, b, ta, tb=None, lens=35, dof=None):
    s = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_end = 500
    c = link(bpy.data.objects.new("cam", cd))
    s.camera = c
    tgt = empty("camtarget", ta)
    con = c.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    c.location = a
    c.keyframe_insert("location", frame=f0)
    c.location = b
    c.keyframe_insert("location", frame=f1)
    tb = tb or ta
    tgt.location = ta
    tgt.keyframe_insert("location", frame=f0)
    tgt.location = tb
    tgt.keyframe_insert("location", frame=f1)
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = dof
    return c


def shake(cam, f0, f1, amp=0.08):
    import random
    rnd = random.Random(7)
    base = cam.location.copy()
    for f in range(f0, f1 + 1, 2):
        cam.delta_location = (rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        cam.keyframe_insert("delta_location", frame=f)
    cam.delta_location = (0, 0, 0)
    cam.keyframe_insert("delta_location", frame=f1 + 1)


# ---------------------------------------------------------------- characters

SKIN = "#f2c49b"


class Char:
    def __init__(self, name, loc=(0, 0, 0), rot=0, scale=1.0, shirt="#ff8a2a", pants="#3d7bd9",
                 skin=SKIN, shoes="#ffffff", hair="boy", hair_color="#6b3a1e", glasses=False,
                 face="smile", tie=None, extra=(), hoodie=True):
        self.name = name
        self.glasses = glasses
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, rot)
        self.root.scale = (scale,) * 3
        sk = mat(hexc(skin), 0.6)
        sh = mat(hexc(shirt), 0.65)
        pa = mat(hexc(pants), 0.7)
        so = mat(hexc(shoes), 0.5)
        r = self.root
        # pelvis empty for bobbing
        self.hip = empty(name + "_hip", (0, 0, 0.9), r)
        self.torso = box(name + "_torso", (0.9, 0.46, 0.9), (0, 0, 0.45), sh, 0.08, self.hip)
        self.chest = self.torso
        self.legs = []
        for i, x in enumerate((-0.225, 0.225)):
            lg = empty(name + f"_leg{i}", (x, 0, 0.0), self.hip)
            box(name + f"_legm{i}", (0.44, 0.44, 0.75), (0, 0, -0.375), pa, 0.06, lg)
            box(name + f"_shoe{i}", (0.46, 0.5, 0.18), (0, -0.02, -0.82), so, 0.06, lg)
            self.legs.append(lg)
        self.arms = []
        for i, x in enumerate((-0.67, 0.67)):
            am = empty(name + f"_arm{i}", (x, 0, 0.82), self.hip)
            box(name + f"_sleeve{i}", (0.42, 0.42, 0.5), (0, 0, -0.2), sh, 0.06, am)
            box(name + f"_hand{i}", (0.4, 0.4, 0.42), (0, 0, -0.62), sk, 0.08, am)
            self.arms.append(am)
        self.neckbase = empty(name + "_nb", (0, 0, 0.88), self.hip)
        self.neck = empty(name + "_neck", (0, 0, 0.04), self.neckbase)
        self.neckcol = box(name + "_neckcol", (0.34, 0.32, 1.0), (0, 0, 0.5), sk, 0, self.neckbase)
        self.neckcol.scale = (1, 1, 0.001)
        self.head = box(name + "_head", (0.66, 0.6, 0.62), (0, 0, 0.33), sk, 0.12, self.neck)
        self._faces = {}
        self.face_default = face
        self.set_face(face)
        if tie:
            box(name + "_tie", (0.14, 0.04, 0.6), (0, -0.24, 0.5), mat(hexc(tie)), 0.02, self.hip)
            box(name + "_collar", (0.34, 0.05, 0.16), (0, -0.235, 0.84), mat(hexc("#ffffff")), 0.02, self.hip)
        if hoodie:
            dk = mat(tuple(c * 0.78 for c in hexc(shirt)), 0.7)
            box(name + "_pocket", (0.62, 0.05, 0.3), (0, -0.235, 0.2), dk, 0.04, self.hip)
            box(name + "_hood", (0.8, 0.22, 0.28), (0, 0.2, 0.92), sh, 0.1, self.hip)
            box(name + "_cuffL", (0.7, 0.3, 0.12), (0, -0.12, 0.86), sh, 0.06, self.hip)
            wst = mat(hexc("#ffffff"), 0.5)
            for x in (-0.1, 0.1):
                box(name + "_str", (0.04, 0.03, 0.32), (x, -0.245, 0.68), wst, 0.01, self.hip)
            box(name + "_hem", (0.92, 0.48, 0.1), (0, 0, 0.02), dk, 0.04, self.hip)
        self._hair(hair, mat(hexc(hair_color), 0.7))
        for e in extra:
            e(self)

    def _hair(self, style, hm):
        n, h = self.name, self.neck
        if style == "boy":
            box(n + "_h1", (0.72, 0.66, 0.22), (0, 0.02, 0.68), hm, 0.08, h)
            box(n + "_h2", (0.72, 0.2, 0.5), (0, 0.24, 0.45), hm, 0.06, h)
            for i, x in enumerate((-0.22, 0.0, 0.22)):
                b = box(n + f"_spk{i}", (0.24, 0.24, 0.24), (x, -0.08 + i * 0.03, 0.8), hm, 0.08, h)
                b.rotation_euler = (0.3, 0.2 * (i - 1), 0)
            box(n + "_fr", (0.7, 0.12, 0.14), (0, -0.28, 0.6), hm, 0.05, h)
        elif style == "curly":
            import random
            rnd = random.Random(hash(n) % 1000)
            box(n + "_hc", (0.7, 0.64, 0.2), (0, 0.02, 0.66), hm, 0.08, h)
            box(n + "_hb", (0.7, 0.2, 0.45), (0, 0.25, 0.45), hm, 0.06, h)
            for i in range(26):
                x = rnd.uniform(-0.34, 0.34); y = rnd.uniform(-0.3, 0.32); z = 0.68 + rnd.uniform(0, 0.16)
                if y > 0.2: z -= rnd.uniform(0, 0.25)
                r_ = rnd.uniform(0.1, 0.15)
                prim("ico", n + "_curl", (x, y, z), (r_, r_, r_ * 0.9), hm, h, subdivisions=2)
            for i in range(7):
                prim("ico", n + "_fcurl", (-0.3 + i * 0.1, -0.3, 0.62 + rnd.uniform(-0.02, 0.04)), (0.09, 0.07, 0.09), hm, h, subdivisions=2)
        elif style == "girl":
            box(n + "_h1", (0.74, 0.68, 0.22), (0, 0.02, 0.68), hm, 0.09, h)
            box(n + "_hb", (0.76, 0.22, 0.95), (0, 0.24, 0.3), hm, 0.08, h)
            box(n + "_hl", (0.14, 0.62, 0.8), (-0.37, 0.02, 0.32), hm, 0.05, h)
            box(n + "_hr", (0.14, 0.62, 0.8), (0.37, 0.02, 0.32), hm, 0.05, h)
            box(n + "_bang", (0.7, 0.12, 0.18), (0, -0.28, 0.58), hm, 0.05, h)
            clip = mat(hexc("#ff4f9a"), 0.4)
            box(n + "_clip", (0.18, 0.08, 0.1), (0.24, -0.33, 0.62), clip, 0.03, h)
        elif style == "ponytail":
            box(n + "_h1", (0.74, 0.68, 0.22), (0, 0.02, 0.68), hm, 0.09, h)
            box(n + "_hb", (0.74, 0.2, 0.6), (0, 0.24, 0.45), hm, 0.08, h)
            box(n + "_bang", (0.7, 0.12, 0.16), (0, -0.28, 0.6), hm, 0.05, h)
            box(n + "_pt", (0.26, 0.26, 0.6), (0, 0.42, 0.42), hm, 0.1, h)
        elif style == "granny":
            box(n + "_h1", (0.72, 0.66, 0.2), (0, 0.02, 0.68), hm, 0.09, h)
            box(n + "_hb", (0.72, 0.2, 0.5), (0, 0.24, 0.45), hm, 0.08, h)
            box(n + "_hl", (0.12, 0.5, 0.36), (-0.36, 0.04, 0.5), hm, 0.05, h)
            box(n + "_hr", (0.12, 0.5, 0.36), (0.36, 0.04, 0.5), hm, 0.05, h)
            prim("sphere", n + "_bun", (0, 0.12, 0.9), (0.22, 0.22, 0.2), hm, h, segments=20, ring_count=12)
        elif style == "bald":
            box(n + "_hb", (0.7, 0.18, 0.3), (0, 0.24, 0.35), hm, 0.06, h)
        elif style == "cap":
            box(n + "_h2", (0.72, 0.2, 0.4), (0, 0.24, 0.45), hm, 0.06, h)
            cm = mat(hexc("#e5322d"), 0.5)
            box(n + "_cap", (0.74, 0.7, 0.2), (0, 0.0, 0.7), cm, 0.08, h)
            box(n + "_brim", (0.6, 0.34, 0.06), (0, -0.42, 0.62), cm, 0.03, h)

    # faces --------------------------------------------------------------
    def _face_obj(self, expr):
        if expr in self._faces:
            return self._faces[expr]
        fn = f"face_{expr}_glasses.png" if self.glasses else f"face_{expr}.png"
        p = prim("plane", self.name + "_face_" + expr, (0, -0.305, 0.33), (0.3, 0.3, 1),
                 img_mat(os.path.join(TEX, fn)), self.neck, rot=(math.radians(90), 0, 0), size=2)
        self._faces[expr] = p
        return p

    def set_face(self, expr):
        self._face_obj(expr)
        for k, o in self._faces.items():
            o.hide_render = k != expr

    def face_seq(self, seq):
        """seq: [(frame, expr), ...] sorted."""
        for e in {e for _, e in seq}:
            self._face_obj(e)
        for k, o in self._faces.items():
            for f, e in seq:
                o.hide_render = k != e
                o.keyframe_insert("hide_render", frame=max(f, 0))

    # posing -------------------------------------------------------------
    def key(self, f, **pose):
        """pose: armL, armR (x-rot deg forward+), armLz/armRz (sideways deg), legL, legR,
        head (z deg), headx, hipz (height), body (z deg), x,y (root)"""
        A = self.arms
        if "armL" in pose or "armLz" in pose:
            A[0].rotation_euler = (math.radians(pose.get("armL", 0)), math.radians(-pose.get("armLz", 0)), 0)
            A[0].keyframe_insert("rotation_euler", frame=f)
        if "armR" in pose or "armRz" in pose:
            A[1].rotation_euler = (math.radians(pose.get("armR", 0)), math.radians(pose.get("armRz", 0)), 0)
            A[1].keyframe_insert("rotation_euler", frame=f)
        if "legL" in pose:
            self.legs[0].rotation_euler = (math.radians(pose["legL"]), 0, 0)
            self.legs[0].keyframe_insert("rotation_euler", frame=f)
        if "legR" in pose:
            self.legs[1].rotation_euler = (math.radians(pose["legR"]), 0, 0)
            self.legs[1].keyframe_insert("rotation_euler", frame=f)
        if "head" in pose or "headx" in pose or "headtilt" in pose:
            self.neck.rotation_euler = (math.radians(pose.get("headx", 0)), math.radians(pose.get("headtilt", 0)), math.radians(pose.get("head", 0)))
            self.neck.keyframe_insert("rotation_euler", frame=f)
        if "hipz" in pose or "body" in pose or "lean" in pose:
            self.hip.location = (0, 0, 0.9 + pose.get("hipz", 0))
            self.hip.keyframe_insert("location", frame=f)
            self.hip.rotation_euler = (math.radians(pose.get("lean", 0)), 0, math.radians(pose.get("body", 0)))
            self.hip.keyframe_insert("rotation_euler", frame=f)
        if "x" in pose or "y" in pose or "z" in pose:
            l = self.root.location
            self.root.location = (pose.get("x", l.x), pose.get("y", l.y), pose.get("z", l.z))
            self.root.keyframe_insert("location", frame=f)
        if "rot" in pose:
            self.root.rotation_euler = (0, 0, math.radians(pose["rot"]))
            self.root.keyframe_insert("rotation_euler", frame=f)

    def neck_len(self, f, length):
        self.neck.location = (0, 0, 0.04 + length)
        self.neck.keyframe_insert("location", frame=f)
        self.neckcol.scale = (1, 1, max(length + 0.06, 0.001))
        self.neckcol.keyframe_insert("scale", frame=f)

    def bend(self, f, deg, side=0):
        self.neckbase.rotation_euler = (math.radians(deg), math.radians(side), 0)
        self.neckbase.keyframe_insert("rotation_euler", frame=f)

    def nod(self, f0, times=2, step=5, amt=16):
        for i in range(times * 2 + 1):
            self.key(f0 + i * step, headx=(amt if i % 2 else 0))

    def shake_no(self, f0, times=3, step=4):
        for i in range(times * 2 + 1):
            self.key(f0 + i * step, head=(18 if i % 2 else -18) if i < times * 2 else 0)

    def idle(self, f0, f1, amp=4, period=36, phase=0):
        f = f0
        i = phase
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            self.key(f, armL=amp * s, armR=-amp * s, armLz=4, armRz=4, hipz=0.012 * s)
            f += period // 2
            i += 1

    def walk(self, f0, f1, start, end, step=8, swing=32, rot=None):
        if rot is None:
            d = Vector(end) - Vector(start)
            rot = math.degrees(math.atan2(d.x, -d.y))
        self.key(f0, x=start[0], y=start[1], rot=rot)
        self.key(f1, x=end[0], y=end[1])
        f = f0
        i = 0
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            self.key(f, armL=swing * s, armR=-swing * s, legL=-swing * s, legR=swing * s,
                     armLz=3, armRz=3, hipz=0.04 if i % 2 else 0.0)
            f += step
            i += 1
        self.key(f1 + 1, armL=0, armR=0, legL=0, legR=0, hipz=0)
        # make root motion linear
        _linear(self.root)

    def run(self, f0, f1, start, end):
        self.walk(f0, f1, start, end, step=5, swing=55)

    def wave(self, f0, f1, arm="R"):
        k = "armR" if arm == "R" else "armL"
        kz = "armRz" if arm == "R" else "armLz"
        f = f0
        i = 0
        while f <= f1:
            self.key(f, **{k: 170, kz: 25 if i % 2 else -10})
            f += 6
            i += 1

    def dance(self, f0, f1, style=0, beat=12):
        f = f0
        i = 0
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            if style == 0:   # arms pumping up, hop
                self.key(f, armL=170 if s > 0 else 20, armR=20 if s > 0 else 170, armLz=20, armRz=20,
                         hipz=0.18 if s > 0 else 0, body=20 * s, legL=-15 * s, legR=15 * s, headtilt=8 * s)
            elif style == 1:  # disco point
                self.key(f, armR=160 if s > 0 else 60, armRz=40 if s > 0 else -30, armL=-20, armLz=10,
                         hipz=0.08 if s > 0 else 0, body=25 * s, headtilt=10 * s, legL=-10 * s, legR=10 * s)
            else:             # spin-ish
                self.key(f, armLz=85, armRz=85, armL=0, armR=0, body=45 * s, hipz=0.12 if s > 0 else 0,
                         headtilt=-12 * s)
            f += beat
            i += 1

    def knit(self, f0, f1):
        f = f0
        i = 0
        while f <= f1:
            s = 1 if i % 2 == 0 else -1
            self.key(f, armL=55 + 8 * s, armR=55 - 8 * s, armLz=-18, armRz=-18, headx=12)
            f += 6
            i += 1

    def shock(self, f):
        self.key(f, armL=0, armR=0, armLz=4, armRz=4, hipz=0)
        self.key(f + 5, armL=150, armR=150, armLz=-25, armRz=-25, hipz=0.12, headx=-8)
        self.key(f + 12, armL=140, armR=140, armLz=-20, armRz=-20, hipz=0.02, headx=-5)

    def hold(self, obj, arm="R"):
        a = self.arms[1 if arm == "R" else 0]
        obj.parent = a
        obj.location = (0, 0, -0.9)
        return obj

    def sunglasses(self):
        g = mat(hexc("#111111"), 0.15)
        b = box(self.name + "_sg", (0.66, 0.04, 0.06), (0, -0.33, 0.43), g, 0.01, self.neck)
        for x in (-0.16, 0.16):
            box(self.name + "_sgl", (0.24, 0.05, 0.16), (x, -0.335, 0.38), g, 0.03, self.neck)
        return b


def _linear(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    try:
        fcs = []
        act = ad.action
        if hasattr(act, "layers") and act.layers:
            for lay in act.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        fcs += list(cb.fcurves)
        else:
            fcs = list(act.fcurves)
        for fc in fcs:
            if fc.data_path == "location":
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"
    except Exception as e:
        print("linear fail", e)


# ---------------------------------------------------------------- animals

def cat(name, loc=(0, 0, 0), rot=0, color="#f29b38", face="happy", scale=1.0):
    r = empty(name, loc)
    r.rotation_euler = (0, 0, rot)
    r.scale = (scale,) * 3
    m = mat(hexc(color), 0.7)
    w = mat(hexc("#fff4e6"), 0.7)
    box(name + "_body", (0.55, 0.9, 0.5), (0, 0.15, 0.45), m, 0.12, r)
    box(name + "_belly", (0.4, 0.05, 0.3), (0, -0.31, 0.45), w, 0.03, r)
    for x in (-0.18, 0.18):
        for y in (-0.15, 0.45):
            box(name + "_leg", (0.16, 0.16, 0.25), (x, y, 0.12), m, 0.05, r)
    head = empty(name + "_neck", (0, -0.2, 0.75), r)
    box(name + "_head", (0.7, 0.6, 0.55), (0, 0, 0.25), m, 0.14, head)
    for x in (-0.22, 0.22):
        e = prim("cone", name + "_ear", (x, 0.05, 0.6), (0.14, 0.1, 0.16), m, head, vertices=4)
    tail = empty(name + "_tailroot", (0, 0.6, 0.55), r)
    box(name + "_tail", (0.12, 0.12, 0.6), (0, 0, 0.3), m, 0.05, tail)
    tail.rotation_euler = (math.radians(-30), 0, 0)
    faces = {}
    for e in ("happy", "guilty"):
        faces[e] = prim("plane", name + "_f" + e, (0, -0.305, 0.25), (0.32, 0.3, 1),
                        img_mat(os.path.join(TEX, f"cat_{e}.png")), head, rot=(math.radians(90), 0, 0), size=2)
        faces[e].hide_render = e != face
    return {"root": r, "head": head, "tail": tail, "faces": faces}


def tail_wag(c, f0, f1, period=10):
    f, i = f0, 0
    while f <= f1:
        c["tail"].rotation_euler = (math.radians(-30), math.radians(25 if i % 2 else -25), 0)
        c["tail"].keyframe_insert("rotation_euler", frame=f)
        f += period // 2
        i += 1


# ---------------------------------------------------------------- meter bubble

def meter_color(v):
    if v >= 70:
        return "#2fd47a"
    if v >= 35:
        return "#ffa31a"
    if v >= 0:
        return "#ff3b3b"
    return "#9b2cff"


def _heart(parent, x, mat_):
    me = bpy.data.meshes.new("heart")
    bm = bmesh.new()
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append(bm.verts.new((hx / 17 * 0.13, 0, hy / 17 * 0.13)))
    bm.faces.new(pts)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new("heart", me))
    o.data.materials.append(mat_)
    o.parent = parent
    o.location = (x, -0.04, 0)
    return o


def meter(target, values, height=3.05, scale=1.3, cam=None):
    """values: [(frame, value)]. Builds a floating bubble that faces the camera.
    target: Char, dict(cat) or an object/empty."""
    if isinstance(target, Char):
        par = target.root
    elif isinstance(target, dict):
        par = target["root"]
    else:
        par = target
    anchor = empty("meter_anchor", (0, 0, height), par)
    anchor.scale = (scale / max(par.scale[0], 1e-6),) * 3
    cam = cam or bpy.context.scene.camera
    if cam:
        c = anchor.constraints.new("COPY_ROTATION")
        c.target = cam
    white = mat((1, 1, 1), 0.4, emit=0.6)
    objs = []
    for idx, (f, v) in enumerate(values):
        g = empty(f"meter_{v}", (0, 0, 0), anchor)
        col = mat(hexc(meter_color(v)), 0.35, emit=0.35)
        b = box("bubble", (1.2, 0.48, 0.12), (0, 0, 0), col, 0.2, g, seg=5)
        ol = box("bubble_ol", (1.3, 0.58, 0.08), (0, 0, -0.03), white, 0.25, g, seg=5)
        tip = prim("cone", "tip", (0, -0.3, 0), (0.12, 0.12, 0.05), col, g, rot=(math.radians(90), 0, 0), vertices=3)
        tipo = prim("cone", "tipo", (0, -0.33, -0.03), (0.16, 0.16, 0.04), white, g, rot=(math.radians(90), 0, 0), vertices=3)
        hh = _heart(g, -0.34, white)
        hh.rotation_euler = (math.radians(-90), 0, 0)
        hh.location = (-0.34, 0, 0.07)
        label = f"{v}%"
        t = text(label, (0.12, 0, 0.07), 0.3, white, rot=(0, 0, 0), extrude=0.0, parent=g)
        objs.append((f, g))
    for i, (f, g) in enumerate(objs):
        f_off = objs[i + 1][0] if i + 1 < len(objs) else None
        vis(g, f if i > 0 else None, f_off)
        # pop animation
        g.scale = (0.6, 0.6, 0.6)
        g.keyframe_insert("scale", frame=max(f, 0))
        g.scale = (1.15, 1.15, 1.15)
        g.keyframe_insert("scale", frame=max(f, 0) + 4)
        g.scale = (1, 1, 1)
        g.keyframe_insert("scale", frame=max(f, 0) + 8)
    return anchor


# ---------------------------------------------------------------- town kit

PASTEL = ["#5fe3c0", "#3d8bff", "#ffd23f", "#ff7eb0", "#b38cff", "#ffa34d", "#7ee06b"]
ROOFS = ["#3b5bdb", "#e8590c", "#2b8a3e", "#c2255c", "#5f3dc4", "#1971c2"]


def grass_mat(color="#5ed13f"):
    m = bpy.data.materials.new("grass")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    nz.inputs["Detail"].default_value = 3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*hexc("#4cc236"), 1)
    ramp.color_ramp.elements[1].color = (*hexc("#7be05a"), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (*hexc(color), 1)
    return m


def ground(size=300, color="#5ed13f"):
    p = prim("plane", "ground", (0, 0, 0), (1, 1, 1), grass_mat(color), size=size)
    return p


def backdrop(y_far=34, span=120, seed=5):
    """Distant hills and tree line so the horizon is never empty."""
    import random
    rnd = random.Random(seed)
    hm = mat(hexc("#57c84a"), 0.9)
    tm = mat(hexc("#2f9e44"), 0.85)
    for side in (-1, 1):
        for i in range(9):
            x = -span / 2 + i * span / 8 + rnd.uniform(-5, 5)
            prim("sphere", "hill", (x, side * (y_far + 18 + rnd.uniform(0, 8)), -6), (rnd.uniform(16, 24), 10, rnd.uniform(9, 13)), hm,
                 segments=24, ring_count=12)
        for i in range(30):
            x = -span / 2 + i * span / 29 + rnd.uniform(-1.5, 1.5)
            yy = side * (y_far + rnd.uniform(0, 6))
            sc = rnd.uniform(1.6, 2.6)
            prim("ico", "ftree", (x, yy, sc * 1.4), (sc, sc, sc * 1.1), tm, subdivisions=2)


def car(x, y, rot=0, color="#e03131"):
    r = empty("car", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    body = mat(hexc(color), 0.25)
    gl = mat(hexc("#9fdcff"), 0.1)
    box("cbody", (3.6, 1.7, 0.75), (0, 0, 0.7), body, 0.2, r, seg=3)
    box("ccab", (2.0, 1.55, 0.7), (-0.2, 0, 1.35), body, 0.2, r, seg=3)
    box("cwin", (2.05, 1.6, 0.48), (-0.2, 0, 1.38), gl, 0.15, r)
    wm = mat(hexc("#222222"), 0.6)
    for wx in (-1.15, 1.15):
        for wy in (-0.82, 0.82):
            prim("cyl", "wheel", (wx, wy, 0.36), (0.36, 0.36, 0.14), wm, r, rot=(math.radians(90), 0, 0), vertices=20)
    for wy in (-0.55, 0.55):
        box("hl", (0.05, 0.3, 0.16), (1.8, wy, 0.8), mat(hexc("#fff3bf"), 0.3, emit=1.0), 0.03, r)
    return r


def road(length=200, width=7, y=0, along="x"):
    dark = mat(hexc("#5a5c60"), 0.85)
    side = mat(hexc("#f4f6f8"), 0.6)
    wh = mat(hexc("#ffffff"), 0.6)
    if along == "x":
        box("road", (length, width, 0.04), (0, y, 0.02), dark, 0)
        for s in (-1, 1):
            box("walk", (length, 2.6, 0.18), (0, y + s * (width / 2 + 1.3), 0.09), side, 0.04)
            gap = mat(hexc("#c9d1d9"), 0.6)
            for i in range(-int(length / 2), int(length / 2), 2):
                box("tileln", (0.04, 2.6, 0.01), (i, y + s * (width / 2 + 1.3), 0.185), gap, 0)
        for i in range(-int(length / 2), int(length / 2), 4):
            box("dash", (2, 0.18, 0.01), (i, y, 0.045), wh, 0)


def house(x, y, rot=0, color=None, roof=None, w=4.2, d=4.0, h=3.2, seed=0, floors=1, door="#e03131"):
    import random
    rnd = random.Random(seed)
    color = color or PASTEL[seed % len(PASTEL)]
    roof = roof or ROOFS[seed % len(ROOFS)]
    r = empty("house", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    H = h * floors
    wall = mat(hexc(color), 0.75)
    box("hbody", (w, d, H), (0, 0, H / 2), wall, 0.05, r)
    # siding strips
    strip = mat(tuple(c * 0.85 for c in hexc(color)), 0.75)
    for zz in [i * 0.45 for i in range(1, int(H / 0.45))]:
        box("sid", (w + 0.02, d + 0.02, 0.04), (0, 0, zz), strip, 0, r)
    # roof prism
    rm = mat(hexc(roof), 0.6)
    me = bpy.data.meshes.new("roof")
    bm = bmesh.new()
    ow, od, rh = w / 2 + 0.35, d / 2 + 0.35, 1.6
    v = [bm.verts.new(p) for p in [(-ow, -od, 0), (ow, -od, 0), (ow, od, 0), (-ow, od, 0), (-ow, 0, rh), (ow, 0, rh)]]
    bm.faces.new((v[0], v[1], v[5], v[4]))
    bm.faces.new((v[3], v[4], v[5], v[2]))
    bm.faces.new((v[0], v[4], v[3]))
    bm.faces.new((v[1], v[2], v[5]))
    bm.faces.new((v[0], v[3], v[2], v[1]))
    bm.to_mesh(me)
    bm.free()
    ro = link(bpy.data.objects.new("roof", me))
    ro.data.materials.append(rm)
    ro.parent = r
    ro.location = (0, 0, H)
    sol = ro.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.12
    # door
    dm = mat(hexc(door), 0.45)
    fr = mat(hexc("#ffffff"), 0.5)
    box("doorframe", (1.15, 0.1, 2.05), (0, -d / 2 - 0.03, 1.02), fr, 0.03, r)
    box("door", (0.95, 0.12, 1.9), (0, -d / 2 - 0.05, 0.97), dm, 0.04, r)
    prim("sphere", "knob", (0.32, -d / 2 - 0.13, 0.95), (0.05, 0.05, 0.05), mat(hexc("#ffd43b"), 0.3, metal=0.6), r, segments=12, ring_count=8)
    box("step", (1.6, 0.6, 0.18), (0, -d / 2 - 0.3, 0.09), fr, 0.03, r)
    # windows
    gl = mat(hexc(WIN), 0.2, emit=2.2) if WIN else (mat(hexc("#ffd27a"), 0.3, emit=3.0) if NIGHT else mat(hexc("#8fd3ff"), 0.15, emit=0.15))
    for fl in range(floors):
        zz = 1.6 + fl * h + (0.6 if fl else 0)
        for wx in (-w / 2 + 0.9, w / 2 - 0.9):
            box("winframe", (1.05, 0.08, 1.05), (wx, -d / 2 - 0.02, zz), fr, 0.03, r)
            box("win", (0.85, 0.1, 0.85), (wx, -d / 2 - 0.03, zz), gl, 0.02, r)
            box("winbar", (0.06, 0.12, 0.85), (wx, -d / 2 - 0.04, zz), fr, 0, r)
            box("sill", (1.15, 0.2, 0.08), (wx, -d / 2 - 0.08, zz - 0.55), fr, 0.02, r)
    # side windows
    for sx in (-1, 1):
        box("swin", (0.1, 0.9, 0.9), (sx * (w / 2 + 0.02), 0, 1.7), gl, 0.02, r)
    # corner trim boards
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("trim", (0.16, 0.16, H), (sx * (w / 2), sy * (d / 2), H / 2), fr, 0.02, r)
    box("band", (w + 0.1, d + 0.1, 0.14), (0, 0, H - 0.05), fr, 0.02, r)
    # porch roof + columns over the door
    box("porchroof", (2.0, 1.2, 0.14), (0, -d / 2 - 0.55, 2.35), mat(hexc(roof), 0.6), 0.04, r)
    for px in (-0.85, 0.85):
        box("porchcol", (0.14, 0.14, 2.2), (px, -d / 2 - 1.05, 1.18), fr, 0.03, r)
    # chimney
    box("chimney", (0.55, 0.55, 1.6), (w / 2 - 0.8, 0.5, H + 1.0), mat(hexc("#b5523b"), 0.8), 0.04, r)
    box("chimcap", (0.68, 0.68, 0.12), (w / 2 - 0.8, 0.5, H + 1.82), mat(hexc("#7a3326"), 0.8), 0.03, r)
    # flower boxes under ground-floor windows
    fcols = ["#ff4d6d", "#ffd43b", "#ff922b", "#f783ac", "#ffffff"]
    for wx in (-w / 2 + 0.9, w / 2 - 0.9):
        box("fbox", (1.0, 0.28, 0.22), (wx, -d / 2 - 0.2, 0.95), mat(hexc("#8b5a2b"), 0.8), 0.03, r)
        for k in range(4):
            prim("ico", "flower", (wx - 0.36 + k * 0.24, -d / 2 - 0.2, 1.12), (0.1, 0.1, 0.1),
                 mat(hexc(fcols[(seed + k) % len(fcols)]), 0.6), r, subdivisions=1)
    # bushes along the front
    bm_ = mat(hexc("#3fb950"), 0.8)
    for bx_ in (-w / 2 + 0.5, w / 2 - 0.5):
        box("hbush", (0.9, 0.7, 0.75), (bx_, -d / 2 - 0.45, 0.37), bm_, 0.25, r, seg=3)
    # path + mailbox
    box("path", (1.0, 1.6, 0.03), (0, -d / 2 - 1.4, 0.015), mat(hexc("#d9d2c5"), 0.8), 0.01, r)
    mb = mat(hexc(["#1c7ed6", "#e03131", "#2b8a3e", "#212529"][seed % 4]), 0.4)
    box("mbpost", (0.1, 0.1, 1.0), (1.3, -d / 2 - 2.0, 0.5), mat(hexc("#ffffff"), 0.6), 0.01, r)
    box("mbox", (0.3, 0.5, 0.3), (1.3, -d / 2 - 2.0, 1.1), mb, 0.08, r)
    return r


def tree(x, y, s=1.0, color="#3fbf3f", seed=0):
    import random
    rnd = random.Random(seed)
    r = empty("tree", (x, y, 0))
    r.scale = (s, s, s)
    box("trunk", (0.35, 0.35, 1.8), (0, 0, 0.9), mat(hexc("#8b5a2b"), 0.8), 0.05, r)
    gm = mat(hexc(color), 0.8)
    blobs = [(0, 0, 2.7, 1.2)] + [(math.cos(a) * 0.8, math.sin(a) * 0.8, 2.3 + rnd.uniform(0, 0.9), rnd.uniform(0.7, 0.9))
                                  for a in [rnd.uniform(0, 6.28) for _ in range(5)]] + [(0, 0, 3.5, 0.75)]
    for (bx, by, bz, br) in blobs:
        o = prim("ico", "crown", (bx, by, bz), (br, br, br * 0.92), gm, r, subdivisions=4)
        d = o.modifiers.new("fluff", "DISPLACE")
        d.texture = _fluff_tex()
        d.strength = 0.12
        d.mid_level = 0.5
    return r


_FT = []


def _fluff_tex():
    if not _FT:
        t = bpy.data.textures.new("fluff", "CLOUDS")
        t.noise_scale = 0.18
        _FT.append(t)
    return _FT[0]


def bush(x, y, s=1.0):
    gm = mat(hexc("#47c75a"), 0.8)
    return box("bush", (1.4 * s, 1.0 * s, 0.9 * s), (x, y, 0.45 * s), gm, 0.25, seg=4)


def fence(x0, x1, y, rot=0):
    wm = mat(hexc("#ffffff"), 0.6)
    r = empty("fence", (0, 0, 0))
    n = int(abs(x1 - x0) / 0.35)
    for i in range(n):
        box("picket", (0.12, 0.06, 0.9), (x0 + i * 0.35, y, 0.45), wm, 0.02, r)
    box("rail", (abs(x1 - x0), 0.05, 0.08), ((x0 + x1) / 2, y + 0.04, 0.6), wm, 0, r)
    box("rail", (abs(x1 - x0), 0.05, 0.08), ((x0 + x1) / 2, y + 0.04, 0.3), wm, 0, r)
    return r


def lamp(x, y, on=False):
    m = mat(hexc("#2b2f3a"), 0.5)
    r = empty("lamp", (x, y, 0))
    box("pole", (0.14, 0.14, 4.2), (0, 0, 2.1), m, 0.02, r)
    box("arm", (0.8, 0.12, 0.12), (0.35, 0, 4.15), m, 0.02, r)
    bulb = mat(hexc("#fff1b8"), 0.3, emit=6 if on else 0.4)
    box("bulb", (0.45, 0.3, 0.18), (0.65, 0, 4.0), bulb, 0.05, r)
    if on:
        pl = point_light((x + 0.65, y, 3.7), "#ffd88a", 350, 0.4)
    return r


def cloud(x, y, z, s=1.0, seed=0):
    import random
    rnd = random.Random(seed)
    wm = mat((1, 1, 1), 0.9, emit=0.3)
    r = empty("cloud", (x, y, z))
    r.scale = (s, s, s)
    for i in range(5):
        prim("ico", "puff", (i * 1.3 - 2.6, rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.6) + (0.5 if i in (1, 2, 3) else 0)),
             (1.3 if i in (1, 2, 3) else 1.0,) * 3, wm, r, subdivisions=2)
    return r


def neighborhood(day=True, rows=(-9.5, 9.5), span=(-40, 40), seed=0, lamps_on=False, skip=(), cars=(), clouds=True):
    """Street along X at y=0. Houses on both sides facing the road."""
    road(span[1] - span[0] + 60)
    i = seed
    for side, yy in ((-1, rows[0]), (1, rows[1])):
        for x in range(span[0], span[1] + 1, 7):
            if (side, x) in skip:
                continue
            rot = 0 if side < 0 else math.pi
            # houses at y<0 face +y (towards road): rotate pi so door (-y) points to road
            house(x, yy, rot=(math.pi if side < 0 else 0), seed=i, floors=1 + (i % 3 == 0))
            tree(x + 3.4, yy * 0.68, 0.9 + (i % 3) * 0.1, seed=i)
            if day or True:
                lamp(x + 3.5, side * 5.0, on=lamps_on) if i % 2 == 0 else None
            i += 1
    backdrop()
    ccols = ["#e03131", "#1c7ed6", "#fab005", "#ffffff", "#7048e8", "#12b886"]
    for k, (x, side) in enumerate(cars):
        car(x, side * 2.55, rot=0 if side < 0 else math.pi, color=ccols[(k + seed) % len(ccols)])
    if day and clouds:
        for k in range(6):
            cloud(-30 + k * 13, 60 + (k % 2) * 20, 16 + (k % 3) * 3, 1.5 + (k % 2) * 0.5, seed=k)


# ---------------------------------------------------------------- interior kit

def room(w=10, d=8, h=4, wall="#ffe3c7", floor="#c98b5a", back_window=True):
    wm = mat(hexc(wall), 0.85)
    fm = mat(hexc(floor), 0.6)
    box("floor", (w, d, 0.2), (0, 0, -0.1), fm, 0)
    for i in range(int(w)):
        box("plank", (0.04, d, 0.01), (-w / 2 + i + 0.5, 0, 0.005), mat(tuple(c * 0.8 for c in hexc(floor)), 0.6), 0)
    box("wallB", (w, 0.3, h), (0, d / 2, h / 2), wm, 0)
    box("wallL", (0.3, d, h), (-w / 2, 0, h / 2), wm, 0)
    box("wallR", (0.3, d, h), (w / 2, 0, h / 2), wm, 0)
    box("base", (w, 0.34, 0.25), (0, d / 2 - 0.02, 0.12), mat(hexc("#ffffff"), 0.5), 0)
    if back_window:
        fr = mat(hexc("#ffffff"), 0.5)
        box("wf", (2.4, 0.36, 1.9), (2.2, d / 2, 2.1), fr, 0.03)
        box("wg", (2.1, 0.4, 1.6), (2.2, d / 2, 2.1), mat(hexc("#9fdcff"), 0.1, emit=1.2), 0.02)
    pl = point_light((0, -1, h - 0.5), "#fff0dd", 600, 1.5)


def table(x, y, w=3.0, d=1.6, h=1.0, color="#a0683c"):
    m = mat(hexc(color), 0.6)
    r = empty("table", (x, y, 0))
    box("top", (w, d, 0.14), (0, 0, h), m, 0.04, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("tleg", (0.14, 0.14, h), (sx * (w / 2 - 0.2), sy * (d / 2 - 0.2), h / 2), m, 0.02, r)
    return r


def chair(x, y, rot=0, color="#d9534f"):
    m = mat(hexc(color), 0.6)
    r = empty("chair", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    box("seat", (0.8, 0.8, 0.12), (0, 0, 0.6), m, 0.03, r)
    box("back", (0.8, 0.12, 0.9), (0, 0.35, 1.05), m, 0.03, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("cl", (0.1, 0.1, 0.6), (sx * 0.32, sy * 0.32, 0.3), m, 0.01, r)
    return r


def couch(x, y, rot=0, color="#4cc9f0"):
    m = mat(hexc(color), 0.8)
    r = empty("couch", (x, y, 0))
    r.rotation_euler = (0, 0, rot)
    box("cbase", (3.2, 1.2, 0.6), (0, 0, 0.35), m, 0.12, r)
    box("cback", (3.2, 0.35, 1.0), (0, 0.45, 0.85), m, 0.14, r)
    for sx in (-1, 1):
        box("carm", (0.35, 1.2, 0.8), (sx * 1.6, 0, 0.6), m, 0.14, r)
    pm = mat(hexc("#ff8fab"), 0.8)
    box("pillow", (0.7, 0.25, 0.6), (-1.0, 0.25, 0.95), pm, 0.12, r).rotation_euler = (0.2, 0, 0.2)
    return r


def frame_pic(x, y, z, w=1.0, h=0.8, color="#ffd43b"):
    box("pf", (w, 0.06, h), (x, y, z), mat(hexc("#6b4226"), 0.6), 0.02)
    box("pp", (w - 0.16, 0.08, h - 0.16), (x, y - 0.01, z), mat(hexc(color), 0.7), 0.01)


def yarn(x, y, z, color="#ff6b9a", s=0.25):
    o = prim("ico", "yarn", (x, y, z), (s, s, s), mat(hexc(color), 0.9), subdivisions=3)
    return o


def cookies(x, y, z):
    plate = prim("cyl", "plate", (x, y, z), (0.5, 0.5, 0.03), mat(hexc("#ffffff"), 0.3), vertices=24)
    cm = mat(hexc("#d9a066"), 0.8)
    for i in range(5):
        a = i * 1.25
        prim("cyl", "cookie", (x + math.cos(a) * 0.25, y + math.sin(a) * 0.25, z + 0.06 + (i % 2) * 0.04),
             (0.14, 0.14, 0.03), cm, vertices=16)


def vase(x, y, z=0, color="#4dabf7", broken=False):
    m = mat(hexc(color), 0.25)
    if not broken:
        r = empty("vase", (x, y, z))
        prim("sphere", "vb", (0, 0, 0.35), (0.3, 0.3, 0.35), m, r, segments=24, ring_count=12)
        prim("cyl", "vn", (0, 0, 0.8), (0.14, 0.14, 0.2), m, r, vertices=20)
        return r
    import random
    rnd = random.Random(3)
    r = empty("shards", (x, y, z))
    for i in range(9):
        b = box("shard", (rnd.uniform(0.12, 0.3), rnd.uniform(0.1, 0.25), 0.05),
                (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.5, 0.5), 0.03), m, 0.01, r)
        b.rotation_euler = (0, 0, rnd.uniform(0, 3))
    return r


def podium(x, y):
    m = mat(hexc("#8b5a2b"), 0.6)
    r = empty("podium", (x, y, 0))
    box("pod", (1.4, 0.9, 1.3), (0, 0, 0.65), m, 0.05, r)
    box("podtop", (1.6, 1.0, 0.12), (0, 0, 1.32), m, 0.03, r)
    prim("sphere", "seal", (0, -0.47, 0.8), (0.28, 0.02, 0.28), mat(hexc("#ffd43b"), 0.3, metal=0.5), r)
    return r


def town_hall(x, y):
    wm = mat(hexc("#f8f9fa"), 0.6)
    r = empty("hall", (x, y, 0))
    box("hb", (14, 5, 7), (0, 2.5, 3.5), wm, 0.05, r)
    box("hstep", (12, 2.5, 0.5), (0, -1.0, 0.25), wm, 0.03, r)
    box("hstep2", (11, 1.5, 0.9), (0, -0.5, 0.45), wm, 0.03, r)
    for i in range(6):
        prim("cyl", "col", (-5 + i * 2, -0.2, 3.9), (0.35, 0.35, 3.0), wm, r, vertices=20)
    box("pedi", (13.5, 1.5, 1.2), (0, -0.2, 7.4), wm, 0.05, r)
    t = text("TOWN HALL", (0, -1.0, 7.4), 0.85, mat(hexc("#1c3d8f"), 0.5), parent=r)
    cols = ["#ff6b6b", "#ffd43b", "#4dabf7", "#51cf66"]
    for i in range(14):
        prim("cone", "flag", (-6.5 + i, -1.05, 6.4), (0.25, 0.04, 0.3), mat(hexc(cols[i % 4]), 0.6), r,
             rot=(math.radians(-90), 0, 0), vertices=3)
    return r


def ice_cream(parent=None, loc=(0, 0, 0)):
    r = empty("icecream", loc, parent)
    prim("cone", "icone", (0, 0, 0), (0.12, 0.12, 0.3), mat(hexc("#e0a96d"), 0.7), r, rot=(math.pi, 0, 0), vertices=16)
    prim("sphere", "iscoop", (0, 0, 0.3), (0.16, 0.16, 0.16), mat(hexc("#ff8fc7"), 0.6), r)
    return r


def warehouse(x, y, lit=True):
    r = empty("warehouse", (x, y, 0))
    wm = mat(hexc("#8d7b68"), 0.85)
    box("wb", (16, 10, 7), (0, 5, 3.5), wm, 0.05, r)
    for i in range(16):
        box("rib", (0.08, 10.05, 7.0), (-7.8 + i, 5, 3.5), mat(hexc("#7a6a59"), 0.85), 0, r)
    box("wroof", (16.6, 10.6, 0.4), (0, 5, 7.2), mat(hexc("#5c4f42"), 0.8), 0.05, r)
    box("wdoor", (4, 0.2, 4.5), (0, -0.05, 2.25), mat(hexc("#3d3d3d"), 0.6), 0.03, r)
    glow = mat(hexc("#ff4fd8"), 0.3, emit=6) if lit else mat(hexc("#333355"), 0.5)
    glow2 = mat(hexc("#42e8ff"), 0.3, emit=6) if lit else glow
    for i, wx in enumerate((-5.5, -3.2, 3.2, 5.5)):
        box("wwin", (1.6, 0.2, 1.2), (wx, -0.06, 4.8), glow if i % 2 else glow2, 0.02, r)
    t = text("OLD WAREHOUSE", (0, -0.2, 6.2), 0.6, mat(hexc("#ffe066"), 0.4, emit=1.0), parent=r)
    return r


def crate(x, y, s=1.0):
    m = mat(hexc("#c08a4d"), 0.8)
    r = empty("crate", (x, y, 0))
    box("cr", (1.0 * s, 1.0 * s, 1.0 * s), (0, 0, 0.5 * s), m, 0.03, r)
    for z in (0.15, 0.85):
        box("crb", (1.02 * s, 1.02 * s, 0.1 * s), (0, 0, z * s), mat(hexc("#8b5a2b"), 0.8), 0.01, r)
    return r


def dance_floor(cx, cy, n=6, size=1.2, f0=0, f1=100):
    import random
    rnd = random.Random(1)
    cols = ["#ff3cac", "#784ba0", "#2b86c5", "#42e8ff", "#ffe066", "#7cff6b"]
    tiles = []
    for i in range(n):
        for j in range(n):
            c = cols[(i + j) % len(cols)]
            m = bpy.data.materials.new("tile")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*hexc(c), 1)
            b.inputs["Emission Color"].default_value = (*hexc(c), 1)
            em = b.inputs["Emission Strength"]
            for f in range(f0, f1 + 1, 12):
                em.default_value = rnd.choice([0.3, 3.0, 5.0])
                em.keyframe_insert("default_value", frame=f)
            box("tile", (size * 0.95, size * 0.95, 0.06), (cx + (i - n / 2 + 0.5) * size, cy + (j - n / 2 + 0.5) * size, 0.03), m, 0.02)
    return tiles


def disco_ball(x, y, z, f0=0, f1=100):
    o = prim("ico", "disco", (x, y, z), (0.6, 0.6, 0.6), mat(hexc("#e9ecef"), 0.05, metal=1.0), subdivisions=2)
    for p in o.data.polygons:
        p.use_smooth = False
    o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("rotation_euler", frame=f0)
    o.rotation_euler = (0, 0, math.radians(180))
    o.keyframe_insert("rotation_euler", frame=f1)
    return o


def calendar(x, y, z, day="TUESDAY"):
    r = empty("cal", (x, y, z))
    box("calb", (1.6, 0.06, 1.9), (0, 0, 0), mat(hexc("#ffffff"), 0.6), 0.03, r)
    box("calt", (1.6, 0.08, 0.5), (0, -0.01, 0.7), mat(hexc("#e03131"), 0.5), 0.03, r)
    text(day, (0, -0.07, 0.68), 0.26, mat((1, 1, 1), 0.5), parent=r, extrude=0)
    text("13", (0, -0.07, -0.2), 0.8, mat(hexc("#222222"), 0.5), parent=r, extrude=0)
    return r


def clock(x, y, z, hour=12, minute=0, color="#ff6b6b"):
    r = empty("clock", (x, y, z))
    prim("cyl", "cface", (0, 0, 0), (0.6, 0.6, 0.06), mat(hexc("#ffffff"), 0.4), r, rot=(math.radians(90), 0, 0), vertices=32)
    prim("torus", "crim", (0, -0.02, 0), (0.62, 0.62, 0.62), mat(hexc(color), 0.4), r, rot=(math.radians(90), 0, 0),
         major_radius=1.0, minor_radius=0.08)
    hm = mat(hexc("#222222"), 0.4)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        box("tick", (0.05, 0.02, 0.1), (math.sin(a) * 0.5, -0.08, math.cos(a) * 0.5), hm, 0, r).rotation_euler = (0, a, 0)
    hh = empty("hh", (0, -0.1, 0), r)
    box("hhand", (0.06, 0.02, 0.3), (0, 0, 0.15), hm, 0, hh)
    hh.rotation_euler = (0, (hour % 12 + minute / 60) / 12 * 2 * math.pi, 0)
    mh = empty("mh", (0, -0.11, 0), r)
    box("mhand", (0.04, 0.02, 0.45), (0, 0, 0.22), hm, 0, mh)
    mh.rotation_euler = (0, minute / 60 * 2 * math.pi, 0)
    return r


def moon(x, y, z, s=3):
    return prim("ico", "moon", (x, y, z), (s, s, s), mat(hexc("#fff6d5"), 0.5, emit=3), subdivisions=3)


def stars(n=80, seed=2):
    import random
    rnd = random.Random(seed)
    m = mat((1, 1, 1), 0.5, emit=8)
    for i in range(n):
        prim("ico", "star", (rnd.uniform(-80, 80), rnd.uniform(70, 110), rnd.uniform(10, 60)), (0.12,) * 3, m, subdivisions=1)


# ---------------------------------------------------------------- render

def render(path, f0, f1):
    s = bpy.context.scene
    s.frame_start, s.frame_end = f0, f1
    s.render.filepath = path
    s.render.use_overwrite = False
    s.render.use_placeholder = False
    bpy.ops.render.render(animation=True)
