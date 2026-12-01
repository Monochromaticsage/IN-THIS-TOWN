#!/bin/bash
# start_party_render.sh: wait until the video 6 render+assembly is finished, then start the video 7 render queues.
cd "$(dirname "$0")"
until grep -qE "FINAL_OK|FINAL_FAIL" out/huss/final.log 2>/dev/null; do sleep 30; done
rm -f out/party/Q1.log out/party/Q2.log out/party/Q3.log out/party/final.log
i=1
while IFS= read -r line; do
  [ -n "$line" ] && setsid nohup ./render_q.sh party_full.py out/party Q$i $line >> out/party/Q$i.log 2>&1 < /dev/null &
  i=$((i+1))
done < out/party/queues.txt
setsid nohup ./auto_final_party.sh > /dev/null 2>&1 < /dev/null &
echo "$(date -u +%T) video 7 render started" >> out/party/started.log
