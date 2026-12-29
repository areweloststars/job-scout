# 다 고른 뒤의 확인: 한 사람의 대사끼리 얼마나 같은 목소리인지, 책이 달라도 같은지, 다른 사람과는 얼마나 다른지(화자 인식 모델 벡터의 코사인, cast/sv.npz에 적어 둔 것만 본다)
#   python dist.py   (스크래치의 tts 폴더에서)
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast',H+'content']
import json,numpy as np,collections; import parts as P; from anchor import key,IND
z=np.load('cast/sv.npz'); have=set(z.files); V=json.load(open('cast/voices3.json')); L=collections.defaultdict(list); CH=collections.defaultdict(set); W={}
for b in ('mrk','luk','jhn'):
    S=json.load(open(f'cast/lines-{b}.json')); C=P.cast(b)
    for n in range(1,P.NCH[b]+1):
        for p in P.parts(b,n):
            k=key(p['who'])
            if k in V and S[p['id']] in have: L[k].append((b,P.syl(p['txt']),z[S[p['id']]])); CH[k].add((b,n)); W[k]=C.WHO[p['who']][1][0]
u=lambda v:v/np.linalg.norm(v); cen={k:u(np.mean([x for _,s,x in v if s>=6] or [x for *_,x in v],0)) for k,v in L.items()}
own={k:np.mean([float(x@cen[k]) for _,s,x in v if s>=6] or [1]) for k,v in L.items()}; print('사람',len(L),'대사',sum(map(len,L.values())),'자기 목소리와 평균',round(float(np.mean(list(own.values()))),2),'가장 낮은',sorted((round(float(v),2),k) for k,v in own.items())[:5])
cross=[]
for k,v in L.items():
    B=collections.defaultdict(list); [B[b].append(x) for b,s,x in v if s>=6]
    if len(B)>1:
        q=[u(np.mean(x,0)) for x in B.values()]; cross.append((min(float(a@c) for i,a in enumerate(q) for c in q[:i]),k,'/'.join(B)))
print('책이 달라도 같은 사람',[(round(a,2),k,b) for a,k,b in sorted(cross)])
pr=sorted(((float(cen[a]@cen[c]),a,c,bool(CH[a]&CH[c])) for i,a in enumerate(cen) for c in list(cen)[:i] if W[a]==W[c]),reverse=True); print('같은 성별 짝',len(pr),'평균',round(np.mean([p[0] for p in pr]),2),'.7 넘는 짝',[(round(s,2),a,c,'한 장' if t else '') for s,a,c,t in pr if s>.7]); print('한 장에 함께 나오는 짝',sum(p[3] for p in pr),'평균',round(np.mean([p[0] for p in pr if p[3]]),2),'가까운 것',[(round(s,2),a,c) for s,a,c,t in pr if t][:8])
