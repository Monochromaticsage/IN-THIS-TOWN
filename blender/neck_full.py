"""Full video: 'In this town, your neck gets longer every time you say no.'
usage: python neck_full.py <shot_id> [--still f1 f2 ...]
Renders frames 1..n of that shot into out/neck/frames/<shot_id>/
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import props as P
bpy = K.bpy
R = math.radians
Z = 0.18
OUT = os.path.join(K.HERE, "out/neck")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))


class Ctx:
    def __init__(self, sid):
        i = [k for k, s in enumerate(T["shots"]) if s["id"] == sid][0]
        self.shot = T["shots"][i]
        self.g0 = round(self.shot["cut"] * K.FPS)
        self.g1 = round(self.shot["cut_end"] * K.FPS)
        self.n = self.g1 - self.g0
        self.words = [w for w in T["words"] if self.shot["cut"] - 0.01 <= w["start"] < self.shot["cut_end"]]

    def f(self, t):
        return max(1, int(round((t - self.shot["cut"]) * K.FPS)) + 1)

    def w(self, sub, k=0):
        m = [x for x in self.words if sub.lower() in x["w"].lower()]
        return self.f(m[min(k, len(m) - 1)]["start"]) if m else 1


def street(seed=3, span=(-21, 21), cars=(), skip=(), shop=False, clouds=True):
    K.world("day"); K.ground()
    K.neighborhood(seed=seed, span=span, cars=cars, skip=set(skip) | ({(-1, 0)} if shop else set()), clouds=clouds)
    if shop:
        P.shop_exterior(0, -11.5)


def shop_room(dusty=False, machine=True, on_frame=None, door_open_f=None, ceiling_hole_f=None):
    K.world("indoor")
    P.shop_interior(dusty=dusty)
    m = None
    if machine:
        m = P.neck_machine(2.0, 2.2, on_frame=on_frame)
        P.machine_sign(None, (1.2, 3.8, 3.7))
    # door on back-left wall
    K.box("doorway", (1.3, 0.1, 2.5), (-3.6, 3.82, 1.25), K.mat(K.hexc("#d0ebff"), 0.5, emit=1.5), 0)
    hinge = K.empty("dhinge", (-4.25, 3.75, 0))
    K.box("sdoor", (1.3, 0.12, 2.5), (0.65, 0, 1.25), K.mat(K.hexc("#2f9e44"), 0.5), 0.04, hinge)
    if door_open_f:
        hinge.keyframe_insert("rotation_euler", frame=max(1, door_open_f - 1))
        hinge.rotation_euler = (0, 0, R(-100))
        hinge.keyframe_insert("rotation_euler", frame=door_open_f + 8)
    if ceiling_hole_f is not None:
        P.ceiling(hole_f=ceiling_hole_f)
    return m


def tilt(cam, frames_targets):
    """Re-key camera target: [(frame,(x,y,z)),...]"""
    tg = cam.constraints[0].target
    for f, loc in frames_targets:
        tg.location = loc
        tg.keyframe_insert("location", frame=f)


def move(cam, frames_locs):
    for f, loc in frames_locs:
        cam.location = loc
        cam.keyframe_insert("location", frame=f)


# =====================================================================  SHOTS
def n01(C):
    street(seed=3, span=(-28, 14))
    specs = [(-16, -5.2, 1.6, P.CROWD[2]), (-12.5, -5.6, 3.2, P.LADY), (-9, -5.0, 0.7, P.CROWD[0]), (-14, -4.6, 2.4, P.CROWD[5])]
    for i, (x, y, nl, sp) in enumerate(specs):
        c = P.char(f"a{i}", (x, y, Z), 180, sp, face="smile")
        c.neck_len(0, nl)
        d = 1 if i % 2 else -1
        c.walk(1, C.n + 2, (x, y), (x + d * 1.4, y), step=8, swing=28)
    K.camera(1, C.n, (-12.4, 3.2, 1.3), (-12.4, 2.2, 1.45), (-12.6, -5.0, 2.4), (-12.6, -5.0, 2.6), lens=18)


def n02(C):
    street(seed=4)
    fl = C.w("longer")
    wom = P.char("wom", (0, -5.0, Z), 180, P.CROWD[5], face="smile")
    wom.idle(1, C.n, amp=4)
    wom.neck_len(0, 0); wom.neck_len(fl - 2, 0); wom.neck_len(fl + 12, 2.6); wom.neck_len(fl + 16, 2.3); wom.neck_len(C.n, 2.4)
    wom.face_seq([(0, "smile"), (fl, "shock")])
    wom.shake_no(C.w("no") - 2, times=2, step=4)
    cam = K.camera(1, C.n, (0.25, -1.4, 2.0), (0.25, -1.1, 2.4), (0, -5.0, 2.2), (0, -5.0, 4.6), lens=26, dof=2.4)
    tilt(cam, [(fl - 2, (0, -5.0, 2.2))])


def n03(C):
    street(seed=5)
    guy = P.char("guy", (0, -6.0, Z), 165, P.LONGGUY, face="determined")
    guy.neck_len(0, 5.6); guy.idle(1, C.n, amp=3)
    guy.key(1, head=0); guy.key(12, head=-12); guy.key(C.n, head=-15)
    wife = P.char("wife", (1.5, -5.6, Z), 200, P.WIFE, face="worried", scale=0.95)
    wife.idle(1, C.n, amp=3, phase=1)
    K.camera(1, C.n, (1.2, -0.6, 1.0), (1.0, 0.2, 1.2), (0.2, -6.0, 2.2), (0.1, -6.0, 7.6), lens=20)


def n04(C):
    street(seed=6)
    fno = C.w("no")
    guy = P.char("guy", (-0.7, -5.6, Z), 140, P.LONGGUY, face="smile")
    guy.neck_len(0, 3.6); guy.neck_len(fno + 2, 3.6); guy.neck_len(fno + 14, 5.0); guy.neck_len(fno + 19, 4.7); guy.neck_len(C.n, 4.8)
    guy.face_seq([(0, "smile"), (fno - 6, "determined")])
    guy.shake_no(fno - 4, times=2, step=4)
    guy.idle(1, C.n, amp=3)
    wife = P.char("wife", (0.9, -5.3, Z), -140, P.WIFE, face="smile", scale=0.95)
    wife.key(1, armL=70, armR=70, armLz=-12, armRz=-12)
    pl = P.cake(0, 0, 0)
    pl.parent = wife.arms[1]; pl.location = (-0.2, -0.1, -0.95)
    wife.face_seq([(0, "smile"), (fno + 10, "sad")])
    cam = K.camera(1, C.n, (1.2, 0.6, 1.3), (1.0, 1.4, 1.5), (0.1, -5.5, 2.6), (-0.4, -5.5, 3.2), lens=20)
    tilt(cam, [(fno + 2, (-0.2, -5.5, 3.0)), (fno + 16, (-0.6, -5.6, 6.0)), (C.n, (-0.6, -5.6, 6.2))])


def n05(C):
    street(seed=7, span=(-21, 28), skip=[(-1, 7)])
    P.church(7.0, -14.0, rot=math.pi)
    guy = P.char("guy", (1.5, -6.2, Z), 160, P.LONGGUY, face="determined")
    guy.neck_len(0, 15.5); guy.idle(1, C.n, amp=2)
    guy.key(1, head=10); guy.key(C.n, head=20)
    for k in range(4):
        K.cloud(-20 + k * 14, 50, 22 + (k % 2) * 4, 2.0, seed=k)
    K.camera(1, C.n, (0.5, 3.4, 1.2), (0.8, 2.6, 1.3), (4.5, -10, 8.5), (4.5, -10, 9.0), lens=17)


def n06(C):
    street(seed=8)
    fno = C.w("no")
    P.cafe_table(0, -5.2)
    P.cake(0.0, -5.15, 1.06)
    lady = P.char("lady", (-0.75, -5.5, Z), 150, P.LADY, face="smile")
    lady.idle(1, C.n, amp=3)
    lady.shake_no(fno - 2, times=3, step=4)
    lady.face_seq([(0, "smile"), (fno - 3, "determined")])
    lady.key(fno - 4, armR=0, armRz=4); lady.key(fno + 2, armR=70, armRz=-30)   # stop hand
    waiter = P.char("waiter", (0.95, -5.4, Z), -150, P.CROWD[3], face="happy")
    waiter.idle(1, C.n, amp=3, phase=1)
    waiter.key(1, armL=60, armLz=-20)
    K.camera(1, C.n, (0.3, -1.6, 2.0), (0.25, -2.1, 1.95), (0, -5.3, 1.8), lens=26, dof=2.4)


def n07(C):
    street(seed=9)
    P.apple_tree(1.2, -6.8, h=7.0)
    lady = P.char("lady", (-0.2, -5.7, Z), 165, P.LADY, face="happy")
    lady.neck_len(0, 6.0)
    lady.idle(1, C.n, amp=3)
    lady.key(1, head=-20, headx=-10)
    ap = K.prim("sphere", "bite", (0, 0, 0), (0.14, 0.14, 0.14), K.mat(K.hexc("#e03131"), 0.3), lady.neck, segments=12, ring_count=8)
    ap.location = (0.1, -0.42, 0.25)
    cat = K.cat("cat", (0, 0, 0), color="#f29b38", scale=0.55)
    cr = cat["root"]
    cr.rotation_euler = (R(-90), 0, 0)
    for f, zz in ((1, 2.2), (C.n, 6.4)):
        cr.location = (-0.2, -5.7 + 0.3, zz)
        cr.keyframe_insert("location", frame=f)
    K._linear(cr)
    K.tail_wag(cat, 1, C.n)
    cam = K.camera(1, C.n, (0.8, 1.2, 1.4), (0.8, 1.6, 2.2), (0, -5.8, 2.6), (0.2, -5.8, 7.2), lens=20)


def n08(C):
    street(seed=10)
    fb = C.w("bend")
    man = P.char("man", (0, -3.7, Z), 0, P.CROWD[6], face="smile")
    man.neck_len(0, 2.6)
    man.idle(1, fb, amp=3)
    man.bend(1, 0); man.bend(fb, 0); man.bend(fb + 10, 100)
    man.face_seq([(0, "smile"), (fb, "nervous")])
    man.walk(fb + 10, C.n, (0, -3.7), (0, -4.6), step=8, swing=22)
    K.camera(1, C.n, (2.6, -3.9, 2.1), (2.4, -4.2, 2.1), (0, -5.4, 2.1), (0, -6.0, 1.9), lens=18)


def n09(C):
    street(seed=11)
    ruby = P.char("ruby", (0, -4.8, Z), 180, P.RUBY, face="happy")
    ruby.idle(1, C.n, amp=4)
    fn = C.w("normal")
    ruby.key(1, armR=0, armRz=4); ruby.key(10, armR=110, armRz=-45)   # hand on chest "me?"
    ruby.key(fn - 6, armR=110, armRz=-45, armL=0, armLz=4)
    ruby.key(fn + 2, armR=40, armRz=40, armL=40, armLz=40)             # ta-da
    walker = P.char("walker", (5.5, -6.6, Z), 90, P.CROWD[1], face="smile")
    walker.neck_len(0, 2.8)
    walker.walk(1, C.n, (5.5, -6.6), (2.6, -6.6))
    K.camera(1, C.n, (0.3, -0.4, 2.2), (0.3, -1.8, 2.1), (0, -4.8, 2.2), lens=26, dof=2.2)


def n10(C):
    street(seed=12)
    ruby = P.char("ruby", (-0.7, -4.8, Z), 165, P.RUBY, face="happy")
    ruby.idle(1, C.n, amp=4)
    ruby.key(1, armL=0, armLz=4); ruby.key(8, armL=90, armLz=60)       # points at the sign
    ruby.nod(C.w("Not"), times=1, step=5)
    sg = P.sign_board(0.9, -5.0, ["TIMES I SAID NO:"], rot=math.pi, color="#2b2f3a", w=1.9, h=1.5, z=Z, size=0.2)
    K.text("0", (0, -0.07, 1.15), 0.75, K.mat(K.hexc("#ffd43b"), 0.4, emit=0.8), parent=sg, extrude=0.01)
    K.camera(1, C.n, (0.3, 0.2, 2.0), (0.3, -0.4, 2.0), (0.15, -4.9, 1.75), lens=24, dof=3.5)


def n11(C):
    K.world("indoor")
    P.classroom()
    for i, (x, y) in enumerate([(-3.5, -0.5), (3.5, -0.5), (-3.5, 1.8), (0.0, 1.8), (3.5, 1.8)]):
        P.school_desk(x, y)
        c = P.char(f"kid{i}", (x, y + 0.6, 0), 0, P.CROWD[i % len(P.CROWD)], face="smile", scale=0.9)
        c.idle(1, C.n, amp=2, phase=i)
    P.school_desk(-0.6, -0.3)
    ruby = P.char("ruby", (-0.6, 0.35, 0), 0, P.RUBY, face="smile")
    ruby.idle(1, C.n, amp=3)
    fy = C.w("Yes")
    ruby.face_seq([(0, "smile"), (fy, "happy")])
    ruby.nod(fy, times=2, step=5)
    cp = P.char("copy", (1.2, 0.1, 0), -55, P.COPY, face="sly")
    cp.idle(1, C.n, amp=3, phase=1)
    fh = C.w("homework")
    cp.key(1, armR=0, armRz=4); cp.key(fh - 4, armR=75, armRz=-30)
    nb = P.notebook(None, (-0.6, -0.3, 1.13))
    nb.keyframe_insert("location", frame=fh)
    nb.location = (0.6, -0.4, 1.45)
    nb.keyframe_insert("location", frame=fh + 10)
    K.camera(1, C.n, (0.3, -5.0, 2.2), (0.3, -4.2, 2.1), (0.2, 0.0, 1.6), lens=30, dof=3.5)


def n12(C):
    K.world("indoor")
    P.cafeteria()
    K.table(0, 0, w=3.2, d=1.4, h=1.0, color="#ced4da")
    ruby = P.char("ruby", (-0.75, 0.95, 0), 0, P.RUBY, face="smile")
    ruby.idle(1, C.n, amp=3)
    tr, fries = P.tray_fries(-0.75, 0.05, 1.08)
    cp = P.char("copy", (0.85, 0.95, 0), -25, P.COPY, face="sly")
    cp.idle(1, C.n, amp=3, phase=1)
    ff = C.w("fries")
    cp.key(1, armR=0, armRz=4); cp.key(ff - 4, armR=70, armRz=-45); cp.key(ff + 10, armR=95, armRz=-10)
    fr = fries[0]
    fr.keyframe_insert("location", frame=ff)
    fr.location = (1.3, 0.3, 0.9)
    fr.keyframe_insert("location", frame=ff + 10)
    fy = C.w("Yes")
    ruby.face_seq([(0, "smile"), (fy, "happy")])
    ruby.nod(fy, times=2, step=5)
    for i in range(3):
        c = P.char(f"bg{i}", (-4 + i * 4, 3.2, 0), 0, P.CROWD[(i + 3) % 8], face="smile", scale=0.9)
        c.idle(1, C.n, amp=2, phase=i)
    K.camera(1, C.n, (0.2, -3.6, 2.2), (0.1, -3.1, 2.15), (0, 0.4, 1.6), lens=28, dof=3.0)


def n13(C):
    street(seed=13, span=(-28, 28))
    fy = C.w("Yes")
    x0, x1 = -5.0, 7.0
    ruby = P.char("ruby", (x0, -4.8, Z), 90, P.RUBY, face="worried")
    ruby.walk(1, C.n, (x0, -4.8), (x1, -4.8), step=5, swing=45)
    f = 1
    while f <= C.n + 1:
        ruby.key(f, armL=80, armR=80, armLz=-5, armRz=-5)
        f += 5
    ruby.face_seq([(0, "worried"), (fy, "happy")])
    cols = ["#c98b4a", "#f1f3f5", "#343a40", "#e0a64a", "#8d6e63", "#fab005", "#adb5bd"]
    for i in range(7):
        dy = -4.8 + (i % 3 - 1) * 0.55
        dx = 1.4 + (i // 3) * 0.7 + (i % 2) * 0.3
        dg = P.dog(f"dog{i}", (x0 + dx, dy, Z), color=cols[i], scale=0.55)
        P.dog_walk(dg, 1, C.n, (x0 + dx, dy), (x1 + dx, dy), step=4)
    cam = K.camera(1, C.n, (x0 + 1.0, 0.0, 1.7), (x1 + 1.0, 0.0, 1.7), (x0 + 1.0, -4.8, 1.2), (x1 + 1.0, -4.8, 1.2), lens=22)
    K._linear(cam); K._linear(cam.constraints[0].target)


def n14(C):
    street(seed=14)
    ruby = P.char("ruby", (-3.0, -4.6, Z), 90, P.RUBY, face="smile")
    ruby.walk(1, C.n, (-3.0, -4.6), (1.0, -4.6), step=8, swing=20)
    f = 1
    while f <= C.n + 1:
        ruby.key(f, armL=88, armR=88, armLz=-8, armRz=-8)
        f += 8
    P.box_stack(ruby.hip, n=6)
    for i, x in enumerate((3.0, 6.0)):
        c = P.char(f"p{i}", (x, -5.4, Z), -90, P.CROWD[i + 4], face="happy")
        c.walk(1, C.n, (x, -5.4), (x - 4.5, -5.4), step=9, swing=26)
    K.camera(1, C.n, (-1.2, -0.2, 2.2), (0.4, -0.2, 2.2), (-1.8, -4.8, 2.4), (0.2, -4.8, 2.4), lens=22)


def n15(C):
    street(seed=15)
    ruby = P.char("ruby", (0, -4.8, Z), 180, P.RUBY, face="smile")
    ruby.idle(1, C.n, amp=3)
    fs = C.w("smile")
    ruby.face_seq([(0, "smile"), (fs, "happy")])
    ruby.nod(C.w("nod"), times=2, step=5)
    ruby.key(1, headtilt=0); ruby.key(fs, headtilt=8)
    K.camera(1, C.n, (0.15, -2.6, 2.3), (0.15, -2.9, 2.3), (0, -4.8, 2.3), lens=30, dof=1.8)


def n16(C):
    street(seed=16)
    bs = P.bus_stop(0, -5.6, rot=math.pi)
    bs.location.z = Z
    gran = P.char("gran", (-0.6, -5.85, Z), 180, P.GRANNY, face="smile", scale=0.95)
    gran.key(1, hipz=-0.27, legL=-90, legR=-90, armL=30, armR=30)
    gran.key(C.w("asked") - 2, head=0); gran.key(C.w("asked") + 6, head=-35)
    ruby = P.char("ruby", (1.3, -5.0, Z), 160, P.RUBY, face="smile")
    ruby.walk(1, 30, (3.2, -5.0), (1.3, -5.0), step=8, swing=24)
    ruby.idle(31, C.n, amp=3)
    ruby.key(34, rot=150)
    K.camera(1, C.n, (0.8, 1.0, 1.9), (0.6, 0.2, 1.9), (0.3, -5.5, 1.5), lens=24)


def n17(C):
    street(seed=16)
    bs = P.bus_stop(0, -5.6, rot=math.pi)
    bs.location.z = Z
    gran = P.char("gran", (-0.6, -5.85, Z), 200, P.GRANNY, face="smile", scale=0.95)
    gran.key(1, hipz=-0.27, legL=-90, legR=-90, armL=30, armR=30)
    gran.key(1, armR=30); gran.key(12, armR=80, armRz=-10)
    gran.face_seq([(0, "smile"), (C.w("shop") - 6, "happy")])
    k_ = P.rusty_key(gran.arms[1], (0, -0.2, -0.95), s=0.9)
    K.camera(1, C.n, (-0.1, -3.4, 1.85), (-0.15, -3.7, 1.85), (-0.55, -5.8, 1.75), lens=32, dof=1.8)


def n18(C):
    street(seed=16)
    ruby = P.char("ruby", (0, -4.8, Z), 190, P.RUBY, face="happy")
    ruby.idle(1, C.n, amp=3)
    ruby.nod(2, times=2, step=5, amt=20)
    ruby.key(1, armL=0, armR=0); ruby.key(8, armL=40, armR=40, armLz=50, armRz=50)
    K.camera(1, C.n, (0.2, -2.6, 2.3), (0.2, -2.8, 2.3), (0, -4.8, 2.3), lens=30, dof=1.8)


def n19(C):
    street(seed=16)
    ruby = P.char("ruby", (0, -4.8, Z), 180, P.RUBY, face="happy")
    ruby.idle(1, C.n, amp=2)
    k_ = P.rusty_key(None, (0, -3.2, 2.05), s=1.4)
    k_.keyframe_insert("rotation_euler", frame=1)
    k_.rotation_euler = (0, R(15), R(70))
    k_.keyframe_insert("rotation_euler", frame=C.n)
    sp = K.point_light((0.4, -2.6, 2.6), "#fff3bf", 0, 0.1)
    for f, e in ((1, 0), (C.n // 2 - 2, 0), (C.n // 2 + 2, 150), (C.n // 2 + 8, 0)):
        sp.data.energy = e
        sp.data.keyframe_insert("energy", frame=f)
    K.camera(1, C.n, (0.0, -2.2, 2.1), (0.0, -2.35, 2.1), (0, -3.2, 2.05), lens=40, dof=1.4)


def n20(C):
    shop_room(dusty=True, machine=False)
    ruby = P.char("ruby", (-4.0, 0.5, 0), 90, P.RUBY, face="worried")
    ruby.walk(1, int(C.n * 0.6), (-4.0, 0.5), (-1.5, 0.3), step=9, swing=22)
    fe = int(C.n * 0.6)
    ruby.key(fe + 1, rot=90); ruby.key(fe + 10, rot=20, head=0); ruby.key(C.n, head=-30)
    K.camera(1, C.n, (1.5, -4.8, 2.0), (0.5, -4.8, 2.0), (-2.5, 0.5, 1.7), (-1.5, 0.3, 1.8), lens=24)


def n21(C):
    m = shop_room(dusty=True, machine=True)
    P.out_of_order(None, (0.6, 2.14, 1.4))
    ruby = P.char("ruby", (-0.9, -0.9, 0), 160, P.RUBY, face="shock")
    ruby.idle(1, C.n, amp=2)
    K.camera(1, C.n, (-1.8, -5.6, 2.7), (-1.0, -3.9, 2.6), (1.0, 2.0, 2.2), (1.3, 2.2, 2.3), lens=26, dof=5.0)


def n22(C):
    m = shop_room(dusty=True, machine=True)
    P.out_of_order(None, (0.6, 2.14, 1.4))
    fo = C.w("Out")
    cam = K.camera(1, C.n, (1.2, 0.6, 3.6), (1.2, 0.9, 3.5), (1.2, 3.8, 3.7), lens=30)
    tilt(cam, [(fo - 2, (1.2, 3.8, 3.7)), (fo + 8, (0.6, 2.1, 1.4)), (C.n, (0.6, 2.1, 1.4))])
    move(cam, [(fo - 2, (1.2, 0.85, 3.5)), (fo + 8, (0.6, -0.6, 1.8)), (C.n, (0.6, -0.4, 1.7))])


def n23(C):
    shop_room(dusty=True, machine=True)
    P.wire_plug(-0.6, 3.82, 0.45, f_plug=None, rot=R(-90))
    K.camera(1, C.n, (-0.1, 1.8, 0.7), (-0.2, 2.1, 0.6), (-0.6, 3.2, 0.35), lens=30, dof=1.2)


def n24(C):
    fp = C.w("plugged") + 6
    fh = C.w("humming")
    m = shop_room(dusty=True, machine=True, on_frame=fh)
    P.wire_plug(-0.6, 3.82, 0.45, f_plug=fp, rot=R(-90))
    r = m["root"]
    for f in range(fh, C.n + 1, 2):
        r.location = (2.0 + (0.03 if f % 4 else -0.03), 2.2, 0)
        r.keyframe_insert("location", frame=f)
    ruby = P.char("ruby", (-0.9, -0.6, 0), 20, P.RUBY, face="worried")
    ruby.idle(1, C.n, amp=3)
    ruby.face_seq([(0, "worried"), (fh, "happy")])
    ruby.key(fh, hipz=0, armL=0, armR=0); ruby.key(fh + 5, hipz=0.25, armL=160, armR=160, armLz=-20, armRz=-20)
    ruby.key(fh + 10, hipz=0); ruby.key(fh + 15, hipz=0.2)
    K.camera(1, C.n, (-0.2, -5.6, 2.3), (0.0, -4.8, 2.4), (0.4, 1.0, 1.8), lens=24)


def n25(C):
    street(seed=17, span=(-21, 21))
    man = P.char("lampman", (-4.0, -5.2, Z), 90, P.LAMPMAN, face="smile")
    man.neck_len(0, 3.3)
    man.walk(1, C.n, (-4.0, -5.2), (2.0, -5.2), step=9, swing=26)
    K.lamp(0.8, -4.5)
    K.camera(1, C.n, (0.4, 1.8, 1.9), (0.8, 1.4, 2.0), (-1.2, -5.0, 3.0), (0.6, -5.0, 3.2), lens=20)


def n26(C):
    shop_room(dusty=True, machine=True)
    fp = C.w("pressed")
    ruby = P.char("ruby", (0, 0.6, 0), 0, P.RUBY, face="determined")
    ruby.idle(1, C.n, amp=2)
    bt, cap = P.red_button(0.25, -0.15, 1.45)
    ruby.key(1, armR=120, armRz=-12); ruby.key(fp, armR=120, armRz=-12); ruby.key(fp + 5, armR=70, armRz=-12)
    cap.keyframe_insert("location", frame=fp + 4)
    cap.location = (0, 0, 0.12)
    cap.keyframe_insert("location", frame=fp + 6)
    K.camera(1, C.n, (0.9, -1.9, 2.1), (0.8, -1.7, 2.0), (0.2, -0.1, 1.7), lens=28, dof=2.0)


def n27(C):
    fz = C.w("Zap")
    fn = C.w("normal")
    m = shop_room(dusty=False, machine=True, on_frame=1)
    man = P.char("lampman", (2.5, 2.4, 0), 0, P.LAMPMAN, face="nervous")
    man.key(1, hipz=0.15, legL=-90, legR=-90, armL=30, armR=30)
    man.neck_len(0, 3.0); man.neck_len(fz + 1, 3.0); man.neck_len(fz + 9, 0.0)
    man.face_seq([(0, "nervous"), (fz, "shock"), (fz + 12, "happy")])
    man.key(fn - 2, armL=30, armR=30); man.key(fn + 4, armL=165, armR=165, armLz=-20, armRz=-20)
    P.flash((2.5, 1.9, 3.2), fz, size=3.0)
    ruby = P.char("ruby", (-0.6, -0.4, 0), 130, P.RUBY, face="determined")
    ruby.idle(1, C.n, amp=3)
    ruby.face_seq([(0, "determined"), (fz + 10, "happy")])
    ruby.key(fn, hipz=0, armL=0, armR=0); ruby.key(fn + 5, hipz=0.2, armL=150, armR=150, armLz=-20, armRz=-20); ruby.key(fn + 10, hipz=0)
    cam = K.camera(1, C.n, (0.6, -4.4, 3.4), (0.8, -4.0, 2.6), (1.8, 1.8, 3.6), (1.8, 1.8, 2.4), lens=24)


def n28(C):
    street(seed=18, span=(-21, 21), shop=True)
    fs = C.w("sign")
    fnn = C.w("Normal")
    ruby = P.char("ruby", (-2.0, -4.6, Z), 90, P.RUBY, face="happy")
    ruby.walk(1, fs, (-2.0, -4.6), (0.6, -4.4), step=8, swing=24)
    ruby.key(fs + 2, rot=170)
    ruby.idle(fs + 3, C.n, amp=3)
    sg = P.sign_board(2.3, -4.9, ["NORMAL NECK!", "ONLY $500"], rot=math.pi, color="#e03131", w=2.0, h=1.4, z=Z, size=0.26)
    K.vis(sg, fs, None)
    c1 = K.camera(1, fnn - 1, (0.5, 3.5, 2.2), (0.8, 3.0, 2.3), (0.5, -8.5, 2.8), lens=20)
    c2 = K.camera(fnn, C.n, (2.3, -2.0, 1.6), (2.3, -2.4, 1.6), (2.3, -4.9, 1.5), lens=28, dof=2.5)
    sc = bpy.context.scene
    for f, c in ((1, c1), (fnn, c2)):
        mk = sc.timeline_markers.new("c", frame=f); mk.camera = c
    sc.camera = c1


def n29(C):
    street(seed=19, span=(-35, 21), shop=True, cars=[(-30, 1), (-19, 1), (-8, 1)])
    import random
    rnd = random.Random(5)
    for i in range(18):
        x = -3.0 - i * 1.3
        c = P.char(f"q{i}", (x, -5.0 + rnd.uniform(-0.15, 0.15), Z), 90, P.CROWD[i % 8], face="smile", scale=rnd.uniform(0.85, 1.0))
        c.neck_len(0, rnd.choice([1.2, 2.0, 2.8, 3.6, 4.4]))
        c.idle(1, C.n, amp=3, phase=i)
    K.camera(1, C.n, (-22, 7.0, 9.0), (-18, 6.0, 8.0), (-8, -6, 1.5), (-6, -6.5, 1.5), lens=22)


def n30(C):
    street(seed=19, span=(-28, 21), shop=True)
    import random
    rnd = random.Random(5)
    mayor = P.char("mayor", (-8, -5.2, Z), 90, P.MAYOR, face="happy")
    mayor.neck_len(0, 8.5)
    mayor.walk(1, C.n, (-8, -5.2), (-4.5, -5.2), step=10, swing=22)
    for i in range(5):
        x = -1.5 - i * 1.4 + (0 if i < 2 else -4.5)
        c = P.char(f"q{i}", (x, -4.4, Z), 180, P.CROWD[i % 8], face="shock", scale=0.95)
        c.neck_len(0, rnd.choice([1.2, 2.0, 2.8]))
        c.key(1, headx=0); c.key(14, headx=-25)
    cam = K.camera(1, C.n, (-3.5, 0.8, 0.9), (-3.8, 0.6, 1.0), (-6.5, -5.2, 3.5), (-5.0, -5.2, 9.5), lens=18)


def n31(C):
    street(seed=20, span=(-21, 21), skip=[(-1, 0)])
    fo = 4
    P.shop_exterior(0, -11.5, open_roof_f=fo)
    mayor = P.char("mayor", (0, -11.5, 0), 180, P.MAYOR, face="happy")
    mayor.neck_len(0, 3.0); mayor.neck_len(fo + 10, 3.0); mayor.neck_len(fo + 26, 8.0); mayor.neck_len(C.n, 7.8)
    mayor.key(fo + 20, head=0); mayor.key(C.n, head=15)
    K.camera(1, C.n, (6.0, 4.0, 3.0), (5.0, 3.4, 3.6), (0, -11.5, 6.0), (0, -11.5, 8.0), lens=20)


def n32(C):
    shop_room(dusty=False, machine=True, on_frame=1)
    ruby = P.char("ruby", (-0.8, 0.0, 0), 10, P.RUBY, face="happy")
    ruby.idle(1, C.n, amp=3)
    ruby.key(1, armL=150, armR=150, armLz=-25, armRz=-25)
    ruby.key(10, hipz=0.2); ruby.key(18, hipz=0); ruby.key(26, hipz=0.2); ruby.key(34, hipz=0)
    for i, (x, y, n) in enumerate([(-2.6, 0.6, 7), (0.9, 0.8, 9), (-2.2, -1.2, 5), (1.4, -0.9, 4)]):
        P.money_stack(x, y, n=n)
    P.money_rain((-0.8, 0.0, 0.1), 1, C.n, n=70, area=3.0, top=4.2)
    K.camera(1, C.n, (-0.6, -4.6, 2.3), (-0.6, -4.0, 2.2), (-0.8, 0.0, 1.8), lens=24, dof=4.0)


def n33(C):
    fd = 3
    shop_room(dusty=False, machine=True, on_frame=1, door_open_f=fd)
    cp = P.char("copy", (-3.6, 3.4, 0), 0, P.COPY, face="sly")
    cp.walk(fd + 6, C.n - 10, (-3.6, 3.4), (-2.0, 0.6), step=9, swing=24)
    cp.key(C.n - 8, rot=-30)
    ruby = P.char("ruby", (1.4, -0.2, 0), -45, P.RUBY, face="happy")
    ruby.idle(1, C.n, amp=3)
    ruby.face_seq([(0, "happy"), (int(C.n * 0.6), "smile")])
    ruby.key(1, head=0); ruby.key(20, head=-15)
    for i, (x, y, n) in enumerate([(2.8, -0.8, 6), (-0.2, 1.2, 4)]):
        P.money_stack(x, y, n=n)
    K.camera(1, C.n, (0.0, -5.4, 2.3), (-0.2, -4.8, 2.2), (-1.4, 1.2, 1.7), (-1.0, 0.6, 1.8), lens=24)


def n34(C):
    shop_room(dusty=False, machine=True, on_frame=1)
    cp = P.char("copy", (-1.0, 0.4, 0), -20, P.COPY, face="sly")
    cp.idle(1, C.n, amp=3)
    cp.face_seq([(0, "sly"), (C.w("free"), "wink")])
    cp.key(1, armL=0, armLz=4); cp.key(8, armL=10, armLz=45)
    cp.key(1, headtilt=0); cp.key(C.w("free"), headtilt=-10)
    K.camera(1, C.n, (-0.7, -1.9, 2.25), (-0.75, -2.1, 2.25), (-1.0, 0.4, 2.25), lens=30, dof=1.8)


def n35(C):
    shop_room(dusty=False, machine=True, on_frame=1)
    ruby = P.char("ruby", (1.2, 0.0, 0), -20, P.RUBY, face="smile")
    ruby.idle(1, C.n, amp=2)
    ruby.face_seq([(0, "smile"), (C.w("said"), "determined")])
    K.camera(1, C.n, (0.9, -2.4, 2.25), (0.95, -2.0, 2.25), (1.2, 0.0, 2.25), lens=30, dof=1.8)


def n36(C):
    shop_room(dusty=False, machine=True, on_frame=1)
    ruby = P.char("ruby", (1.2, 0.0, 0), -20, P.RUBY, face="determined")
    ruby.shake_no(1, times=2, step=4)
    ruby.neck_len(0, 0); ruby.neck_len(C.n - 10, 0); ruby.neck_len(C.n, 0.5)
    ruby.face_seq([(0, "determined"), (C.n - 8, "shock")])
    cam = K.camera(1, C.n, (0.95, -2.0, 2.25), (0.95, -1.9, 2.35), (1.2, 0.0, 2.25), (1.2, 0.0, 2.9), lens=30, dof=1.8)


def n37(C):
    hit = 12
    shop_room(dusty=False, machine=False, ceiling_hole_f=hit)
    ruby = P.char("ruby", (0, 0, 0), -20, P.RUBY, face="shock")
    ruby.neck_len(0, 0.5); ruby.neck_len(hit, 1.9); ruby.neck_len(C.n, 9.0)
    ruby.idle(1, C.n, amp=2)
    P.debris((0, 0, 4.4), hit, n=24)
    cp = P.char("copy", (-1.8, -0.6, 0), 40, P.COPY, face="shock")
    cp.shock(hit)
    bpy.context.scene.view_settings.exposure = -1.1
    cam = K.camera(1, C.n, (1.8, -5.0, 1.4), (1.8, -4.8, 1.3), (0, 0, 2.8), (0, 0, 4.2), lens=20)


def n38(C):
    street(seed=21, span=(-21, 21), skip=[(-1, 0)])
    P.shop_exterior(0, -11.5)
    ruby = P.char("ruby", (0, -11.5, 0), 180, P.RUBY, face="happy")
    ruby.neck_len(0, 4.2); ruby.neck_len(10, 4.8)
    ruby.key(1, head=-30); ruby.key(int(C.n * 0.6), head=30); ruby.key(C.n, head=10)
    P.debris((0, -11.5, 4.8), 2, n=16, color="#868e96")
    K.camera(1, C.n, (2.2, -4.0, 6.4), (1.9, -4.6, 6.8), (0, -11.5, 7.2), lens=32, dof=4.0)


def n39(C):
    street(seed=22, span=(-35, 35), skip=[(-1, 0)], cars=[(-25, 1), (-12, -1), (9, 1), (20, -1)])
    P.shop_exterior(0, -11.5)
    ruby = P.char("ruby", (0, -11.5, 0), 0, P.RUBY, face="happy")
    ruby.neck_len(0, 10.0)
    ruby.key(1, head=-12); ruby.key(C.n, head=12)
    for i in range(3):
        P.bird(-5 + i * 1.2, -13.5 + i * 0.5, 13.2 + i * 0.4, 1, C.n, dx=9, seed=i)
    for k in range(4):
        K.cloud(-25 + k * 16, 30, 16 + (k % 2) * 3, 1.8, seed=k)
    hz = 0.9 + 0.88 + 10.0 + 0.3
    cam = K.camera(1, C.n, (-2.6, -15.8, hz + 1.4), (2.6, -15.6, hz + 1.8), (0, -11.5, hz - 1.2), (0, -11.5, hz - 1.0), lens=20)


# =====================================================================  main
if __name__ == "__main__":
    sid = sys.argv[1]
    C = Ctx(sid)
    s = K.reset(samples=6)
    globals()[sid](C)
    print("SHOT", sid, "frames", C.n)
    if "--still" in sys.argv:
        fr = [int(a) for a in sys.argv[sys.argv.index("--still") + 1:]] or [C.n // 2]
        for f in fr:
            f = min(max(f, 1), C.n)
            s.frame_set(f)
            s.render.filepath = os.path.join(OUT, "stills", f"{sid}_{f}.png")
            bpy.ops.render.render(write_still=True)
    else:
        K.render(os.path.join(OUT, "frames", sid) + "/", 1, C.n)
