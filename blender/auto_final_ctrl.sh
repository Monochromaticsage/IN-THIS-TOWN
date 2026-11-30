#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/ctrl/Q1.log && grep -q ALLDONE out/ctrl/Q2.log && grep -q ALLDONE out/ctrl/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_ctrl.py > out/ctrl/final.log 2>&1 && echo FINAL_OK >> out/ctrl/final.log || echo FINAL_FAIL >> out/ctrl/final.log
