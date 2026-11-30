"""Assemble rendered frames + voice + word-by-word captions into a 1080x1920 MP4.
usage: python assemble.py <frames_dir> <timing.json> <voice.mp3> <out.mp4>
"""
import json, sys, subprocess, os

frames, timing, voice, out = sys.argv[1:5]
T = json.load(open(timing))
ass = os.path.splitext(out)[0] + ".ass"


def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


# Yellow word, thick black outline, pop-in scale animation. Positioned ~60% down.
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Inter Black,118,&H0033F0FF,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
W = T["words"]
for i, w in enumerate(W):
    st = w["start"]
    en = W[i + 1]["start"] if i + 1 < len(W) else T["duration"]
    en = min(en, st + 1.2) if i + 1 < len(W) and W[i + 1]["start"] - st > 1.2 else en
    word = w["w"].strip('.,!?;:"').upper() if False else w["w"].strip('.,!?;:"')
    if not word:
        continue
    pop = r"{\pos(540,1180)\fscx70\fscy70\t(0,90,\fscx112\fscy112)\t(90,160,\fscx100\fscy100)}"
    lines.append(f"Dialogue: 0,{ts(st)},{ts(en)},W,,0,0,0,,{pop}{word}")
open(ass, "w").write(hdr + "\n".join(lines) + "\n")

cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", os.path.join(frames, "%05d.png" if len(sorted(os.listdir(frames))[0]) == 9 else "%04d.png"), "-i", voice,
       "-filter_complex", f"[0:v]split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.12,eq=saturation=1.22:contrast=1.08:gamma=0.97,scale=1080:1920:flags=lanczos,ass={ass}:fontsdir=/usr/share/fonts/opentype/inter[v]", "-map", "[v]", "-map", "1:a",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
       "-c:a", "aac", "-b:a", "192k", "-shortest", out]
subprocess.run(cmd, check=True)
print("wrote", out)
