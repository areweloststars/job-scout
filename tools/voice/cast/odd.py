# 고른 토막 가운데 길이가 이상한 것 찾기: 같은 사람·같은 마음의 말 빠르기보다 유난히 느리거나(끝에 숨소리·쉿 소리가 길게 붙은 것), 말 가운데 1.6초 넘게 멈춘 것
#   python odd.py mrk        cast/{nar,jes,lines}-<책>.json을 읽는다. ★ 토막은 다시 고르거나(다른 후보) 다시 만든다
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']
import json,re,os,numpy as np,parts as P
from collections import defaultdict
b=sys.argv[1]; pick={}; [pick.update(json.load(open(f'cast/{f}-{b}.json'))) for f in ('nar','jes','lines') if os.path.exists(f'cast/{f}-{b}.json')]; R=defaultdict(list); O=[]
from voices import shape as _s, sf
def shape(k): f=next((f'{d}/{k}.wav' for d in ('cast/ln','cast/sy') if os.path.exists(f'{d}/{k}.wav')),None); return _s(sf.read(f)[0]) if f else None
syl=P.syl
for n in range(1,P.NCH[b]+1):
    for p in P.parts(b,n):
        k=pick.get(p['id']); s=shape(k) if k else None
        if s: v=syl(p['txt'])/max(.3,s[0]-max(0,s[1]-.5)); R[p['who'] if p['who'] in('nar','jes') else 'etc',p['mind'] if p['who'] in('nar','jes') else ''].append(v); O.append((p,k,s,v))
bad=[]
for p,k,(d,m,at,h),v in O:
    g=R[p['who'] if p['who'] in('nar','jes') else 'etc',p['mind'] if p['who'] in('nar','jes') else '']; q=np.median(g) if len(g)>4 else 4.6; lim=.62 if p['who'] in('nar','jes') else .5
    if m>1.6 or h>.7 or v<q*lim or v>q*1.7: bad.append(p['id']); print('★',k,p['who'],p['mind'],f'{d:.1f}초 음절/초 {v:.1f}(가운데 {q:.1f}) 긴 쉼 {m:.1f}초@{at:.1f} 끝 쉿 {h:.1f}초 |',p['txt'][:50],flush=True)
print(b,'토막',len(O),'이상한 것',len(bad)); json.dump(bad,open(f'cast/odd-{b}.json','w'))
