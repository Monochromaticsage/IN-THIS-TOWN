import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit as K
bpy=K.bpy
T=json.load(open(os.path.join(K.HERE,'out/test5_timing.json')))
F=lambda t: int(round(t*K.FPS))+1
W={w['w'].strip('.,?!').lower()+str(i):w for i,w in enumerate(T['words'])}
fA,fB,fC,fD,END=1,F(1.09),F(2.6),F(3.61),F(5.0)
s=K.reset(samples=6)
K.world('day'); K.ground(); K.neighborhood(seed=3, span=(-35,35))
Z=0.18
# ---- A: establishing street, people with different necks
A=[]
for i,(x,y,nl,sh,hr,sc) in enumerate([(-16,-5.2,1.6,'#ffd23f','cap',1.0),(-12.5,-5.6,3.2,'#b38cff','ponytail',0.95),(-9,-5.0,0.7,'#5fe3c0','curly',1.0),(-14,5.0,2.4,'#ff7eb0','granny',0.95)]):
    c=K.Char(f'a{i}',(x,y,Z),shirt=sh,pants='#2b2f3a',hair=hr,hair_color=['#3b2314','#7a3b12','#2b1a10','#e9ecef'][i],face='smile',scale=sc,glasses=(hr=='granny'))
    c.neck_len(0,nl); d=1 if i%2 else -1
    c.walk(fA,fB+2,(x,y),(x+d*1.6,y),step=8,swing=28)
cA=K.camera(fA,fB,(-12.4,3.2,1.3),(-12.4,1.8,1.5),(-12.6,-5.0,2.4),(-12.6,-5.0,2.7),lens=18)
# ---- B: woman's neck grows on "longer"
fl=F(W['longer6']['start'])
wom=K.Char('wom',(0,-5.0,Z),rot=math.radians(180),shirt='#ff8c1a',pants='#3d7bd9',hair='ponytail',hair_color='#5a2e14',face='smile')
wom.idle(fB,fC,amp=4)
wom.neck_len(0,0); wom.neck_len(fl-2,0); wom.neck_len(fl+12,2.6); wom.neck_len(fl+16,2.3); wom.neck_len(fC,2.4)
wom.face_seq([(0,'smile'),(fl,'shock')])
cB=K.camera(fB,fC,(0.25,-1.4,2.0),(0.25,-1.2,2.3),(0,-5.0,2.2),(0,-5.0,4.4),lens=26,dof=2.4)
tB=cB.constraints[0].target
tB.location=(0,-5.0,2.2); tB.keyframe_insert('location',frame=fl-2)
# ---- C: Ruby close-up, "you say no" head shake, sly
ruby=K.Char('ruby',(14,-5.0,Z),rot=math.radians(180),shirt='#ff5d8f',pants='#5a4fcf',hair='girl',hair_color='#5a2e14',face='smile')
ruby.idle(fC,fD,amp=4)
ruby.face_seq([(0,'smile'),(F(W['no11']['start'])-3,'sly')])
ruby.shake_no(F(W['say10']['start']),times=2,step=4)
ruby.key(fC,armR=0,armRz=4); ruby.key(fC+6,armR=95,armRz=-15)   # finger-wag arm up
cC=K.camera(fC,fD,(14.2,-2.6,2.25),(14.2,-2.25,2.2),(14,-5.0,2.25),lens=28,dof=1.8)
# ---- D: "See that guy?" towering neck above the house
X=28
guy=K.Char('guy',(X,-6.0,Z),rot=math.radians(165),shirt='#2f9bff',pants='#2b2f3a',hair='curly',hair_color='#4a2a12',face='determined')
guy.neck_len(0,5.6); guy.idle(fD,END,amp=3)
guy.key(fD,head=0); guy.key(fD+12,head=-12); guy.key(END,head=-15)
wife=K.Char('wife',(X+1.5,-5.6,Z),rot=math.radians(200),shirt='#ff5fa2',pants='#5c3d99',hair='ponytail',hair_color='#7a3b12',face='worried',scale=0.95)
wife.idle(fD,END,amp=3,phase=1)
cD=K.camera(fD,END,(X+1.2,-0.6,1.0),(X+1.0,0.2,1.2),(X+0.2,-6.0,2.2),(X+0.1,-6.0,7.6),lens=20)
for f,c in ((fA,cA),(fB,cB),(fC,cC),(fD,cD)):
    m=s.timeline_markers.new('c',frame=f); m.camera=c
s.camera=cA
print('frames',END,'cuts',fB,fC,fD)
if '--still' in sys.argv:
    for f in [int(a) for a in sys.argv[sys.argv.index('--still')+1:]]:
        s.frame_set(f); s.render.filepath=f'/tmp/claude-0/-home-user-IN-THIS-TOWN/53efd554-f89f-5c50-991d-bf1b1a5c139a/scratchpad/n5_{f}.png'; bpy.ops.render.render(write_still=True)
else:
    K.render(os.path.join(K.HERE,'out/frames_neck5/'),1,END-1)
