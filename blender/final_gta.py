"""Assemble the LOOPING GTA/soccer video.
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_gta.py
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/gta")
T = json.load(open(os.path.join(OUT, "voice_timing.json")))
FPS = 24

AUDIO_ONLY = "--audio-only" in sys.argv
alld = os.path.join(OUT, "all")
os.makedirs(alld, exist_ok=True)
for f in os.listdir(alld):
    os.remove(os.path.join(alld, f))
g = 1
for s in ([] if AUDIO_ONLY else T["shots"]):
    n = round(s["cut_end"] * FPS) - round(s["cut"] * FPS)
    d = os.path.join(OUT, "frames", s["id"])
    for i in range(1, n + 1):
        src = os.path.join(d, f"{i:04d}.png")
        if not os.path.exists(src):
            sys.exit(f"missing {src}")
        os.symlink(src, os.path.join(alld, f"{g:05d}.png"))
        g += 1
NF = round(T["duration"] * FPS) if AUDIO_ONLY else g - 1
L = NF / FPS
print("frames", NF, "seconds", L)


def shot(sid):
    return [x for x in T["shots"] if x["id"] == sid][0]


def word_t(sid, sub, k=0):
    s = shot(sid)
    ws = [w for w in T["words"] if s["cut"] - 0.01 <= w["start"] < s["cut_end"] and sub.lower() in w["w"].lower()]
    return ws[min(k, len(ws) - 1)]["start"]


def shot_t(sid, frame=1):
    return round(shot(sid)["cut"] * FPS) / FPS + (frame - 1) / FPS


sfx = []
for k in range(3):
    sfx.append(("kick", word_t("g03", "Huss", k), 0.7))
    sfx.append(("kick", word_t("g14", "Huss", k) + 1 / 24, 0.8))
    sfx.append(("kick", word_t("g34", "Huss", k), 0.6))
for k in range(5):
    sfx.append(("kick", shot_t("g13", 2 + k * 10), 0.45))
sfx += [
    ("gamebeeps", shot_t("g01", 41), 0.35),
    ("alarm", shot_t("g05"), 0.45),
    ("gamebeeps", shot_t("g06", 10), 0.3),
    ("paper", shot_t("g07"), 0.5),
    ("gamebeeps", shot_t("g08", 6), 0.3),
    ("wind", shot_t("g10"), 0.5),
    ("wind", shot_t("g11"), 0.35),
    ("engine", word_t("g15", "drive"), 0.22),
    ("whoosh", word_t("g16", "sports") - 0.05, 0.7),
    ("paper", shot_t("g17"), 0.45),
    ("sting", word_t("g19", "Forever"), 0.6),
    ("gasp", shot_t("g20"), 0.55),
    ("whistle", word_t("g24", "run"), 0.6),
    ("cheer", shot_t("g26"), 0.3),
    ("laugh", shot_t("g28"), 0.6),
    ("respawn", word_t("g30", "respawn") + 0.05, 0.6),
    ("wahwah", word_t("g32", "three"), 0.45),
    ("kick", word_t("g35", "One") - 7 / 24, 0.6), ("net", word_t("g35", "One"), 0.6),
    ("kick", word_t("g35", "Two") - 7 / 24, 0.6), ("net", word_t("g35", "Two"), 0.6),
    ("kick", word_t("g35", "Three") - 7 / 24, 0.6), ("net", word_t("g35", "Three"), 0.6),
    ("kick", word_t("g36", "Huss"), 0.9), ("whoosh", word_t("g36", "Huss") + 0.05, 0.6),
    ("net", shot_t("g37"), 0.7), ("cheer", shot_t("g37"), 0.75), ("whistle", shot_t("g37", 4), 0.45),
    ("cheer", shot_t("g38", 30), 0.3),
    ("kick", shot_t("g39", 3), 0.35), ("kick", shot_t("g39", 30), 0.35), ("kick", shot_t("g39", 60), 0.35),
    ("gamebeeps", shot_t("g41", 10), 0.35),
    ("engine", shot_t("g42", 10), 0.2),       # runs past the end -> folded onto the start (TV sound across the seam)
]

X = 2.0          # music crossfade length (s)
music = os.path.join(OUT, "music_full.mp3")
voice = os.path.join(OUT, "voice.wav")
AF = "aresample=44100,aformat=channel_layouts=stereo"
# music = [ music[0:X] fading in + music[L:L+X] fading out ] + music[X:L]  -> its end runs into its start
inputs = ["-i", voice, "-i", music, "-ss", f"{L:.6f}", "-t", f"{X + 0.5}", "-i", music, "-i", music]
fil = [f"[0:a]{AF},apad=whole_dur={L},atrim=0:{L}[v]",
       f"[1:a]{AF},atrim=0:{X},afade=t=in:st=0:d={X}:curve=qsin[h1]",
       f"[2:a]{AF},atrim=0:{X},asetpts=PTS-STARTPTS,afade=t=out:st=0:d={X}:curve=qsin[h2]",
       f"[h1][h2]amix=inputs=2:duration=first:normalize=0[head]",
       f"[3:a]{AF},atrim={X}:{L},asetpts=PTS-STARTPTS[body]",
       f"[head][body]concat=n=2:v=0:a=1,volume=0.13[mus]"]


def adur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


labels, k = [], 4
for nm, t, vol in sfx:
    p = os.path.join(OUT, f"sfx_{nm}.mp3")
    if not os.path.exists(p):
        p = os.path.join(HERE, "out/neck", f"sfx_{nm}.mp3")
    parts = [(t, 0.0)]
    if t + adur(p) > L:                      # runs past the end: also play the rest from the start
        parts.append((0.0, L - t))
    for pos, skip in parts:
        inputs += ["-i", p]
        ms = int(max(pos, 0) * 1000)
        fil.append(f"[{k}:a]{AF},atrim=start={skip:.4f},asetpts=PTS-STARTPTS,volume={vol},adelay={ms}|{ms},apad=whole_dur={L}[s{k}]")
        labels.append(f"[s{k}]")
        k += 1
fil.append("".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0,atrim=0:{L}[sfx]")
fil.append(f"[v][mus][sfx]amix=inputs=3:duration=first:normalize=0,atrim=0:{L},volume=1.5,alimiter=limit=0.95[a]")
mix = os.path.join(OUT, "mix.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(fil), "-map", "[a]",
                "-c:a", "pcm_s16le", mix], check=True)

if AUDIO_ONLY:
    sys.exit(0)
timing = dict(T)
timing["duration"] = L
json.dump(timing, open(os.path.join(OUT, "final_timing.json"), "w"))
subprocess.run(["/home/user/bvenv/bin/python", os.path.join(HERE, "assemble.py"),
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_gta_LOOP.mp4")], check=True)
