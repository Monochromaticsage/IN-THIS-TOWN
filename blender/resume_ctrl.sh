#!/bin/bash
# resume_ctrl.sh: restart the video 4 render queues after a container restart (keeps finished frames).
cd "$(dirname "$0")"
pgrep -f "render_q.sh ctrl_full" >/dev/null && { echo "already running"; exit 0; }
python3 - <<'PY' > out/ctrl/queues_now.txt
import json, glob
T = json.load(open('out/ctrl/voice_timing.json'))
N = {s['id']: round(s['cut_end'] * 24) - round(s['cut'] * 24) for s in T['shots']}
for q in open('out/ctrl/queues.txt').read().split('\n'):
    rem = [s for s in q.split() if len(glob.glob(f'out/ctrl/frames/{s}/*.png')) < N[s]]
    print(' '.join(rem))
PY
i=1
while IFS= read -r line; do
  if [ -n "$line" ]; then
    echo "--- relaunch $(date -u +%T)" >> out/ctrl/Q$i.log
    setsid nohup ./render_q.sh ctrl_full.py out/ctrl Q$i $line >> out/ctrl/Q$i.log 2>&1 < /dev/null &
  else
    grep -q ALLDONE out/ctrl/Q$i.log || echo "Q$i ALLDONE" >> out/ctrl/Q$i.log
  fi
  i=$((i+1))
done < out/ctrl/queues_now.txt
pgrep -f auto_final_ctrl >/dev/null || setsid nohup ./auto_final_ctrl.sh > /dev/null 2>&1 < /dev/null &
sleep 1
pgrep -af "render_q.sh ctrl_full|auto_final_ctrl"
