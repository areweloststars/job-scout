# 본목소리를 '실제로 나온 목소리'끼리 잘 갈리게 다시 정한다. anchor.py는 본보기 소리끼리 견주었지만, 화자 벡터로 옮겨 가면 서로 가까워져서(베드로·도마·나다나엘이 .8) 한 사람처럼 들릴 수 있었다
#   python pool.py make 씨앗 → cast/pool/사람~후보.npy: 사람마다 열두어 가지 후보로 같은 글을 하나씩 읽힌다
#   python pool.py real 씨앗 → cast/real: 네 번 넘게 말하는 사람은 좋은 후보 여섯으로 실제 대사 다섯 줄씩을 마음을 담아 읽힌다(담담한 글 하나로는 마음이 담겼을 때의 목소리를 알 수 없었다. 베드로가 담담할 때 예수님과 .40, 실제 대사로는 .65)
#   python pool.py pick2    → 실제 대사로 다시 고른다
#   python pool.py pick     → cast/voices3.json {사람: 후보}   후보 = 본보기[^늘이기][+붙박이 목소리*무게]
#   붙박이 목소리는 모델에 들어 있는 아홉 사람(Apache 2.0). 그대로 쓰지 않고 우리 본보기와 섞는다
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast',H+'content']; _A=sys.argv; sys.argv=['x','mrk','0']
import re,json,os,collections; from anchor import *; from keep import Keep,save; from sv import vecs; sys.argv=_A
MEN,WOMEN=['ryan','aiden','uncle_fu','eric','dylan'],['serena','vivian','ono_anna','sohee']; TXT='저는 그 일을 처음부터 지켜보았습니다. 이제 제가 보고 들은 대로 말씀드리겠습니다.'
def parts_of(c): m=re.match(r'^(.+?\.\d+-\d+(?:r\d+)?)(?:\^([\d.]+))?(?:\+(\w+)\*([\d.]+))?$',c); return m[1],float(m[2] or 1),m[3],float(m[4] or 0)
def vectors(L,E0,ids):  # {후보: 화자 자리에 넣을 벡터}. 늘이기는 남녀 평균에서 멀어지는 쪽으로
    M0=[f'{w}.71-{i}' for w in ('pet','pil','nic','smn','jud','cen','sam','mth','mgd','eli','mar','mam') for i in (1,3,5)]; B=sorted({parts_of(c)[0] for c in L}|set(M0)); w=wavs('cast/an',B); X=dict(zip(B,xvec_many([w[n] for n in B],unit=False))); W=who()[0]; S={n:W[n.split('.')[0]][1][0]=='M' for n in B}; mean={s:np.mean([X[n] for n in M0 if S[n]==s],0) for s in (True,False)}; O={}
    for c in L:
        a,k,b,g=parts_of(c); x=X[a]; r=np.linalg.norm(x); x=mean[S[a]]+k*(x-mean[S[a]])
        if b: e=E0[ids[b]].float().numpy(); x=(1-g)*x+g*e*r/np.linalg.norm(e)
        O[c]=torch.from_numpy(np.asarray(x*r/np.linalg.norm(x))).float()
    return O
def options(w,F,W):
    f=lambda r: max((n for n in F if n.startswith(w+'.')),key=lambda n: .3*F[n]['mos']-4*F[n]['err']-F[n]['odd']-.1*max(0,abs(12*np.log2(F[n]['hz']*r/100/want(W[w])))-1))+('' if r==100 else f'r{r}'); men=W[w][1][0]=='M'
    return [f(84),f(90),f(100),f(110)]+[f'{f(84)}^1.8',f'{f(110)}^1.8']+[f'{f(100)}+{b}*0.5' for b in (MEN if men else WOMEN)]+([f'{f(84)}+uncle_fu*0.5',f'{f(110)}+eric*0.5'] if men else [f'{f(84)}+serena*0.5'])
