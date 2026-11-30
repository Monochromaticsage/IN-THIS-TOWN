"""Seamless-loop narration.
usage: python voice_loop.py script.json out/prefix
The script's last line flows into its first line. We send TTS the whole script PLUS a copy of the
opening ("loop_tail"), so the last line is spoken leading into the opening. Then we cut the audio from
the first word to the start of the repeated opening, so the end runs straight back into the start.
Writes prefix.wav (exact length) + prefix_timing.json (times relative to the cut, cut/cut_end per shot).
"""
import json, base64, urllib.request, sys, subprocess

sc = json.load(open(sys.argv[1]))
out = sys.argv[2]
body = " ".join(s["text"] for s in sc["shots"])
text = body + " " + sc["loop_tail"]
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{sc['voice_id']}/with-timestamps?output_format=mp3_44100_128",
    data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                     "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35, "speed": 1.05}}).encode(),
    headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
r = json.load(urllib.request.urlopen(req))
open(out + "_raw.mp3", "wb").write(base64.b64decode(r["audio_base64"]))
al = r["alignment"]
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
assert "".join(chars) == text

LEAD = 0.04
tail_i = len(body) + 1
a = max(0.0, st[0] - LEAD)
b = st[tail_i] - LEAD
FPS = 24
nfr = round((b - a) * FPS)
L = nfr / FPS          # exact video length in seconds (whole frames)
b = a + L

# words (only the body)
words = []
i = 0
while i < len(body):
    if body[i] == " ":
        i += 1
        continue
    j = i
    while j < len(body) and body[j] != " ":
        j += 1
    words.append({"w": body[i:j], "start": st[i] - a, "end": min(en[j - 1] - a, L)})
    i = j
pos, shots = 0, []
for s in sc["shots"]:
    p = body.index(s["text"], pos)
    q = p + len(s["text"])
    pos = q
    shots.append({"id": s["id"], "scene": s["scene"], "start": st[p] - a, "end": en[q - 1] - a, "text": s["text"]})
for k in range(len(shots)):
    shots[k]["cut"] = 0.0 if k == 0 else shots[k]["start"]
    shots[k]["cut_end"] = shots[k + 1]["start"] if k + 1 < len(shots) else L
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out + "_raw.mp3", "-af",
                f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS", "-ar", "44100", "-ac", "1", out + ".wav"], check=True)
json.dump({"duration": L, "loop": True, "words": words, "shots": shots}, open(out + "_timing.json", "w"), indent=1)
for s in shots:
    print(s["id"], round(s["cut"], 2), round(s["cut_end"] - s["cut"], 2), s["scene"])
print("total", round(L, 2), "frames", nfr, "| seam gap after last word:", round(L - words[-1]["end"], 2))
