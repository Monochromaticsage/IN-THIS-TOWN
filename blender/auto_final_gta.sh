#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/gta/Q1.log && grep -q ALLDONE out/gta/Q2.log && grep -q ALLDONE out/gta/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_gta.py > out/gta/final.log 2>&1 && echo FINAL_OK >> out/gta/final.log || echo FINAL_FAIL >> out/gta/final.log
