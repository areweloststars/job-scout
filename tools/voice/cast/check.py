# 이어 붙인 소리(cast/voice/책c-장.mp4)를 시각표(cast/tl/책/장.json)대로 줄마다 잘라 받아써서 화면의 글과 견준다: 빠지거나 겹친 토막, 어긋난 때를 찾는다
#   python check.py mrk [장…] [mix=파일 앞이름: 배경 소리와 섞은 파일로 재기]   줄마다 어긋남 .2가 넘거나 3글자 넘게 빠지면 ★
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']; A_=sys.argv; sys.argv=['','mrk','0']
from voices import *; from post import pho,dist,reads; import subprocess,time; sys.argv=A_
b=sys.argv[1]; NN=[int(a) for a in sys.argv[2:] if a.isdigit()]
def wave(f,ss=None,t=None): q=subprocess.run(['ffmpeg','-v','error',*(['-ss',str(ss)] if ss is not None else []),*(['-t',str(t)] if t else []),'-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True); return np.frombuffer(q.stdout,'<f4').copy()
if __name__=='__main__':
    from qwen_asr import Qwen3ASRModel
    m=Qwen3ASRModel.from_pretrained('models/Qwen3-ASR-0.6B',dtype=torch.bfloat16,device_map='cpu',max_inference_batch_size=24,max_new_tokens=300); J=json.load(open(f'{H}content/{b}/voice.json')); tot=bad=0
    for n in NN or sorted(int(f[:-5]) for f in os.listdir(f'cast/tl/{b}') if f[:-5].isdigit()):
        T=json.load(open(f'cast/tl/{b}/{n}.json')); y=wave(f'cast/voice/{b}c-{n:02d}.mp4'); L=J[str(n)]['L']; K=[]; t0=time.time(); assert abs(len(y)/16-T['d'])<120,(n,len(y)/16,T['d'])
        for i,((v,t,_),w) in enumerate(zip(L,T['T'])):  # 줄이 짧으면 다음 줄과 붙여 잰다(짧은 말은 받아쓰기가 흔들린다)
            if K and (K[-1][3]-K[-1][2]<2500 or w[-1]-w[0]<1500) and K[-1][3]-K[-1][2]<14000: K[-1][1]+=' '+t; K[-1][3]=w[-1]
            else: K.append([v,t,w[0],w[-1]])
        R=m.transcribe(audio=[(y[max(0,int((a-60)*16)):int((z+120)*16)],16000) for _,_,a,z in K],language=['Korean']*len(K)); e_=0; p_=0
        for (v,t,a,z),r in zip(K,R):
            e,run=min(dist(pho(t),pho(x)) for x in reads(r.text)); e_+=e; p_+=len(pho(t)); q=e/max(8,len(pho(t)))
            if q>.2 or run>4: bad+=1; print('★',n,v,f'{q:.2f}/{run}',f'{a/1000:.1f}–{z/1000:.1f}초 |',t[:70],'|',r.text[:70],flush=True)
        tot+=len(K); print(b,n,'장 줄',len(K),f'글자 어긋남 {e_/p_:.3f}',round(time.time()-t0),'초',flush=True)
    print('줄',tot,'살필 곳',bad)
