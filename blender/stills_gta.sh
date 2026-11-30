#!/bin/bash
# stills_gta.sh <shot ids...> : one still at 2/3 of each shot (retry on crash)
cd "$(dirname "$0")"
for sid in "$@"; do
  n=$(python3 -c "import json;T=json.load(open('out/gta/voice_timing.json'));s=[x for x in T['shots'] if x['id']=='$sid'][0];print(round(s['cut_end']*24)-round(s['cut']*24))")
  f=$(( n * 2 / 3 ))
  for i in 1 2 3; do
    /home/user/bvenv/bin/python gta_full.py $sid --still $f > out/gta/stills/$sid.log 2>&1 && break
  done
  grep -q Saved out/gta/stills/$sid.log && echo "ok $sid" || { echo "FAIL $sid"; grep -E "Error|line [0-9]+" out/gta/stills/$sid.log | tail -3; }
done
