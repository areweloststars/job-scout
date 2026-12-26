#!/bin/bash
# 앱 장면을 녹음하는 동안만 목소리 만들기를 멈췄다가 다시 돌린다: recs.sh 책 장:요점:초 …(둘씩 함께)
S=/tmp/claude-0/s/026919356553/scratchpad; b=$1; shift; P=$(pgrep -f "cast/say.py|cast/lines.py|cast/check.py|cast/pick.py|cast/mix.py" | tr '\n' ' ')
trap 'kill -CONT $P' EXIT; kill -STOP $P; cd /home/user/job-scout/tools/voice/check
while [ $# -gt 0 ]; do for a in "$1" "$2"; do [ -n "$a" ] && { IFS=: read c k s <<< "$a"; BOOK=$b VOICE=$S/tts/cast/voice OUT=$S/shots node rec.js $c $k $s > $S/tts/log/rec-$b-$c-$k.log 2>&1 & }; done; wait; shift; [ $# -gt 0 ] && shift; done
