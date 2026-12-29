# 대사 몇 줄만 다시 고른다: 그 줄의 모든 테이크를 받아쓰기·닮음·자연스러움·이상한 길이로 재어 가장 나은 것으로 바꾼다(cast/lines-책.json). python swap.py mrk mrk-14-068 …
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']
sys.path.insert(0,H+'content'); from voices import *; import parts as P; from roles import SAME
b=sys.argv[1]; ids=sys.argv[2:]; AN={k:np.array(v) for k,v in json.load(open('cast/anchor.json')).items()}; O=json.load(open(f'cast/lines-{b}-f.json')); S=json.load(open(f'cast/lines-{b}.json')); D='cast/ln'
I={p['id']:p for n in range(1,P.NCH[b]+1) for p in P.parts(b,n)}; N={i:sorted(f[:-4] for f in os.listdir(D) if f.endswith('.npy') and f.startswith(i+'.')) for i in ids}; A=[n for v in N.values() for n in v]; W=wavs(D,A); X=dict(zip(A,xvec_many(list(W.values()))))
new=[n for n in A if n not in O]
if new: O|=feats({n:W[n] for n in new},{n:I[n.split('.')[0]]['txt'] for n in new}); json.dump(O,open(f'cast/lines-{b}-f.json','w'),ensure_ascii=False)
for i in ids:
    p=I[i]; c=AN[SAME.get(p['who'],p['who'])]; q={}
    for n in N[i]: o=O[n]; s=float(X[n]@c)/np.linalg.norm(X[n]); d=odd(W[n],P.syl(p['txt'])); q[n]=-3*o['err']-.5*max(0,o['run']-2)+.12*o['mos']+1.2*s-d; print(n,p['who'],p['mind'],f"점수 {q[n]:.2f} 닮음 {s:.2f} 자연 {o['mos']:.1f} 어긋남 {o['err']:.2f} 이상 {d:.1f} 길이 {shape(W[n])[0]:.1f}초 높이 {o['hz']:.0f} 폭 {o['st']:.0f}",'← 지금' if S.get(i)==n else '',flush=True)
    k=max(q,key=q.get); print('  →',k); S[i]=k
json.dump(S,open(f'cast/lines-{b}.json','w'),ensure_ascii=False,indent=0)
