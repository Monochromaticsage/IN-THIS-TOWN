#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/snake/Q1.log && grep -q ALLDONE out/snake/Q2.log && grep -q ALLDONE out/snake/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_snake.py > out/snake/final.log 2>&1 && echo FINAL_OK >> out/snake/final.log || echo FINAL_FAIL >> out/snake/final.log
