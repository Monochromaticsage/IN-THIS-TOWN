"""Assemble the LOOPING saying-huss-is-forbidden video (video 6).
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_huss.py [--audio-only]
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/huss")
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
    ("squeak", word_t("s02", "huss"), 0.35), ("squeak", word_t("s02", "huss", 2), 0.35),
    ("whoosh_dark", shot_t("s03", 1), 0.7), ("eyes", shot_t("s03", 16), 0.5), ("growl", word_t("s03", "takes") - 0.3, 0.5),
    ("vanish", word_t("s03", "away"), 0.7), ("pop", shot_t("s03", wf("s03", "takes") + 7), 0.45),
    ("creak", shot_t("s04", 10), 0.5), ("crickets", shot_t("s04", 24), 0.5),
    ("crowd_ooh", shot_t("s05", 12), 0.35),
    ("lightsoff", word_t("s06", "out"), 0.8), ("crash", shot_t("s06", wf("s06", "out") + 6), 0.45),
    ("eyes", shot_t("s06", wf("s06", "out") + 6), 0.45), ("lightson", word_t("s06", "came"), 0.6),
    ("gasp2", word_t("s06", "only"), 0.45),
    ("sizzle", shot_t("s07", 1), 0.7),
    ("cheer", shot_t("s08", 1), 0.45), ("runzoom", word_t("s08", "Huss"), 0.4),
    ("runzoom", word_t("s09", "kept"), 0.6), ("crowd_ooh", word_t("s09", "Into"), 0.4), ("vanish", word_t("s09", "nothing"), 0.6),
    ("ding", word_t("s10", "winning"), 0.4),
    ("keyboard", shot_t("s11", 1), 0.6), ("vanish", word_t("s11", "vanished"), 0.6), ("chairspin", word_t("s11", "vanished") + 0.1, 0.45),
    ("chairspin", shot_t("s12", 1), 0.6),
    ("knock", shot_t("s13", 6), 0.7),
    ("crickets2", shot_t("s14", 1), 0.3),
    ("gymclank", shot_t("s15", 1), 0.4), ("crickets", shot_t("s15", 20), 0.35),
    ("scratch", word_t("s16", "Hus"), 0.5), ("gasp2", word_t("s16", "Hus") + 0.3, 0.35),
    ("gymclank", shot_t("s16", wf("s16", "Hus") + 14), 0.7),
    ("ding", word_t("s17", "noticed"), 0.4),
    ("pop", word_t("s18", "strongest"), 0.3), ("pop", word_t("s18", "fastest"), 0.3), ("pop", word_t("s18", "best"), 0.3),
    ("dundun", word_t("s18", "choosing"), 0.6),
    ("sparkle", word_t("s19", "safe"), 0.45),
    ("spark", shot_t("s20", 1), 0.35), ("spark", shot_t("s20", 50), 0.35),
    ("lightsoff", shot_t("s21", wf("s21", "huss") + 28), 0.6), ("vanish", shot_t("s21", wf("s21", "huss") + 30), 0.6),
    ("gasp2", word_t("s21", "gone"), 0.5),
    ("spark", shot_t("s22", 10), 0.3),
    ("crickets2", shot_t("s23", 1), 0.4), ("walkie", word_t("s23", "Until"), 0.7),
    ("walkie", shot_t("s24", 1), 0.6), ("gasp2", word_t("s24", "Mom"), 0.4),
    ("walkie", word_t("s25", "Husser"), 0.4), ("walkie", word_t("s25", "needs"), 0.4),
    ("scratch", shot_t("s27", 1), 0.45), ("strike", shot_t("s27", 20), 0.7),
    ("metalcrash", shot_t("s28", 6), 0.7), ("thud", shot_t("s28", 9), 0.5),
    ("eyes", word_t("s29", "glowing"), 0.6), ("growl", word_t("s29", "opened"), 0.5),
    ("whoosh", word_t("s30", "picked"), 0.5), ("boing", shot_t("s30", wf("s30", "back") + 8), 0.5),
    ("wahwah", word_t("s30", "small") + 0.2, 0.4),
    ("eyes", shot_t("s32", 4), 0.6), ("slidewhistle", shot_t("s32", 8), 0.5),
    ("gutter", shot_t("s33", 12), 0.7), ("trophy", word_t("s33", "We"), 0.6), ("crowdcheer", word_t("s33", "We"), 0.6),
    ("party", word_t("s33", "We"), 0.4),
    ("hammer", shot_t("s34", 1), 0.6), ("hammer", shot_t("s34", 50), 0.5),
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
    for alt in ("out/snake", "out/ctrl", "out/luck", "out/gta", "out/neck"):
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
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_huss_LOOP.mp4")], check=True)
