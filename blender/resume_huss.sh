#!/bin/bash
# resume_huss.sh: restart the video 6 render queues after a container restart (keeps finished frames).
cd "$(dirname "$0")"
pgrep -f "render_q.sh huss_full" >/dev/null && { echo "already running"; exit 0; }
python3 - <<'PY' > out/huss/queues_now.txt
import json, glob
T = json.load(open('out/huss/voice_timing.json'))
N = {s['id']: round(s['cut_end'] * 24) - round(s['cut'] * 24) for s in T['shots']}
for q in open('out/huss/queues.txt').read().split('\n'):
    rem = [s for s in q.split() if len(glob.glob(f'out/huss/frames/{s}/*.png')) < N[s]]
    print(' '.join(rem))
PY
i=1
while IFS= read -r line; do
  if [ -n "$line" ]; then
    echo "--- relaunch $(date -u +%T)" >> out/huss/Q$i.log
    setsid nohup ./render_q.sh huss_full.py out/huss Q$i $line >> out/huss/Q$i.log 2>&1 < /dev/null &
  else
    grep -q ALLDONE out/huss/Q$i.log || echo "Q$i ALLDONE" >> out/huss/Q$i.log
  fi
  i=$((i+1))
done < out/huss/queues_now.txt
pgrep -f auto_final_huss >/dev/null || setsid nohup ./auto_final_huss.sh > /dev/null 2>&1 < /dev/null &
sleep 1
pgrep -af "render_q.sh huss_full|auto_final_huss"
