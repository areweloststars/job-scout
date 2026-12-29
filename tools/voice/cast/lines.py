# 예수님 말고 다른 사람들의 대사: 줄마다 배역과 마음을 적은 설명으로 씨앗을 바꿔 여러 번 만들고, 받아쓰기가 맞고 그 사람의 다른 대사와 목소리가 닮은 것을 고른다.
#   python lines.py mrk 씨앗… → cast/ln/토막.씨앗-번호.npy (ONLY=토막,토막… 이면 그 대사만) · python lines.py mrk pick → cast/lines-mrk.json {토막: 고른 이름}, cast/anchor.json {사람: 목소리 벡터}
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']
from voices import *; import parts as P, collections
b=sys.argv[1]; C=P.cast(b); D='cast/ln'
LAY={'mob':3}  # 여럿이 함께 외치는 대사는 목소리를 겹친다
def items(): return [p for n in range(1,P.NCH[b]+1) for p in P.parts(b,n) if p['who'] not in ('nar','jes')]
def one(p,w=None): w=w or p['who']; return desc(C.WHO[w],C.MIND[p['mind']])
if __name__=='__main__' and sys.argv[2]!='pick':
    I=items(); K=4; ON=set(os.environ.get('ONLY','').split(','))-{''}; I=[p for p in I if not ON or p['id'] in ON]  # ONLY=토막,토막…: 그 대사만 새로
    for sd in map(int,sys.argv[2:]): design([(f"{p['id']}.{sd}-{i}",p['txt'],one(p)) for p in I for i in range(K)],sd,D,maxr=8)
elif __name__=='__main__':
    # 본목소리(anchor.py)가 있는 사람은 keep.py로 만든 것 가운데 그 사람 목소리의 가운데와 가장 닮은 것, 무리와 한 번만 말하는 사람은 그 장의 다른 사람들과 갈리는 것을 고른다
    from anchor import key; from sv import vecs,emb
    HOT=set('order wow angry rage mock protest scream shout vow sneer preach joy panic beg merry cheer demand curse rebuke love plead deny eager'.split()); LOW=set('awe low fear hope shame grim soft thought plot lure long sad ang'.split())
    V3=json.load(open('cast/voices3.json')); AN=V3; from anchor import want
    I=items(); N={p['id']:sorted(f[:-4] for f in os.listdir(D) if f.endswith('.npy') and f.startswith(p['id']+'.')) for p in I}
    for p in I:
        if key(p['who']) in AN: N[p['id']]=[n for n in N[p['id']] if '.k' in n] or N[p['id']]
    from cut import capped; CUT=capped(b); N={i:[n for n in v if n not in CUT] or v for i,v in N.items()}; print('길이에서 잘린 것',len(CUT),'다 잘린 대사',[i for i,v in N.items() if v and all(n in CUT for n in v)],flush=True)
    names=[n for v in N.values() for n in v]; T={n:p['txt'] for p in I for n in N[p['id']]}; f=f'cast/lines-{b}-f.json'; O=json.load(open(f)) if os.path.exists(f) else {}; new=[n for n in names if n not in O]
    for i in range(0,len(new),200): k=new[i:i+200]; O|=feats(wavs(D,k),{n:T[n] for n in k}); json.dump(O,open(f,'w'),ensure_ascii=False); print(i+len(k),'/',len(new),flush=True)
    W=wavs(D,names); BD={n:odd(W[n],P.syl(T[n])) for n in names}; X=vecs(D,names); CH=collections.defaultdict(set); S={}; R=collections.defaultdict(list); [CH[p['id'][:6]].add(key(p['who'])) for p in I]
    # 한 사람의 실제 목소리는 그 사람 대사들의 가운데(담담한 것들의 평균)로 본다. 책이 바뀌어도 같은 값을 쓰게 cast/cen3.json에 적어 둔다(처음 본목소리와는 .6쯤이지만 저희끼리는 .87로 한 사람이다)
    fc='cast/cen3.json'; Q=json.load(open(fc)) if os.path.exists(fc) else {}; unit=lambda v: v/np.linalg.norm(v)
    for k in {key(p['who']) for p in I if key(p['who']) in V3}-set(Q):
        al=[(n,p['mind']) for p in I if key(p['who'])==k for n in N[p['id']] if '.k' in n]; g=[n for n,m in al if m not in HOT] or [n for n,m in al]
        if g: Q[k]={'v':[float(x) for x in unit(np.mean([X[n] for n in g],0))],'hz':float(np.median([O[n]['hz'] for n in g]))}
    json.dump(Q,open(fc,'w')); AN={k:np.array(q['v'],'float32') for k,q in Q.items()}; J3=json.load(open('cast/jes-ref3.json')); JV=unit(np.mean(list(vecs('cast/jes3',list(J3.values())).values()),0))
    was=json.load(open(f'cast/lines-{b}.json')) if os.environ.get('GRP')=='old' else {}  # GRP=old: 무리와 한 번만 말하는 사람은 전에 고른 것 그대로 둔다
    for p in I:
        if key(p['who']) not in AN and p['id'] in was: S[p['id']]=was[p['id']]; continue
        k,mi=key(p['who']),p['mind']; near=[JV]+[AN[u] for u in CH[p['id'][:6]] if u in AN and u!=k]
        def sc(n):
            o=O[n]; s=-3*o['err']-.5*max(0,o['run']-2)+.12*o['mos']-BD[n]; far=max(float(X[n]@v) for v in near)
            if k not in AN: return s-.6*max(0,far-.35)
            up=12*np.log2(o['hz']/Q[k]['hz']); off=abs(12*np.log2(o['hz']/want(C.WHO[p['who']]))); return s+(1.2 if mi in HOT else 1.6 if mi in LOW else 2)*float(X[n]@AN[k])-.4*max(0,far-.45)-.12*max(0,12*np.log2(o['hz']/(215 if C.WHO[p['who']][1][0]=='M' else 330)))+(.25*float(np.clip(up/5,-.6,1)) if mi in HOT else -.05*max(0,abs(up)-4)-.04*max(0,off-4))
        n=max(N[p['id']],key=sc); o=O[n]; S[p['id']]=n; a=float(X[n]@AN[k]) if k in AN else 0; R[k].append(a); far=max(float(X[n]@v) for v in near); print(k,mi,n,f"본목소리와 {a:.2f} 남과 {far:.2f} 자연 {o['mos']:.1f} 어긋남 {o['err']:.2f} 높이 {o['hz']:.0f} 폭 {o['st']:.0f} {o['sec']:.1f}초",'|',p['txt'][:26],'' if o['err']<=.12 and o['run']<=3 else '★ '+o['asr'][:60],'★ 길이가 이상함' if BD[n] else '','★ 목소리가 멀다' if k in AN and a<.6 else '')
    json.dump(S,open(f'cast/lines-{b}.json','w'),ensure_ascii=False,indent=0)
    for k,v in sorted(R.items(),key=lambda t:-len(t[1])):
        if k in AN: print(k,len(v),'대사 본목소리와',round(float(np.mean(v)),2),'가장 먼',round(min(v),2))
