#!/bin/bash
# render_q.sh <scene.py> <outdir e.g. out/gta> <worker_name> <shot ids...>   (each shot crash-resumed)
cd "$(dirname "$0")"
PY=$1; OD=$2; W=$3; shift 3
for sid in "$@"; do
  n=$(python3 -c "import json;T=json.load(open('$OD/voice_timing.json'));s=[x for x in T['shots'] if x['id']=='$sid'][0];print(round(s['cut_end']*24)-round(s['cut']*24))")
  mkdir -p $OD/frames/$sid
  for i in $(seq 1 80); do
    c=$(ls $OD/frames/$sid | grep -c png)
    [ "$c" -ge "$n" ] && break
    last=$(ls $OD/frames/$sid | sort | tail -1)
    [ -n "$last" ] && /home/user/bvenv/bin/python -c "
from PIL import Image;import sys,os
try: Image.open(sys.argv[1]).load()
except Exception: os.remove(sys.argv[1])" $OD/frames/$sid/$last
    /home/user/bvenv/bin/python $PY $sid >> $OD/frames/$sid.log 2>&1
  done
  echo "$(date +%T) $W done $sid $(ls $OD/frames/$sid | grep -c png)/$n"
done
echo "$W ALLDONE"
