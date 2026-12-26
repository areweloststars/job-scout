#!/bin/bash
# v3b.sh: 누가·마가도 본목소리 하나로(예수님과 여러 번 말하는 38명만 다시 만들고, 해설·무리·한 번만 말하는 사람은 그대로). v3a.sh가 끝난 뒤에 돌린다
cd "$(dirname "$0")"; . ./env.sh; export PATH="$PWD/venv/bin:$PATH"; C=/home/user/job-scout/tools/voice/cast; L=log/v3.log
st(){ n=$1; shift; [ -e v3/$n ] && return 0; echo "$(date -u +%T) 시작 $n" >> $L; if "$@" > log/v3-$n.log 2>&1; then touch v3/$n; echo "$(date -u +%T) 끝 $n" >> $L; else echo "$(date -u +%T) 실패 $n" >> $L; exit 1; fi; }
jespick(){ b=$1; python $C/pick.py $b jes; for s in 77 78 79; do [ "$(cat cast/jes-$b-bad.json)" = "[]" ] && break; ONLY=@cast/jes-$b-bad.json python $C/say.py $b jes $s 3; python $C/pick.py $b jes; done; true; }
mkdir -p v3 cast/old_sy
for b in luk mrk; do [ $b = luk ] && s=48 || s=49
st keep-$b python $C/keep.py make 82 6 $b
[ -e v3/mv-$b ] || { python -c "
import sys,os,glob; sys.path[:0]=['$C']; sys.argv=['x','$b','0']; import parts as P
for n in range(1,P.NCH['$b']+1):
    for p in P.parts('$b',n):
        if p['who']=='jes':
            for f in glob.glob('cast/sy/'+p['id']+'.*'): os.rename(f,'cast/old_sy/'+os.path.basename(f))" && cp cast/jes-$b.json cast/old_sy/ && cp cast/lines-$b.json cast/old_sy/ && rm -f cast/jes-$b-f.json cast/jes-$b.json && touch v3/mv-$b; } || exit 1
st jes-$b python $C/say.py $b jes $s 1
st redo-$b jespick $b
st pick-$b env GRP=old python $C/lines.py $b pick
st mix-$b python -u $C/mix.py $b
st join-$b python $C/mix.py $b join
st odd-$b python $C/odd.py $b
st check-$b python -u $C/check.py $b
done
echo "$(date -u +%T) 누가·마가 다 끝남" >> $L
