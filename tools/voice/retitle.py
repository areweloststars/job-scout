# 장 제목을 고친 뒤: 제목 토막(책-장-000)만 소희 목소리로 다시 만들어 그 장의 소리와 시각표에 갈아 끼운다.
#   python retitle.py list jhn luk   고친 제목 보기
#   python retitle.py gen jhn luk    제목마다 세 번 만들고, 받아쓰기로 가장 맞는 것을 고르고, 어절 시각을 잰다
#   python retitle.py mix jhn luk    고친 장만 voice/책-장.mp3로, 시각표는 tl/책.json 전체
import sys,os,json,glob,shutil,subprocess,numpy as np
from units import *
_a=sys.argv; sys.argv=['post','jhn','1']; import post; sys.argv=_a  # post.py는 불러올 때 인수를 읽는다
TRY=(4,5,6); BS=sys.argv[2:]; INS='Read as a warm, calm audiobook narrator telling a story, with gentle emotion, unhurried and clearly pronounced.'
def old(x,best): return json.load(open(f'res/{x}.{best[x]}.json'))['t']
def plan(b):
    keep=f'bad/{b}-best.before.json'; p=f'bad/{b}-best.json'
    if not os.path.exists(keep): shutil.copy(p,keep)
    best=json.load(open(keep)); A=book(b); C=[(x,t) for x,t,_ in A if old(x,best)!=t]
    assert all(x.endswith('-000') for x,_ in C),[x for x,_ in C if not x.endswith('-000')][:5]
    return A,best,C
if sys.argv[1]=='list':
    for b in BS:
        A,best,C=plan(b); print(b,len(C)); [print(' ',x,old(x,best),'→',t) for x,t in C]
if sys.argv[1]=='gen':
    P={b:plan(b) for b in BS}; J=[(x,k,t) for b in BS for x,t in P[b][2] for k in TRY if not os.path.exists(f'codes/{x}.{k}.npy')]
    if J:
        from fast import *; m=TTS('models/Qwen3-TTS-12Hz-1.7B-CustomVoice',B=24,T=400,seed=1224)
        def on(n,c,ok): np.save(f'codes/{n}.npy',c.numpy().astype('int16')); ok or print('안 끝남',n,flush=True)
        print(m.many([(f'{x}.{k}',t,INS) for x,k,t in J],on=on),flush=True); del m
    import torch; from dec import load; from fdec import Dec; from qwen_asr import Qwen3ASRModel
    torch.set_num_threads(4); f=Dec(load().decoder); W={}
    J=[(x,k,t) for b in BS for x,t in P[b][2] for k in TRY]
    with torch.inference_mode():
        for x,k,t in J:
            c=np.load(f'codes/{x}.{k}.npy'); w=f(torch.from_numpy(c.astype('int64')).T[None])[0].numpy(); np.save(f'wav/{x}.{k}.npy',(w*32767).round().astype('int16')); W[x,k]=w
    m=Qwen3ASRModel.from_pretrained('models/Qwen3-ASR-0.6B',dtype=torch.bfloat16,device_map='cpu',max_inference_batch_size=24,max_new_tokens=100); R={}
    for s in range(0,len(J),24):
        K=J[s:s+24]
        for (x,k,t),r in zip(K,m.transcribe(audio=[(W[x,k],24000) for x,k,_ in K],language=['Korean']*len(K))):
            e,run=min(post.dist(post.pho(t),post.pho(y)) for y in post.reads(r.text)); sec=len(W[x,k])/24000
            o={'t':t,'asr':r.text,'e':e,'n':len(post.pho(t)),'run':run,'sec':round(sec,2),'syl':syl(t)}; json.dump(o,open(f'res/{x}.{k}.json','w'),ensure_ascii=False); R.setdefault(x,[]).append((e+(9 if run>=5 else 0)+(5 if not 2.4<o['syl']/sec<6.5 else 0),k,r.text))
    del m; import align; al=align.load()
    for b in BS:
        A,best,C=P[b]; N={}
        for x,t in C:
            e,k,a=min(R[x]); N[x]=k; print(x,k,e,t,'|',a,flush=True)
        for x,t in C:
            r=align.align(al,[np.load(f'wav/{x}.{N[x]}.npy').astype('float32')/32767],[t])[0]; json.dump({'k':N[x],'w':r},open(f'al/{x}.json','w'),ensure_ascii=False)
        json.dump({**best,**N},open(f'bad/{b}-best.json','w'))
if sys.argv[1]=='mix':
    sys.path.insert(0,'/home/user/job-scout/tools/voice'); import importlib.util as iu
    s=iu.spec_from_file_location('mx','/home/user/job-scout/tools/voice/mix.py'); M=iu.module_from_spec(s); s.loader.exec_module(M)
    for b in BS:
        keep=json.load(open(f'/home/user/job-scout/content/{b}/voice.json')); A=book(b); best=json.load(open(f'bad/{b}-best.json')); O={}; ch=lambda x: int(x.split('-')[1]); diff=[]
        for n in range(1,NCH[b]+1):
            get=lambda x,u: (u,np.load(f'wav/{x}.{best[x]}.npy').astype('float32')/32767,json.load(open(f'al/{x}.json'))['w'])
            if b in M.PAGE: it,st=M.paged(b,n,{(ch(x),int(u[0][0].split(':')[1]) if ':' in u[0][0] else 0): get(x,u) for x,t,u in A if ch(x) in (n,n+1)})
            else: it,st=[get(x,u) for x,t,u in A if ch(x)==n],points(b,n) if 'points' in globals() else M.points(b,n)
            y,o=M.chapter(it,st); O[n]=o; k=keep[str(n)]
            if json.loads(json.dumps(o['L'],ensure_ascii=False))!=k['L']:  # 제목 말고는 같은 간격이어야 한다
                d=o['L'][2][2][0]-k['L'][2][2][0]; same=all(p[1]==q[1] and max(abs(i-j-d) for i,j in zip(p[2],q[2]))<=2 for p,q in zip(o['L'][2:],k['L'][2:])); diff.append((n,d,same)); M.mp3(y,f'voice/{b}-{n:02d}.mp3',32)
        json.dump(O,open(f'tl/{b}.json','w'),ensure_ascii=False,separators=(',',':')); print(b,'고친 장',diff)
