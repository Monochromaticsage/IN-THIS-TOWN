"""contact.py <stills_dir> <out.jpg> [ids...] : grid of the latest still per shot"""
import sys, os, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
ids = sys.argv[3:] or sorted({os.path.basename(p).split("_")[0] for p in glob.glob(os.path.join(d, "*.png"))})
ims = []
for s in ids:
    ps = sorted(glob.glob(os.path.join(d, f"{s}_*.png")), key=os.path.getmtime)
    if not ps:
        continue
    im = Image.open(ps[-1]).convert("RGB").resize((216, 384))
    ImageDraw.Draw(im).text((5, 5), s, fill=(255, 255, 0))
    ims.append(im)
cols = min(7, len(ims)); rows = (len(ims) + cols - 1) // cols
sh = Image.new("RGB", (cols * 216, rows * 384))
for i, im in enumerate(ims):
    sh.paste(im, ((i % cols) * 216, (i // cols) * 384))
sh.save(out, quality=85)
print(len(ims))
