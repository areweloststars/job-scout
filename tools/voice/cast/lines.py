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
    from roles import SAME; AN={k:np.array(v) for k,v in json.load(open('cast/anchor.json')).items()} if os.path.exists('cast/anchor.json') else {}  # 앞 책에서 정한 사람마다의 목소리(책이 달라도 같은 사람은 같은 목소리)
    I=items(); N={p['id']:sorted(f[:-4] for f in os.listdir(D) if f.endswith('.npy') and f.startswith(p['id']+'.')) for p in I}; names=[n for v in N.values() for n in v]; T={n:p['txt'] for p in I for n in N[p['id']]}
    f=f'cast/lines-{b}-f.json'; O=json.load(open(f)) if os.path.exists(f) else {}; new=[n for n in names if n not in O]
    if new: O|=feats(wavs(D,new),{n:T[n] for n in new}); json.dump(O,open(f,'w'),ensure_ascii=False)
    W=wavs(D,names); BD={n:odd(W[n],P.syl(T[n])) for n in names}; X=dict(zip(names,xvec_many(list(W.values())))); G=collections.defaultdict(list); S={}
    for p in I: G[SAME.get(p['who'],p['who'])].append(p)
    for w,L in G.items():  # 한 사람의 대사들끼리 닮게: 가운데 벡터를 정하고 고르기를 되풀이
        good=lambda n: O[n]['err']<=.12 and O[n]['run']<=3; sx=C.WHO[w][1]; q={}
        base={n:-3*O[n]['err']-.5*max(0,O[n]['run']-2)+.12*O[n]['mos']-BD[n] for p in L for n in N[p['id']]}
        a=AN.get(w); c=np.mean([X[n] for p in L for n in N[p['id']]],0) if a is None else a
        for _ in range(6):
            q={p['id']:max(N[p['id']],key=lambda n: base[n]+1.2*float(X[n]@c)/np.linalg.norm(c)*(len(L)>1 or a is not None)) for p in L}; c=np.mean([X[n] for n in q.values()],0); c=c if a is None else .7*a+.3*c/np.linalg.norm(c)
        if a is None: AN[w]=c/np.linalg.norm(c)
        for p in L:
            n=q[p['id']]; o=O[n]; S[p['id']]=n; print(w,p['mind'],n,f"닮음 {float(X[n]@c)/np.linalg.norm(c):.2f} 자연 {o['mos']:.1f} 어긋남 {o['err']:.2f} 높이 {o['hz']:.0f} 폭 {o['st']:.0f} {o['sec']:.1f}초",'|',p['txt'][:26],('' if good(n) else '★ '+o['asr'][:60])+(' ★ 길이가 이상함' if BD[n] else ''))
    json.dump(S,open(f'cast/lines-{b}.json','w'),ensure_ascii=False,indent=0); json.dump({k:[round(float(x),5) for x in v] for k,v in AN.items()},open('cast/anchor.json','w'))
