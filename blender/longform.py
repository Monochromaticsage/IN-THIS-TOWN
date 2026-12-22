"""Long-form compilations: merge the 7 vertical 'In this town' shorts into two 16:9 videos.
usage: python longform.py [part1|part2|mix1|mix2|mix3|all|mixes] [--test SECONDS] [--thumbs]
  -> out/longform/in_this_town_long_part1.mp4 / _part2.mp4, chapters_part*.txt, thumbnail_long_part*.jpg

Each episode: the vertical video sits in the middle of a 1920x1080 frame over a blurred, darkened copy of
itself, with the episode name on the left and the series name on the right. The loop videos end mid-sentence
("So, once again,"), so each one gets the first line of its own video appended ("...in this town, ...") and
then fades out. Every episode gets a short title card with a whoosh, the audio of each episode is brought
to the same loudness (-14 LUFS), and each part ends with a 10 s outro that leaves room for YouTube's
end-screen elements.
"""
import os, sys, json, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LF = os.path.join(OUT, "longform")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
W, H = 1920, 1080
FG_W = 608                       # 1080x1920 scaled to 1080 tall
FG_X = (W - FG_W) // 2
TARGET_LUFS = -14.0
CARD = 2.4
OUTRO = 10.0
WHOOSH = os.path.join(OUT, "neck", "sfx_whoosh.mp3")
YELLOW = (255, 212, 59)
WHITE = (255, 255, 255)
PINK = (255, 93, 143)

# tail = seconds of the video's own opening appended after its end (finishes the looping sentence);
# each stays inside the first shot (before its cut) and ends after the last word of the first line.
EPS = [
    dict(n=1, src="neck/in_this_town_neck_FULL.mp4", tail=0.0,
         title='Saying "NO" Makes Your Neck Grow', thumb="neck/thumb_raw.png"),
    dict(n=2, src="gta/in_this_town_gta_LOOP.mp4", tail=4.95,
         title="Everyone Plays GTA 6... Except Me", thumb="gta/thumb_raw.png"),
    dict(n=3, src="luck/in_this_town_luck_LOOP.mp4", tail=2.70,
         title="You Get Paid For Being Unlucky", thumb="luck/thumb_raw.png"),
    dict(n=4, src="ctrl/in_this_town_control_LOOP.mp4", tail=2.49,
         title="YOU Control Everything", thumb="ctrl/thumb_raw.png"),
    dict(n=5, src="snake/in_this_town_letter_S_LOOP.mp4", tail=2.33,
         title="The Letter S Is Banned", thumb="snake/thumb_raw.png"),
    dict(n=6, src="huss/in_this_town_huss_LOOP.mp4", tail=2.73,
         title='Saying "Huss" Is Forbidden', thumb="huss/thumb_raw.png"),
    dict(n=7, src="party/in_this_town_party_LOOP.mp4", tail=3.90,
         title="Everybody Goes Out Partying... Except Me", thumb="party/thumb_raw.png"),
]
PARTS = {
    "part1": dict(eps=[1, 2, 3, 4], next="NEXT: PART 2", thumb_line="EVERYTHING IS WEIRD", badge="PART 1",
                  outro_bg=("ctrl/in_this_town_control_LOOP.mp4", 20.0)),
    "part2": dict(eps=[5, 6, 7], next="WATCH PART 1", thumb_line="IT GETS WEIRDER", badge="PART 2",
                  outro_bg=("party/in_this_town_party_LOOP.mp4", 96.0)),
    # three more long videos, each a different mix of four stories (numbered STORY 1-4 inside each video),
    # each with its own colours and a 3 s opening hook made from its thumbnail
    "mix1": dict(eps=[5, 1, 3, 6], label="STORY", next="WATCH MORE", thumb_line="WEIRDEST RULES EVER",
                 badge="4 STORIES", intro=True, accent=PINK, bar=YELLOW, thumb_color=YELLOW,
                 badge_color=(224, 49, 49), outro_bg=("snake/in_this_town_letter_S_LOOP.mp4", 30.0)),
    "mix2": dict(eps=[2, 4, 6, 7], label="STORY", next="WATCH MORE", thumb_line="RUBY VS THE WHOLE TOWN",
                 badge="4 STORIES", intro=True, accent=(66, 232, 255), bar=PINK, thumb_color=(66, 232, 255),
                 badge_color=(124, 58, 237), outro_bg=("gta/in_this_town_gta_LOOP.mp4", 40.0)),
    "mix3": dict(eps=[7, 5, 4, 3], label="STORY", next="WATCH MORE", thumb_line="WOULD YOU SURVIVE?",
                 badge="4 STORIES", intro=True, accent=(124, 255, 107), bar=(66, 232, 255),
                 thumb_color=(124, 255, 107), badge_color=(47, 158, 68),
                 outro_bg=("luck/in_this_town_luck_LOOP.mp4", 50.0)),
    # the whole first season in one video, episodes 1-7 in order
    "all7": dict(eps=[1, 2, 3, 4, 5, 6, 7], next="WATCH MORE", thumb_line="ALL 7 STORIES", badge="SEASON 1",
                 intro=True, accent=YELLOW, bar=PINK, thumb_color=YELLOW, badge_color=(224, 49, 49),
                 outro_bg=("huss/in_this_town_huss_LOOP.mp4", 60.0)),
}
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "24",
       "-video_track_timescale", "12288", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit("ffmpeg failed: " + " ".join(cmd[:6]))
    return r


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def font(sz):
    return ImageFont.truetype(FONT, int(sz))


