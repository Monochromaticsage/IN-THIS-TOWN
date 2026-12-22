#!/bin/bash
# stills_party.sh <sid[:f1,f2]> ... : stills for video 8 (default: frame at 2/3 of the shot), retry on crash
cd "$(dirname "$0")"
mkdir -p out/chest/stills
for arg in "$@"; do
  sid=${arg%%:*}
  n=$(python3 -c "import json;T=json.load(open('out/chest/voice_timing.json'));s=[x for x in T['shots'] if x['id']=='$sid'][0];print(round(s['cut_end']*24)-round(s['cut']*24))")
  if [[ "$arg" == *:* ]]; then fr=$(echo ${arg#*:} | tr ',' ' '); else fr=$(( n * 2 / 3 )); fi
  for i in 1 2 3; do
    nice -n 19 /home/user/bvenv/bin/python chest_full.py $sid --still $fr > out/chest/stills/$sid.log 2>&1 && break
  done
  grep -q Saved out/chest/stills/$sid.log && echo "ok $sid" || { echo "FAIL $sid"; grep -E "Error|line [0-9]+" out/chest/stills/$sid.log | tail -3; }
done
