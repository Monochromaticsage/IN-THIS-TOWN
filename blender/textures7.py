"""Textures for video 7 (everybody goes out partying except me): the seam poster, gym signs and banners.
usage: python textures7.py  -> blender/tex/*.png
"""
import os, math, random
from PIL import Image, ImageDraw
from textures5 import TEX, INK, RED, font, ctext

PINK = (255, 60, 172)
CYAN = (66, 232, 255)
GOLD = (252, 196, 25)
NIGHT = (36, 18, 74)
WHITE = (255, 255, 255)


def disco(d, cx, cy, r):
    d.line([(cx, cy - r - 160), (cx, cy - r)], fill=(200, 200, 210), width=10)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(206, 212, 218))
    n = 9
    for i in range(n):
        for j in range(n):
            x = cx - r + (i + 0.5) * 2 * r / n
            y = cy - r + (j + 0.5) * 2 * r / n
            if (x - cx) ** 2 + (y - cy) ** 2 > (r * 0.95) ** 2:
                continue
            c = random.Random(i * 31 + j).choice([(248, 249, 250), (173, 181, 189), (134, 142, 150), (255, 240, 246)])
            s = r / n * 0.86
            d.rectangle([x - s, y - s, x + s, y + s], fill=c)
    for a in range(0, 360, 30):
        x = cx + math.cos(math.radians(a)) * (r + 60)
        y = cy + math.sin(math.radians(a)) * (r + 60)
        d.line([(cx + math.cos(math.radians(a)) * (r + 20), cy + math.sin(math.radians(a)) * (r + 20)), (x, y)],
               fill=(255, 236, 153), width=10)


def poster_party(path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(140):
        x, y = rnd.randint(40, W - 40), rnd.randint(40, H - 40)
        c = rnd.choice([PINK, CYAN, GOLD, (124, 255, 107), WHITE])
        d.rectangle([x, y, x + rnd.randint(12, 26), y + rnd.randint(6, 12)], fill=c)
    d.rectangle([24, 24, W - 24, H - 24], outline=PINK, width=30)
    d.rectangle([66, 66, W - 66, H - 66], outline=CYAN, width=10)
    disco(d, W // 2, 470, 210)
    y = 800
    for ln, sz, col in (("PARTY", 270, PINK), ("TONIGHT!", 150, WHITE), ("(AND EVERY NIGHT)", 72, CYAN)):
        ctext(d, W, y, ln, sz, col, stroke=6, sfill=(20, 8, 40))
        y += int(sz * 1.18)
    y += 40
    for ln, sz, col in (("POOL PARTY - FOAM PARTY", 56, WHITE), ("DOGS WELCOME", 56, GOLD), ("NO TRAINING ALLOWED", 56, RED)):
        ctext(d, W, y, ln, sz, col)
        y += int(sz * 1.45)
    ctext(d, W, H - 170, "(SNACKS: RUBY)", 52, (173, 181, 189))
    im.save(path)


def board(path, lines, bg=(255, 255, 255), border=RED, W=1920, H=1080):
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=border, width=36)
    tot = sum(int(sz * 1.25) for _, sz, _ in lines)
    y = (H - tot) // 2
    for ln, sz, col in lines:
        ctext(d, W, y, ln, sz, col)
        y += int(sz * 1.25)
    im.save(path)


if __name__ == "__main__":
    poster_party(os.path.join(TEX, "poster_party.png"))
    board(os.path.join(TEX, "sign_days.png"),
          [("DAYS SINCE", 150, INK), ("OUR LAST WIN:", 150, INK), ("2,921", 300, RED)])
    board(os.path.join(TEX, "banner_final.png"),
          [("CHAMPIONSHIP FINAL", 170, WHITE), ("PARTY ANIMALS  vs  GOLDVALE", 120, GOLD)],
          bg=(25, 113, 194), border=GOLD, W=2400, H=900)
    board(os.path.join(TEX, "banner_gold.png"),
          [("GOLDVALE", 230, (33, 37, 41)), ("UNDEFEATED SINCE FOREVER", 110, (33, 37, 41))],
          bg=GOLD, border=(33, 37, 41), W=2400, H=900)
    board(os.path.join(TEX, "sign_oldgym.png"),
          [("OLD GYM", 210, INK), ("CLOSED (MOSTLY)", 120, RED)], bg=(233, 236, 239), border=(134, 142, 150))
    board(os.path.join(TEX, "sign_victory.png"),
          [("VICTORY PARTY", 200, PINK), ("DAY 94", 330, WHITE)], bg=NIGHT, border=CYAN)
    board(os.path.join(TEX, "sign_snacks.png"),
          [("SNACK", 300, INK), ("CAPTAIN", 300, RED)], bg=GOLD, border=RED)
    print("textures7 ok")