def wrap(d, txt, sz, maxw):
    f = font(sz)
    lines, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines, f


def draw_center(d, cx, y, txt, sz, fill, maxw, stroke=0, gap=1.12):
    lines, f = wrap(d, txt, sz, maxw)
    while max(d.textlength(l, font=f) for l in lines) > maxw:
        sz *= 0.94
        lines, f = wrap(d, txt, sz, maxw)
    if len(lines) > 1:   # balance the lines so no single word is left alone on the last one
        w = maxw
        while w > 100:
            l2, _ = wrap(d, txt, sz, w - 10)
            if len(l2) > len(lines) or max(d.textlength(l, font=f) for l in l2) > w - 10:
                break
            w -= 10
            lines = l2
    for l in lines:
        d.text((cx - d.textlength(l, font=f) / 2, y), l, font=f, fill=fill,
               stroke_width=stroke, stroke_fill=(0, 0, 0))
        y += int(sz * gap)
    return y


def one_line(d, cx, y, txt, sz, fill, maxw, stroke):
    f = font(sz)
    while d.textlength(txt, font=f) > maxw:
        sz *= 0.95
        f = font(sz)
    d.text((cx - d.textlength(txt, font=f) / 2, y), txt, font=f, fill=fill,
           stroke_width=stroke, stroke_fill=(0, 0, 0))


def grab(src, t, png):
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", src, "-frames:v", "1", png])


def blur_bg(png, dark=0.5):
    im = Image.open(png).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(28))
    im = ImageEnhance.Color(im).enhance(1.25)
    return ImageEnhance.Brightness(im).enhance(dark)


def side_overlay(ep, path, label=None, accent=YELLOW):
    """Transparent 1920x1080 layer: episode name on the left, series name on the right."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = FG_X / 2
    y = draw_center(d, cx, 360, label or f"EPISODE {ep['n']}", 66, accent, 540, stroke=5)
    y = draw_center(d, cx, y + 28, "In this town,", 46, WHITE, 540, stroke=4)
    draw_center(d, cx, y + 6, ep["title"].replace("...", "…"), 54, WHITE, 580, stroke=5)
    cx = FG_X + FG_W + (W - FG_X - FG_W) / 2
    y = 330
    for word in ("IN", "THIS", "TOWN…"):
        y = draw_center(d, cx, y, word, 120, WHITE, 560, stroke=7, gap=1.08)
    draw_center(d, cx, y + 24, "a 3D animated story", 40, accent, 560, stroke=4)
    im.save(path)


def card_png(ep, frame_png, path, label=None, accent=YELLOW, bar=PINK):
    im = blur_bg(frame_png, 0.42)
    d = ImageDraw.Draw(im)
    y = draw_center(d, W / 2, 300, label or f"EPISODE {ep['n']}", 120, accent, 1500, stroke=8)
    d.rectangle([W / 2 - 160, y + 22, W / 2 + 160, y + 32], fill=bar)
    y = draw_center(d, W / 2, y + 70, "IN THIS TOWN…", 78, WHITE, 1600, stroke=6)
    draw_center(d, W / 2, y + 16, ep["title"].replace("...", "…"), 112, WHITE, 1640, stroke=8)
    im.save(path)


def outro_png(part, frame_png, path):
    im = blur_bg(frame_png, 0.4)
    d = ImageDraw.Draw(im)
    draw_center(d, W / 2, 110, "THANKS FOR WATCHING!", 118, YELLOW, 1700, stroke=8)
    draw_center(d, W / 2, 270, "Which town would you survive in? Tell me in the comments!", 50, WHITE, 1600, stroke=4)
    # room for YouTube end-screen elements: a subscribe circle (left) and a video box (right)
    lx, ly, r = 560, 640, 150
    d.ellipse([lx - r, ly - r, lx + r, ly + r], outline=WHITE, width=8)
    draw_center(d, lx, ly + r + 30, "SUBSCRIBE", 58, WHITE, 600, stroke=5)
    bx0, by0, bx1, by1 = 940, 470, 1540, 808
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([bx0, by0, bx1, by1], fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    acc = PARTS[part].get("accent", YELLOW)
    d.rectangle([bx0, by0, bx1, by1], outline=acc, width=8)
    draw_center(d, (bx0 + bx1) / 2, by1 + 30, PARTS[part]["next"] + " →", 58, acc, 800, stroke=5)
    im.save(path)


def intro_video(part, out, dur=3.0):
    """Opening hook: the compilation's own thumbnail, slowly zooming in, with a whoosh."""
    thumb = os.path.join(LF, f"thumbnail_long_{part}.jpg")
    fr = int(dur * 24)
    fc = (f"[0:v]scale=3840:2160,zoompan=z='1+0.07*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={fr}:s=1920x1080:fps=24,format=yuv420p,fade=t=out:st={dur - 0.3:.3f}:d=0.3[v];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-3dB,apad,atrim=0:{dur:.3f}[a]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", thumb, "-i", WHOOSH, "-filter_complex", fc,
         "-map", "[v]", "-map", "[a]", "-t", f"{dur}"] + ENC + [out])


