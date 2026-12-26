#!/bin/bash
# 본목소리 하나로 다시 만들기(요한 먼저): 본목소리 고르기 → 무리의 대사 → 예수님 본보기·38명 대사 → 예수님 말씀 → 고르기 → 이어 붙이기 → 확인
cd "$(dirname "$0")"; . ./env.sh; export PATH="$PWD/venv/bin:$PATH"; C=/home/user/job-scout/tools/voice/cast; L=log/v3.log
st(){ n=$1; shift; [ -e v3/$n ] && return 0; echo "$(date -u +%T) 시작 $n" >> $L; if "$@" > log/v3-$n.log 2>&1; then touch v3/$n; echo "$(date -u +%T) 끝 $n" >> $L; else echo "$(date -u +%T) 실패 $n" >> $L; exit 1; fi; }
mkdir -p v3 cast/old_sy; while pgrep -f "anchor.py make|say.py jhn jes 47" > /dev/null; do sleep 3; done
st anchor python $C/anchor.py pick
st ids python -c "
import sys; sys.path[:0]=['$C']; sys.argv=['x','jhn','0']
from anchor import IND,key,P
print('IDS='+','.join(p['id'] for n in range(1,P.NCH['jhn']+1) for p in P.parts('jhn',n) if p['who'] not in ('nar','jes') and key(p['who']) not in IND))"
st mob env ONLY=$(grep -h '^IDS=' log/v3-ids.log | cut -c5-) python $C/lines.py jhn 63
st keep python $C/keep.py make 81 6 jes jhn
st jesref python $C/keep.py jespick
[ -e v3/mv ] || { python -c "
import sys,os,glob; sys.path[:0]=['$C']; sys.argv=['x','jhn','0']; import parts as P
for n in range(1,P.NCH['jhn']+1):
    for p in P.parts('jhn',n):
        if p['who']=='jes':
            for f in glob.glob('cast/sy/'+p['id']+'.43-*'): os.rename(f,'cast/old_sy/'+os.path.basename(f))" && rm -f cast/jes-jhn-f.json cast/jes-jhn.json && touch v3/mv; } || exit 1
st jes python $C/say.py jhn jes 47 1
st try python $C/keep.py try 83 jhn pil=pil.71-2r105,pil.71-1r110,pil.71-2r110,pil.71-1r105,pil.71-4r105 jhn=jhn.71-4r110,jhn.71-4r105,jhn.71-3r90,jhn.71-4r90  # 높이가 너무 높게 나온 두 사람
st redo bash redo.sh jhn 77 78 79
st pick python $C/lines.py jhn pick
st mix python -u $C/mix.py jhn
st join python $C/mix.py jhn join
st odd python $C/odd.py jhn
st check python -u $C/check.py jhn
echo "$(date -u +%T) 다 끝남" >> $L
