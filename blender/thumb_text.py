"""Add the thumbnail look + bold text.
usage: python thumb_text.py raw.png out.jpg '<json lines>' [arrow x0,y0,x1,y1]
lines: [[text, size, "#hex", y], ...]  (centered, black outline)
"""
import sys, json, math
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
raw, out, lines = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
im = Image.open(raw).convert("RGB")
W, H = im.size
glow = im.filter(ImageFilter.GaussianBlur(14 * W / 576))
im = Image.blend(im, Image.eval(glow, lambda v: v), 0.0)
im = Image.composite(im, im, Image.new("L", im.size, 255))
im = ImageEnhance.Color(im).enhance(1.3)
im = ImageEnhance.Contrast(im).enhance(1.1)
d = ImageDraw.Draw(im)

if len(sys.argv) > 4:
    x0, y0, x1, y1 = [float(v) for v in sys.argv[4].split(",")]
    ang = math.atan2(y1 - y0, x1 - x0)
    wdt, head = 34, 95
    bx, by = x1 - math.cos(ang) * head, y1 - math.sin(ang) * head
    nx, ny = -math.sin(ang), math.cos(ang)
    shaft = [(x0 + nx * wdt / 2, y0 + ny * wdt / 2), (bx + nx * wdt / 2, by + ny * wdt / 2),
             (bx + nx * head * 0.62, by + ny * head * 0.62), (x1, y1),
             (bx - nx * head * 0.62, by - ny * head * 0.62), (bx - nx * wdt / 2, by - ny * wdt / 2),
             (x0 - nx * wdt / 2, y0 - ny * wdt / 2)]
    d.polygon(shaft, fill="#ff2020", outline="#000000", width=10)

for txt, size, col, y in lines:
    f = ImageFont.truetype(FONT, int(size))
    tw = d.textlength(txt, font=f)
    while tw > W * 0.94:
        size *= 0.95
        f = ImageFont.truetype(FONT, int(size))
        tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, y), txt, font=f, fill=col, stroke_width=max(6, int(size * 0.09)), stroke_fill="#000000")
im.save(out, quality=93)
print("wrote", out, im.size)
