import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K
bpy=K.bpy
T=json.load(open(os.path.join(K.HERE,'out/clip3_timing.json')))
F=lambda t: int(round(t*K.FPS))+1
end=F(T['duration']+0.45)
fno=F([w for w in T['words'] if w['w'].startswith('no')][0]['start'])
s=K.reset(samples=6)
K.world('day'); K.ground()
K.road(80)
Z=0.18
K.house(0.5,-10.5,rot=math.pi,color='#3d8bff',roof='#e8590c',seed=2,floors=2)
K.house(-7.5,-10.5,rot=math.pi,color='#ffd23f',roof='#5f3dc4',seed=3)
K.house(8.5,-10.5,rot=math.pi,color='#5fe3c0',roof='#c2255c',seed=4)
K.tree(-3.6,-7.4,1.0,seed=1); K.tree(4.6,-7.6,1.1,seed=2)
K.fence(-6,6,-7.3); K.lamp(-2.2,-4.0)
for k in range(4): K.cloud(-20+k*14,60,18+(k%2)*4,1.8,seed=k)
man=K.Char('man',(-0.75,-5.0,Z),rot=math.radians(140),shirt='#2f9bff',pants='#2b2f3a',hair='curly',hair_color='#4a2a12',face='smile')
wife=K.Char('wife',(0.85,-5.0,Z),rot=math.radians(-140),shirt='#ff5fa2',pants='#5c3d99',hair='ponytail',hair_color='#7a3b12',face='smile',scale=0.95)
man.idle(1,end,amp=4); wife.idle(1,end,amp=4,phase=1)
wife.key(1,armL=0,armLz=4); wife.key(10,armL=75,armLz=-10); wife.key(22,armL=60,armLz=-5)
man.face_seq([(0,'smile'),(fno-5,'determined')])
man.shake_no(fno-3,times=2,step=4)
man.neck_len(0,0.0); man.neck_len(fno+2,0.0); man.neck_len(fno+14,3.6); man.neck_len(fno+20,3.1); man.neck_len(fno+25,3.3); man.neck_len(end,3.25)
wife.face_seq([(0,'smile'),(fno+7,'shock')]); wife.shock(fno+7)
c=K.camera(1,end,(0.3,-0.9,1.95),(0.3,-0.6,2.0),(0,-5.0,2.1),lens=26,dof=2.2)
tg=c.constraints[0].target
tg.location=(0,-5.0,2.15); tg.keyframe_insert('location',frame=fno+2)
tg.location=(-0.5,-5.0,4.6); tg.keyframe_insert('location',frame=fno+18)
tg.location=(-0.55,-5.0,4.7); tg.keyframe_insert('location',frame=end)
c.location=(0.3,-0.8,2.0); c.keyframe_insert('location',frame=fno+2)
c.location=(0.3,1.2,2.4); c.keyframe_insert('location',frame=fno+18)
c.location=(0.3,1.4,2.45); c.keyframe_insert('location',frame=end)
print('frames',end,'no',fno)
if '--still' in sys.argv:
    for f in [int(a) for a in sys.argv[sys.argv.index('--still')+1:]]:
        s.frame_set(f); s.render.filepath=f'/tmp/claude-0/-home-user-IN-THIS-TOWN/53efd554-f89f-5c50-991d-bf1b1a5c139a/scratchpad/c3_{f}.png'; bpy.ops.render.render(write_still=True)
else:
    K.render(os.path.join(K.HERE,'out/frames_clip3/'),1,end-1)
