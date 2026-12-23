#!/bin/bash
# 한 책: 만들기 → 확인 → 어긋난 묶음만 두 번까지 다시
cd "$(dirname "$0")"; . ./env.sh; b=$1
for t in 1 2 3; do ./venv/bin/python gen.py $b $t && ./venv/bin/python post.py $b $t; done 2>&1 | grep --line-buffered "묶음\|걸음\|초\|안 끝남\|Error\|error\|받아쓰기" 
echo "$b 끝"
