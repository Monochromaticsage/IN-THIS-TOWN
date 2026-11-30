import sys,os,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K
bpy=K.bpy
s=K.reset(samples=int(sys.argv[1]))
K.world('day'); K.ground(); K.neighborhood(seed=3, span=(-21,21))
c=K.Char('a',(0,-5,0.18),rot=math.pi); K.camera(1,10,(0.3,-1.4,2.0),(0.3,-1.0,2.0),(0,-5,2.0),lens=26,dof=2.4)
for k in sys.argv[2:]:
    a,b=k.split('=')
    try: setattr(s.eevee,a,type(getattr(s.eevee,a))(eval(b))); print('set',a,getattr(s.eevee,a))
    except Exception as e: print('fail',a,e)
s.frame_start=1; s.frame_end=4; s.render.filepath='/tmp/claude-0/-home-user-IN-THIS-TOWN/53efd554-f89f-5c50-991d-bf1b1a5c139a/scratchpad/sp_'
t=time.time(); bpy.ops.render.render(animation=True); print('PER FRAME',round((time.time()-t)/4,2))
