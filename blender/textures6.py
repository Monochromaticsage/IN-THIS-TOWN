"""Textures for video 6 (saying huss is forbidden): the seam poster, boards and screens.
usage: python textures6.py  -> blender/tex/*.png
"""
import os, math, random
from PIL import Image, ImageDraw
from textures5 import TEX, INK, RED, font, ctext, tv_frame

SKIN = (242, 196, 155)
PURPLE = (112, 72, 232)


def poster_nohuss(path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (255, 243, 191))
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 24, H - 24], outline=RED, width=30)
    ctext(d, W, 100, "BY ORDER OF THE TOWN", 76)
    cx, cy, r = W // 2, 800, 400
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=RED, width=70)
    f = font(215)
    tw = d.textlength("HUSS", font=f)
    bb = d.textbbox((0, 0), "HUSS", font=f)
    d.text((cx - tw / 2, cy - (bb[1] + bb[3]) / 2), "HUSS", font=f, fill=INK)
    a = math.radians(45)
    x0, y0 = cx - (r - 35) * math.cos(a), cy - (r - 35) * math.sin(a)
    x1, y1 = cx + (r - 35) * math.cos(a), cy + (r - 35) * math.sin(a)
    d.line([(x0, y0), (x1, y1)], fill=RED, width=70)
    y = 1270
    for ln, sz, col in (("NO HUSSING", 150, RED), ("VIOLATORS WILL BE TAKEN", 62, INK), ("BY THE HUSSER", 62, INK)):
        ctext(d, W, y, ln, sz, col)
        y += int(sz * 1.3)
    ctext(d, W, H - 190, "(PLEASE GRUNT QUIETLY)", 52, (134, 142, 150))
    im.save(path)


def block_face(im, cx, cy, s, hair=(107, 58, 30), expr="happy", shirt=(255, 107, 107), style="boy", band=None):
    d = ImageDraw.Draw(im)
    d.rectangle([cx - s * 0.85, cy + s * 0.9, cx + s * 0.85, cy + s * 1.9], fill=shirt)
    d.rounded_rectangle([cx - s, cy - s * 0.92, cx + s, cy + s * 0.92], int(s * 0.25), fill=SKIN)
    if style == "boy":
        d.rounded_rectangle([cx - s * 1.05, cy - s * 1.2, cx + s * 1.05, cy - s * 0.6], int(s * 0.2), fill=hair)
    elif style == "pony":
        d.rounded_rectangle([cx - s * 1.08, cy - s * 1.2, cx + s * 1.08, cy - s * 0.55], int(s * 0.2), fill=hair)
        d.rounded_rectangle([cx + s * 0.8, cy - s * 0.9, cx + s * 1.35, cy + s * 0.3], int(s * 0.2), fill=hair)
    elif style == "bald":
        pass
    if band:
        d.rectangle([cx - s * 1.02, cy - s * 0.72, cx + s * 1.02, cy - s * 0.5], fill=band)
    fc = Image.open(os.path.join(TEX, f"face_{expr}.png")).convert("RGBA").resize((int(s * 2), int(s * 2)))
    im.paste(fc, (int(cx - s), int(cy - s)), fc)


def polaroid(im, cx, cy, w, h, label, rot, **face):
    ph = Image.new("RGBA", (w, h), (250, 250, 245, 255))
    d = ImageDraw.Draw(ph)
    d.rectangle([24, 24, w - 24, h - 140], fill=(165, 216, 255))
    block_face(ph, w // 2, int((h - 140) * 0.48), int(w * 0.2), **face)
    d.rectangle([24, h - 140, w, h], fill=(250, 250, 245))
    f = font(60)
    tw = d.textlength(label, font=f)
    d.text(((w - tw) / 2, h - 118), label, font=f, fill=INK)
    ph = ph.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.paste(ph, (int(cx - ph.width / 2), int(cy - ph.height / 2)), ph)


def detective_board(path):
    W, H = 1920, 1080
    rnd = random.Random(4)
    im = Image.new("RGB", (W, H), (196, 140, 86))
    d = ImageDraw.Draw(im)
    for _ in range(9000):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        c = rnd.randint(-28, 18)
        d.point((x, y), fill=(196 + c, 140 + c, 86 + c))
    d.rectangle([0, 0, W - 1, H - 1], outline=(122, 79, 46), width=40)
    pins = [(370, 190), (950, 170), (1560, 190)]
    polaroid(im, 360, 420, 420, 520, "STRONGEST", -6, hair=(59, 35, 20), shirt=(255, 107, 107), expr="determined")
    polaroid(im, 960, 400, 420, 520, "FASTEST", 4, hair=(232, 163, 61), shirt=(81, 207, 102), expr="happy", style="pony",
             band=(250, 82, 82))
    polaroid(im, 1560, 420, 420, 520, "BEST GAMER", -3, hair=(43, 26, 16), shirt=(132, 94, 247), expr="tongue")
    d = ImageDraw.Draw(im)
    note_c = (960, 860)
    for p in pins:
        d.line([p, note_c], fill=(201, 42, 42), width=9)
    d.line([pins[0], pins[1]], fill=(201, 42, 42), width=9)
    d.line([pins[1], pins[2]], fill=(201, 42, 42), width=9)
    for p in pins:
        d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=(224, 49, 49))
    d.rectangle([700, 760, 1220, 980], fill=(255, 236, 153))
    ctext(d, W, 785, "ALL THE BEST", 80)
    ctext(d, W, 880, "AT SOMETHING?!", 70, RED)
    d.ellipse([note_c[0] - 22, 760 - 22, note_c[0] + 22, 760 + 22], fill=(224, 49, 49))
    im.save(path)


