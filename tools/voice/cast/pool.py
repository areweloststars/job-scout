# 본목소리를 '실제로 나온 목소리'끼리 잘 갈리게 다시 정한다. anchor.py는 본보기 소리끼리 견주었지만, 화자 벡터로 옮겨 가면 서로 가까워져서(베드로·도마·나다나엘이 .8) 한 사람처럼 들릴 수 있었다
#   python pool.py make 씨앗 → cast/pool/사람~후보.npy: 사람마다 열두어 가지 후보로 같은 글을 하나씩 읽힌다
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
if __name__=='__main__':
    W,CH=who(); F=json.load(open('cast/an.json')); OP={w:options(w,F,W) for w in IND}
    if _A[1]=='make':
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
