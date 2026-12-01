#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE out/party/Q1.log && grep -q ALLDONE out/party/Q2.log && grep -q ALLDONE out/party/Q3.log; do sleep 30; done
/home/user/bvenv/bin/python final_party.py > out/party/final.log 2>&1 && echo FINAL_OK >> out/party/final.log || echo FINAL_FAIL >> out/party/final.log
