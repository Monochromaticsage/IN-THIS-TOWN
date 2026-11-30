"""Assemble the full neck video: concat shot frames, mix voice+music+sfx, burn captions.
usage: python final_neck.py
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/neck")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
FPS = 24

# 1) frames -> one numbered sequence
alld = os.path.join(OUT, "all")
os.makedirs(alld, exist_ok=True)
for f in os.listdir(alld):
    os.remove(os.path.join(alld, f))
g = 1
for s in T["shots"]:
    n = round(s["cut_end"] * FPS) - round(s["cut"] * FPS)
    d = os.path.join(OUT, "frames", s["id"])
    for i in range(1, n + 1):
        src = os.path.join(d, f"{i:04d}.png")
        if not os.path.exists(src):
            sys.exit(f"missing {src}")
        os.symlink(src, os.path.join(alld, f"{g:05d}.png"))
        g += 1
total = (g - 1) / FPS
print("frames", g - 1, "seconds", total)


# 2) audio mix
def word_t(shot, sub, k=0):
    s = [x for x in T["shots"] if x["id"] == shot][0]
    ws = [w for w in T["words"] if s["cut"] - 0.01 <= w["start"] < s["cut_end"] and sub.lower() in w["w"].lower()]
    return ws[min(k, len(ws) - 1)]["start"]


def shot_t(shot, frame=1):
    s = [x for x in T["shots"] if x["id"] == shot][0]
    return round(s["cut"] * FPS) / FPS + (frame - 1) / FPS


sfx = [
    ("sfx_stretch.mp3", word_t("n02", "longer") + 0.1, 0.7),
    ("sfx_stretch.mp3", word_t("n04", "no") + 0.1, 0.7),
    ("sfx_whoosh.mp3", shot_t("n05"), 0.5),
    ("sfx_pop.mp3", word_t("n08", "bend") + 0.3, 0.6),
    ("sfx_dogs.mp3", shot_t("n13"), 0.5),
    ("sfx_pop.mp3", shot_t("n19", 20), 0.6),
    ("sfx_pop.mp3", word_t("n24", "plugged") + 0.25, 0.7),
    ("sfx_hum.mp3", word_t("n24", "humming"), 0.5),
    ("sfx_zap.mp3", word_t("n27", "Zap"), 0.9),
    ("sfx_pop.mp3", word_t("n28", "sign"), 0.6),
    ("sfx_cash.mp3", word_t("n28", "$500"), 0.6),
    ("sfx_crowd_ooh.mp3", shot_t("n30"), 0.5),
    ("sfx_whoosh.mp3", shot_t("n31", 4), 0.6),
    ("sfx_cash.mp3", word_t("n32", "millionaire"), 0.7),
    ("sfx_bell.mp3", shot_t("n33", 3), 0.6),
    ("sfx_stretch.mp3", shot_t("n36", 26), 0.7),
    ("sfx_crash.mp3", shot_t("n37", 12), 0.8),
    ("sfx_birds.mp3", shot_t("n39"), 0.5),
]
inputs = ["-i", os.path.join(OUT, "voice.mp3"), "-stream_loop", "-1", "-i", os.path.join(OUT, "music_long.mp3")]
fil = [f"[0:a]apad=whole_dur={total}[v]", f"[1:a]volume=0.12,atrim=0:{total}[m]"]
labels = ["[v]", "[m]"]
sfxdir = [OUT, os.path.join(HERE, "out")]
for i, (fn, t, vol) in enumerate(sfx):
    p = next(os.path.join(d, fn) for d in sfxdir if os.path.exists(os.path.join(d, fn)))
    inputs += ["-i", p]
    ms = int(max(t, 0) * 1000)
    fil.append(f"[{i + 2}:a]volume={vol},adelay={ms}|{ms},apad=whole_dur={total}[s{i}]")
    labels.append(f"[s{i}]")
fil.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0,atrim=0:{total},"
           f"afade=t=out:st={total - 0.6}:d=0.6,alimiter=limit=0.95[a]")
mix = os.path.join(OUT, "mix.mp3")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fil), "-map", "[a]",
                "-c:a", "libmp3lame", "-b:a", "192k", mix], check=True)

# 3) captions + video
timing = dict(T)
timing["duration"] = total
json.dump(timing, open(os.path.join(OUT, "final_timing.json"), "w"))
subprocess.run([os.path.join("/home/user/bvenv/bin/python"), os.path.join(HERE, "assemble.py"),
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_neck_FULL.mp4")], check=True)
