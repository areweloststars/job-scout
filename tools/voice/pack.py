# 고른 소리 부호(codes)를 책마다 한 파일로 묶는다 → 저장소의 tools/voice/codes/책.npz (소리는 이것으로 언제든 다시 풀 수 있다)
# 풀기: python pack.py 책 풀기 → codes/이름.1.npy와 bad/책-best.json
import sys,os,json,numpy as np
from units import R
b=sys.argv[1]; p=f'{R}/tools/voice/codes/{b}.npz'
if len(sys.argv)>2:
    z=np.load(p); N=json.loads(str(z['names'])); e=np.cumsum(z['len']); os.makedirs('codes',exist_ok=True); os.makedirs('bad',exist_ok=True)
    for n,c in zip(N,np.split(z['codes'],e[:-1])): np.save(f'codes/{n}.1.npy',c.astype('int16'))
    json.dump({n:1 for n in N},open(f'bad/{b}-best.json','w')); print(b,len(N),'묶음 풂')
else:
    best=json.load(open(f'bad/{b}-best.json')); N=list(best); C=[np.load(f'codes/{n}.{best[n]}.npy') for n in N]; os.makedirs(os.path.dirname(p),exist_ok=True)
    np.savez_compressed(p,names=json.dumps(N),len=np.array([len(c) for c in C]),codes=np.concatenate(C).astype('int16')); print(b,len(N),'묶음',os.path.getsize(p)//1000,'KB')
