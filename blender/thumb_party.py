"""Thumbnail still for the 'everybody goes out partying except me' loop video.
usage: python thumb_party.py [--hi]   -> out/party/thumb_raw.png (or thumb_test.png)
Ruby jumps for the last-second shot ("HUSS!") in the packed championship arena, a giant Goldvale player behind her,
the coach in his party hat in shock, the scoreboard at 61-62 with one second left.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props3 as U
import props5 as S
import props7 as B
import party_full as F
bpy = K.bpy
R = math.radians

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
B.arena(crowd=44, f1=20, faces=("shock", "scream"), score=((1, "61", "62", "0:01"),))

cam = (0.5, -4.2, 1.5)
tgt = (0.2, 2.0, 3.3)
r = F.ruby((0.0, 0.0, 0.55), 0, face="strain")
r.key(1, armL=-172, armR=-172, armLz=6, armRz=6, legL=-30, legR=10, hipz=0)
ball = B.basketball((0.0, -0.25, 3.55))
g = P.char("bigG", (1.55, 1.6, 0), -20, B.GOLD[0], face="shock", scale=1.35)
B.jersey(g, 1, "#212529")
g.key(1, armL=-165, armR=-165, armLz=-20, armRz=-20)
co = F.coach((-1.05, -1.2, 0), 25, face="scream")
co.key(1, armL=-150, armR=-150, armLz=-30, armRz=-30)
S.bubble(["HUSS!"], (-0.9, -0.3, 4.3), cam, 1, None, size=0.3, tail=1)

K.camera(1, 1, cam, cam, tgt, lens=22)
for cu in bpy.data.curves:
    if isinstance(cu, bpy.types.TextCurve):
        cu.font = U.bold_font()
s.frame_set(10)
s.render.filepath = os.path.join(F.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
