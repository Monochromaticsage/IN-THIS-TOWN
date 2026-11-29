import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K, math
K.reset(samples=8)
K.world('day'); K.ground(); K.neighborhood(seed=1)
me=K.Char('me',(0,-4.6,0.18),rot=math.radians(165),shirt='#ff5d8f',pants='#5a4fcf',hair='girl',hair_color='#5a2e14',face='happy')
c=K.cat('pickles',(1.6,-4.3,0.18),rot=math.radians(200))
gr=K.Char('gran',(-2,-5.0,0.18),rot=math.radians(160),shirt='#b197fc',pants='#868e96',hair='granny',hair_color='#e9ecef',glasses=True,scale=0.95)
cam=K.camera(1,48,(0.8,2.5,1.9),(0.6,1.5,1.8),(0,-4.6,1.6),lens=30)
K.meter(me,[(1,100)]); K.meter(c,[(1,100)],height=1.6,scale=0.8); K.meter(gr,[(1,100)])
me.key(1,armR=150,armRz=20)
bpy=K.bpy; s=bpy.context.scene; s.frame_set(1); s.render.filepath='/tmp/claude-0/-home-user-IN-THIS-TOWN/53efd554-f89f-5c50-991d-bf1b1a5c139a/scratchpad/still.png'
t=time.time(); bpy.ops.render.render(write_still=True); print('render',round(time.time()-t,1))
