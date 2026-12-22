"""Props for video 8 (one token hidden in ten million chests).
Treasure chest with a hinged lid, the Diamond Token, socks, grandma's crowbar and forklift, the homework dolphin,
Ruby's private jet, a fountain, a garden hole, and the giant downtown screen that swings open like a door onto a
dark hallway. The screen is 9:16 so the loop seam can fill the frame with it.
"""
import os, math, random
import kit as K
import props as P
import props2 as Q
import props3 as U
import props4 as V
import props5 as S
from kit import mat, hexc, box, prim, empty, text, vis

bpy = K.bpy
R = math.radians
TEX = os.path.join(K.HERE, "tex")

WOOD = "#9c5e2c"
DWOOD = "#6e3e1a"
GOLDC = "#fcc419"
SOCKS = ["#ff6b6b", "#4dabf7", "#51cf66", "#ffd43b", "#cc5de8", "#ff922b", "#f783ac"]

# downtown screen: bottom edge just above the plinth, so Ruby can touch the pixel door in its lower-left corner
SCREEN_W = 3.4
SCREEN_H = SCREEN_W * 16 / 9
SCREEN = (0.0, 10.0, 0.62 + SCREEN_H / 2)


def rbox(name, size, center, material, bevel, parent, rot):
    """Box rotated about its own centre (K.box offsets the mesh, so rotating it would swing it around the parent)."""
    e = empty(name + "_p", center, parent)
    e.rotation_euler = rot
    return box(name, size, (0, 0, 0), material, bevel, e)


def gold_mat():
    return mat(hexc(GOLDC), 0.3, metal=0.6)


# ------------------------------------------------------------------ chest
def chest(loc, rot=0.0, s=1.0, open_f=None, open_to=-108, glow=False, parent=None, close_f=None):
    """Treasure chest, front faces local -y. Lid hinged at the back top edge; opens at open_f (pops past and settles)."""
    r = empty("chest", loc, parent)
    r.rotation_euler = (0, 0, R(rot))
    r.scale = (s,) * 3
    wood = mat(hexc(WOOD), 0.7)
    dark = mat(hexc(DWOOD), 0.75)
    gold = gold_mat()
    box("cb", (1.0, 0.66, 0.56), (0, 0, 0.28), wood, 0.04, r)
    box("cin", (0.88, 0.54, 0.02), (0, 0, 0.565), mat(hexc("#2b1608"), 0.9), 0.0, r)
    for sx in (-0.32, 0.32):
        box("cbd", (0.1, 0.69, 0.58), (sx, 0, 0.28), gold, 0.02, r)
    box("clk", (0.18, 0.05, 0.22), (0, -0.345, 0.46), gold, 0.02, r)
    prim("cyl", "ckh", (0, -0.375, 0.47), (0.03, 0.03, 0.02), mat(hexc("#212529"), 0.5), r, rot=(R(90), 0, 0), vertices=10)
    hg = empty("chinge", (0, 0.33, 0.56), r)
    box("cl", (1.0, 0.66, 0.24), (0, -0.33, 0.12), wood, 0.1, hg)
    for sx in (-0.32, 0.32):
        box("cld", (0.1, 0.69, 0.26), (sx, -0.33, 0.12), gold, 0.03, hg)
    box("cll", (0.18, 0.05, 0.12), (0, -0.675, 0.06), gold, 0.02, hg)
    if glow:
        g = box("cglow", (0.86, 0.52, 0.02), (0, 0, 0.58), mat(hexc("#ffe066"), 0.3, emit=6.0), 0.0, r)
        if open_f:
            vis(g, open_f)
    if open_f:
        hg.rotation_euler = (0, 0, 0)
        hg.keyframe_insert("rotation_euler", frame=open_f)
        hg.rotation_euler = (R(open_to - 14), 0, 0)
        hg.keyframe_insert("rotation_euler", frame=open_f + 5)
        hg.rotation_euler = (R(open_to), 0, 0)
        hg.keyframe_insert("rotation_euler", frame=open_f + 9)
        if close_f:
            hg.keyframe_insert("rotation_euler", frame=close_f)
            hg.rotation_euler = (0, 0, 0)
            hg.keyframe_insert("rotation_euler", frame=close_f + 4)
    return dict(root=r, hinge=hg)


def open_now(ch, deg=-108):
    ch["hinge"].rotation_euler = (R(deg), 0, 0)


