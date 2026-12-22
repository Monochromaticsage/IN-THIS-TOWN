#!/bin/bash
# start_chest_render.sh: split video 8 shots into 3 balanced render queues (by frame count x shot cost) and start them,
# plus the auto-assembly that runs final_chest.py when all queues are done.
cd "$(dirname "$0")"
python3 - <<'PY' > out/chest/queues.txt
import json
T = json.load(open('out/chest/voice_timing.json'))
heavy = {'c02': 1.6, 'c10': 1.4, 'c20': 1.6, 'c11': 1.3, 'c31': 1.3}
jobs = sorted(((round(s['cut_end'] * 24) - round(s['cut'] * 24)) * heavy.get(s['id'], 1.0), s['id']) for s in T['shots'])[::-1]
Q = [[0, []] for _ in range(3)]
for cost, sid in jobs:
    q = min(Q, key=lambda x: x[0])
    q[0] += cost
    q[1].append(sid)
for c, ids in Q:
    print(' '.join(sorted(ids)))
PY
rm -f out/chest/Q1.log out/chest/Q2.log out/chest/Q3.log out/chest/final.log
i=1
while IFS= read -r line; do
  [ -n "$line" ] && setsid nohup ./render_q.sh chest_full.py out/chest Q$i $line >> out/chest/Q$i.log 2>&1 < /dev/null &
  i=$((i+1))
done < out/chest/queues.txt
setsid nohup ./auto_final_chest.sh > /dev/null 2>&1 < /dev/null &
echo "$(date -u +%T) video 8 render started" >> out/chest/started.log
cat out/chest/queues.txt
