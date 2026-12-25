# python3 tools/gospels/scene_check.py <책>   연출표 검사: 절이 있는가, 낱말이 쉬운 번역에 있는가, 소리 이름이 있는가, 빛 이름, 감각 줄 길이, 순서
import sys,re,json,subprocess,importlib.util
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); b=sys.argv[1]
s=importlib.util.spec_from_file_location(b,f'{R}/content/{b}/scene.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
t=subprocess.run(['python3',__file__.replace('scene_check','scene_text'),b,*map(str,sorted(m.S))],capture_output=True,text=True,cwd=R).stdout
V={}
for l in t.split('\n'):
    k=re.match(r'(\d+:\d+) (.*)',l)
    if k: V[k[1]]=k[2]
A=json.load(open(R+'/tools/sound/sounds.json')); LI='blackout dark dawn day dusk fire gold lamp night predawn stone storm sun water'.split(); n=0
order=list(V)
for c in sorted(m.S):
    last=-1
    for v,li,snd,x in m.S[c]:
        if v not in V: print('없는 절',v); n+=1; continue
        if order.index(v)<=last: print('순서',v); n+=1
        last=order.index(v)
        if li not in LI: print('빛',v,li); n+=1
        if len(x)>26: print('길다',v,len(x),x); n+=1
        nq=lambda s: re.sub(r'[^가-힣0-9]','',s)
        for w in re.findall('“([^”]*)”',x):
            if nq(w) not in nq(''.join(V[k] for k in order if k.startswith(f'{c}:'))): print('인용 다름',v,w); n+=1
        for q in snd.split():
            k=q.split(':')[0]
            if k not in A or not A[k]['loop']: print('이어지는 소리 없음',v,k); n+=1
    if m.S[c][0][0]!=f'{c}:1': print('첫 절 아님',c); n+=1
    for v,w,k,g in m.C.get(c,[]):
        if v not in V: print('없는 절',v,w); n+=1; continue
        if w.rstrip('>') not in V[v]: print('낱말 없음',v,w,'|',V[v][:230]); n+=1
        if k[0]!='=' and (k not in A or A[k]['loop']): print('소리 없음',v,k); n+=1
print(b,'장면',sum(map(len,m.S.values())),'소리',sum(map(len,m.C.values())),'문제',n)
