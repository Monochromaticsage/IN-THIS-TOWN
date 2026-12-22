#!/bin/bash
# resume_party.sh: restart the video 8 render queues after a container restart (keeps finished frames).
cd "$(dirname "$0")"
pgrep -f "render_q.sh chest_full" >/dev/null && { echo "already running"; exit 0; }
python3 - <<'PY' > out/chest/queues_now.txt
import json, glob
T = json.load(open('out/chest/voice_timing.json'))
N = {s['id']: round(s['cut_end'] * 24) - round(s['cut'] * 24) for s in T['shots']}
for q in open('out/chest/queues.txt').read().split('\n'):
    rem = [s for s in q.split() if len(glob.glob(f'out/chest/frames/{s}/*.png')) < N[s]]
    print(' '.join(rem))
PY
i=1
while IFS= read -r line; do
  if [ -n "$line" ]; then
    echo "--- relaunch $(date -u +%T)" >> out/chest/Q$i.log
    setsid nohup ./render_q.sh chest_full.py out/chest Q$i $line >> out/chest/Q$i.log 2>&1 < /dev/null &
  else
    grep -q ALLDONE out/chest/Q$i.log || echo "Q$i ALLDONE" >> out/chest/Q$i.log
  fi
  i=$((i+1))
done < out/chest/queues_now.txt
pgrep -f auto_final_chest >/dev/null || setsid nohup ./auto_final_chest.sh > /dev/null 2>&1 < /dev/null &
sleep 1
pgrep -af "render_q.sh chest_full|auto_final_chest"
