"""Thumbnail still for the 'you control everything' loop video.
usage: python thumb_ctrl.py [--hi]   -> out/ctrl/thumb_raw.png (or thumb_test.png)
Ruby in front with an evil grin, aiming the VIEWER CONTROL remote at you; behind her the T-rex has the school bus
in its mouth (Gary waving on the roof) and the pink giraffe in a top hat peeks in. The low battery icon blinks
at the top, and the viewer's giant thumb pokes in from the bottom.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props3 as U
import props4 as V
import ctrl_full as CF
bpy = K.bpy
R = math.radians
Z = 0.18

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
CF.sun()
CF.street(seed=9, skip=CF.NORTH_OPEN + ((-1, 0), (-1, 7)))

d = V.dino((3.2, -10.5, 0), rot=math.pi + R(12), s=1.25)
CF.dino_pose(d, 1, CF.UP, jaw=16)
b = CF.bus_in_mouth(d)
g = P.char("gary", (0, 0, 0), 0, V.GARY, face="happy")
g.root.parent = b
g.root.location = (-0.55, -0.2, 3.06)
g.key(1, armR=170, armRz=20, armL=0, armLz=6)

gf = V.giraffe((-3.4, -8.6, 0), rot=math.pi - R(10))
gf["neck"].rotation_euler = (R(18), 0, 0)
gf["head"].rotation_euler = (R(-12), 0, 0)

r = CF.ruby((0.0, -3.7, Z), 180, face="evil")
rm = CF.ruby_remote(r)
r.key(1, armR=-90, armRz=-16, armL=0, armLz=6, headtilt=-6)

cam = (0.15, -0.55, 2.05)
tgt = (0.0, -4.6, 2.75)
bt = V.battery(CF.cam_point(cam, tgt, 6.0, 0.48, 0.86, 22), cam, s=0.55, levels=((1, 0.04, "1%"),))
th = V.thumb(CF.cam_point(cam, tgt, 0.75, -0.55, -0.62, 22), cam, s=0.11)

K.camera(1, 1, cam, cam, tgt, lens=22)
for cu in bpy.data.curves:
    if isinstance(cu, bpy.types.TextCurve):
        cu.font = U.bold_font()
s.frame_set(1)
s.render.filepath = os.path.join(CF.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
