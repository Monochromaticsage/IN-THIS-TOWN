import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K
bpy=K.bpy
s=K.reset(samples=6)
K.world('day'); K.ground(); K.neighborhood(seed=1, span=(-21,21))
Z=0.18
boy=K.Char('boy',(0,-4.8,Z),rot=math.radians(180),shirt='#ff8c1a',pants='#3d7bd9',hair='curly',hair_color='#5c3317',face='happy')
boy.key(1,armL=20,armR=20,armLz=8,armRz=8)
dog=K.cat('dog',(1.4,-4.3,Z),rot=math.radians(200),color='#e0a64a')
K.camera(1,2,(0.5,-1.6,1.9),(0.5,-1.6,1.9),(0.1,-4.8,2.1),lens=26,dof=1.6)
K.meter(boy,[(1,100)])
s.frame_set(1); s.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
