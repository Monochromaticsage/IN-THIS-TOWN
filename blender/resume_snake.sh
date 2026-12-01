#!/bin/bash
# resume_snake.sh: restart the video 5 render queues after a container restart (keeps finished frames).
cd "$(dirname "$0")"
pgrep -f "render_q.sh snake_full" >/dev/null && { echo "already running"; exit 0; }
python3 - <<'PY' > out/snake/queues_now.txt
import json, glob
T = json.load(open('out/snake/voice_timing.json'))
N = {s['id']: round(s['cut_end'] * 24) - round(s['cut'] * 24) for s in T['shots']}
for q in open('out/snake/queues.txt').read().split('\n'):
    rem = [s for s in q.split() if len(glob.glob(f'out/snake/frames/{s}/*.png')) < N[s]]
    print(' '.join(rem))
PY
i=1
while IFS= read -r line; do
  if [ -n "$line" ]; then
    echo "--- relaunch $(date -u +%T)" >> out/snake/Q$i.log
    setsid nohup ./render_q.sh snake_full.py out/snake Q$i $line >> out/snake/Q$i.log 2>&1 < /dev/null &
  else
    grep -q ALLDONE out/snake/Q$i.log || echo "Q$i ALLDONE" >> out/snake/Q$i.log
  fi
  i=$((i+1))
done < out/snake/queues_now.txt
pgrep -f auto_final_snake >/dev/null || setsid nohup ./auto_final_snake.sh > /dev/null 2>&1 < /dev/null &
sleep 1
pgrep -af "render_q.sh snake_full|auto_final_snake"
