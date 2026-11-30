"""Generate an instrumental background track with ElevenLabs music.
usage: python music_gen.py <out.mp3> <seconds> "<prompt>"
"""
import json, sys, urllib.request

out, secs, prompt = sys.argv[1], float(sys.argv[2]), sys.argv[3]
req = urllib.request.Request("https://api.elevenlabs.io/v1/music",
                             data=json.dumps({"prompt": prompt, "music_length_ms": int(secs * 1000),
                                              "force_instrumental": True}).encode(),
                             headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
data = urllib.request.urlopen(req, timeout=600).read()
open(out, "wb").write(data)
print("ok", out, len(data))
