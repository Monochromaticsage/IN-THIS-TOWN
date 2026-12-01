#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/huss/Q1.log && grep -q ALLDONE out/huss/Q2.log && grep -q ALLDONE out/huss/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_huss.py > out/huss/final.log 2>&1 && echo FINAL_OK >> out/huss/final.log || echo FINAL_FAIL >> out/huss/final.log
