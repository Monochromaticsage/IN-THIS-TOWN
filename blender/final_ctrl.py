"""Assemble the LOOPING you-control-everything video (video 4).
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_ctrl.py [--audio-only]
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/ctrl")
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
    ("tap", shot_t("c04", max(wf("c04", "once") + 12, nfr("c04") - 16)), 0.8),
    ("whoosh", shot_t("c05", 3), 0.7), ("boing", shot_t("c05", 25), 0.5), ("sparkle", shot_t("c05", 29), 0.3),
    ("slidewhistle", shot_t("c06", wf("c06", "sandwich") - 8), 0.4),
    ("splat", shot_t("c06", wf("c06", "sandwich") + 6), 0.8),
    ("creak", shot_t("c07", wf("c07", "left")), 0.5),
    ("creak", shot_t("c08", 1), 0.6), ("bigsplash", shot_t("c08", 28), 0.7), ("bigsplash", shot_t("c08", 44), 0.45),
    ("surf", shot_t("c09", 1), 0.6),
    ("surf", word_t("c10", "pretty"), 0.45), ("sparkle", word_t("c10", "good"), 0.3),
    ("rattle", word_t("c13", "Gently"), 0.7), ("apples", word_t("c13", "apples") + 0.3, 0.7),
    ("meows", word_t("c13", "cats"), 0.7), ("meows", word_t("c13", "Mostly") + 0.2, 0.6),
    ("bonk", shot_t("c13", nfr("c13") - 22 + 13), 0.6),
    ("crickets", word_t("c14", "Of"), 0.35),
    ("dundun", word_t("c15", "What"), 0.8),
    ("scratch", shot_t("c16", 1), 0.5),
    ("whoosh", word_t("c17", "looked"), 0.6), ("thud", shot_t("c17", wf("c17", "looked") + 5), 0.5),
    ("roar", word_t("c17", "dinosaur"), 0.8), ("crunch", word_t("c17", "ate"), 0.8),
    ("crunch", shot_t("c18", 20), 0.35), ("pop", word_t("c18", "waved"), 0.5),
    ("lowbatt", shot_t("c19", 10), 0.45),
    ("lowbatt", word_t("c20", "battery"), 0.7),
    ("gasp", word_t("c21", "run"), 0.6),
    ("panic", shot_t("c22", 1), 0.75), ("alarm", shot_t("c22", 1), 0.25),
    ("squeak", word_t("c23", "hamster"), 0.6),
    ("hamster", word_t("c24", "quit"), 0.7), ("powerdown", word_t("c24", "four"), 0.4),
    ("party", word_t("c25", "birthday"), 0.35),
    ("ding", word_t("c26", "smartest") + 0.6, 0.5),
    ("drawer", word_t("c27", "opened"), 0.8),
    ("choir", shot_t("c28", 1), 0.7), ("sparkle", shot_t("c28", 10), 0.4),
    ("evil", word_t("c29", "fun") - 0.2, 0.8),
    ("click", word_t("c30", "Click"), 0.9), ("pop", word_t("c30", "manually"), 0.5),
    ("breath", word_t("c30", "manually") + 0.5, 0.6),
    ("click", word_t("c31", "Click"), 0.9), ("pop", word_t("c31", "tongue"), 0.5),
    ("boing", word_t("c31", "tongue") + 0.25, 0.3),
    ("click", word_t("c32", "Click"), 0.9),
    ("hooves", shot_t("c33", 1), 0.4), ("honk", word_t("c33", "hi"), 0.8),
    ("sparkle", word_t("c34", "follow"), 0.4),
    ("deadclick", word_t("c35", "Click", 0), 0.8), ("deadclick", word_t("c35", "Click", 1), 0.8),
    ("wahwah", word_t("c35", "too") + 0.3, 0.55),
    ("whoosh", shot_t("c36", 6), 0.5), ("bonk", shot_t("c36", 24), 0.6), ("crash", shot_t("c36", 24), 0.3),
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
    for alt in ("out/luck", "out/gta", "out/neck"):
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
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_control_LOOP.mp4")], check=True)
