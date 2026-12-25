# 묵상 질문(me)만 갈아 끼운다(인용이 그 요점의 절에 있는지 본다): python3 tools/gospels/me.py lev 질문.txt [write]. 질문.txt는 “장-요점|질문”
import sys,re,json,importlib.util as iu
import os
R=os.path.dirname(os.path.abspath(__file__))+'/../../'; b,f=sys.argv[1:3]; W='write' in sys.argv
han=json.load(open(os.environ['GOSPEL_REF']+f'/han-{b}.json',encoding='utf-8'))
def mod(n):
    s=iu.spec_from_file_location('c',f'{R}content/{b}/ch{n:02d}.py'); x=iu.module_from_spec(s); s.loader.exec_module(x); return x
N={}
for l in open(f,encoding='utf-8'):
    if l.strip(): k,t=l.rstrip('\n').split('|',1); c,i=map(int,k.split('-')); assert (c,i) not in N,k; N[c,i]=t
nz=lambda s:re.sub(r'\s+','',s); bad=0; done=0; seen={}
for c in sorted({c for c,_ in N}):
    m=mod(c); p=f'{R}content/{b}/ch{c:02d}.py'; t=open(p,encoding='utf-8').read(); V=han[str(c)]; V=V.get('verses',V)
    for i,x in enumerate(m.PTS,1):
        if (c,i) not in N: continue
        new=N[c,i]; r=x['r'].replace('–','-'); 
        if not new.endswith('?'): print('물음표 없음',c,i); bad+=1
        if new in seen: print('같은 질문',c,i); bad+=1
        seen[new]=1
        for q in re.findall(r'‘(.*?)’',new):
            a=[int(v) for v in re.findall(r'\d+',x['r'].split(':',1)[1].split(':')[-1] if x['r'].count(':')==1 else '')]
            src=''.join(V.values()); rng=''.join(v for k,v in V.items() if a and a[0]<=int(k)<=a[-1]) if len(a)>=1 else src
            if nz(q) not in nz(rng): print('인용 확인',c,i,x['r'],q,'(장 안에는 있음)' if nz(q) in nz(src) else '(없음)'); bad+=1
        o=f'me="{x["me"]}"'
        if t.count(o)!=1: print('자리 못 찾음',c,i,t.count(o)); bad+=1; continue
        t=t.replace(o,f'me="{new}"'); done+=1
    if W and not bad: open(p,'w',encoding='utf-8').write(t)
    if len(m.PTS)!=sum(1 for k in N if k[0]==c): print('빠진 요점',c,len(m.PTS))
print(b,'질문',done,'확인할 것',bad,'긴 것',max(map(len,N.values())))
