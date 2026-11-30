#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/neck/W1.log && grep -q ALLDONE out/neck/W2.log && grep -q ALLDONE out/neck/W3.log; do sleep 30; done
/home/user/bvenv/bin/python final_neck.py > out/neck/final.log 2>&1 && echo FINAL_OK >> out/neck/final.log || echo FINAL_FAIL >> out/neck/final.log