# ------------------------------------------------------------------ token, sock, crowbar
def token(loc, s=1.0, parent=None, spin=None, glow=2.5):
    """Gold coin with a glowing diamond, facing local -y. spin=(f0, f1, turns)."""
    r = empty("token", loc, parent)
    r.scale = (s,) * 3
    gold = gold_mat()
    prim("cyl", "tcoin", (0, 0, 0), (0.34, 0.34, 0.05), gold, r, rot=(R(90), 0, 0), vertices=40)
    prim("torus", "trim", (0, -0.05, 0), (0.3, 0.3, 0.3), mat(hexc("#e8a10a"), 0.3, metal=0.7), r,
         rot=(R(90), 0, 0), major_radius=1.0, minor_radius=0.08)
    prim("ico", "tgem", (0, -0.1, 0), (0.17, 0.09, 0.22), mat(hexc("#63e6ff"), 0.05, emit=glow), r, subdivisions=1)
    if spin:
        f0, f1, turns = spin
        r.rotation_euler = (0, 0, 0)
        r.keyframe_insert("rotation_euler", frame=f0)
        r.rotation_euler = (0, 0, R(360 * turns))
        r.keyframe_insert("rotation_euler", frame=f1)
        U.interp(r, "LINEAR", "rotation_euler")
    return r


def sock(loc, rot=(0, 0, 0), color="#ff6b6b", s=1.0, parent=None):
    """Standing sock: leg up +z, foot toward local -y."""
    r = empty("sock", loc, parent)
    r.rotation_euler = rot
    r.scale = (s,) * 3
    m = mat(hexc(color), 0.85)
    w = mat(hexc("#f8f9fa"), 0.85)
    box("sl", (0.2, 0.14, 0.44), (0, 0, 0.26), m, 0.05, r)
    box("sf", (0.2, 0.34, 0.15), (0, -0.1, 0.075), m, 0.06, r)
    box("ss", (0.21, 0.15, 0.07), (0, 0, 0.42), w, 0.02, r)
    box("st", (0.21, 0.08, 0.15), (0, -0.25, 0.075), w, 0.03, r)
    box("sh", (0.21, 0.06, 0.15), (0, 0.06, 0.075), w, 0.03, r)
    return r


def lying_sock(loc, color, zrot=0.0, s=1.0, parent=None):
    return sock(loc, (R(90), 0, R(zrot)), color, s, parent)


