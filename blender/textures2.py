"""Procedural textures for the soccer / video-game story (no real game logos or art).
usage: python textures2.py   -> writes tex/game_bg.png, tex/game_car.png, tex/letter.png
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def font(p, s):
    return ImageFont.truetype(p, s)


def game_bg():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    hz = 430
    top, mid = (92, 40, 160), (255, 120, 80)
    for y in range(hz):
        t = y / hz
        c = tuple(int(top[i] + (mid[i] - top[i]) * t ** 1.3) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    d.ellipse([W / 2 - 120, hz - 170, W / 2 + 120, hz + 70], fill=(255, 214, 90))
    rnd = random.Random(4)
    x = 0
    while x < W:                                  # skyline
        bw = rnd.randint(40, 110); bh = rnd.randint(60, 230)
        d.rectangle([x, hz - bh, x + bw, hz], fill=(70, 30, 110))
        for wy in range(hz - bh + 12, hz - 10, 22):
            for wx in range(x + 8, x + bw - 8, 18):
                if rnd.random() < 0.35:
                    d.rectangle([wx, wy, wx + 7, wy + 10], fill=(255, 200, 120))
        x += bw + rnd.randint(0, 12)
    d.rectangle([0, hz, W, H], fill=(60, 150, 90))   # grass
    d.polygon([(W / 2 - 40, hz), (W / 2 + 40, hz), (W + 260, H), (-260, H)], fill=(58, 58, 66))
    for k in range(9):                               # centre dashes (perspective)
        t0, t1 = (k / 9) ** 2, ((k + 0.45) / 9) ** 2
        y0, y1 = hz + (H - hz) * t0, hz + (H - hz) * t1
        w0, w1 = 3 + 22 * t0, 3 + 22 * t1
        d.polygon([(W / 2 - w0, y0), (W / 2 + w0, y0), (W / 2 + w1, y1), (W / 2 - w1, y1)], fill=(255, 210, 60))
    for side in (-1, 1):                             # palm trees
        for k, (px, s) in enumerate(((0.12, 1.0), (0.27, 0.7), (0.37, 0.5))):
            bx = W / 2 + side * (W * (0.5 - px)) * (1 if side > 0 else 1)
            bx = W * px if side < 0 else W * (1 - px)
            by = hz + (1 - s) * 40 + 120 * s
            d.line([(bx, by), (bx + side * 18 * s, by - 300 * s)], fill=(40, 20, 60), width=int(16 * s))
            cx, cy = bx + side * 18 * s, by - 300 * s
            for a in range(0, 360, 45):
                r = math.radians(a)
                d.line([(cx, cy), (cx + math.cos(r) * 110 * s, cy + math.sin(r) * 45 * s + 30 * s)], fill=(40, 20, 60), width=int(14 * s))
    # HUD: minimap, money, stars, health
    d.ellipse([40, H - 250, 250, H - 40], fill=(30, 40, 50), outline=(255, 255, 255), width=6)
    d.line([(60, H - 145), (230, H - 145)], fill=(160, 160, 170), width=10)
    d.line([(145, H - 230), (145, H - 60)], fill=(160, 160, 170), width=10)
    d.polygon([(145, H - 160), (133, H - 132), (157, H - 132)], fill=(255, 255, 255))
    d.rectangle([40, H - 30, 250, H - 16], fill=(80, 200, 90))
    f = font(BLACK, 64)
    d.text((W - 40, 40), "$1,250,000", font=f, fill=(120, 230, 120), anchor="ra", stroke_width=6, stroke_fill=(0, 0, 0))
    for k in range(5):
        cx, cy = W - 70 - k * 62, 150
        pts = [(cx + math.cos(math.radians(-90 + i * 36)) * (26 if i % 2 == 0 else 11),
                cy + math.sin(math.radians(-90 + i * 36)) * (26 if i % 2 == 0 else 11)) for i in range(10)]
        d.polygon(pts, fill=(255, 255, 255) if k < 2 else (60, 60, 60), outline=(0, 0, 0))
    im.save(os.path.join(TEX, "game_bg.png"))


def game_car():
    W, H = 600, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([60, 300, 540, 370], fill=(0, 0, 0, 110))                       # shadow
    d.rounded_rectangle([70, 250, 170, 350], 18, fill=(25, 25, 28, 255))      # wheels
    d.rounded_rectangle([430, 250, 530, 350], 18, fill=(25, 25, 28, 255))
    d.rounded_rectangle([40, 150, 560, 320], 50, fill=(230, 40, 50, 255))     # body
    d.polygon([(150, 160), (450, 160), (400, 70), (200, 70)], fill=(200, 30, 45, 255))  # cabin
    d.polygon([(175, 155), (425, 155), (385, 85), (215, 85)], fill=(40, 50, 80, 255))   # rear glass
    d.rectangle([30, 120, 570, 140], fill=(30, 30, 35, 255))                  # spoiler
    d.rectangle([90, 140, 110, 165], fill=(30, 30, 35, 255)); d.rectangle([490, 140, 510, 165], fill=(30, 30, 35, 255))
    d.rounded_rectangle([65, 195, 205, 235], 14, fill=(255, 60, 60, 255))     # tail lights
    d.rounded_rectangle([395, 195, 535, 235], 14, fill=(255, 60, 60, 255))
    d.rounded_rectangle([240, 250, 360, 285], 6, fill=(250, 250, 250, 255))   # plate
    d.text((300, 268), "RUBY", font=font(BLACK, 26), fill=(20, 20, 20, 255), anchor="mm")
    glow = im.filter(ImageFilter.GaussianBlur(2))
    im = Image.alpha_composite(glow, im)
    im.save(os.path.join(TEX, "game_car.png"))


def letter():
    W, H = 900, 1200
    im = Image.new("RGB", (W, H), (252, 244, 222))
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 24, H - 24], outline=(200, 170, 120), width=8)
    d.text((W / 2, 150), "CHALLENGE!", font=font(BLACK, 120), fill=(220, 40, 40), anchor="mm")
    d.text((W / 2, 300), "SOCCER MATCH", font=font(BLACK, 70), fill=(40, 40, 50), anchor="mm")
    d.text((W / 2, 470), "5 vs 5", font=font(BLACK, 200), fill=(30, 100, 220), anchor="mm")
    lines = ["THE LOSING TOWN", "DELETES THEIR", "GAME. FOREVER."]
    for i, ln in enumerate(lines):
        d.text((W / 2, 690 + i * 92), ln, font=font(BLACK, 76), fill=(40, 40, 50), anchor="mm")
    d.text((W / 2, 1010), "- The Town Next Door", font=font(BOLD, 48), fill=(90, 80, 70), anchor="mm")
    d.ellipse([80, H - 190, 210, H - 60], fill=(190, 30, 40))
    d.ellipse([102, H - 168, 188, H - 82], outline=(140, 20, 30), width=6)
    im.save(os.path.join(TEX, "letter.png"))


if __name__ == "__main__":
    game_bg(); game_car(); letter()
    print("ok")
