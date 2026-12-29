# 사람마다: 저희끼리 닮음, 한 장에 나오는 다른 사람과, 높이(원하는 값) — python who3.py jhn k81
import sys,os,json,collections; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast',H+'content']; b,tag=sys.argv[1:3]; sys.argv=['x',b,'0']
import numpy as np, librosa; import parts as P; from anchor import key,want; from sv import vecs,emb; from voices import wavs
C=P.cast(b); W={p['id']:p for n in range(1,P.NCH[b]+1) for p in P.parts(b,n)}; F=sorted(f[:-4] for f in os.listdir('cast/ln') if f.startswith(b) and f'.{tag}-' in f and f.endswith('.npy')); X=vecs('cast/ln',F); R=collections.defaultdict(list); CH=collections.defaultdict(set); u=lambda v:v/np.linalg.norm(v)
for n in F: R[key(W[n.split('.')[0]]['who'])].append(n)
for p in W.values():
    if key(p['who']) in R: CH[key(p['who'])].add(p['id'][:6])
cen={k:u(np.mean([X[n] for n in v],0)) for k,v in R.items()}; cen['jes']=u(np.mean(list(vecs('cast/jes3',sorted(f[:-4] for f in os.listdir('cast/jes3') if f.endswith('.npy'))).values()),0)); wh={key(p['who']):C.WHO[p['who']] for p in W.values() if key(p['who']) in R}
for k,v in sorted(R.items(),key=lambda t:-len(t[1])):
    Y=np.array([X[n] for n in v]); G=Y@Y.T; L=[W[n.split('.')[0]]['id'] for n in v]; dif=[G[i,j] for i in range(len(v)) for j in range(i) if L[i]!=L[j]]; hz=[]
    for n in v[::max(1,len(v)//12)]:
        y=librosa.resample(wavs('cast/ln',[n])[n],orig_sr=24000,target_sr=8000); f=librosa.yin(y,fmin=60,fmax=450,sr=8000,frame_length=512,hop_length=160); r=librosa.feature.rms(y=y,frame_length=512,hop_length=160)[0]; m=min(len(f),len(r)); hz.append((W[n.split('.')[0]]['mind'],float(np.median(f[:m][r[:m]>.25*np.percentile(r,95)]))))
    near=sorted(((float(cen[k]@cen[o]),o) for o in cen if o!=k and (o=='jes' or CH[k]&CH.get(o,set()))),reverse=True)[:3]
    print(f"{k:4}{wh[k][0]:9} 대사 {len(set(L))} 다른 대사끼리 {np.mean(dif) if dif else 0:.2f} (가장 먼 {min(dif) if dif else 0:.2f}) 높이 {np.median([h for _,h in hz]):.0f}({want(wh[k])}) 닮은 이",' '.join(f'{o} {s:.2f}' for s,o in near),'|',' '.join(f'{m}{h:.0f}' for m,h in hz[:8]))
