"""Thumbnail still for the GTA/soccer loop video.
usage: python thumb_gta.py [--hi]   -> out/gta/thumb_raw.png (or thumb_test.png)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props2 as Q
import gta_full as G
bpy = K.bpy
Z = 0.18

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
G.street(seed=4, span=(-21, 21))

# zombie gamers sitting on the sidewalk behind her, glued to their controllers
for i, (x, sp, fc) in enumerate(((1.7, P.CROWD[0], "shock"), (-1.9, P.CROWD[4], "determined"), (3.3, P.GRANNY, "shock"))):
    c = P.char(f"z{i}", (x, -6.0, Z), 180 + (i - 1) * 12, sp, face=fc, scale=0.95)
    Q.sit(c, 1, hipz=-0.68, legs=-80)
    Q.game_pose(c, 1, 2, jitter=False)
    c.key(1, headx=14)

# Ruby front, smug, foot on the ball
r = P.char("ruby", (-0.35, -3.0, Z), 172, P.RUBY, face="sly")
r.key(1, armL=0, armLz=-35, armR=0, armRz=-35, legR=-22, headtilt=-6)
Q.soccer_ball((-0.15, -2.45, Z + 0.22))

K.camera(1, 1, (0.0, 0.2, 1.25), (0.0, 0.2, 1.25), (0.3, -5.0, 2.6), lens=18)
s.frame_set(1)
s.render.filepath = os.path.join(G.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
