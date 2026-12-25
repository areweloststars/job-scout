# 앱에서 녹음한 소리(tools/voice/check/rec.js)를 귀 대신 살핀다: 목소리와 장면 소리의 크기 차이, 섞은 소리를 받아써도 말이 그대로 들리는지
#   python earmix.py rec-mrk-4-6 …(앞이름. -v.wav 목소리, -s.wav 장면 소리, -m.wav 섞은 것)
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']; A_=sys.argv; sys.argv=['','mrk','0']
from voices import *; from post import pho,dist,reads; sys.argv=A_
from qwen_asr import Qwen3ASRModel
m=Qwen3ASRModel.from_pretrained('models/Qwen3-ASR-0.6B',dtype=torch.bfloat16,device_map='cpu',max_inference_batch_size=12,max_new_tokens=500); db=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-7)
for f in sys.argv[1:]:
    v,s,x=(librosa.load(f'{f}-{k}.wav',sr=16000)[0] for k in 'vsm'); n=min(map(len,(v,s,x))); w=1600; E=lambda y: np.array([np.sqrt((y[i:i+w]**2).mean())+1e-7 for i in range(0,n-w,w)]); ev,es=E(v),E(s); on=ev>.12*np.percentile(ev,95); far=np.array([not on[max(0,i-4):i+5].any() for i in range(len(on))])
    d=20*np.log10(np.percentile(ev[on],50)/es[on]); cut=lambda y: [(y[i:i+16000*20],16000) for i in range(0,n,16000*20)]; a,b=(' '.join(r.text for r in m.transcribe(audio=cut(y),language=['Korean']*len(cut(y)))) for y in (v,x)); e,run=dist(pho(a),pho(b))
    print(os.path.basename(f),f"목소리 {db(v[:n][np.repeat(on,w)[:n]] if len(on)*w>=n else v[:len(on)*w][np.repeat(on,w)]):.0f}dB · 말하는 동안 장면 소리는 {np.percentile(d,10):.0f}…{np.percentile(d,50):.0f}…{np.percentile(d,90):.0f}dB 아래 · 긴 쉼 {far.sum()/10:.0f}초의 장면 소리 {20*np.log10(np.median(es[far])/np.percentile(ev[on],50)) if far.any() else 0:.0f}dB · 섞으면 달라지는 글자 {e}/{len(pho(a))}(이어서 {run})",flush=True)
    if e: print('   맨 목소리:',a[:300]); print('   섞은 소리:',b[:300])
