"""Textures for video 8 (one token hidden in ten million chests): the giant downtown screen in each state.
usage: python textures8.py  -> blender/tex/*.png
All screens are 1080x1920 (9:16) so the seam shot can fill the frame with the screen.
"""
import os, math, random
from PIL import Image, ImageDraw
from textures5 import TEX, INK, RED, font, ctext

GOLD = (252, 196, 25)
DGOLD = (201, 139, 0)
NAVY = (16, 24, 64)
CYAN = (99, 230, 255)
WHITE = (255, 255, 255)
WOOD = (156, 94, 44)
DWOOD = (110, 62, 26)
PINK = (255, 93, 143)
GREEN = (64, 192, 87)


def sparkle_bg(d, W, H, seed=8, n=120, cols=(GOLD, CYAN, WHITE)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, r = rnd.randint(30, W - 30), rnd.randint(30, H - 30), rnd.randint(3, 9)
        c = rnd.choice(cols)
        d.polygon([(x, y - r * 2), (x + r * 0.5, y - r * 0.5), (x + r * 2, y), (x + r * 0.5, y + r * 0.5),
                   (x, y + r * 2), (x - r * 0.5, y + r * 0.5), (x - r * 2, y), (x - r * 0.5, y - r * 0.5)], fill=c)


def frame(d, W, H, outer=GOLD, inner=CYAN):
    d.rectangle([22, 22, W - 22, H - 22], outline=outer, width=28)
    d.rectangle([62, 62, W - 62, H - 62], outline=inner, width=8)


def chest_icon(d, cx, cy, w, open_=False, glow=False):
    h = w * 0.62
    x0, x1 = cx - w / 2, cx + w / 2
    if glow:
        for k in range(10, 0, -1):
            rr = w * (0.45 + k * 0.07)
            a = int(18 + k * 6)
            d.ellipse([cx - rr, cy - h * 0.2 - rr * 0.6, cx + rr, cy - h * 0.2 + rr * 0.6], fill=(255, 220, 90 - k * 4))
    d.rectangle([x0, cy, x1, cy + h], fill=WOOD, outline=DWOOD, width=8)
    for fx in (0.18, 0.82):
        d.rectangle([x0 + w * fx - 14, cy, x0 + w * fx + 14, cy + h], fill=GOLD)
    if open_:
        d.polygon([(x0, cy), (x1, cy), (x1 - w * 0.06, cy - h * 0.75), (x0 + w * 0.06, cy - h * 0.75)], fill=DWOOD)
    else:
        d.rounded_rectangle([x0, cy - h * 0.55, x1, cy + 6], 40, fill=WOOD, outline=DWOOD, width=8)
        for fx in (0.18, 0.82):
            d.rectangle([x0 + w * fx - 14, cy - h * 0.55 + 6, x0 + w * fx + 14, cy], fill=GOLD)
    d.rectangle([cx - 34, cy - 30, cx + 34, cy + 50], fill=GOLD, outline=DGOLD, width=5)
    d.ellipse([cx - 9, cy - 4, cx + 9, cy + 14], fill=INK)
    d.rectangle([cx - 4, cy + 10, cx + 4, cy + 30], fill=INK)


def diamond(d, cx, cy, r, col=CYAN):
    d.ellipse([cx - r * 1.45, cy - r * 1.45, cx + r * 1.45, cy + r * 1.45], fill=GOLD, outline=DGOLD, width=10)
    pts = [(cx, cy - r), (cx + r * 0.8, cy - r * 0.25), (cx, cy + r), (cx - r * 0.8, cy - r * 0.25)]
    d.polygon(pts, fill=col)
    d.polygon([(cx, cy - r), (cx + r * 0.8, cy - r * 0.25), (cx, cy - r * 0.25)], fill=(200, 250, 255))
    d.line([(cx - r * 0.8, cy - r * 0.25), (cx + r * 0.8, cy - r * 0.25)], fill=(30, 140, 190), width=6)


def pixel_door(d, x, y, s=6):
    """A tiny pixel-art door (about 12x18 'pixels' of size s) in the corner of the screen."""
    px = ["....######....",
          "..##++++++##..",
          ".#++++++++++#.",
          ".#+########+#.",
          ".#+#......#+#.",
          ".#+#......#+#.",
          ".#+#......#+#.",
          ".#+#....o.#+#.",
          ".#+#......#+#.",
          ".#+#......#+#.",
          ".#+#......#+#.",
          ".#+########+#.",
          ".############."]
    cols = {"#": (60, 36, 16), "+": (160, 100, 50), ".": None, "o": GOLD}
    for j, row in enumerate(px):
        for i, ch in enumerate(row):
            c = cols.get(ch)
            if c is None and ch == ".":
                continue
            if c is None:
                c = (120, 74, 34)
            d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=c)
    # the door panel itself
    for j in range(4, 11):
        for i in range(4, 10):
            d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=(120, 74, 34))
    d.rectangle([x + 8 * s, y + 7 * s, x + 9 * s - 1, y + 8 * s - 1], fill=GOLD)


def base(seed=8):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    sparkle_bg(d, W, H, seed)
    frame(d, W, H)
    return im, d, W, H


