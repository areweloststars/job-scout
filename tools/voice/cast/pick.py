# 해설과 예수님 토막에서 받아쓰기가 맞고 본보기와 닮은 것을 고른다. 다시 만들 것(★)을 알려 준다.
#   python pick.py mrk nar|jes → cast/nar-mrk.json 또는 cast/jes-mrk.json {토막: 고른 이름}
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']
from voices import *; import parts as P; from say import NAR,D
b,who=sys.argv[1:3]; I=[p for n in range(1,P.NCH[b]+1) for p in P.parts(b,n) if p['who']==who]; F=os.listdir(D); N={p['id']:sorted(f[:-4] for f in F if f.endswith('.npy') and f.startswith(p['id']+'.')) for p in I}; I=[p for p in I if N[p['id']]]
f=f'cast/{who}-{b}-f.json'; O=json.load(open(f)) if os.path.exists(f) else {}; T={n:p['txt'] for p in I for n in N[p['id']]}
ref=librosa.load(NAR[0] if who=='nar' else 'cast/jes1/b0.wav',sr=24000)[0]
ok=lambda o:o['err']<=.08 and o['run']<=3 and o['sim']>=.62 and not o.get('odd')
for turn in range(max(map(len,N.values()))):  # 가장 새 씨앗부터 재고, 모자란 토막만 다음 것을 더 잰다
    new=[N[p['id']][-1-turn] for p in I if len(N[p['id']])>turn and not any(n in O and ok(O[n]) for n in N[p['id']])]; new=[n for n in new if n not in O]
    for i in range(0,len(new),120):
        k=new[i:i+120]; W=wavs(D,k); O|=feats(W,{n:T[n] for n in k},ref,quick=True); [O[n].update(odd=odd(W[n],P.syl(T[n]))) for n in k]; json.dump(O,open(f,'w'),ensure_ascii=False); print(turn+1,'번째',i+len(k),'/',len(new),flush=True)
N={k:[n for n in v if n in O] for k,v in N.items()}
S={}; bad=[]; med={}
for p in I: med.setdefault(p['mind'],[]).extend(O[n]['hz'] for n in N[p['id']])
med={m:float(np.median(v)) for m,v in med.items()}
for p in I:
    def sc(n): o=O[n]; return -4*o['err']-.4*max(0,o['run']-2)+.9*o['sim']+.12*o['mos']-.05*max(0,abs(12*np.log2(o['hz']/med[p['mind']]))-2.5)-.4*(not 3.2<=P.syl(p['txt'])/o['sec']<=8.2 and P.syl(p['txt'])>8)-o.get('odd',0)
    n=max(N[p['id']],key=sc); o=O[n]; S[p['id']]=n
    if o['err']>.08 or o['run']>3 or o['sim']<.55 or o.get('odd'): bad.append(p['id']); print('★',n,p['mind'],f"어긋남 {o['err']:.2f}/{o['run']} 닮음 {o['sim']:.2f} 자연 {o['mos']:.1f} {o['sec']:.1f}초 | {p['txt'][:50]} | {o['asr'][:60]}")
json.dump(bad,open(f'cast/{who}-{b}-bad.json','w')); json.dump(S,open(f'cast/{who}-{b}.json','w'),indent=0); q=[O[n] for n in S.values()]; print(who,len(S),'토막 닮음',round(np.mean([o['sim'] for o in q]),2),'자연',round(np.mean([o['mos'] for o in q]),2),'음절/초',round(sum(P.syl(T[n]) for n in S.values())/sum(o['sec'] for o in q),2),'다시',len(bad))
for m in med: q=[O[S[p['id']]] for p in I if p['mind']==m]; print(m,len(q),f"높이 {np.median([o['hz'] for o in q]):.0f} 폭 {np.median([o['st'] for o in q]):.1f} 크기 {np.median([o['db'] for o in q]):.0f} 빠르기 {np.median([P.syl(p['txt'])/O[S[p['id']]]['sec'] for p in I if p['mind']==m]):.1f} 닮음 {np.mean([o['sim'] for o in q]):.2f}")