def still_video(png, out, dur, audio=None, music=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "24", "-t", f"{dur}", "-i", png]
    fv = f"[0:v]format=yuv420p,fade=t=in:st=0:d=0.25,fade=t=out:st={dur - 0.3:.3f}:d=0.3[v]"
    if audio:
        cmd += ["-i", audio]
        fa = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-3dB,apad,"
              f"atrim=0:{dur:.3f}[a]")
    elif music:
        cmd += ["-ss", str(music[1]), "-i", music[0]]
        fa = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={music[2]}dB,atrim=0:{dur:.3f},"
              f"afade=t=in:st=0:d=0.6,afade=t=out:st={dur - 2.0:.3f}:d=2.0,apad,atrim=0:{dur:.3f}[a]")
    cmd += ["-filter_complex", fv + ";" + fa, "-map", "[v]", "-map", "[a]", "-t", f"{dur}"] + ENC + [out]
    run(cmd)


def episode_video(ep, out, test=None, tag="", label=None, accent=YELLOW):
    src = os.path.join(OUT, ep["src"])
    tail = ep["tail"]
    T = duration(src) + tail
    gain = TARGET_LUFS - lufs(src)
    side = os.path.join(LF, f"side_ep{ep['n']}{tag}.png")
    side_overlay(ep, side, label, accent)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", src]
    if tail:
        cmd += ["-t", f"{tail}", "-i", src]
        f0 = "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v0][a0];"
        k = 2
    else:
        f0 = "[0:v]null[v0];[0:a]anull[a0];"
        k = 1
    cmd += ["-i", side]
    fo = 0.6 if not tail else 0.3
    fc = (f0 +
          "[v0]split[x][y];"
          "[x]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=sigma=9,"
          "eq=brightness=-0.17:saturation=1.25,scale=1920:1080[bg];"
          f"[y]scale={FG_W}:1080:flags=lanczos[fg];"
          f"[bg][fg]overlay={FG_X}:0[c];"
          f"[c][{k}:v]overlay=0:0,fade=t=in:st=0:d=0.2,fade=t=out:st={T - fo:.3f}:d={fo},format=yuv420p[v];"
          f"[a0]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain:.2f}dB,"
          "alimiter=limit=0.84:level=false,"
          f"afade=t=in:st=0:d=0.04,afade=t=out:st={T - fo:.3f}:d={fo}[a]")
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]"]
    if test:
        cmd += ["-t", str(test)]
    run(cmd + ENC + [out])
    print(f"  ep{ep['n']}: {T:.2f}s gain {gain:+.1f} dB")


