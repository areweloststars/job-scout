import sys,os,json,numpy as np
from fast import *; from units import *
b,tr=sys.argv[1],int(sys.argv[2]); B=int(os.environ.get('BB','48')); D='codes'; os.makedirs(D,exist_ok=True)
INS='Read as a warm, calm audiobook narrator telling a story, with gentle emotion, unhurried and clearly pronounced.'
A=book(b); 
if tr>1: bad=set(json.load(open(f'bad/{b}.json'))); A=[a for a in A if a[0] in bad]
A=[a for a in A if not os.path.exists(f'{D}/{a[0]}.{tr}.npy')]; A.sort(key=lambda a:-len(a[1])); print(b,tr,len(A),'묶음',flush=True)
if A:
    m=TTS('models/Qwen3-TTS-12Hz-1.7B-CustomVoice',B=min(B,max(8,len(A))),T=900,seed=100*tr+7)
    def on(n,c,ok):
        p=f'{D}/{n}.{tr}'; np.save(p+'.tmp.npy',c.numpy().astype('int16')); os.replace(p+'.tmp.npy',p+'.npy'); ok or print('안 끝남',n,flush=True)
    sec,aud=m.many([(n,t,INS) for n,t,_ in A],on=on); print(b,tr,'만들기 초',round(sec),'소리',round(aud),'RTF',round(sec/aud,3),flush=True)
