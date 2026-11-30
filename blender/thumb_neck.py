"""Thumbnail still for the neck video.
usage: python thumb_neck.py [--hi]   -> out/neck/thumb_raw.png
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import neck_full as N
bpy = K.bpy
Z = 0.18

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
N.street(seed=4, span=(-21, 21))

# the long-neck guy behind, smug
guy = P.char("guy", (1.35, -4.9, Z), 200, P.LONGGUY, face="sly")
guy.neck_len(1, 4.3)
guy.key(1, head=-8, headx=6, armL=0, armR=0, armLz=8, armRz=8)

# a second long neck far left for depth
lady = P.char("lady", (-2.7, -7.4, Z), 160, P.LADY, face="happy", scale=0.95)
lady.neck_len(1, 2.6)
lady.key(1, head=12)

# Ruby front, shocked, hands on cheeks
ruby = P.char("ruby", (-0.3, -2.25, Z), 176, P.RUBY, face="shock")
ruby.key(1, armL=172, armLz=24, armR=10, armRz=6, headx=-4, headtilt=-5)

cam = K.camera(1, 1, (0.05, 0.5, 1.2), (0.05, 0.5, 1.2), (0.3, -5.0, 3.3), lens=17)
s.frame_set(1)
s.render.filepath = os.path.join(N.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
