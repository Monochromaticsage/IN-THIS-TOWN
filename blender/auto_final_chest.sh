#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/chest/Q1.log && grep -q ALLDONE out/chest/Q2.log && grep -q ALLDONE out/chest/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_chest.py > out/chest/final.log 2>&1 && echo FINAL_OK >> out/chest/final.log || echo FINAL_FAIL >> out/chest/final.log