def ribbon(d, cx, cy, r, col, txt, sub):
    for k, dx in enumerate((-0.45, 0.15)):
        d.polygon([(cx + dx * r, cy + r * 0.6), (cx + (dx + 0.3) * r, cy + r * 0.6),
                   (cx + (dx + 0.3) * r, cy + r * 2.3), (cx + (dx + 0.15) * r, cy + r * 2.0),
                   (cx + dx * r, cy + r * 2.3)], fill=col)
    for i in range(16):
        a = i * math.pi / 8
        d.ellipse([cx + math.cos(a) * r * 0.85 - r * 0.3, cy + math.sin(a) * r * 0.85 - r * 0.3,
                   cx + math.cos(a) * r * 0.85 + r * 0.3, cy + math.sin(a) * r * 0.85 + r * 0.3], fill=col)
    d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], fill=(255, 255, 255))
    f = font(int(r * 0.36))
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - r * 0.32), txt, font=f, fill=INK)
    f2 = font(int(r * 0.25))
    tw = d.textlength(sub, font=f2)
    d.text((cx - tw / 2, cy + r * 0.12), sub, font=f2, fill=(134, 142, 150))


def ribbons_wall(path):
    W, H = 1920, 1080
    im = Image.new("RGB", (W, H), (255, 236, 210))
    d = ImageDraw.Draw(im)
    items = [((300, 300), (77, 171, 247), "YOU", "TRIED!"), ((800, 280), (255, 212, 59), "8TH", "OF 8"),
             ((1320, 300), (240, 101, 149), "PARTI-", "CIPANT"), ((1720, 330), (81, 207, 102), "NICE", "EFFORT"),
             ((540, 700), (151, 117, 250), "MOST", "PRESENT"), ((1080, 690), (255, 146, 43), "LAST", "PLACE"),
             ((1560, 720), (34, 184, 207), "SHOWED", "UP")]
    for (cx, cy), col, a, b in items:
        ribbon(d, cx, cy, 150, col, a, b)
    im.save(path)


def race_board(path):
    im, d = tv_frame(bg=(20, 24, 33))
    W, H = im.size
    d.rectangle([0, 0, W, 190], fill=(224, 49, 49))
    d.text((60, 30), "100 M FINAL - RESULTS", font=font(120), fill=(255, 255, 255))
    rows = [("1", "SPEEDY SUE", "STILL RUNNING", (255, 212, 59)), ("2", "KEVIN", "12.4 s", (255, 255, 255)),
            ("3", "GARY", "15.1 s", (255, 255, 255)), ("4", "GRANDPA JOE", "2 DAYS", (255, 255, 255))]
    y = 250
    for n, nm, t, col in rows:
        d.text((70, y), n, font=font(96), fill=col)
        d.text((200, y), nm, font=font(96), fill=col)
        tw = d.textlength(t, font=font(96))
        d.text((W - 70 - tw, y), t, font=font(96), fill=col)
        y += 200
    im.save(path)


