#!/bin/bash
# stills_at.sh sid:f1,f2 sid:f ...
cd "$(dirname "$0")"
for a in "$@"; do
  sid=${a%%:*}; fr=${a#*:}; fr=${fr//,/ }
  for i in 1 2 3; do
    /home/user/bvenv/bin/python gta_full.py $sid --still $fr > out/gta/stills/$sid.log 2>&1 && break
  done
  grep -q Saved out/gta/stills/$sid.log && echo "ok $sid" || { echo "FAIL $sid"; grep -E "Error|line [0-9]+" out/gta/stills/$sid.log | tail -3; }
done
