"""Textures for video 5 (the letter S is banned): posters, TV screens, phone recording screen.
usage: python textures5.py  -> blender/tex/*.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
INK = (33, 37, 41)
RED = (224, 49, 49)


def font(sz):
    return ImageFont.truetype(FONT, sz)


def ctext(d, W, y, txt, sz, fill=INK, stroke=0, sfill=(255, 255, 255)):
    f = font(sz)
    while d.textlength(txt, font=f) > W * 0.9:
        sz = int(sz * 0.94)
        f = font(sz)
    tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)


def ban_poster(letter, top, lines, small, path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (255, 243, 191))
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 24, H - 24], outline=RED, width=30)
    ctext(d, W, 110, top, 76)
    cx, cy, r = W // 2, 820, 400
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=RED, width=70)
    f = font(560)
    tw = d.textlength(letter, font=f)
    bb = d.textbbox((0, 0), letter, font=f)
    d.text((cx - tw / 2, cy - (bb[1] + bb[3]) / 2), letter, font=f, fill=INK)
    import math
    a = math.radians(45)
    w = 70
    x0, y0 = cx - (r - 35) * math.cos(a), cy - (r - 35) * math.sin(a)
    x1, y1 = cx + (r - 35) * math.cos(a), cy + (r - 35) * math.sin(a)
    d.line([(x0, y0), (x1, y1)], fill=RED, width=w)
    y = 1290
    for ln, sz, col in lines:
        ctext(d, W, y, ln, sz, col)
        y += int(sz * 1.25)
    ctext(d, W, H - 190, small, 52, (134, 142, 150))
    im.save(path)


def tv_frame(W=1920, H=1080, bg=(28, 126, 214)):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    for i in range(0, H, 8):
        c = tuple(min(255, int(v * (0.85 + 0.15 * i / H))) for v in bg)
        d.line([(0, i), (W, i)], fill=c, width=8)
    return im, d


def tv_robot(path):
    im, d = tv_frame(bg=(22, 54, 120))
    W, H = im.size
    cx, cy = W // 2, 470
    d.rectangle([cx - 260, cy - 230, cx + 260, cy + 230], fill=(173, 181, 189), outline=(73, 80, 87), width=14)
    d.line([(cx, cy - 230), (cx, cy - 330)], fill=(73, 80, 87), width=14)
    d.ellipse([cx - 34, cy - 380, cx + 34, cy - 312], fill=(250, 82, 82))
    for ex in (cx - 120, cx + 120):
        d.ellipse([ex - 70, cy - 120, ex + 70, cy + 20], fill=(255, 255, 255), outline=(33, 37, 41), width=10)
        d.ellipse([ex - 26, cy - 76, ex + 26, cy - 24], fill=(33, 37, 41))
    d.rectangle([cx - 150, cy + 80, cx + 150, cy + 150], fill=(33, 37, 41))
    for x in range(cx - 120, cx + 150, 60):
        d.line([(x, cy + 80), (x, cy + 150)], fill=(173, 181, 189), width=8)
    d.rounded_rectangle([cx + 330, 170, cx + 760, 380], 40, fill=(255, 255, 255), outline=(33, 37, 41), width=10)
    d.polygon([(cx + 360, 330), (cx + 290, 420), (cx + 430, 360)], fill=(255, 255, 255))
    f = font(130)
    d.text((cx + 395, 195), "BEEP.", font=f, fill=INK)
    d.rectangle([0, H - 250, W, H - 120], fill=(224, 49, 49))
    d.text((60, H - 235), "MAYOR'S ADDRESS", font=font(96), fill=(255, 255, 255))
    d.rectangle([0, H - 120, W, H], fill=(255, 255, 255))
    d.text((60, H - 105), "THE MAYOR IT BUTHY  *  HE THENDTH HITH ROBOT  *  BEEP", font=font(70), fill=INK)
    d.rectangle([W - 260, 40, W - 40, 130], fill=(224, 49, 49))
    d.text((W - 230, 46), "LIVE", font=font(76), fill=(255, 255, 255))
    im.save(path)


def mayor_face(im, cx, cy, s, expr="nervous"):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([cx - s, cy - s * 0.92, cx + s, cy + s * 0.92], int(s * 0.25), fill=(242, 196, 155))
    d.rounded_rectangle([cx - s * 1.05, cy - s * 0.98, cx + s * 1.05, cy - s * 0.55], int(s * 0.2), fill=(173, 181, 189))
    d.rounded_rectangle([cx - s * 1.05, cy - s * 0.98, cx + s * 1.05, cy - s * 0.78], int(s * 0.15), fill=(242, 196, 155))
    fc = Image.open(os.path.join(TEX, f"face_{expr}.png")).convert("RGBA").resize((int(s * 2), int(s * 2)))
    im.paste(fc, (int(cx - s), int(cy - s)), fc)
    d.rectangle([cx - s * 0.8, cy + s * 0.92, cx + s * 0.8, cy + s * 1.6], fill=(43, 47, 58))
    d.polygon([(cx - s * 0.12, cy + s * 0.95), (cx + s * 0.12, cy + s * 0.95), (cx, cy + s * 1.5)], fill=(224, 49, 49))


def tv_mayor(path):
    im, d = tv_frame(bg=(33, 37, 41))
    W, H = im.size
    mayor_face(im, 700, 470, 230, "nervous")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([1040, 170, 1840, 520], 50, fill=(255, 255, 255), outline=INK, width=10)
    d.polygon([(1080, 420), (960, 520), (1140, 470)], fill=(255, 255, 255))
    d.text((1090, 230), "THUPER", font=font(120), fill=INK)
    d.text((1090, 360), "THPAGHETTI", font=font(110), fill=INK)
    d.rectangle([0, H - 260, W, H - 120], fill=(224, 49, 49))
    d.text((50, H - 248), "BREAKING: MAYOR CAN'T SAY S!", font=font(100), fill=(255, 255, 255))
    d.rectangle([0, H - 120, W, H], fill=(255, 212, 59))
    d.text((50, H - 105), "SECRET VIDEO  *  CITY HALL  *  THIXTY THIX THAUTHAGETH", font=font(70), fill=INK)
    d.rectangle([40, 40, 470, 130], fill=(224, 49, 49))
    d.text((66, 46), "BREAKING", font=font(70), fill=(255, 255, 255))
    im.save(path)


def phone_rec(path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (20, 20, 24))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 220, W, 1560], fill=(120, 30, 40))
    for x in range(0, W, 90):
        d.rectangle([x, 220, x + 45, 1560], fill=(150, 40, 52))
    d.rounded_rectangle([600, 420, 980, 1200], 30, fill=(200, 230, 255), outline=(250, 200, 80), width=24)
    mayor_face(im, 790, 720, 130, "determined")
    mayor_face(im, 380, 760, 170, "determined")
    d = ImageDraw.Draw(im)
    d.ellipse([60, 80, 120, 140], fill=(250, 82, 82))
    d.text((140, 70), "REC 00:42", font=font(70), fill=(255, 255, 255))
    d.rounded_rectangle([80, 1300, 1000, 1500], 40, fill=(255, 255, 255))
    d.text((110, 1345), "THUPER THPAGHETTI", font=font(72), fill=INK)
    d.ellipse([W // 2 - 90, 1640, W // 2 + 90, 1820], outline=(255, 255, 255), width=14)
    d.rounded_rectangle([W // 2 - 50, 1680, W // 2 + 50, 1780], 16, fill=(250, 82, 82))
    im.save(path)


if __name__ == "__main__":
    ban_poster("S", "BY ORDER OF THE MAYOR",
               [("THE LETTER S", 120, INK), ("IS BANNED", 150, RED), ("VIOLATORS GO TO JAIL", 64, INK)],
               "(THAY \"TH\" INTHTEAD!)", os.path.join(TEX, "poster_nos.png"))
    ban_poster("P", "STARTING TOMORROW",
               [("THE LETTER P", 120, INK), ("IS BANNED", 150, RED), ("BY ORDER OF THE MAYOR", 64, INK)],
               "(THANK YOU FOR YOUR FATIENCE)", os.path.join(TEX, "poster_nop.png"))
    tv_robot(os.path.join(TEX, "tv_robot.png"))
    tv_mayor(os.path.join(TEX, "tv_mayor.png"))
    phone_rec(os.path.join(TEX, "phone_rec.png"))
    print("textures5 ok")
