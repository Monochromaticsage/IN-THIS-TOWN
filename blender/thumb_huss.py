"""Thumbnail still for the 'saying huss is forbidden' loop video.
usage: python thumb_huss.py [--hi]   -> out/huss/thumb_raw.png (or thumb_test.png)
Ruby slaps both hands over her mouth, eyes wide, in front of the NO HUSSING poster. Behind her the giant Husser
looms with glowing eyes and grabs a man who just yelled "HUSS! HUSS! HUSS!" while opening a pickle jar.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props3 as U
import props5 as S
import props6 as H
import huss_full as F
bpy = K.bpy
R = math.radians
PL = F.PL

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
S.town_square(seed=5, poster=None)
S.poster_board((-2.6, 8.4, 4.6), 0.0, "poster_nohuss.png", W=2.6)

cam = (0.35, -2.4, 2.2)
tgt = (0.4, 4.0, 2.6)

hs = H.husser("husser", (1.3, 5.6, PL), -10, s=2.3)
hs.key(1, armL=-70, armR=-110, armLz=10, armRz=-10, lean=8, headtilt=-8)
g = P.char("guy", (2.75, 4.4, PL + 0.95), -30, P.CROWD[0], face="scream")
g.key(1, armL=-150, armR=-150, armLz=-20, armRz=-20, legL=-25, legR=25)
jar, lid = H.pickle_jar(None, (2.9, 3.8, PL + 0.27))
lid.location = (0.25, -0.2, -0.24)
S.bubble(["HUSS! HUSS!", "HUSS!"], (1.3, 4.6, PL + 6.5), cam, 1, None, size=0.22, tail=1)

r = F.ruby((0.3, 1.4, PL), 0, face="shock")
r.key(1, armL=-128, armR=-128, armLz=-36, armRz=-36, headtilt=4)

K.camera(1, 1, cam, cam, tgt, lens=24)
for cu in bpy.data.curves:
    if isinstance(cu, bpy.types.TextCurve):
        cu.font = U.bold_font()
s.frame_set(10)
s.render.filepath = os.path.join(F.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
