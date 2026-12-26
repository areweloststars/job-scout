#!/bin/bash
# 예수님의 대사 가운데 목소리가 먼 것만 새로(jesfix.py), 바뀐 장만 다시 이어 붙이고 받아써 확인
cd "$(dirname "$0")"; . ./env.sh; export PATH="$PWD/venv/bin:$PATH"; C=/home/user/job-scout/tools/voice/cast; L=log/jf.log; say(){ echo "$(date -u +%T) $*" >> $L; }
rm -f $L  # 고리 안의 ffmpeg이 장 목록(표준 입력)을 먹어 버리므로 < /dev/null을 꼭 붙인다
python $C/jesfix.py list > log/jf-list.log 2>&1
for b in mrk luk jhn; do say 만들기 $b; ONLY=@cast/jesfix-$b.json python $C/say.py $b jes 57 12 > log/jf-say-$b.log 2>&1 || { say 실패 say $b; exit 1; }; done
say 고르기; python $C/jesfix.py pick > log/jf-pick.log 2>&1 || { say 실패 pick; exit 1; }
while read -r b ch; do [ -n "$b" ] || continue; say 붙이기 $b $ch; python -u $C/mix.py $b $ch < /dev/null > log/jf-mix-$b.log 2>&1 && python $C/mix.py $b join > log/jf-join-$b.log 2>&1 || { say 실패 mix $b; exit 1; }; done < cast/jesfix-ch.txt
while read -r b ch; do [ -n "$b" ] || continue; say 확인 $b; python -u $C/check.py $b $ch < /dev/null > log/jf-check-$b.log 2>&1 || { say 실패 check $b; exit 1; }; done < cast/jesfix-ch.txt
say 다 됨