def crowbar(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    r = empty("crowbar", loc, parent)
    r.rotation_euler = rot
    r.scale = (s,) * 3
    m = mat(hexc("#e03131"), 0.35, metal=0.3)
    box("cbs", (0.07, 0.07, 1.1), (0, 0, 0), m, 0.02, r)
    box("cbh", (0.07, 0.24, 0.07), (0, -0.1, 0.55), m, 0.02, r)
    box("cbt", (0.07, 0.07, 0.12), (0, -0.2, 0.5), m, 0.02, r)
    return r


# ------------------------------------------------------------------ forklift
def forklift(loc, rot=0.0, lift=(), color="#fab005"):
    """Forklift; forks at local -y. lift: [(frame, height)] for the fork carriage. Driver seat at local (0, 0.45, 1.25)."""
    r = empty("forklift", loc)
    r.rotation_euler = (0, 0, R(rot))
    y_ = mat(hexc(color), 0.45)
    dk = mat(hexc("#343a40"), 0.5)
    bl = mat(hexc("#212529"), 0.7)
    box("fkb", (1.4, 1.9, 0.8), (0, 0.25, 0.75), y_, 0.08, r)
    box("fkc", (1.42, 0.5, 1.0), (0, 1.25, 0.85), dk, 0.08, r)
    for (wx, wy, wr) in ((-0.74, -0.45, 0.38), (0.74, -0.45, 0.38), (-0.74, 0.95, 0.32), (0.74, 0.95, 0.32)):
        prim("cyl", "fkw", (wx, wy, wr), (wr, wr, 0.14), bl, r, rot=(0, R(90), 0), vertices=20)
    box("fks", (0.62, 0.5, 0.14), (0, 0.45, 1.22), dk, 0.05, r)
    box("fksb", (0.62, 0.12, 0.6), (0, 0.72, 1.5), dk, 0.05, r)
    for (px, py) in ((-0.62, -0.35), (0.62, -0.35), (-0.62, 1.0), (0.62, 1.0)):
        box("fkp", (0.08, 0.08, 1.5), (px, py, 1.9), dk, 0.02, r)
    box("fkr", (1.36, 1.5, 0.08), (0, 0.33, 2.66), dk, 0.02, r)
    box("fkwheel", (0.08, 0.36, 0.36), (0, -0.05, 1.55), bl, 0.03, r)
    for sx in (-0.42, 0.42):
        box("fkm", (0.12, 0.12, 3.0), (sx, -0.92, 1.6), dk, 0.02, r)
    car = empty("fkcar", (0, -1.0, 0.12), r)
    box("fkbp", (1.0, 0.08, 0.7), (0, 0.02, 0.38), dk, 0.02, car)
    for sx in (-0.3, 0.3):
        box("fkf", (0.16, 1.25, 0.07), (sx, -0.6, 0.0), dk, 0.02, car)
    for f, h in lift:
        car.location = (0, -1.0, 0.12 + h)
        car.keyframe_insert("location", frame=f)
    return dict(root=r, carriage=car)


def driver(c, fk):
    """Seat a character on the forklift (parented), facing the forks."""
    c.root.parent = fk["root"]
    c.root.location = (0, 0.5, 0.42)
    c.root.rotation_euler = (0, 0, 0)
    c.key(1, hipz=-0.27 + 0.0, legL=-90, legR=-90, armL=-60, armR=-60, armLz=10, armRz=10)
    return c


# ------------------------------------------------------------------ dream items
def dolphin(loc, rot=0.0, parent=None, pencil=True):
    """Dolphin facing local -y, body along y (about 2 m long)."""
    r = empty("dolphin", loc, parent)
    r.rotation_euler = (0, 0, R(rot))
    bl = mat(hexc("#4dabf7"), 0.35)
    wh = mat(hexc("#e7f5ff"), 0.4)
    prim("sphere", "dbody", (0, 0, 0), (0.36, 0.95, 0.36), bl, r, segments=24, ring_count=14)
    prim("sphere", "dbelly", (0, -0.05, -0.1), (0.3, 0.8, 0.28), wh, r, segments=20, ring_count=12)
    prim("sphere", "dsnout", (0, -1.0, -0.06), (0.13, 0.3, 0.11), bl, r, segments=16, ring_count=10)
    prim("cone", "dfin", (0, 0.15, 0.36), (0.05, 0.28, 0.32), bl, r, vertices=12, rot=(R(-20), 0, 0))
    for sx in (-1, 1):
        rbox("dtail", (0.5, 0.2, 0.06), (sx * 0.22, 1.0, 0.0), bl, 0.03, r, (0, 0, R(sx * 25)))
        rbox("dflip", (0.35, 0.16, 0.05), (sx * 0.38, -0.35, -0.2), bl, 0.02, r, (0, R(sx * 30), 0))
    ek = mat(hexc("#111111"), 0.3)
    for sx in (-0.21, 0.21):
        prim("sphere", "deye", (sx, -0.62, 0.12), (0.05, 0.05, 0.05), ek, r, segments=10, ring_count=8)
    box("dsmile", (0.16, 0.02, 0.02), (0, -1.22, -0.1), ek, 0.0, r)
    if pencil:
        S.pencil(r, (0.0, -1.3, -0.06), 0.55).rotation_euler = (0, R(90), 0)
    return r


def kiddie_pool(loc, r_=1.6):
    root = empty("kpool", loc)
    prim("torus", "kpr", (0, 0, 0.32), (r_, r_, 1.0), mat(hexc("#ff8fab"), 0.4), root, major_radius=1.0, minor_radius=0.3)
    prim("cyl", "kpw", (0, 0, 0.3), (r_ - 0.05, r_ - 0.05, 0.02), V.water_mat(), root, vertices=40)
    prim("cyl", "kpb", (0, 0, 0.02), (r_, r_, 0.02), mat(hexc("#74c0fc"), 0.5), root, vertices=40)
    return root


def jet(loc, rot=0.0, color="#ff5d8f"):
    """Private jet, nose toward local -y, about 11 m long. Door on its left side (local -x) near the nose."""
    r = empty("jet", loc)
    r.rotation_euler = (0, 0, R(rot))
    wm = mat(hexc("#f8f9fa"), 0.35)
    pm = mat(hexc(color), 0.4)
    dk = mat(hexc("#212529"), 0.3, emit=0.2)
    prim("cyl", "jfus", (0, 0, 0), (0.95, 0.95, 4.6), wm, r, rot=(R(90), 0, 0), vertices=28)
    prim("sphere", "jnose", (0, -4.6, 0), (0.95, 1.7, 0.95), wm, r, segments=24, ring_count=12)
    prim("cone", "jtail", (0, 5.4, 0.15), (0.95, 0.95, 1.6), wm, r, rot=(R(-90), 0, 0), vertices=28)
    rbox("jcock", (1.3, 0.5, 0.35), (0, -5.15, 0.35), dk, 0.12, r, (R(-25), 0, 0))
    box("jwing", (10.0, 2.0, 0.16), (0, 0.6, -0.35), wm, 0.06, r)
    rbox("jfin", (0.16, 1.8, 2.1), (0, 5.6, 1.6), pm, 0.06, r, (R(-15), 0, 0))
    box("jstab", (3.6, 0.9, 0.12), (0, 6.4, 2.5), wm, 0.04, r)
    box("jstripe", (1.96, 9.2, 0.16), (0, -0.2, -0.05), pm, 0.04, r)
    for sx in (-2.4, 2.4):
        prim("cyl", "jeng", (sx, 0.9, -0.75), (0.38, 0.38, 0.9), mat(hexc("#ced4da"), 0.3, metal=0.4), r,
             rot=(R(90), 0, 0), vertices=20)
    for k in range(7):
        for sx in (-0.95, 0.95):
            prim("sphere", "jwin", (sx, -2.8 + k * 0.85, 0.32), (0.04, 0.2, 0.2), dk, r, segments=10, ring_count=8)
    for (gx, gy) in ((0, -3.6), (-1.0, 1.0), (1.0, 1.0)):
        box("jgear", (0.08, 0.08, 0.6), (gx, gy, -1.2), mat(hexc("#495057"), 0.4), 0.01, r)
        prim("cyl", "jtyre", (gx, gy, -1.5), (0.22, 0.22, 0.1), mat(hexc("#212529"), 0.7), r, rot=(0, R(90), 0), vertices=16)
    t = text("RUBY AIR", (0.97, 2.4, 0.0), 0.42, pm, rot=(R(90), 0, R(90)), extrude=0.01, parent=r)
    t.data.font = U.bold_font()
    t2 = text("RUBY AIR", (-0.97, 2.4, 0.0), 0.42, pm, rot=(R(90), 0, R(-90)), extrude=0.01, parent=r)
    t2.data.font = U.bold_font()
    box("jdoor", (0.05, 0.75, 1.3), (-0.96, -3.0, -0.1), mat(hexc("#e9ecef"), 0.4), 0.02, r)
    sm = mat(hexc("#ced4da"), 0.5, metal=0.3)
    for k in range(5):
        box("jstep", (0.7, 0.75, 0.1), (-1.25 - k * 0.3, -3.0, -0.75 - k * 0.3), sm, 0.02, r)
    return r


def fountain(loc, r_=2.2, f1=300):
    root = empty("fountain", loc)
    st = mat(hexc("#ced4da"), 0.7)
    wm = V.water_mat()
    prim("cyl", "fb", (0, 0, 0.25), (r_, r_, 0.25), st, root, vertices=40)
    prim("cyl", "fw", (0, 0, 0.47), (r_ - 0.18, r_ - 0.18, 0.03), wm, root, vertices=40)
    prim("cyl", "fc", (0, 0, 1.0), (0.22, 0.22, 0.75), st, root, vertices=16)
    prim("cyl", "ft", (0, 0, 1.75), (0.8, 0.8, 0.1), st, root, vertices=28)
    prim("cyl", "ftw", (0, 0, 1.84), (0.68, 0.68, 0.02), wm, root, vertices=28)
    sp = prim("cone", "fsp", (0, 0, 2.2), (0.18, 0.18, 0.45), mat(hexc("#d0ebff"), 0.1, emit=0.5), root, vertices=12)
    for f in range(1, f1, 6):
        sp.scale = (0.18, 0.18, 0.45 if (f // 6) % 2 else 0.5)
        sp.keyframe_insert("scale", frame=f)
    return root


def garden_hole(loc, r_=1.3):
    root = empty("ghole", loc)
    prim("cyl", "gh", (0, 0, 0.01), (r_, r_ * 0.8, 0.02), mat(hexc("#3b2314"), 0.95), root, vertices=28)
    rnd = random.Random(3)
    dm = mat(hexc("#7a4a24"), 0.95)
    for k in range(9):
        a = rnd.uniform(0, 6.28)
        prim("ico", "dirt", (math.cos(a) * (r_ + 0.6), math.sin(a) * (r_ + 0.5) * 0.8, 0.15),
             (rnd.uniform(0.35, 0.6), rnd.uniform(0.35, 0.6), rnd.uniform(0.2, 0.4)), dm, root, subdivisions=2)
    return root


def shovel(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = empty("shovel", loc, parent)
    r.rotation_euler = rot
    box("shh", (0.06, 0.06, 1.3), (0, 0, 0), mat(hexc("#8b5a2b"), 0.7), 0.02, r)
    box("shb", (0.34, 0.05, 0.42), (0, 0, -0.82), mat(hexc("#adb5bd"), 0.35, metal=0.6), 0.03, r)
    return r


def car_keys(parent=None, loc=(0, 0, 0), s=1.0):
    """Car keys with a big 'LOST 2009' tag, hanging down from loc."""
    r = empty("keys", loc, parent)
    r.scale = (s,) * 3
    m = mat(hexc("#adb5bd"), 0.25, metal=0.8)
    prim("torus", "kring", (0, 0, -0.05), (0.06, 0.06, 0.06), m, r, rot=(R(90), 0, 0), major_radius=1.0, minor_radius=0.2)
    box("key1", (0.05, 0.02, 0.22), (-0.04, 0, -0.2), m, 0.01, r)
    box("key2", (0.05, 0.02, 0.2), (0.05, 0, -0.19), mat(hexc("#212529"), 0.4), 0.01, r)
    prim("plane", "ktag", (0.0, -0.02, -0.42), (0.17, 0.1, 1), Q.emit_img(os.path.join(TEX, "tag_2009.png"), 0.9), r,
         rot=(R(90), 0, 0), size=2)
    return r


def homework_page(loc, rot=0.0, w=0.7, parent=None):
    p = prim("plane", "hw", loc, (w / 2, w * 0.667, 1), Q.emit_img(os.path.join(TEX, "homework_aplus.png"), 0.9), parent,
             rot=(R(90), 0, R(rot)), size=2)
    return p


# ------------------------------------------------------------------ the downtown screen
def screen_building(states, open_f=None, open_deg=-100, depth_hall=14.0, hall=False):
    """Big building with a 9:16 screen in its front wall (front faces -y), on a low plinth.
    states: [(tex, f_on, f_off)] screen pictures shown in turn. The screen is a door hinged on its left edge;
    open_f swings it open onto a dark hallway (built when hall=True) that runs back into the building.
    Returns a poster_board-like dict (center/rot/W/H) for S.fill_pose, plus the hinge."""
    W, H = SCREEN_W, SCREEN_H
    cx, cy, cz = SCREEN
    root = empty("sbld", (cx, cy, 0))
    wall = mat(hexc("#5f3dc4"), 0.6)
    trim = gold_mat()
    dark = mat(hexc("#212529"), 0.5)
    zb = cz - H / 2
    # facade around the screen hole
    side = 5.0
    top = 15.0
    box("sbl", (side, 16.0, top), (-W / 2 - 0.15 - side / 2, 8.0, top / 2), wall, 0.05, root)
    box("sbr", (side, 16.0, top), (W / 2 + 0.15 + side / 2, 8.0, top / 2), wall, 0.05, root)
    box("sbt", (W + 0.3, 16.0, top - (zb + H)), (0, 8.0, zb + H + (top - zb - H) / 2), wall, 0.05, root)
    box("sbp", (W + 0.3, 16.0, zb), (0, 8.0, zb / 2), dark, 0.03, root)
    box("sbsteps", (W + 3.0, 1.2, 0.3), (0, -0.6, 0.15), mat(hexc("#adb5bd"), 0.7), 0.03, root)
    # gold frame around the screen
    for (fx, fz, sx, sz) in ((0, zb + H + 0.12, W + 0.5, 0.24), (0, zb - 0.12, W + 0.5, 0.24),
                             (-W / 2 - 0.12, cz, 0.24, H + 0.5), (W / 2 + 0.12, cz, 0.24, H + 0.5)):
        box("sfr", (sx, 0.3, sz), (fx, -0.12, fz), trim, 0.03, root)
    # sign on top
    box("ssign", (W + 4.0, 0.3, 1.3), (0, -0.2, zb + H + 1.3), mat(hexc("#212529"), 0.4), 0.05, root)
    t = text("DOWNTOWN", (0, -0.37, zb + H + 1.3), 0.75, mat(hexc("#ffd43b"), 0.4, emit=1.6), parent=root, extrude=0)
    t.data.font = U.bold_font()
    # windows on the facade
    gl = mat(hexc("#ffe8a3"), 0.2, emit=0.8)
    for sx in (-1, 1):
        for i in range(2):
            for j in range(4):
                box("swin", (1.1, 0.08, 1.4), (sx * (W / 2 + 1.4 + i * 2.0), -0.02, 2.2 + j * 3.2), gl, 0.02, root)
    # the screen door
    hg = empty("shinge", (-W / 2, -0.011, cz), root)
    for tex, f_on, f_off in states:
        p = prim("plane", "sscr", (W / 2, 0, 0), (W / 2, H / 2, 1), Q.emit_img(os.path.join(TEX, tex), 1.0), hg,
                 rot=(R(90), 0, 0), size=2)
        vis(p, f_on, f_off)
    box("sback", (W, 0.12, H), (W / 2, 0.08, 0), dark, 0.01, hg)
    if open_f:
        hg.rotation_euler = (0, 0, 0)
        hg.keyframe_insert("rotation_euler", frame=open_f)
        hg.rotation_euler = (0, 0, R(open_deg))
        hg.keyframe_insert("rotation_euler", frame=open_f + 22)
    if hall:
        hm = mat(hexc("#1a1530"), 0.8)
        box("hfl", (W, depth_hall, 0.1), (0, depth_hall / 2 + 0.1, zb - 0.05), mat(hexc("#2b2440"), 0.7), 0, root)
        box("hwl", (0.1, depth_hall, H), (-W / 2 + 0.05, depth_hall / 2 + 0.1, cz), hm, 0, root)
        box("hwr", (0.1, depth_hall, H), (W / 2 - 0.05, depth_hall / 2 + 0.1, cz), hm, 0, root)
        box("hce", (W, depth_hall, 0.1), (0, depth_hall / 2 + 0.1, zb + H), hm, 0, root)
        box("hend", (W, 0.1, H), (0, depth_hall + 0.1, cz), hm, 0, root)
        lm = mat(hexc("#ffd43b"), 0.3, emit=4.0)
        for k in range(7):
            for sx in (-W / 2 + 0.25, W / 2 - 0.25):
                prim("sphere", "hdot", (sx, 1.2 + k * 1.8, zb + 0.08), (0.06,) * 3, lm, root, segments=8, ring_count=6)
    return dict(root=root, center=(cx, cy, cz), rot=0.0, W=W, H=H, hinge=hg)


def hall_chest(open_f=None, glow_light=True):
    """The glowing chest at the far end of the hallway behind the screen (world coords)."""
    zb = SCREEN[2] - SCREEN_H / 2
    ch = chest((SCREEN[0], SCREEN[1] + 12.6, zb), 0, 1.0, open_f=open_f, glow=True)
    if glow_light:
        K.point_light((SCREEN[0], SCREEN[1] + 12.2, zb + 1.2), "#ffd43b", 260, 0.5)
    return ch


# ------------------------------------------------------------------ sky + crowd
def sunset():
    w = bpy.context.scene.world
    nt = w.node_tree
    ramps = [n for n in nt.nodes if n.bl_idname == "ShaderNodeValToRGB" and n.inputs["Fac"].is_linked
             and n.inputs["Fac"].links[0].from_node.bl_idname == "ShaderNodeSeparateXYZ"]
    ramp = ramps[0]
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeBackground" and not n.inputs["Color"].is_linked:
            n.inputs["Color"].default_value = (*hexc("#ffd2b0"), 1)
    ramp.color_ramp.elements[0].color = (*hexc("#ffb36b"), 1)
    ramp.color_ramp.elements[1].color = (*hexc("#7048e8"), 1)
    ramp.color_ramp.elements[1].position = 0.7
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.color = hexc("#ffb072")
            o.data.energy = 3.6
            o.rotation_euler = (R(76), 0, R(-35))


def person(name, loc, rot, i, face="happy"):
    return P.char(name, loc, rot, P.CROWD[i % len(P.CROWD)], face=face)


def crowd(spots, f1, seed=1, faces=("happy", "shock", "determined"), idle=True):
    rnd = random.Random(seed)
    out = []
    for i, (x, y, rot) in enumerate(spots):
        c = person(f"crowd{seed}_{i}", (x, y, 0), rot, i + seed, rnd.choice(faces))
        if idle:
            c.idle(1, f1 + 10, amp=3, period=30 + rnd.randint(0, 12), phase=rnd.randint(0, 20))
        out.append(c)
    return out


def chest_pile(center, n=24, seed=4, socks=True, spread=2.4, layers=3):
    """A heap of open, empty chests with socks spilling out."""
    rnd = random.Random(seed)
    k = 0
    for L in range(layers):
        m = max(1, n // (L + 1) // 2)
        for i in range(m):
            a = rnd.uniform(0, 6.28)
            rr = rnd.uniform(0, spread * (1 - L * 0.3))
            x, y = center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr
            ch = chest((x, y, L * 0.55), rnd.uniform(0, 360), rnd.uniform(0.8, 1.05))
            ch["root"].rotation_euler = (R(rnd.uniform(-12, 12)), R(rnd.uniform(-12, 12)), R(rnd.uniform(0, 360)))
            open_now(ch, rnd.uniform(-125, -95))
            if socks and rnd.random() < 0.6:
                lying_sock((x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.6, 0.6), L * 0.55 + 0.62),
                           SOCKS[k % len(SOCKS)], rnd.uniform(0, 360), 1.0)
            k += 1


def pigeon(loc, rot=0.0, s=1.0, path=None, flap=None, scared=True):
    """Chunky pigeon, beak toward local -y. path=[(frame, loc)] flies it (wings flap from flap=(f0, f1), then freeze)."""
    r = empty("pigeon", loc)
    r.rotation_euler = (0, 0, R(rot))
    r.scale = (s,) * 3
    g = mat(hexc("#868e96"), 0.7)
    dg = mat(hexc("#5c677d"), 0.7)
    prim("sphere", "pgb", (0, 0, 0), (0.22, 0.34, 0.2), g, r, segments=16, ring_count=10)
    prim("sphere", "pgh", (0, -0.3, 0.2), (0.14, 0.14, 0.14), dg, r, segments=14, ring_count=10)
    prim("torus", "pgn", (0, -0.24, 0.1), (0.13, 0.13, 0.08), mat(hexc("#2b9e8f"), 0.4), r, major_radius=1.0, minor_radius=0.35)
    prim("cone", "pgk", (0, -0.47, 0.18), (0.04, 0.04, 0.08), mat(hexc("#ff922b"), 0.5), r, rot=(R(90), 0, 0), vertices=8)
    ew = mat(hexc("#ffffff"), 0.4)
    ek = mat(hexc("#111111"), 0.3)
    er = 0.06 if scared else 0.04
    for sx in (-0.08, 0.08):
        prim("sphere", "pge", (sx, -0.41, 0.25), (er, er * 0.6, er), ew, r, segments=10, ring_count=8)
        prim("sphere", "pgp", (sx, -0.45, 0.25), (0.022, 0.02, 0.022), ek, r, segments=8, ring_count=6)
    box("pgt", (0.18, 0.24, 0.04), (0, 0.4, 0.04), dg, 0.02, r)
    om = mat(hexc("#ff922b"), 0.5)
    for sx in (-0.07, 0.07):
        box("pgf", (0.04, 0.1, 0.12), (sx, -0.02, -0.24), om, 0.01, r)
    wings = []
    for sx in (-1, 1):
        h = empty("pgwh", (sx * 0.16, 0.02, 0.1), r)
        box("pgw", (0.46, 0.26, 0.04), (sx * 0.23, 0, 0), dg, 0.02, h)
        wings.append((h, sx))
    if path:
        for f, p in path:
            r.location = p
            r.keyframe_insert("location", frame=f)
    if flap:
        f0, f1 = flap
        for f in range(f0, f1 + 1, 3):
            a = 40 if (f // 3) % 2 else -25
            for h, sx in wings:
                h.rotation_euler = (0, R(-a * sx), 0)
                h.keyframe_insert("rotation_euler", frame=f)
    return r
