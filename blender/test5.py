import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K
bpy=K.bpy
T=json.load(open(os.path.join(K.HERE,'out/test5_timing.json')))
F=lambda t: int(round(t*K.FPS))+1
cut=F(T['shots'][1]['cut']); end=F(T['duration'])
nos=[w for w in T['words'] if w['w'].lower().startswith('no') and w['start']>T['shots'][1]['cut']]
fno=F(nos[0]['start']); fguy=F([w for w in T['words'] if w['w'].startswith('guy')][0]['start'])
s=K.reset(samples=6)
K.world('day'); K.ground(); K.neighborhood(seed=1, span=(-28,28))
Z=0.18
# ---- shot 1: Ruby on the sidewalk, long-neck guy walks behind
ruby=K.Char('ruby',(0,-4.7,Z),rot=math.radians(180),shirt='#ff5d8f',pants='#5a4fcf',hair='girl',hair_color='#5a2e14',face='happy')
ruby.idle(1,cut,amp=5)
ruby.wave(10,40); ruby.key(46,armR=0,armRz=4)
g1=K.Char('long1',(-6,-5.6,Z),shirt='#20c997',pants='#343a40',hair='cap',face='smile')
g1.neck_len(1,2.6); g1.walk(1,cut,(-6,-5.6),(3,-5.6))
g2=K.Char('walker',(5,-5.4,Z),shirt='#ffd43b',pants='#1c7ed6',hair='ponytail',hair_color='#2b1a10',face='smile',scale=0.95)
g2.walk(1,cut,(5,-5.4),(-1.5,-5.4))
c1=K.camera(1,cut,(0.6,1.6,2.0),(0.3,-0.9,1.9),(0,-4.7,1.9),(0,-4.7,1.8),lens=30)
# ---- shot 2: guy says no to wife, neck shoots up
X=14
man=K.Char('man',(X-0.8,-5.0,Z),rot=math.radians(125),shirt='#4dabf7',pants='#495057',hair='boy',hair_color='#3b2314',face='smile')
wife=K.Char('wife',(X+0.9,-5.0,Z),rot=math.radians(-125),shirt='#e64980',pants='#5c3d99',hair='ponytail',hair_color='#7a3b12',face='smile',scale=0.95)
man.idle(cut,end,amp=4); wife.idle(cut,end,amp=4,phase=1)
wife.key(cut,armL=0,armLz=4); wife.key(cut+6,armL=70,armLz=-10)   # gestures asking
man.face_seq([(0,'smile'),(fno-4,'determined')])
man.shake_no(fno-2,times=3,step=4)
man.neck_len(0,0.0); man.neck_len(fno+2,0.0); man.neck_len(fno+16,3.4); man.neck_len(fno+22,3.0); man.neck_len(fno+27,3.15)
wife.face_seq([(0,'smile'),(fno+8,'shock')]); wife.shock(fno+8)
ruby2=None
c2=K.camera(cut,end,(X+0.1,1.2,1.9),(X+0.1,0.2,2.3),(X,-5.0,2.0),(X,-5.0,2.0),lens=32)
# tilt up following the neck
tg=c2.constraints[0].target
tg.location=(X,-5.0,2.0); tg.keyframe_insert('location',frame=fno+2)
tg.location=(X-0.6,-5.0,4.6); tg.keyframe_insert('location',frame=fno+20)
tg.location=(X-0.6,-5.0,4.5); tg.keyframe_insert('location',frame=end)
c2.location=(X+0.1,0.6,2.1); c2.keyframe_insert('location',frame=fno+2)
c2.location=(X+0.1,2.0,2.6); c2.keyframe_insert('location',frame=fno+20)
m=s.timeline_markers.new('c1',frame=1); m.camera=c1
m=s.timeline_markers.new('c2',frame=cut); m.camera=c2
s.camera=c1
print('frames',1,end,'cut',cut,'no',fno)
if '--still' in sys.argv:
    for f in [int(a) for a in sys.argv[sys.argv.index('--still')+1:]]:
        s.frame_set(f); s.render.filepath=f'/tmp/claude-0/-home-user-IN-THIS-TOWN/53efd554-f89f-5c50-991d-bf1b1a5c139a/scratchpad/t5_{f}.png'; bpy.ops.render.render(write_still=True)
else:
    K.render(os.path.join(K.HERE,'out/frames_test5/'),1,end-1)
