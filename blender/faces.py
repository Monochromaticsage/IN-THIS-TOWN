"""Generate face textures (PNG, transparent) for the blocky characters.
Tweaked face design: tall glossy oval eyes with two sparkles, eyebrows, blush."""
from PIL import Image, ImageDraw
import os, sys

S = 512
INK = (35, 28, 30, 255)
WHITE = (255, 255, 255, 255)
BLUSH = (255, 120, 140, 110)


def base():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def oval_eye(d, cx, cy, w=58, h=92, look=(0, 0)):
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=INK)
    lx, ly = look
    d.ellipse([cx - 18 + lx, cy - 34 + ly, cx + 6 + lx, cy - 8 + ly], fill=WHITE)
    d.ellipse([cx + 6 + lx, cy + 10 + ly, cx + 18 + lx, cy + 22 + ly], fill=WHITE)


def brows(d, y=150, tilt=0, gap=0):
    # tilt>0 = worried (inner up), tilt<0 = angry
    d.line([(118, y + tilt), (196 - gap, y - tilt)], fill=INK, width=14)
    d.line([(316 + gap, y - tilt), (394, y + tilt)], fill=INK, width=14)


def blush(d):
    d.ellipse([92, 300, 172, 340], fill=BLUSH)
    d.ellipse([340, 300, 420, 340], fill=BLUSH)


def glasses(d):
    for cx in (176, 336):
        d.ellipse([cx - 62, 240 - 62, cx + 62, 240 + 62], outline=(90, 60, 40, 255), width=10)
    d.line([(238, 236), (274, 236)], fill=(90, 60, 40, 255), width=10)


def face(expr, opts=()):
    im, d = base()
    E = (176, 240)
    E2 = (336, 240)
    if expr == "smile":
        brows(d); oval_eye(d, *E); oval_eye(d, *E2); blush(d)
        d.arc([196, 300, 316, 380], 20, 160, fill=INK, width=14)
    elif expr == "happy":
        brows(d, 140); oval_eye(d, *E); oval_eye(d, *E2); blush(d)
        d.chord([190, 300, 322, 410], 0, 180, fill=INK)
        d.chord([222, 360, 290, 404], 0, 180, fill=(240, 100, 120, 255))
    elif expr == "shock":
        brows(d, 120, tilt=8)
        for cx, cy in (E, E2):
            d.ellipse([cx - 52, cy - 58, cx + 52, cy + 58], fill=WHITE, outline=INK, width=10)
            d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=INK)
        d.ellipse([228, 330, 284, 400], fill=INK)
    elif expr == "worried":
        brows(d, 150, tilt=14)
        oval_eye(d, *E, h=80); oval_eye(d, *E2, h=80); blush(d)
        d.arc([206, 340, 306, 400], 200, 340, fill=INK, width=14)
    elif expr == "sad":
        brows(d, 150, tilt=18)
        oval_eye(d, *E, h=70, look=(0, 6)); oval_eye(d, *E2, h=70, look=(0, 6))
        d.arc([206, 345, 306, 410], 200, 340, fill=INK, width=14)
    elif expr == "sly":
        brows(d, 170, tilt=-6, gap=-6)
        for cx, cy in (E, E2):
            d.chord([cx - 30, cy - 46, cx + 30, cy + 46], 0, 180, fill=INK)
            d.line([(cx - 40, cy), (cx + 40, cy)], fill=INK, width=12)
        blush(d)
        d.arc([220, 300, 330, 370], 10, 120, fill=INK, width=14)
    elif expr == "wink":
        brows(d); oval_eye(d, *E); blush(d)
        d.arc([E2[0] - 40, E2[1] - 20, E2[0] + 40, E2[1] + 30], 200, 340, fill=INK, width=14)
        d.chord([196, 300, 316, 400], 0, 180, fill=INK)
    elif expr == "determined":
        brows(d, 160, tilt=-14)
        oval_eye(d, *E, h=78); oval_eye(d, *E2, h=78)
        d.line([(216, 352), (296, 352)], fill=INK, width=14)
    elif expr == "nervous":
        brows(d, 150, tilt=10)
        oval_eye(d, *E, h=84, look=(10, 0)); oval_eye(d, *E2, h=84, look=(10, 0)); blush(d)
        pts = [(200, 360), (222, 345), (244, 360), (266, 345), (288, 360), (310, 345)]
        d.line(pts, fill=INK, width=10)
        d.ellipse([400, 150, 430, 200], fill=(120, 190, 255, 230))  # sweat drop
    elif expr == "deadpan":
        brows(d, 168)
        for cx, cy in (E, E2):
            d.chord([cx - 30, cy - 46, cx + 30, cy + 46], 0, 180, fill=INK)
            d.line([(cx - 42, cy), (cx + 42, cy)], fill=INK, width=12)
        d.line([(220, 356), (292, 356)], fill=INK, width=14)
    elif expr == "evil":
        brows(d, 160, tilt=-20, gap=-4)
        for cx, cy in (E, E2):
            d.chord([cx - 30, cy - 46, cx + 30, cy + 46], 0, 180, fill=INK)
            d.line([(cx - 40, cy), (cx + 40, cy)], fill=INK, width=12)
        blush(d)
        d.chord([170, 290, 342, 420], 0, 180, fill=INK)
        d.rectangle([190, 356, 322, 376], fill=WHITE)
        for x in range(212, 322, 26):
            d.line([(x, 356), (x, 376)], fill=INK, width=4)
    elif expr == "tongue":
        brows(d, 140); oval_eye(d, *E); oval_eye(d, *E2); blush(d)
        d.chord([196, 300, 316, 390], 0, 180, fill=INK)
        d.chord([230, 330, 290, 430], 0, 180, fill=(240, 100, 120, 255))
        d.line([(260, 350), (260, 410)], fill=(200, 70, 95, 255), width=5)
    elif expr == "scream":
        brows(d, 125, tilt=16)
        for cx, cy in (E, E2):
            d.ellipse([cx - 50, cy - 56, cx + 50, cy + 56], fill=WHITE, outline=INK, width=10)
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=INK)
        d.ellipse([206, 318, 306, 440], fill=INK)
        d.ellipse([226, 390, 286, 432], fill=(240, 100, 120, 255))
    elif expr == "puff":
        brows(d, 150)
        d.arc([E[0] - 40, E[1] - 20, E[0] + 40, E[1] + 30], 200, 340, fill=INK, width=14)
        d.arc([E2[0] - 40, E2[1] - 20, E2[0] + 40, E2[1] + 30], 200, 340, fill=INK, width=14)
        d.ellipse([70, 270, 190, 370], fill=(255, 120, 140, 160))
        d.ellipse([322, 270, 442, 370], fill=(255, 120, 140, 160))
        d.ellipse([238, 336, 274, 372], fill=INK)
    elif expr == "sleep":
        brows(d, 160)
        for cx, cy in (E, E2):
            d.arc([cx - 40, cy - 30, cx + 40, cy + 30], 20, 160, fill=INK, width=14)
        blush(d)
        d.ellipse([240, 340, 272, 372], fill=INK)
    elif expr == "strain":
        d.line([(118, 140), (200, 170)], fill=INK, width=16)
        d.line([(312, 170), (394, 140)], fill=INK, width=16)
        for cx, cy, sgn in ((E[0], E[1], 1), (E2[0], E2[1], -1)):
            d.line([(cx - 40 * sgn, cy - 34), (cx + 34 * sgn, cy), (cx - 40 * sgn, cy + 34)], fill=INK, width=16, joint="curve")
        d.ellipse([70, 280, 200, 370], fill=(255, 80, 90, 190))
        d.ellipse([312, 280, 442, 370], fill=(255, 80, 90, 190))
        d.rounded_rectangle([180, 326, 332, 392], 18, fill=WHITE, outline=INK, width=10)
        d.line([(186, 359), (326, 359)], fill=INK, width=6)
        for x in range(212, 322, 28):
            d.line([(x, 330), (x, 388)], fill=INK, width=5)
    elif expr == "laugh":
        brows(d, 128)
        for cx, cy in (E, E2):
            d.arc([cx - 42, cy - 26, cx + 42, cy + 40], 200, 340, fill=INK, width=15)
        d.ellipse([96, 262, 120, 300], fill=(120, 190, 255, 230))
        d.ellipse([392, 262, 416, 300], fill=(120, 190, 255, 230))
        blush(d)
        d.chord([170, 290, 342, 440], 0, 180, fill=INK)
        d.chord([214, 372, 298, 436], 0, 180, fill=(240, 100, 120, 255))
    if "glasses" in opts:
        glasses(d)
    if "lipstick" in opts:
        pass
    return im


