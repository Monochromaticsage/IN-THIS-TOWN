"""Thumbnail still for the 'paid for being unlucky' loop video.
usage: python thumb_luck.py [--hi]   -> out/luck/thumb_raw.png (or thumb_test.png)
Ruby in front, annoyed, showing her $0 phone; behind her the lightning neighbour (glowing hair, cash) with
money raining on him.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
import props3 as U
import luck_full as L
bpy = K.bpy
R = math.radians
Z = 0.18

hi = "--hi" in sys.argv
s = K.reset(res=(1080, 1920) if hi else (576, 1024), samples=16 if hi else 6)
L.street(seed=5, skip=((-1, 0),))
K.house(0, -9.5, rot=math.pi, seed=4, color="#ffd8a8", roof="#e8590c")

# lightning neighbour, left, mid-strike with glowing hair and cash
nb = P.char("neigh", (2.05, -6.3, Z), 195, U.NEIGHBOR, face="shock")
nb.key(1, armL=0, armR=150, armLz=-60, armRz=-15)
L.glow_hair(nb, "#ffd43b", 2.2)
U.bolt((2.35, -6.3, 12.0), (2.05, -6.3, Z + 2.7), [1], seed=3, width=0.14)
P.money_stack(2.6, -5.8, n=3, z=Z)

# money raining on the (unlucky = rich) neighbour
P.money_rain((1.6, -6.3, Z), 1, 2, n=40, area=1.9, top=3.4, seed=5)

# Ruby front, annoyed, holding up her $0 phone
r = P.char("ruby", (0.3, -3.9, Z), 180, P.RUBY, face="worried")
r.key(1, armR=-90, armRz=0, armL=-8, armLz=8, headtilt=-7)
U.phone((-0.62, -3.2, Z + 2.12), rot=math.pi, tex="phone_zero.png", s=0.95)

K.camera(1, 1, (0.1, -0.5, 2.0), (0.1, -0.5, 2.0), (-0.05, -4.6, 2.25), lens=22)
s.frame_set(2)
s.render.filepath = os.path.join(L.OUT, "thumb_raw.png" if hi else "thumb_test.png")
bpy.ops.render.render(write_still=True)