def screen_hunt(path):
    im, d, W, H = base(8)
    y = 150
    for ln, sz, col in (("THE GREAT", 120, WHITE), ("CHEST", 250, GOLD), ("HUNT", 250, GOLD)):
        ctext(d, W, y, ln, sz, col, stroke=8, sfill=(10, 12, 40))
        y += int(sz * 1.12)
    chest_icon(d, W / 2, 1060, 520, glow=False)
    y = 1330
    for ln, sz, col in (("10,000,000 CHESTS", 84, WHITE), ("1 DIAMOND TOKEN", 84, CYAN), ("EVERY 10 YEARS", 66, GOLD)):
        ctext(d, W, y, ln, sz, col, stroke=5, sfill=(10, 12, 40))
        y += int(sz * 1.45)
    ctext(d, W, H - 190, "(NO SOCKS, PLEASE)", 46, (173, 181, 189))
    im.save(path)


def screen_num(path, n):
    im, d, W, H = base(10 + n)
    ctext(d, W, 260, "THE HUNT STARTS IN", 80, WHITE, stroke=5, sfill=(10, 12, 40))
    ctext(d, W, 560, str(n), 900, GOLD, stroke=18, sfill=(10, 12, 40))
    im.save(path)


def screen_stats(path, show=3, vals=("5,000,000", "4,000,000", "NOPE")):
    im, d, W, H = base(21)
    ctext(d, W, 150, "LIVE COUNTER", 90, PINK, stroke=6, sfill=(10, 12, 40))
    rows = (("CHESTS OPENED", vals[0], WHITE), ("SOCKS FOUND", vals[1], GOLD), ("DIAMOND TOKEN", vals[2], RED))
    y = 400
    for k, (lab, val, col) in enumerate(rows):
        if k >= show:
            d.rounded_rectangle([90, y - 20, W - 90, y + 380], 40, fill=(22, 30, 76), outline=(40, 60, 120), width=6)
            y += 460
            continue
        d.rounded_rectangle([90, y - 20, W - 90, y + 380], 40, fill=(28, 40, 96), outline=CYAN, width=6)
        ctext(d, W, y + 20, lab, 80, CYAN)
        ctext(d, W, y + (175 if len(val) > 10 else 150), val, 110 if len(val) > 10 else 158 if len(val) > 6 else 150 if len(val) > 4 else 200, col, stroke=6, sfill=(10, 12, 40))
        y += 460
    im.save(path)


def screen_left(path):
    im, d, W, H = base(31)
    ctext(d, W, 260, "CHESTS LEFT:", 130, WHITE, stroke=7, sfill=(10, 12, 40))
    ctext(d, W, 480, "1", 1000, RED, stroke=20, sfill=(10, 12, 40))
    pixel_door(d, 110, H - 250, 9)
    im.save(path)


def screen_winner(path):
    im, d, W, H = base(41)
    rnd = random.Random(5)
    for _ in range(160):
        x, y = rnd.randint(70, W - 70), rnd.randint(70, H - 70)
        d.rectangle([x, y, x + rnd.randint(14, 30), y + rnd.randint(8, 14)], fill=rnd.choice([PINK, GOLD, CYAN, GREEN, WHITE]))
    ctext(d, W, 210, "WINNER!", 230, GOLD, stroke=10, sfill=(10, 12, 40))
    diamond(d, W / 2, 940, 260)
    ctext(d, W, 1350, "RUBY", 320, WHITE, stroke=12, sfill=(10, 12, 40))
    im.save(path)


def homework(path):
    W, H = 900, 1200
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for y in range(160, H, 70):
        d.line([(40, y), (W - 40, y)], fill=(165, 216, 255), width=4)
    d.line([(120, 0), (120, H)], fill=(255, 135, 135), width=5)
    ctext(d, W, 40, "MATH HOMEWORK", 70, INK)
    for i, ln in enumerate(("2 + 2 = 4", "7 x 8 = 56", "100 / 4 = 25", "12 - 5 = 7")):
        d.text((170, 190 + i * 140), ln, font=font(80), fill=(28, 126, 214))
    d.ellipse([W - 330, H - 360, W - 50, H - 80], outline=RED, width=16)
    ctext(d, W + (W - 380), H - 320, "A+", 170, RED)
    im.save(path)


def key_tag(path):
    W, H = 600, 360
    im = Image.new("RGB", (W, H), (255, 236, 153))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], outline=(201, 139, 0), width=14)
    ctext(d, W, 50, "LOST", 110, INK)
    ctext(d, W, 180, "2009", 140, RED)
    im.save(path)


if __name__ == "__main__":
    screen_hunt(os.path.join(TEX, "screen_hunt.png"))
    for n in (3, 2, 1):
        screen_num(os.path.join(TEX, f"screen_{n}.png"), n)
    screen_stats(os.path.join(TEX, "screen_stats.png"))
    for k in (1, 2):
        screen_stats(os.path.join(TEX, f"screen_stats{k}.png"), show=k)
    counts = (("1,204,551", "980,112"), ("2,318,904", "1,870,436"), ("3,507,112", "2,811,905"), ("4,410,298", "3,529,377"))
    for i, (a, b) in enumerate(counts):
        screen_stats(os.path.join(TEX, f"screen_count{i}.png"), vals=(a, b, "SEARCHING..."))
    screen_left(os.path.join(TEX, "screen_left.png"))
    screen_winner(os.path.join(TEX, "screen_winner.png"))
    homework(os.path.join(TEX, "homework_aplus.png"))
    key_tag(os.path.join(TEX, "tag_2009.png"))
    print("textures8 ok")
