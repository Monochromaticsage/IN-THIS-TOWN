#!/bin/bash
# usage: render_resume.sh <shot.py> <frames_dir> <n_frames>
cd "$(dirname "$0")"
for i in $(seq 1 60); do
  n=$(ls "$2" 2>/dev/null | grep -c png)
  [ "$n" -ge "$3" ] && { echo "done $n"; exit 0; }
  # drop possibly-truncated last frame
  last=$(ls "$2" 2>/dev/null | sort | tail -1); [ -n "$last" ] && python3 -c "
from PIL import Image;import sys
try: Image.open(sys.argv[1]).load()
except Exception: import os; os.remove(sys.argv[1])" "$2/$last" 2>/dev/null
  /home/user/bvenv/bin/python "$1" >> "$2.log" 2>&1
  echo "pass $i exit $? frames $(ls "$2" | grep -c png)"
done
