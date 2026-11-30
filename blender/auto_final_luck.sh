#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/luck/Q1.log && grep -q ALLDONE out/luck/Q2.log && grep -q ALLDONE out/luck/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_luck.py > out/luck/final.log 2>&1 && echo FINAL_OK >> out/luck/final.log || echo FINAL_FAIL >> out/luck/final.log