def game_screen(path):
    im, d = tv_frame(bg=(36, 18, 66))
    W, H = im.size
    for i in range(0, W, 120):
        d.line([(i, H * 0.55), (W / 2 + (i - W / 2) * 3, H)], fill=(170, 60, 255), width=5)
    d.rectangle([0, int(H * 0.55), W, int(H * 0.555)], fill=(170, 60, 255))
    cx, cy = W // 2, 470
    d.polygon([(cx - 300, cy + 250), (cx, cy - 260), (cx + 300, cy + 250)], fill=(250, 82, 82))
    for ex in (cx - 90, cx + 90):
        d.ellipse([ex - 50, cy - 20, ex + 50, cy + 80], fill=(255, 255, 255))
        d.ellipse([ex - 18, cy + 15, ex + 18, cy + 60], fill=INK)
    d.rectangle([cx - 120, cy + 140, cx + 120, cy + 170], fill=INK)
    d.text((60, 40), "FINAL BOSS", font=font(90), fill=(255, 255, 255))
    d.rectangle([60, 150, 900, 200], fill=(73, 80, 87))
    d.rectangle([60, 150, 160, 200], fill=(64, 192, 87))
    d.rectangle([W - 560, 40, W - 60, 140], fill=(255, 212, 59))
    d.text((W - 530, 50), "GRAND FINAL", font=font(70), fill=INK)
    d.text((60, H - 150), "PLAYER 1: GAMER GUS", font=font(80), fill=(255, 255, 255))
    im.save(path)


def bowling_board(path, win=False):
    im, d = tv_frame(bg=(25, 23, 60))
    W, H = im.size
    d.rectangle([0, 0, W, 170], fill=PURPLE)
    title = "TEAM HUSS WINS!" if win else "BOWLING FINALS"
    tw = d.textlength(title, font=font(120))
    d.text(((W - tw) / 2, 22), title, font=font(120), fill=(255, 255, 255))
    if win:
        rows = [("THE HUSSER", "300"), ("MOM", "298"), ("STRONG STEVE", "290"), ("SPEEDY SUE", "289"),
                ("GAMER GUS", "287"), ("RUBY", "3")]
    else:
        rows = [("THE HUSSER", "300"), ("MOM", "298"), ("STRONG STEVE", "290"), ("SPEEDY SUE", "289"),
                ("GAMER GUS", "287"), ("???", "-")]
    y = 200
    for nm, sc in rows:
        col = (255, 212, 59) if nm in ("RUBY", "???") else (255, 255, 255)
        d.text((80, y), nm, font=font(100), fill=col)
        tw = d.textlength(sc, font=font(100))
        d.text((W - 80 - tw, y), sc, font=font(100), fill=col)
        y += 140
    im.save(path)


def bowling_banner(path):
    W, H = 1600, 400
    im = Image.new("RGB", (W, H), (25, 23, 60))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, W - 20, H - 20], 60, outline=(255, 92, 210), width=24)
    ctext(d, W, 70, "HUSS LANES", 210, (255, 255, 255))
    im.save(path)


def no_huss_small(path, top="NO", mid="HUSSING", sub="", bg=(255, 255, 255)):
    W, H = 900, 600
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 12, H - 12], outline=RED, width=24)
    ctext(d, W, 60, top, 150, RED)
    ctext(d, W, 240, mid, 150, INK)
    if sub:
        ctext(d, W, 440, sub, 64, (134, 142, 150))
    im.save(path)


if __name__ == "__main__":
    poster_nohuss(os.path.join(TEX, "poster_nohuss.png"))
    detective_board(os.path.join(TEX, "detective_board.png"))
    ribbons_wall(os.path.join(TEX, "ribbons_wall.png"))
    race_board(os.path.join(TEX, "race_board.png"))
    game_screen(os.path.join(TEX, "game_boss.png"))
    bowling_board(os.path.join(TEX, "bowl_finals.png"))
    bowling_board(os.path.join(TEX, "bowl_win.png"), win=True)
    bowling_banner(os.path.join(TEX, "bowl_banner.png"))
    no_huss_small(os.path.join(TEX, "sign_nohuss.png"))
    no_huss_small(os.path.join(TEX, "sign_shhh.png"), "SHHH!", "NO HUSSING", "THIS MEANS YOU, GARY")
    no_huss_small(os.path.join(TEX, "sign_gym.png"), "SILENCE", "PLEASE", "NO HUSSING. NO GRUNTING.")
    no_huss_small(os.path.join(TEX, "sign_zone.png"), "HUSS-FREE", "ZONE", "SINCE 2021", bg=(255, 243, 191))
    print("textures6 ok")
