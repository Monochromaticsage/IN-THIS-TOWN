"""Assemble the LOOPING paid-for-being-unlucky video.
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_gta.py
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/luck")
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


sfx = [
    ("busgo", shot_t("u01", 2), 0.35),
    ("cash", word_t("u02", "hundred"), 0.6),
    ("slip", shot_t("u02", max(10, round((word_t("u02", "hundred") - shot_t("u02")) * 24) - 3)), 0.5),
    ("cash", shot_t("u02", max(10, round((word_t("u02", "hundred") - shot_t("u02")) * 24) - 3) + 6), 0.35),
    ("rain", shot_t("u03"), 0.4),
    ("boing", shot_t("u03", 6), 0.3), ("boing", shot_t("u03", 26), 0.3), ("boing", shot_t("u03", 46), 0.3),
    ("cash", word_t("u03", "Five"), 0.6),
    ("collapse", word_t("u04", "falls"), 0.6),
    ("cash", word_t("u04", "million"), 0.7),
    ("party", word_t("u04", "party"), 0.7),
    ("sparkle", shot_t("u05"), 0.3),
    ("zap", word_t("u06", "hit"), 0.5), ("zap", word_t("u06", "lightning"), 0.5),
    ("zap", word_t("u06", "four"), 0.5), ("zap", word_t("u06", "times"), 0.5),
    ("sparkle", shot_t("u08"), 0.45),
    ("ding", word_t("u08", "reading"), 0.45),
    ("heli", shot_t("u09"), 0.35), ("heli", shot_t("u10"), 0.4),
    ("bigsplash", word_t("u10", "pool"), 0.75),
    ("cash", shot_t("u11", 2), 0.7),
    ("heli", word_t("u11", "bought"), 0.4),
    ("pop", word_t("u11", "case"), 0.7),
    ("birds", shot_t("u12"), 0.25),
    ("piano", word_t("u14", "unlucky"), 0.8),
    ("sparkle", word_t("u14", "once"), 0.45),
    ("busgo", shot_t("u15"), 0.45),
    ("cash", word_t("u16", "hundred"), 0.35),
    ("limo", shot_t("u17"), 0.5),
    ("scratch", word_t("u18", "Zero") - 0.05, 0.6),
    ("slurp", word_t("u18", "snacks") + 0.25, 0.7),
    ("thunder", shot_t("u19"), 0.5), ("rain", shot_t("u19", 10), 0.35),
    ("birds", word_t("u20", "rainbow"), 0.35), ("sparkle", word_t("u20", "rainbow"), 0.4),
    ("scratch", word_t("u21", "Zero") - 0.05, 0.6),
    ("tweet", word_t("u21", "bird") + 0.15, 0.6),
    ("jackpot", shot_t("u23"), 0.6),
    ("scratch", word_t("u24", "count"), 0.45),
    ("plop", word_t("u25", "toilet") + 1 / 24, 0.7),
    ("cash", shot_t("u26", 2), 0.6),
    ("hooves", shot_t("u27"), 0.5),
    ("bling", word_t("u27", "richer"), 0.6),
    ("scan", shot_t("u29", 4), 0.4),
    ("ladylaugh", shot_t("u30"), 0.45),
    ("stamp", word_t("u30", "Next"), 0.8),
    ("oldbus", shot_t("u32"), 0.45),
    ("hiss", shot_t("u33"), 0.5),
    ("ratchet", word_t("u35", "jumped") + 0.5, 0.55), ("whoosh", word_t("u35", "jumped"), 0.5),
    ("ding", word_t("u35", "seconds"), 0.55),
    ("crickets", word_t("u35", "Why"), 0.5),
    ("crickets", shot_t("u36", 20), 0.35),
    ("buzz", word_t("u37", "buzzed"), 0.7),
    ("sting", shot_t("u39"), 0.5),
    ("moneyburst", shot_t("u40"), 0.7), ("cash", shot_t("u40", 3), 0.7),
    ("slidewhistle", word_t("u42", "tripped") - 0.2, 0.6),
    ("bonk", word_t("u42", "tripped") + 0.3, 0.7),
    ("cash", word_t("u43", "hundred"), 0.45),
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
    for alt in ("out/gta", "out/neck"):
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
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_luck_LOOP.mp4")], check=True)
