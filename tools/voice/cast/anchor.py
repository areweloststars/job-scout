# 사람마다 본목소리 하나를 정한다: 같은 담담한 글을 여덟에서 열 가지 목소리로 만들어(VoiceDesign), 설명한 나이와 높이에 맞고 한 장에 함께 나오는 사람끼리 가장 잘 갈리는 것을 고른다
#   python anchor.py make 씨앗 몇개 → cast/an/사람.씨앗-번호   python anchor.py pick → cast/voices3.json {사람: 고른 이름}
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast',H+'content']; A_=sys.argv; sys.argv=['x','mrk','0']
from voices import *; import parts as P, collections; from roles import SAME; sys.argv=A_
# 한 사람이 두 번 넘게 말하는 이들. 무리(제자들·사람들·바리새인들…)는 여럿이므로 줄마다 다른 목소리가 자연스럽다
IND='pet pil bap bli isa sam mth bar gab god jhn mar mgd her dad hig zec nic tho phl jud eli smn nat ang gir sch cen sim rob adr mam crp lep ric lay mai jam'.split()
SAY='저는 그 일을 처음부터 지켜보았습니다. 사람들은 저마다 다른 이야기를 하지만, 제가 보고 들은 대로 차근차근 말씀드리겠습니다.'
CALM=('','Calm, natural, sincere','Natural, plain conversational tone','Moderate','Medium'); key=lambda w: SAME.get(w,w)
HZ={'M':{'very low':88,'low':100,'medium-low':118,'medium':138,'medium-high':160},'F':{'low':172,'medium-low':185,'medium':205,'medium-high':228,'high':262}}
def who():  # {사람: 배역 설명}, {사람: 나오는 장들}
    W={}; CH=collections.defaultdict(set)
    for b in ('mrk','luk','jhn'):
        C=P.cast(b)
        for n in range(1,P.NCH[b]+1):
            for p in P.parts(b,n):
                if p['who'] in ('nar','jes'): CH[p['who']].add((b,n)); continue
                k=key(p['who']); W.setdefault(k,C.WHO[p['who']]); CH[k].add((b,n))
    return W,CH
def want(c): return next(v for k,v in sorted(HZ[c[1][0]].items(),key=lambda t:-len(t[0])) if c[2].lower().startswith(k))
if __name__=='__main__' and A_[1]=='make':
    W,_=who(); sd,k=int(A_[2]),int(A_[3]); design([(f'{w}.{sd}-{i}',SAY,desc(W[w],CALM)) for w in IND for i in range(k)],sd,'cast/an')
elif __name__=='__main__':
    from sv import vecs,emb; W,CH=who(); N={w:sorted(f[:-4] for f in os.listdir('cast/an') if f.endswith('.npy') and f.startswith(w+'.')) for w in IND}; al=[n for v in N.values() for n in v]
    f='cast/an.json'; F=json.load(open(f)) if os.path.exists(f) else {}; new=[n for n in al if n not in F]
    if new: Z=wavs('cast/an',new); F|=feats(Z,{n:SAY for n in new}); [F[n].update(odd=odd(Z[n],P.syl(SAY))) for n in new]; json.dump(F,open(f,'w'),ensure_ascii=False)
    for w in IND:  # 몸집을 바꾼 것도 후보로: 소리를 0.84–1.17배 빠르기로 돌리면 높이와 울림통이 함께 달라져 다른 사람이 된다. 그 벡터로 새로 읽히므로 소리는 자연스럽다
        for n in list(N[w]):
            for r in (84,90,95,105,110,117):
                m=f'{n}r{r}'; g=f'cast/an/{m}.wav'
                if not os.path.exists(g): y=librosa.load(f'cast/an/{n}.wav',sr=24000)[0]; sf.write(g,librosa.resample(y,orig_sr=24000,target_sr=int(24000*100/r)),24000)
                F[m]=F[n]|{'hz':F[n]['hz']*r/100,'mos':F[n]['mos']-abs(100-r)/80}; N[w].append(m)
    al=[n for v in N.values() for n in v]; near2=collections.Counter()  # 바로 말을 주고받는 사이
    for b in ('mrk','luk','jhn'):
        for n in range(1,P.NCH[b]+1):
            q_=[key(p['who']) for p in P.parts(b,n) if p['who']!='nar']; near2.update(tuple(sorted((u,v))) for i,u in enumerate(q_) for v in q_[i+1:i+3] if u!=v)
    X=vecs('cast/an',al); fix={'nar':emb(librosa.load(H+'tools/voice/pick/ref/d2.flac',sr=24000)[0]),'jes':emb(librosa.load('cast/jes1/b0.wav',sr=24000)[0])}
    def q(w,n): o=F[n]; return .25*o['mos']-4*o['err']-.4*max(0,o['run']-2)-o['odd']-.14*max(0,abs(12*np.log2(o['hz']/want(W[w])))-1.5)-(.12*max(0,12*np.log2(o['hz']/172)) if W[w][1][0]=='M' else 0)
    wt=lambda a,b: 0 if {a,b}=={'jhn','jam'} else 18 if {a,b}=={'jes','pet'} else 6 if 'jes' in (a,b) and near2[tuple(sorted((a,b)))]>3 else 2.5 if near2[tuple(sorted((a,b)))] else 1. if CH[a]&CH[b] else .2; best=None
    for st in range(60):
        r=np.random.default_rng(st); S={w:N[w][r.integers(len(N[w]))] for w in IND}
        for _ in range(8):
            for w in IND: S[w]=max(N[w],key=lambda n: q(w,n)-sum(wt(w,u)*max(0,float(X[n]@(fix[u] if u in fix else X[S[u]]))-.25) for u in [*IND,*fix] if u!=w))
        J=sum(q(w,S[w]) for w in IND)-sum(wt(a,b)*max(0,float(X[S[a]]@X[S[b]])-.25) for i,a in enumerate(IND) for b in IND[:i])
        if best is None or J>best[0]: best=(J,dict(S))
    S=best[1]; json.dump(S,open('cast/voices3.json','w'),indent=0)
    for w in IND:
        o=F[S[w]]; near=sorted((((0 if near2[tuple(sorted((w,u)))] else -1)+float(X[S[w]]@(fix[u] if u in fix else X[S[u]])),u) for u in [*IND,*fix] if u!=w and CH[w]&CH[u]),reverse=True)[:4]; print(f"{w:4}{W[w][0]:10} {S[w]:10} 높이 {o['hz']:.0f}({want(W[w])}) 자연 {o['mos']:.1f} 어긋남 {o['err']:.2f} 말을 주고받는 이",' '.join(f'{u} {s:.2f}' for s,u in near if s>=0),'★' if o['err']>.06 or near and near[0][0]>.55 else '')
