#!/bin/bash
# render a mid-shot still for each given shot id (sequentially), logging errors
cd "$(dirname "$0")"
for sid in "$@"; do
  n=$(python3 -c "import json;T=json.load(open('out/neck/voice_timing.json'));s=[x for x in T['shots'] if x['id']=='$sid'][0];print(round(s['cut_end']*24)-round(s['cut']*24))")
  /home/user/bvenv/bin/python neck_full.py $sid --still $((n*2/3)) > out/neck/stills/$sid.log 2>&1 || echo "FAIL $sid"
  grep -E "Error|Traceback" out/neck/stills/$sid.log | head -2 | sed "s/^/$sid: /"
done
echo DONE
