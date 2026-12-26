#!/bin/bash
# v3c.sh: 세 책의 본목소리를 더 잘 갈리게 다시 정하고(pool.py), 예수님(누가·마가)과 여러 번 말하는 38명의 대사를 다시 만든다. 해설·무리·한 번만 말하는 사람은 그대로. v3a.sh(요한)가 앱에 들어간 뒤에 돌린다
cd "$(dirname "$0")"; . ./env.sh; export PATH="$PWD/venv/bin:$PATH"; C=/home/user/job-scout/tools/voice/cast; L=log/v3.log
st(){ n=$1; shift; [ -e v3/$n ] && return 0; echo "$(date -u +%T) 시작 $n" >> $L; if "$@" > log/v3-$n.log 2>&1; then touch v3/$n; echo "$(date -u +%T) 끝 $n" >> $L; else echo "$(date -u +%T) 실패 $n" >> $L; exit 1; fi; }
jespick(){ b=$1; python $C/pick.py $b jes; for s in 77 78 79; do [ "$(cat cast/jes-$b-bad.json)" = "[]" ] && break; ONLY=@cast/jes-$b-bad.json python $C/say.py $b jes $s 3; python $C/pick.py $b jes; done; true; }
mv1(){ python -c "
import sys,os,glob; sys.path[:0]=['$C']; sys.argv=['x','mrk','0']; import parts as P
for b in ('luk','mrk'):
    for n in range(1,P.NCH[b]+1):
        for p in P.parts(b,n):
            if p['who']=='jes':
                for f in glob.glob('cast/sy/'+p['id']+'.*'): os.rename(f,'cast/old_sy/'+os.path.basename(f))
os.makedirs('cast/old_ln',exist_ok=True)
for f in glob.glob('cast/ln/*.k8*'): os.rename(f,'cast/old_ln/'+os.path.basename(f))" && for b in luk mrk; do cp cast/jes-$b.json cast/lines-$b.json cast/old_sy/; rm -f cast/jes-$b-f.json; done; cp cast/lines-jhn.json cast/old_sy/; cp cast/cen3.json cast/old_sy/; rm -f cast/cen3.json; }
mkdir -p v3 cast/old_sy
while pgrep -f "cast/(keep|say|pick|lines|pool|mix|check|odd)\.py" > /dev/null; do sleep 3; done
st pool python $C/pool.py make 90
st poolpick python $C/pool.py pick
st mv1 mv1
st real python $C/pool.py real 96
st pick2 python $C/pool.py pick2
st keep2 python $C/keep.py make 91 6 luk mrk jhn
st jes-luk python $C/say.py luk jes 48 1
st jes-mrk python $C/say.py mrk jes 49 1
for b in luk mrk jhn; do [ $b = jhn ] || st redo-$b jespick $b; st pick2-$b env GRP=old python $C/lines.py $b pick; done
st long python $C/keep.py long 92 8 luk-01-031
st pick3-luk env GRP=old python $C/lines.py luk pick
st more python $C/keep.py long 93 12 mrk-14-049 mrk-14-073 jhn-01-021 jhn-01-055 jhn-18-026 jhn-18-037 jhn-18-063 jhn-19-007 jhn-19-023 jhn-19-035 jhn-21-013
for b in mrk jhn; do st pick3-$b env GRP=old python $C/lines.py $b pick; done
st cut python $C/cut.py luk mrk jhn
for b in luk mrk jhn; do st mix2-$b python -u $C/mix.py $b; st join2-$b python $C/mix.py $b join; st odd2-$b python $C/odd.py $b; st check2-$b python -u $C/check.py $b; done
echo "$(date -u +%T) 세 책 다 끝남" >> $L
