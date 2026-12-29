# 예수님의 대사 가운데 목소리가 한가운데에서 먼 것만 새로 만들어 바꾼다(화자 인식 모델로 잰다. 전의 고르기(pick.py)는 Qwen 화자 벡터를 써서 이런 것을 못 걸렀다)
#   python jesfix.py list          → cast/jesfix-<책>.json(먼 대사들)
#   ONLY=@cast/jesfix-<책>.json python say.py <책> jes 씨앗 몇개   로 더 만든 뒤
#   python jesfix.py pick          → 가장 나은 것으로 cast/jes-<책>.json을 고치고, 바뀐 장을 cast/jesfix-ch.txt에 적는다
import sys; H='/home/user/job-scout/'; A=sys.argv[1:]; sys.argv=['x','mrk','0']; sys.path[:0]=['.',H+'tools/voice/cast',H+'content']
from voices import *; import parts as P, collections; from sv import vecs; from keep import HZJ
u=lambda v:v/np.linalg.norm(v); B=('mrk','luk','jhn'); K={b:[p for n in range(1,P.NCH[b]+1) for p in P.parts(b,n) if p['who']=='jes'] for b in B}; S={b:json.load(open(f'cast/jes-{b}.json')) for b in B}
X={}; [X.update(vecs('cast/sy',[S[b][p['id']] for p in K[b]])) for b in B]; c=u(np.mean([X[S[b][p['id']]] for b in B for p in K[b] if P.syl(p['txt'])>=8],0))
if A[0]=='list':
    for b in B:
        L=[(float(X[S[b][p['id']]]@c),p) for p in K[b]]; far=[(s,p) for s,p in L if s<(.68 if P.syl(p['txt'])>=8 else .55 if P.syl(p['txt'])>=4 else -1)]; json.dump([p['id'] for _,p in far],open(f'cast/jesfix-{b}.json','w')); print(b,len(far),' / '.join(f"{p['id'][4:]} {p['mind']} {s:.2f} {p['txt'][:14]}" for s,p in sorted(far,key=lambda t:t[0])),flush=True)
else:
    ch=[]
    for b in B:
        F=set(json.load(open(f'cast/jesfix-{b}.json'))); Q=[p for p in K[b] if p['id'] in F]; N={p['id']:sorted({f[:-4] for f in os.listdir('cast/sy') if f.endswith('.npy') and f.startswith(p['id']+'.')}|{S[b][p['id']]}) for p in Q}; al=[n for v in N.values() for n in v]
        if not al: continue
        T={n:p['txt'] for p in Q for n in N[p['id']]}; Z=wavs('cast/sy',al); O=feats(Z,T); Y=vecs('cast/sy',al)
        for p in Q:
            def sc(n): o=O[n]; return -3*o['err']-.5*max(0,o['run']-2)+.12*o['mos']-odd(Z[n],P.syl(p['txt']))+2.2*float(Y[n]@c)-.06*max(0,abs(12*np.log2(o['hz']/HZJ.get(p['mind'],100)))-4)
            w=S[b][p['id']]; n=max(N[p['id']],key=sc); n=n if sc(n)>sc(w)+.12 else w; print(b,p['id'][4:],p['mind'],p['txt'][:22],'|',f"{float(Y[w]@c):.2f} → {float(Y[n]@c):.2f}",n,f"자연 {O[n]['mos']:.1f} 어긋남 {O[n]['err']:.2f} 높이 {O[w]['hz']:.0f}→{O[n]['hz']:.0f} {O[n]['sec']:.1f}초",'' if O[n]['err']<=.08 else '★ '+O[n]['asr'][:50],flush=True)
            if n!=w: S[b][p['id']]=n; ch.append((b,int(p['id'][4:6])))
        json.dump(S[b],open(f'cast/jes-{b}.json','w'),ensure_ascii=False,indent=0)
    open('cast/jesfix-ch.txt','w').write('\n'.join(f"{b} {' '.join(map(str,sorted({n for x,n in ch if x==b})))}" for b in B if any(x==b for x,_ in ch))+'\n')
