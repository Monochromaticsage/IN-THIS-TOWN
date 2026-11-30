"""Generate sound effects with ElevenLabs sound-generation.
usage: python sfx_gen.py <outdir> name="prompt"@seconds ...
"""
import json, sys, os, urllib.request

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for arg in sys.argv[2:]:
    name, rest = arg.split("=", 1)
    prompt, dur = rest.rsplit("@", 1)
    p = os.path.join(out, f"sfx_{name}.mp3")
    if os.path.exists(p):
        print("skip", name)
        continue
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation",
                                 data=json.dumps({"text": prompt, "duration_seconds": float(dur), "prompt_influence": 0.6}).encode(),
                                 headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
    try:
        data = urllib.request.urlopen(req, timeout=120).read()
        open(p, "wb").write(data)
        print("ok", name, len(data))
    except Exception as e:
        print("FAIL", name, e)
