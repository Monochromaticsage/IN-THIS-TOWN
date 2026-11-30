import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K
bpy=K.bpy
s=K.reset(samples=6)
K.world('day'); K.ground(); K.neighborhood(seed=3, span=(-28,28), cars=[(-9,1),(6,1),(14,-1)])
r=K.Char('r',(0,-4.8,0.18),rot=math.pi,shirt='#ff5d8f',pants='#5a4fcf',hair='girl',hair_color='#5a2e14',face='happy')
K.camera(1,2,(2.5,4.5,2.4),(2.5,4.5,2.4),(0,-5.5,2.2),lens=22)
s.frame_set(1); s.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