CAT = (60, 45, 40, 255)


def cat_face(expr):
    im, d = base()
    if expr == "guilty":
        for cx in (170, 342):
            d.ellipse([cx - 40, 220, cx + 40, 300], fill=WHITE, outline=CAT, width=8)
            d.ellipse([cx - 4, 250, cx + 26, 290], fill=CAT)
        d.line([(120, 190), (210, 210)], fill=CAT, width=10)
        d.line([(302, 210), (392, 190)], fill=CAT, width=10)
    else:
        for cx in (170, 342):
            d.ellipse([cx - 36, 210, cx + 36, 300], fill=CAT)
            d.ellipse([cx - 18, 222, cx + 2, 246], fill=WHITE)
    d.polygon([(236, 312), (276, 312), (256, 336)], fill=(255, 130, 160, 255))
    d.arc([206, 316, 258, 366], 0, 160, fill=CAT, width=8)
    d.arc([254, 316, 306, 366], 20, 180, fill=CAT, width=8)
    for y in (330, 352):
        d.line([(60, y - 10), (170, y)], fill=CAT, width=5)
        d.line([(342, y), (452, y - 10)], fill=CAT, width=5)
    return im


def dog_face(expr="happy"):
    im, d = base()
    for cx in (176, 336):
        d.ellipse([cx - 42, 170, cx + 42, 270], fill=INK)
        d.ellipse([cx - 22, 184, cx + 2, 210], fill=WHITE)
    d.ellipse([206, 300, 306, 370], fill=INK)            # nose
    d.ellipse([228, 308, 252, 324], fill=(120, 120, 120, 255))
    d.line([(256, 370), (256, 400)], fill=INK, width=8)
    d.arc([196, 360, 258, 430], 20, 160, fill=INK, width=8)
    d.arc([254, 360, 316, 430], 20, 160, fill=INK, width=8)
    if expr == "happy":
        d.chord([226, 400, 286, 480], 0, 180, fill=(255, 110, 140, 255))
    return im


EXPRS = ["smile", "happy", "shock", "worried", "sad", "sly", "wink", "determined", "nervous", "deadpan", "evil", "tongue", "scream", "puff", "sleep", "strain", "laugh"]

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for e in EXPRS:
        face(e).save(f"{out}/face_{e}.png")
        face(e, ("glasses",)).save(f"{out}/face_{e}_glasses.png")
    for e in ("happy", "guilty"):
        cat_face(e).save(f"{out}/cat_{e}.png")
    dog_face("happy").save(f"{out}/dog_happy.png")
    print("faces ok")
