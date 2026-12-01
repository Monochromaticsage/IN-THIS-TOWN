"""Thumbnail still for the 'letter S is banned' loop video.
usage: python thumb_snake.py [--hi]   -> out/snake/thumb_raw.png (or thumb_test.png)
Ruby screams at the camera, hands on her cheeks, in front of the giant NO-S poster. Behind her a man sits in the
cage that dropped on him (the snake slithers past), a cop gives a thumbs-up, and the sweaty mayor says
"THUPER THPAGHETTI!" in a speech bubble.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props3 as U
import props5 as S
import snake_full as F
bpy = K.bpy
R = math.radians
PL = F.PL

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
S.town_square(seed=5, poster=None)
S.poster_board((-0.6, 7.2, 5.1), 0.0, "poster_nos.png", W=3.0)

cam = (0.35, -2.2, 2.25)
tgt = (0.3, 4.0, 1.9)

g = P.char("guy", (-1.9, 5.0, PL), 20, P.CROWD[3], face="shock")
g.key(1, armL=150, armR=150, armLz=-20, armRz=-20)
S.cage((-1.9, 5.0, PL), s=1.0)
S.snake((-0.9, 4.0, PL + 0.1), rot=R(150), s=1.0)

m = F.mayor((2.0, 4.6, PL), -25, face="nervous")
m.key(1, armR=-100, armRz=-20, armL=0, headtilt=-6)
S.bubble(["THUPER", "THPAGHETTI!"], (1.75, 4.4, PL + 3.95), cam, 1, None, size=0.27, tail=1)

r = F.ruby((0.3, 1.5, PL), 0, face="scream")
r.key(1, armL=-150, armR=-150, armLz=-22, armRz=-22, headtilt=-4)

K.camera(1, 1, cam, cam, tgt, lens=24)
for cu in bpy.data.curves:
    if isinstance(cu, bpy.types.TextCurve):
        cu.font = U.bold_font()
s.frame_set(10)
s.render.filepath = os.path.join(F.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
