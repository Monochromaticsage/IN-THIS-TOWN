"""Assemble the LOOPING letter-S-is-banned video (video 5).
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_snake.py [--audio-only]
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/snake")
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


def wf(sid, sub, k=0):
    """shot-local frame of a word (same as Ctx.w in ctrl_full.py)"""
    return max(1, int(round((word_t(sid, sub, k) - shot(sid)["cut"]) * FPS)) + 1)


def nfr(sid):
    s = shot(sid)
    return round(s["cut_end"] * FPS) - round(s["cut"] * FPS)


sfx = [
    ("snake2", shot_t("s02", 2), 0.5), ("siren", word_t("s02", "jail"), 0.5),
    ("clang", shot_t("s02", wf("s02", "jail") + 2), 0.8),
    ("pop", shot_t("s03", 6), 0.3), ("pop", shot_t("s03", max(18, wf("s03", "T-H") - 4)), 0.3),
    ("ding", word_t("s04", "checked"), 0.5),
    ("schoolbell", shot_t("s05", 1), 0.35), ("boing", shot_t("s05", wf("s05", "yelled") + 4), 0.4),
    ("ding", word_t("s06", "legal"), 0.4),
    ("cry", shot_t("s07", 2), 0.6),
    ("munch", shot_t("s08", 1), 0.7),
    ("siren", shot_t("s09", 1), 0.45), ("whistle", word_t("s09", "Thtop"), 0.5),
    ("robberlaugh", word_t("s10", "laughed"), 0.7), ("cash", word_t("s10", "gave"), 0.5),
    ("ding", shot_t("s11", 1), 0.3),
    ("sockboing", word_t("s12", "thock", 0), 0.6), ("scratch", word_t("s12", "thock", 1), 0.5),
    ("sting", word_t("s13", "robot"), 0.4),
    ("beep", word_t("s14", "beep"), 0.8),
    ("tiptoe", shot_t("s15", 1), 0.6), ("crickets2", shot_t("s15", 1), 0.25),
    ("curtain", shot_t("s16", 1), 0.5),
    ("gasp2", shot_t("s18", 1), 0.7), ("dundun", word_t("s18", "couldn't"), 0.5),
    ("phonerec", shot_t("s19", 2), 0.6), ("tvon", word_t("s19", "played"), 0.6),
    ("march", shot_t("s20", 1), 0.6), ("march", shot_t("s20", 70), 0.5),
    ("crowd_ooh", word_t("s21", "Fine"), 0.5),
    ("crowdcheer", shot_t("s22", 1), 0.8), ("party", shot_t("s22", 2), 0.5),
    ("signdrop", shot_t("s23", wf("s23", "banned") - 4), 0.7),
    ("crickets2", shot_t("s24", 1), 0.6), ("tumbleweed", shot_t("s24", 1), 0.6),
    ("march", shot_t("s27", 1), 0.6), ("panic2", word_t("s27", "panicked"), 0.7),
    ("wahwah", word_t("s28", "one") + 0.3, 0.45),
    ("hammer", shot_t("s29", 1), 0.6), ("facepalm", shot_t("s29", 6), 0.5),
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
    for alt in ("out/ctrl", "out/luck", "out/gta", "out/neck"):
        if not os.path.exists(p):
            p = os.path.join(HERE, alt, f"sfx_{nm}.mp3")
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
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_letter_S_LOOP.mp4")], check=True)