HOT=set('order wow angry rage mock protest scream shout vow sneer preach joy panic beg merry cheer demand curse rebuke love plead deny eager'.split())
def real(k=5):  # {사람: [(줄, 글, 지시, 마음)]}: 마음이 고루 섞이게 k줄
    O={}
    for b in ('mrk','luk','jhn'):
        C=P.cast(b)
        for n in range(1,P.NCH[b]+1):
            for p in P.parts(b,n):
                if key(p['who']) in IND: O.setdefault(key(p['who']),[]).append((p['id'],p['txt'],desc(C.WHO[p['who']],C.MIND[p['mind']]),p['mind'],P.syl(p['txt'])))
    R={}
    for w,L in O.items():
        if len(L)<4: continue
        L=[l for l in L if 9<=l[4]<=45] or L; S=[]; seen=set()
        for l in sorted(L,key=lambda l:(l[3] in HOT,abs(l[4]-22))):
            if l[3] not in seen: seen.add(l[3]); S.append(l)
        calm=[l for l in S if l[3] not in HOT]; hot=[l for l in S if l[3] in HOT]; S=calm[:3]+hot[:2]; S+=[l for l in sorted(L,key=lambda l:abs(l[4]-22)) if l not in S][:k-len(S)]; R[w]=S[:k]
    return R
