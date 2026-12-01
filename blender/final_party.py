"""Assemble the LOOPING everybody-goes-out-partying video (video 7).
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_huss.py [--audio-only]
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/party")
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
    ("partycrowd", shot_t("s01", 1), 0.22), ("dribble", shot_t("s01", 1), 0.35), ("dribble", shot_t("s01", 43), 0.35),
    ("wahwah", word_t("s01", "me") + 0.25, 0.22),
    ("party", shot_t("s02", 1), 0.4), ("airhorn", shot_t("s02", 18), 0.28),
    ("bigsplash", shot_t("s03", 1), 0.35), ("foam", word_t("s03", "Foam"), 0.6),
    ("doggydisco", shot_t("s04", 1), 0.5),
    ("sneakers", shot_t("s05", 1), 0.4), ("wahwah", word_t("s05", "years"), 0.4),
    ("partyhorn", shot_t("s06", 8), 0.45), ("partyhorn", word_t("s06", "hat"), 0.6),
    ("snore", shot_t("s07", 1), 0.5), ("snore", shot_t("s07", 42), 0.5),
    ("pop", word_t("s08", "sure"), 0.3), ("pop", word_t("s08", "As", 1), 0.3), ("paper", shot_t("s08", wf("s08", "As", 1) + 6), 0.5),
    ("sparkle", word_t("s09", "captain"), 0.4), ("slidewhistle", word_t("s09", "Of"), 0.5),
    ("partycrowd", shot_t("s10", 1), 0.28), ("pop", shot_t("s10", 18), 0.3),
    ("creak", shot_t("s11", 1), 0.5), ("crickets", shot_t("s11", 12), 0.3), ("buzz", word_t("s11", "flickering"), 0.5),
    ("bounce1", word_t("s11", "ball"), 0.5),
    ("dribble", shot_t("s12", 1), 0.6),
    ("thunder", shot_t("s13", 1), 0.6), ("rain", shot_t("s13", 1), 0.45), ("dribble", word_t("s13", "Huss"), 0.5),
    ("wind", shot_t("s14", 1), 0.45), ("dribble", word_t("s14", "Huss"), 0.5),
    ("partyhorn", shot_t("s15", 4), 0.25), ("dribble", word_t("s15", "Huss"), 0.45),
    ("deflate", shot_t("s15", wf("s15", "Huss") + 8), 0.5),
    ("rimclank", shot_t("s16", 21), 0.6), ("bounce1", shot_t("s16", 35), 0.5),
    ("bonkhead", shot_t("s16", wf("s16", "janitor") + 1), 0.7), ("boing", shot_t("s16", wf("s16", "janitor") + 4), 0.35),
    ("crowdcheer", shot_t("s17", 1), 0.5), ("airhorn", word_t("s17", "Goldvale"), 0.4),
    ("sparkle", word_t("s18", "abs"), 0.5),
    ("crowd_ooh", word_t("s19", "sunglasses"), 0.35), ("airhorn", word_t("s19", "DJ"), 0.45), ("scratch", word_t("s19", "DJ") + 0.4, 0.4),
    ("dundun", word_t("s20", "down"), 0.45), ("partyhorn", word_t("s20", "For") + 0.2, 0.5), ("airhorn", word_t("s20", "miracle"), 0.3),
    ("crickets", word_t("s21", "There"), 0.4),
    ("crowdlaugh", shot_t("s22", 1), 0.6),
    ("sneakers", shot_t("s23", 1), 0.4), ("bounce1", shot_t("s23", wf("s23", "got") + 3), 0.5),
    ("sneakers", shot_t("s24", 10), 0.35), ("whoosh", word_t("s24", "Huss"), 0.5),
    ("swish", shot_t("s25", 6), 0.8), ("buzzer", shot_t("s25", 8), 0.6),
    ("recordstop", word_t("s26", "dropped"), 0.7), ("crickets2", word_t("s26", "The", 1), 0.5), ("tumbleweed", word_t("s26", "The", 1), 0.4),
    ("crowdcheer", shot_t("s27", 1), 0.7), ("airhorn", shot_t("s27", 2), 0.5),
    ("cheer", shot_t("s28", 1), 0.3),
    ("bling", word_t("s29", "since"), 0.5),
    ("crickets", shot_t("s30", 1), 0.3), ("dribble", word_t("s30", "Huss"), 0.4),
    ("dogs", shot_t("s31", 1), 0.4),
    ("paper", shot_t("s32", 3), 0.3), ("paper", shot_t("s32", 15), 0.3), ("paper", shot_t("s32", 27), 0.3),
    ("partycrowd", word_t("s32", "Then"), 0.5), ("fireworks", shot_t("s32", wf("s32", "Then") + 18), 0.6),
    ("airhorn", word_t("s32", "party"), 0.4),
    ("snore", shot_t("s33", 1), 0.4), ("partyhorn", shot_t("s33", 18), 0.3),
    ("whoosh", shot_t("s34", 1), 0.35),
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
    for alt in ("out/huss", "out/snake", "out/ctrl", "out/luck", "out/gta", "out/neck"):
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
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_party_LOOP.mp4")], check=True)
