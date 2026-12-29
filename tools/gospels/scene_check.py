# python3 tools/gospels/scene_check.py <책>   연출표 검사: 절이 있는가, 낱말이 쉬운 번역에 있는가, 소리 이름이 있는가, 빛 이름, 감각 줄 길이, 순서
import sys,re,json,subprocess,importlib.util,scene_opt
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); b=sys.argv[1]
s=importlib.util.spec_from_file_location(b,f'{R}/content/{b}/scene.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.B=getattr(m,'B',{})
for f in sys.argv[2:]:  # 장 하나씩 적은 파일(…-NN.py: S, C, B 목록)을 덮어 검사한다
    import runpy; q=runpy.run_path(f); c=int(re.search(r'(\d+)\.py$',f)[1]); m.S[c],m.C[c],m.B[c]=q['S'],q['C'],q.get('B',[])
only=[int(re.search(r'(\d+)\.py$',f)[1]) for f in sys.argv[2:]]
if only: m.S={c:m.S[c] for c in only}
t=subprocess.run(['python3',__file__.replace('scene_check','scene_text'),b,*map(str,sorted(m.S))],capture_output=True,text=True,cwd=R).stdout
V={}
for l in t.split('\n'):
    k=re.match(r'(\d+:\d+) (.*)',l)
    if k: V[k[1]]=k[2]
A=json.load(open(R+'/tools/sound/sounds.json')); A={**(json.load(open(os.environ['PLAN'])) if os.environ.get('PLAN') else {}),**A}; LI='blackout dark dawn day dusk fire gold lamp night predawn stone storm sun water'.split(); n=0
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
        try: B,o=scene_opt.bed(snd)
        except AssertionError as e: print(v,e); n+=1; continue
        for q in B:
            if q[0] not in A or not A[q[0]]['loop']: print('이어지는 소리 없음',v,q[0]); n+=1
        for q in o.get('x',[]):
            if q[0] not in A or A[q[0]]['loop']: print('드문드문 소리 없음',v,q[0]); n+=1
            if q[1]<4 or not -26<=q[2]<=-8: print('드문드문 때·크기',v,q); n+=1
        if sum(q[1] for q in B)>(3.1 if li=='storm' else 2.1 if any(q[0]=='mob' for q in B) else 1.75) or len(B)>4: print('배경이 많다',v,snd); n+=1
    if m.S[c][0][0]!=f'{c}:1': print('첫 절 아님',c); n+=1
    for v,w,k,g,*o in m.C.get(c,[]):
        try: o=scene_opt.opt(o[0]) if o else {}
        except ValueError as e: print(v,w,e); n+=1
        if v not in V: print('없는 절',v,w); n+=1; continue
        if w.rstrip('>') not in V[v]: print('낱말 없음',v,w,'|',V[v][:230]); n+=1
        if k[0]!='=' and (k not in A or A[k]['loop']): print('소리 없음',v,k); n+=1
    for v,w,t in m.B.get(c,[]):
        if v not in V or not w.endswith('>') or not re.search(re.escape(w[:-1])+r'[^가-힣]*[.?!…]',V[v]): print('쉼: 문장 끝 낱말이 아님',v,w,'|',V.get(v,'')[:200]); n+=1
        elif not .3<=t<=2.5: print('쉼 길이',v,t); n+=1
    if only: print(c,'장: 장면',len(m.S[c]),'효과음',len(m.C.get(c,[])),'쉼',len(m.B.get(c,[])))
print(b,'장면',sum(map(len,m.S.values())),'소리',sum(map(len,m.C.values())),'문제',n)