def build(part, test=None):
    os.makedirs(LF, exist_ok=True)
    P = PARTS[part]
    acc, bar = P.get("accent", YELLOW), P.get("bar", PINK)
    segs, chapters, t = [], [], 0.0
    if P.get("intro"):
        thumbnail(part)
        imp4 = os.path.join(LF, f"seg_{part}_intro.mp4")
        intro_video(part, imp4)
        segs.append(imp4)
        t += duration(imp4)
    for i, n in enumerate(P["eps"]):
        ep = EPS[n - 1]
        num = i + 1 if P.get("label") == "STORY" else n
        label = f"{P.get('label', 'EPISODE')} {num}"
        src = os.path.join(OUT, ep["src"])
        fr = os.path.join(LF, f"frame_ep{n}.png")
        grab(src, 6.0, fr)
        cpng = os.path.join(LF, f"card_{part}_{i + 1}.png")
        card_png(ep, fr, cpng, label, acc, bar)
        cmp4 = os.path.join(LF, f"seg_{part}_card{i + 1}.mp4")
        still_video(cpng, cmp4, CARD, audio=WHOOSH)
        emp4 = os.path.join(LF, f"seg_{part}_ep{i + 1}.mp4")
        episode_video(ep, emp4, test, tag=f"_{part}", label=label, accent=acc)
        chapters.append((0.0 if i == 0 else t, f"{label.title()}: In This Town, {ep['title'].replace('...', '…')}"))
        for s in (cmp4, emp4):
            segs.append(s)
            t += duration(s)
    obg, ot = P["outro_bg"]
    fr = os.path.join(LF, f"frame_outro_{part}.png")
    grab(os.path.join(OUT, obg), ot, fr)
    opng = os.path.join(LF, f"outro_{part}.png")
    outro_png(part, fr, opng)
    omp4 = os.path.join(LF, f"seg_outro_{part}.mp4")
    still_video(opng, omp4, OUTRO, music=(os.path.join(OUT, "party", "music_full.mp3"), 0.0, -9))
    segs.append(omp4)
    t += duration(omp4)
    lst = os.path.join(LF, f"concat_{part}.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{s}'\n" for s in segs)
    out = os.path.join(LF, f"in_this_town_long_{part}{'_TEST' if test else ''}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
         "-movflags", "+faststart", out])
    with open(os.path.join(LF, f"chapters_{part}.txt"), "w") as f:
        for c0, name in chapters:
            f.write(f"{int(c0 // 60)}:{int(c0 % 60):02d} {name}\n")
    print("wrote", out, f"{duration(out):.2f}s")
    print(open(os.path.join(LF, f"chapters_{part}.txt")).read())


def thumbnail(part):
    """1280x720: one vertical panel per episode, series name on top, hook line at the bottom, PART badge."""
    os.makedirs(LF, exist_ok=True)
    P = PARTS[part]
    TW, TH = 1280, 720
    n = len(P["eps"])
    im = Image.new("RGB", (TW, TH), (0, 0, 0))
    pw = TW / n
    for i, e in enumerate(P["eps"]):
        raw = Image.open(os.path.join(OUT, EPS[e - 1]["thumb"])).convert("RGB")
        sh = 1400 * raw.height / 1920
        s = TH / sh
        need = (int(pw) + 2) / s
        cx = raw.width / 2
        box = (int(cx - need / 2), int(330 * raw.height / 1920), int(cx + need / 2),
               int(330 * raw.height / 1920 + sh))
        p = raw.crop(box).resize((int(pw) + 2, TH), Image.LANCZOS)
        im.paste(p, (int(i * pw), 0))
    im = ImageEnhance.Color(im).enhance(1.3)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    shade = Image.new("L", (1, TH))
    for y in range(TH):
        a = max(0.0, 1 - y / 170) * 150 + max(0.0, (y - (TH - 230)) / 230) * 190
        shade.putpixel((0, y), int(min(255, a)))
    im = Image.composite(Image.new("RGB", (TW, TH), (0, 0, 0)), im, shade.resize((TW, TH)))
    d = ImageDraw.Draw(im)
    for i in range(1, n):
        x = int(i * pw)
        d.rectangle([x - 4, 0, x + 4, TH], fill=(0, 0, 0))
    one_line(d, TW / 2, 18, "IN THIS TOWN…", 104, WHITE, 1200, 9)
    one_line(d, TW / 2, TH - 140, P["thumb_line"], 112, P.get("thumb_color", YELLOW), 1230, 10)
    f = font(58)
    tw = d.textlength(P["badge"], font=f)
    bw, bh = int(tw + 56), 86
    bx, by = TW - bw - 26, 150
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 18, fill=P.get("badge_color", (224, 49, 49)),
                        outline=(0, 0, 0), width=6)
    d.text((bx + (bw - tw) / 2, by + 10), P["badge"], font=f, fill=WHITE)
    out = os.path.join(LF, f"thumbnail_long_{part}.jpg")
    im.save(out, quality=93)
    print("wrote", out)


if __name__ == "__main__":
    which = [a for a in sys.argv[1:] if a in PARTS or a in ("all", "mixes")] or ["all"]
    parts = {"all": ["part1", "part2"], "mixes": ["mix1", "mix2", "mix3"]}.get(which[0], which)
    test = float(sys.argv[sys.argv.index("--test") + 1]) if "--test" in sys.argv else None
    for p in parts:
        if "--thumbs" in sys.argv:
            thumbnail(p)
        else:
            build(p, test)
            thumbnail(p)
