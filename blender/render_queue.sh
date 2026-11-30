#!/bin/bash
# render_queue.sh <worker_name> <shot ids...>   (each shot crash-resumed)
cd "$(dirname "$0")"
for sid in "${@:2}"; do
  n=$(python3 -c "import json;T=json.load(open('out/neck/voice_timing.json'));s=[x for x in T['shots'] if x['id']=='$sid'][0];print(round(s['cut_end']*24)-round(s['cut']*24))")
  mkdir -p out/neck/frames/$sid
  for i in $(seq 1 80); do
    c=$(ls out/neck/frames/$sid | grep -c png)
    [ "$c" -ge "$n" ] && break
    last=$(ls out/neck/frames/$sid | sort | tail -1)
    [ -n "$last" ] && /home/user/bvenv/bin/python -c "
from PIL import Image;import sys,os
try: Image.open(sys.argv[1]).load()
except Exception: os.remove(sys.argv[1])" out/neck/frames/$sid/$last
    /home/user/bvenv/bin/python neck_full.py $sid >> out/neck/frames/$sid.log 2>&1
  done
  echo "$(date +%T) $1 done $sid $(ls out/neck/frames/$sid | grep -c png)/$n"
done
echo "$1 ALLDONE"
