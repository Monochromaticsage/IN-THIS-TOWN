"""Thumbnail still for the treasure-hunt loop video (video 8).
usage: python thumb_chest.py [--hi]   -> out/chest/thumb_raw.png (or thumb_test.png)
Ruby kneels at a glowing open chest and pulls out... a sock (shock face). Behind her: Grandma on a forklift with a
crowbar, piles of open chests, and the giant downtown screen reading 'CHESTS LEFT: 1'.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props3 as U
import props8 as E
import chest_full as F
bpy = K.bpy
R = math.radians

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
F.downtown(20, states=(("screen_left.png", 0, None),), sunset=True)

cam = (0.7, -4.3, 1.7)
tgt = (-0.3, 2.5, 2.2)
ch = E.chest((0, 0.0, 0), 0, 1.3, glow=True)
E.open_now(ch)
K.point_light((0, -0.3, 1.4), "#ffd43b", 160, 0.5)
r = F.ruby((0, 1.2, 0), 0, face="shock")
F.crouch(r)
r.key(1, armL=-125, armR=-60, armLz=-12, armRz=14, headtilt=-8)
so = E.sock((0, 0, 0), (0, 0, 0), "#51cf66", 1.6)
r.hold(so, "L")
so.location = (0, 0.12, -0.85)
so.rotation_euler = (0, 0, 0)
fk = E.forklift((-2.9, 4.0, 0), -25, lift=((1, 2.3),))
g = F.granny((0, 0, 0), 0, face="evil")
E.driver(g, fk)
E.crowbar(g.arms[1], (0, -0.1, -0.9), (R(90), 0, 0))
g.key(1, armR=160, armRz=-10)
for k in range(2):
    E.chest((0, -0.7, 0.25 + k * 0.62), 90 + k * 8, 0.9, parent=fk["carriage"])
E.chest_pile((3.2, 3.6), n=12, seed=3, spread=1.4, layers=2)
for k, (x, y) in enumerate(((-1.6, -0.9), (1.7, -0.6), (2.4, 1.0))):
    E.lying_sock((x, y, 0.12), E.SOCKS[(k + 2) % 7], 40 * k, 1.0)
K.camera(1, 1, cam, cam, tgt, lens=22)
for cu in bpy.data.curves:
    if isinstance(cu, bpy.types.TextCurve):
        cu.font = U.bold_font()
s.frame_set(10)
s.render.filepath = os.path.join(F.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
