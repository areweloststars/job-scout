#!/bin/bash
# 마가 → 마태 → 누가 → 요한 차례로: 만들기·확인(one.sh) → 어절 시각(align) → 장마다 MP3와 줄(mix)
cd "$(dirname "$0")"; . ./env.sh
while pgrep -f "one.sh mrk" >/dev/null; do sleep 3; done
for b in "$@"; do
  [ "$b" = mrk ] || ./one.sh $b > log-$b.txt 2>&1
  ./venv/bin/python align.py $b > log-$b-al.txt 2>&1 || { echo "$b 맞추기 실패"; continue; }
  ./venv/bin/python mix.py $b > log-$b-mix.txt 2>&1 || { echo "$b 잇기 실패"; continue; }
  echo "$b 다 됨 $(date -u +%H:%M)"; tail -1 log-$b-mix.txt
done
echo "모두 끝"
