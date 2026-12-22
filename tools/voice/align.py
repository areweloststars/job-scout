# 고른 소리(bad/책-best.json)와 읽은 글을 맞춰 어절마다 시작·끝 시각(ms)을 구한다 → al/이름.json {'k':시도,'w':[[어절,시작,끝]…]}
import sys,os,json,time,torch,re,numpy as np
from units import *
from qwen_asr import Qwen3ForcedAligner
torch.set_num_threads(int(os.environ.get('TH','4'))); os.makedirs('al',exist_ok=True)
def load():
    m=Qwen3ForcedAligner.from_pretrained('models/Qwen3-ForcedAligner-0.6B',dtype=torch.bfloat16,device_map='cpu'); from soynlp.tokenizer import LTokenizer; m.lt=LTokenizer(scores=m.aligner_processor.ko_score); return m
@torch.inference_mode()
def align(m,wavs,texts):
    import librosa
    P=m.aligner_processor; L=[]; X=[]; Q=[]
    for t in texts:
        W=t.split(); toks=[]; own=[]
        for i,w in enumerate(W):
            for x in P.tokenize_korean(m.lt,w) or []: toks.append(x); own.append(i)
        L.append((W,toks,own)); X.append('<|audio_start|><|audio_pad|><|audio_end|>'+'<timestamp><timestamp>'.join(toks)+'<timestamp><timestamp>')
    au=[librosa.resample(w,orig_sr=24000,target_sr=16000) for w in wavs]
    I=m.processor(text=X,audio=au,return_tensors='pt',padding=True).to(m.model.dtype); lg=m.model.thinker(**I).logits; o=lg.argmax(-1); out=[]
    for ids,oo,(W,toks,own) in zip(I['input_ids'],o,L):
        ts=P.fix_timestamp((oo[ids==m.timestamp_token_id]*m.timestamp_segment_time).numpy()); r=[[w,None,None] for w in W]
        for j,i in enumerate(own):
            s,e=ts[2*j],ts[2*j+1]; r[i][1]=s if r[i][1] is None else r[i][1]; r[i][2]=e
        out.append(r)
    return out
if __name__=='__main__':
    b=sys.argv[1]; best=json.load(open(f'bad/{b}-best.json')); T={n:t for n,t,_ in book(b)}; N=[]
    for n,k in best.items():
        p=f'al/{n}.json'
        if not (os.path.exists(p) and json.load(open(p))['k']==k): N.append(n)
    W={n:np.load(f'wav/{n}.{best[n]}.npy').astype('float32')/32767 for n in N}; N.sort(key=lambda n:-len(W[n])); m=load(); t0=time.time(); d=sum(map(len,W.values()))/24000
    for s in range(0,len(N),12):
        K=N[s:s+12]
        for n,r in zip(K,align(m,[W[n] for n in K],[T[n] for n in K])): json.dump({'k':best[n],'w':r},open(f'al/{n}.json','w'),ensure_ascii=False)
    print(b,'맞추기',len(N),'묶음',round(time.time()-t0),'초 / 소리',round(d),'초',flush=True)
