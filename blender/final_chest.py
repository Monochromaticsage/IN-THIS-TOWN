"""Assemble the LOOPING treasure-hunt video (video 8).
- frames of all shots -> one sequence (exact length L = frames/24)
- voice.wav is already cut so its end runs into its start
- music: one long track, the part past L is crossfaded into the start (no restart, no fade-out)
- sfx: anything that runs past the end is folded back onto the start
usage: python final_chest.py [--audio-only]
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out/chest")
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


def c13_pops():
    fc = wf("c13", "crowbar")
    t_end = max(fc - 6, 12)
    xs = [-4.5 + k * 1.5 for k in range(7)]
    return [("pop", shot_t("c13", 1 + int((x + 6.0) / (xs[-1] + 6.9) * (t_end - 1))), 0.35) for x in xs]


sfx = [
    ("crowd_ooh", word_t("c01", "biggest"), 0.35), ("sparkle", shot_t("c01", 1), 0.3),
    ("whoosh", shot_t("c02", 1), 0.4), ("sparkle", word_t("c02", "hidden"), 0.35), ("bling", word_t("c02", "city"), 0.3),
    ("creak", word_t("c03", "inside"), 0.5), ("choir", word_t("c03", "inside") + 0.2, 0.45), ("sparkle", word_t("c03", "Diamond"), 0.5),
    ("sparkle", shot_t("c04", 1), 0.3), ("ding", word_t("c04", "anything"), 0.4), ("bling", word_t("c04", "Forever"), 0.4),
    ("choir", shot_t("c05", 1), 0.3), ("cash", word_t("c05", "Free"), 0.5),
    ("whoosh", shot_t("c06", 1), 0.4), ("cash", word_t("c06", "Free"), 0.5),
    ("squeak", shot_t("c07", 6), 0.5), ("paper", word_t("c07", "homework"), 0.4), ("ding", word_t("c07", "homework") + 0.6, 0.4),
    ("cash", word_t("c07", "Also"), 0.45),
    ("crowd_ooh", shot_t("c08", 1), 0.3), ("dundun", word_t("c08", "begins"), 0.4),
    ("beep", word_t("c09", "Three"), 0.5), ("beep", word_t("c09", "Two"), 0.5), ("beep", word_t("c09", "One"), 0.6),
    ("startpistol", shot_t("c10", 1), 0.6), ("airhorn", shot_t("c10", 2), 0.4), ("panic", shot_t("c10", 3), 0.5), ("runzoom", shot_t("c10", 6), 0.4),
    ("creak", shot_t("c11", 4), 0.3), ("bigsplash", shot_t("c11", wf("c11", "dive") + 9), 0.6),
    ("crunch", shot_t("c12", 3), 0.4), ("crunch", shot_t("c12", 13), 0.4), ("bling", word_t("c12", "found"), 0.4),
    ("wahwah", word_t("c12", "2009") + 0.3, 0.35),
] + c13_pops() + [
    ("runzoom", shot_t("c13", 1), 0.3), ("metalcrash", word_t("c13", "crowbar"), 0.3),
    ("engine", shot_t("c14", 1), 0.5), ("beep", shot_t("c14", 8), 0.3),
    ("creak", word_t("c15", "open"), 0.5), ("crickets", word_t("c15", "Empty"), 0.45), ("tumbleweed", word_t("c15", "Empty"), 0.45),
    ("creak", shot_t("c16", max(2, wf("c16", "sock") - 10)), 0.5), ("sockboing", word_t("c16", "sock"), 0.6),
    ("creak", shot_t("c17", wf("c17", "Third") + 4), 0.5), ("sockboing", word_t("c17", "Another"), 0.55),
    ("wahwah", word_t("c17", "Different"), 0.35),
    ("gamebeeps", shot_t("c18", 1), 0.35), ("runzoom", shot_t("c18", 4), 0.3),
    ("ding", word_t("c19", "Chests"), 0.4), ("ding", word_t("c19", "Socks"), 0.4), ("buzzer", word_t("c19", "Nope"), 0.5),
    ("wind", shot_t("c20", 1), 0.35), ("snore", shot_t("c20", 10), 0.3),
    ("buzz", word_t("c21", "changes"), 0.5), ("dundun", word_t("c21", "one"), 0.6),
    ("tweet", shot_t("c22", 1), 0.3), ("recordstop", word_t("c22", "silent"), 0.6), ("crickets2", word_t("c22", "silent") + 0.4, 0.4),
    ("deadclick", word_t("c22", "stop"), 0.5),
    ("engine", shot_t("c23", 1), 0.45), ("crunch", shot_t("c23", 4), 0.3), ("ding", word_t("c23", "third"), 0.4),
    ("wind", shot_t("c24", 1), 0.25), ("creak", word_t("c24", "sit"), 0.35), ("breath", word_t("c24", "tired"), 0.4),
    ("eyes", word_t("c25", "see"), 0.5), ("sparkle", word_t("c25", "pixels"), 0.45), ("gamebeeps", word_t("c25", "pixels") + 0.3, 0.3),
    ("sneakers", shot_t("c26", 1), 0.35), ("click", word_t("c26", "Click"), 0.7),
    ("creak", word_t("c27", "opens"), 0.7), ("whoosh_dark", word_t("c27", "Behind"), 0.4), ("hum", word_t("c27", "dark"), 0.4),
    ("hum", shot_t("c28", 1), 0.4), ("tiptoe", shot_t("c28", 1), 0.35), ("choir", word_t("c28", "Glowing"), 0.4),
    ("breath", shot_t("c29", 1), 0.4), ("rattle", shot_t("c29", 3), 0.35), ("creak", word_t("c29", "open"), 0.6),
    ("choir", word_t("c29", "open") + 0.3, 0.6),
    ("sparkle", shot_t("c30", 1), 0.5), ("bling", word_t("c30", "Diamond"), 0.6),
    ("tvon", word_t("c31", "lights"), 0.5), ("lightson", word_t("c31", "lights") + 0.2, 0.5), ("fireworks", word_t("c31", "Winner"), 0.5),
    ("crowdcheer", word_t("c31", "Winner"), 0.4), ("airhorn", word_t("c31", "Ruby"), 0.4),
    ("clang", shot_t("c32", wf("c32", "drops") + 7), 0.6), ("metalcrash", shot_t("c32", wf("c32", "forklift") + 7), 0.7),
    ("thud", shot_t("c32", wf("c32", "forklift") + 7), 0.6),
    ("sparkle", shot_t("c33", 1), 0.4), ("choir", word_t("c33", "anything"), 0.35),
    ("bling", word_t("c34", "wished"), 0.5), ("whoosh", shot_t("c34", wf("c34", "chest") + 2), 0.5),
    ("thud", shot_t("c34", wf("c34", "chest") + 6), 0.7),
    ("creak", shot_t("c35", 1), 0.4), ("sockboing", word_t("c35", "sock"), 0.7), ("wahwah", word_t("c35", "sock") + 0.4, 0.45),
    ("whoosh", shot_t("c36", max(1, nfr("c36") - 20)), 0.35),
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
    if not os.path.exists(p):                # reuse the sound library from the earlier videos
        import glob
        p = sorted(glob.glob(os.path.join(HERE, "out", "*", f"sfx_{nm}.mp3")))[0]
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
                alld, os.path.join(OUT, "final_timing.json"), mix, os.path.join(OUT, "in_this_town_chest_LOOP.mp4")], check=True)