if __name__=='__main__':
    W,CH=who(); F=json.load(open('cast/an.json')); OP={w:options(w,F,W) for w in IND}
    if _A[1] in ('real','pick2'):
        R=real(); G=json.load(open('cast/pool.json')); z=np.load('cast/sv.npz'); u=lambda v:v/np.linalg.norm(v); J3=json.load(open('cast/jes-ref3.json')); J=u(np.mean([z['jes3/'+n] for n in J3.values()],0)); S0=json.load(open('cast/voices3.json')); near2=collections.Counter(); NL=collections.Counter()
        def st(w,c): o=G[f'{w}~{c}']; h=12*np.log2(o['hz']/want(W[w])); return .3*o['mos']-4*o['err']-o['odd']-.1*max(0,abs(h)-3)-(.2*max(0,12*np.log2(o['hz']/172)) if W[w][1][0]=='M' else 0)-1.5*max(0,float(z[f'pool/{w}~{c}']@J)-.4)
        K={w:sorted(OP[w],key=lambda c:-st(w,c))[:6] for w in R}
        if _A[1]=='real':
            m=Keep(MD+'CustomVoice',B=32,T=400,seed=int(_A[2])); V=vectors(sorted({c for v in K.values() for c in v}),m.E0,json.load(open(MD+'CustomVoice/config.json'))['talker_config']['spk_id']); save(m,[(f'{w}~{c}~{l[0]}',l[1],(l[2],V[c])) for w in R for c in K[w] for l in R[w]],'cast/real')
        else:
            for b in ('mrk','luk','jhn'):
                for n in range(1,P.NCH[b]+1):
                    q_=[key(p['who']) for p in P.parts(b,n) if p['who']!='nar']; NL.update(q_); near2.update(tuple(sorted((a,c))) for i,a in enumerate(q_) for c in q_[i+1:i+3] if a!=c)
            al=[f'{w}~{c}~{l[0]}' for w in R for c in K[w] for l in R[w]]; Z=wavs('cast/real',al); X=vecs('cast/real',al); f='cast/real.json'; F=json.load(open(f)) if os.path.exists(f) else {}; new=[n for n in al if n not in F]
            if new: F|=feats({n:Z[n] for n in new},{n:next(l[1] for l in R[n.split('~')[0]] if l[0]==n.split('~')[2]) for n in new},asr=False); json.dump(F,open(f,'w'),ensure_ascii=False)
            D={}
            for w in R:
                for c in K[w]:
                    g=[f'{w}~{c}~{l[0]}' for l in R[w]]; Y=np.array([X[n] for n in g]); H=Y@Y.T; cal=[F[f'{w}~{c}~{l[0]}']['hz'] for l in R[w] if l[3] not in HOT] or [F[n]['hz'] for n in g]; hz=float(np.median(cal)); own=float((H.sum()-len(g))/(len(g)*(len(g)-1))) if len(g)>1 else .65; mos=float(np.mean([F[n]['mos'] for n in g])); h=12*np.log2(hz/want(W[w])); D[w,c]=dict(v=u(Y.mean(0)),own=own,hz=hz,mos=mos,q=.7*mos-1.2*max(0,3.2-mos)*(1+.3*np.log(NL[w]))+1.6*own-(.16 if h>0 else .08)*max(0,abs(h)-2.5)-(.2*max(0,12*np.log2(hz/172)) if W[w][1][0]=='M' else 0)-(.1 if '+' in c else 0))
            fixv={w:u(z[f'pool/{w}~{c}']) for w,c in S0.items() if w not in R}; pen=lambda s:max(0,s-.5)+2*max(0,s-.7)
            def wt(a,b): k=tuple(sorted((a,b))); return 0 if set(k)=={'jhn','jam'} else .1 if set(k)=={'mar','mam'} else (2.5 if near2[k] else 1. if CH[a]&CH[b] else .45)*(1+.4*np.log(max(1,min(NL[a],NL[b]))))
            wj=lambda w: 5 if w=='pet' else 3 if near2[tuple(sorted((w,'jes')))]>2 else 1.2; best=None; M=list(R); vec=lambda S,b: D[b,S[b]]['v'] if b in S else fixv[b]
            for s_ in range(60):
                r=np.random.default_rng(s_); S={w:K[w][r.integers(len(K[w]))] for w in M}
                for _ in range(10):
                    was=dict(S)
                    for w in M: S[w]=max(K[w],key=lambda c: D[w,c]['q']-wj(w)*pen(float(D[w,c]['v']@J))-sum(wt(w,o)*pen(float(D[w,c]['v']@vec(S,o))) for o in [*M,*fixv] if o!=w))
                    if S==was: break
                Q=sum(D[w,S[w]]['q']-wj(w)*pen(float(D[w,S[w]]['v']@J)) for w in M)-sum(wt(a,b)*pen(float(vec(S,a)@vec(S,b))) for i,a in enumerate(M) for b in [*M[:i],*fixv])
                if best is None or Q>best[0]: best=(Q,dict(S))
            S=best[1]
            for w in sorted(M,key=lambda w:-NL[w]):
                for c in K[w]: d=D[w,c]; nr=sorted(((float(d['v']@vec(S,o)),o) for o in [*M,*fixv] if o!=w and CH[o]&CH[w]),reverse=True)[:2]; na=sorted(((float(d['v']@vec(S,o)),o) for o in [*M,*fixv] if o!=w),reverse=True)[:2]; print(f"{'→' if c==S[w] else '  '}{w:4}{NL[w]:3} {c:26} 저희끼리 {d['own']:.2f} 자연 {d['mos']:.2f} 높이 {d['hz']:.0f}({want(W[w])}) 예수님 {float(d['v']@J):.2f} 한 장",' '.join(f'{o} {s:.2f}' for s,o in nr),'모두',' '.join(f'{o} {s:.2f}' for s,o in na))
            json.dump(S0|S,open('cast/voices3.json','w'),indent=0); A=[float(D[a,S[a]]['v']@D[b,S[b]]['v']) for i,a in enumerate(M) for b in M[:i] if W[a][1][0]==W[b][1][0]]; print('주요 인물끼리(같은 성별) 평균',round(float(np.mean(A)),2),'.7 넘는 짝',sum(a>.7 for a in A),'/',len(A))
    elif _A[1]=='make':
        m=Keep(MD+'CustomVoice',B=32,T=300,seed=int(_A[2])); V=vectors([c for v in OP.values() for c in v],m.E0,json.load(open(MD+'CustomVoice/config.json'))['talker_config']['spk_id']); save(m,[(f'{w}~{c}',TXT,(desc(W[w],CALM),V[c])) for w,v in OP.items() for c in v],'cast/pool')
    else:
        al=[f'{w}~{c}' for w,v in OP.items() for c in v]; al=[n for n in al if os.path.exists(f'cast/pool/{n}.npy')]; Z=wavs('cast/pool',al); X=vecs('cast/pool',al); f='cast/pool.json'; G=json.load(open(f)) if os.path.exists(f) else {}; new=[n for n in al if n not in G]
        if new: G|=feats({n:Z[n] for n in new},{n:TXT for n in new}); [G[n].update(odd=odd(Z[n],P.syl(TXT))) for n in new]; json.dump(G,open(f,'w'),ensure_ascii=False)
        J3=json.load(open('cast/jes-ref3.json')); u=lambda v:v/np.linalg.norm(v); fix={'jes':u(np.mean(list(vecs('cast/jes3',list(J3.values())).values()),0))}; NL=collections.Counter(); near2=collections.Counter()
        for b in ('mrk','luk','jhn'):
            for n in range(1,P.NCH[b]+1):
                q_=[key(p['who']) for p in P.parts(b,n) if p['who']!='nar']; NL.update(q_); near2.update(tuple(sorted((a,c))) for i,a in enumerate(q_) for c in q_[i+1:i+3] if a!=c)
        def q(w,n): o=G[n]; h=12*np.log2(o['hz']/want(W[w])); return .3*o['mos']-4*o['err']-.4*max(0,o['run']-2)-o['odd']-.12*max(0,abs(h)-2.5)-(.2*max(0,12*np.log2(o['hz']/172)) if W[w][1][0]=='M' else 0)-(.12 if '+' in n else 0)-(.08 if '^' in n else 0)
        def wt(a,b): k=tuple(sorted((a,b))); return 0 if set(k)=={'jhn','jam'} else .15 if set(k)=={'mar','mam'} else (8 if 'pet' in k else 3 if near2[k]>2 else 1) if 'jes' in k else (2.5 if near2[k] else 1. if CH[a]&CH[b] else .4)*(1+.5*np.log(min(NL[a],NL[b])))
        T={(a,b):wt(a,b) for a in IND for b in [*IND,*fix] if a!=b}; N={w:[n for n in al if n.startswith(w+'~')] for w in IND}; M={n:{m:float(X[n]@X[m]) for m in al} for n in al}; JS={n:float(X[n]@fix['jes']) for n in al}; best=None; pen=lambda s: max(0,s-.4)+2*max(0,s-.65)
        for st in range(80):
            r=np.random.default_rng(st); S={w:N[w][r.integers(len(N[w]))] for w in IND}
            for _ in range(10):
                was=dict(S)
                for w in IND: S[w]=max(N[w],key=lambda n: q(w,n)-T[w,'jes']*pen(JS[n])-sum(T[w,u_]*pen(M[n][S[u_]]) for u_ in IND if u_!=w))
                if S==was: break
            J=sum(q(w,S[w])-T[w,'jes']*pen(JS[S[w]]) for w in IND)-sum(T[a,b]*pen(M[S[a]][S[b]]) for i,a in enumerate(IND) for b in IND[:i])
            if best is None or J>best[0]: best=(J,dict(S))
        S=best[1]; json.dump({w:n.split('~')[1] for w,n in S.items()},open('cast/voices3.json','w'),indent=0)
        for w in IND: o=G[S[w]]; nr=sorted(((M[S[w]][S[v]],v) for v in IND if v!=w),reverse=True)[:3]; ch=sorted(((M[S[w]][S[v]],v) for v in IND if v!=w and CH[v]&CH[w]),reverse=True)[:2]; print(f"{w:4}{W[w][0][:8]:9} {S[w].split('~')[1]:26} 높이 {o['hz']:.0f}({want(W[w])}) 자연 {o['mos']:.1f} 어긋남 {o['err']:.2f} 예수님 {JS[S[w]]:.2f} | 한 장에서",' '.join(f'{v} {s:.2f}' for s,v in ch),'| 모두에서',' '.join(f'{v} {s:.2f}' for s,v in nr))
        A=[M[S[a]][S[b]] for i,a in enumerate(IND) for b in IND[:i] if W[a][1][0]==W[b][1][0]]; print('같은 성별끼리 평균',round(float(np.mean(A)),2),'0.7 넘는 짝',sum(a>.7 for a in A),'/',len(A)); k=collections.defaultdict(list)
        for n in al: k[re.sub(r'^.+?~.+?\.\d+-\d+','',n) or 'r100'].append(G[n])
        for c,v in k.items(): print('후보',c,len(v),'자연 %.2f 어긋남 %.3f 높이 %.0f'%(np.mean([o['mos'] for o in v]),np.mean([o['err'] for o in v]),np.median([o['hz'] for o in v])))
