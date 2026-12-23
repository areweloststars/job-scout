# 본보기 목소리를 Qwen3-TTS Base로 따라 읽힌다. VoxCPM2(vox.py)보다 다섯 배쯤 빠르고 더 매끄럽지만, 본보기보다 조금 젊게 들린다.
# 작업 폴더(venv와 models가 있는 tts/)에서: python 저장소/tools/voice/pick/clone.py 나올폴더 본보기.flac "본보기의 글" 글목록.json [씨앗] → 나올폴더/번호.wav (24 kHz)
#   본보기의 글과 소리를 앞에 놓고 이어 읽게 한다. ‘새 다1’은 ref/d2.flac에 이어 읽은 것(voices.json의 q1). 준비: models/Qwen3-TTS-12Hz-1.7B-Base
import sys,os,json,warnings,torch,numpy as np,librosa,soundfile as sf; warnings.filterwarnings('ignore'); sys.path[:0]=['.',os.path.dirname(os.path.abspath(__file__))+'/..']
from fast import *
class Clone(TTS):  # instruct 자리에 본보기(글, 부호 [T,16], 화자 벡터)를 넣는다
    def prompt(s,text,spk,lang,ref):
        t=s.t; rt,rc,xv=ref; ids=s.tok(f'<|im_start|>assistant\n{text}<|im_end|>\n<|im_start|>assistant\n',return_tensors='pt').input_ids[0]; rid=s.tok(f'<|im_start|>assistant\n{rt}<|im_end|>\n',return_tensors='pt').input_ids[0]
        a=torch.cat((s.E0[torch.tensor([t['codec_think_id'],t['codec_think_bos_id'],t['codec_language_id'][lang],t['codec_think_eos_id']])],xv.bfloat16()[None],s.E0[torch.tensor([t['codec_pad_id']])]))
        P=[s.text(ids[:3]),torch.cat((s.pad.expand(len(a)-1,-1),s.bos[None]))+a,torch.cat((s.text(torch.cat((rid[3:-2],ids[3:-5]))),s.eos[None]))+s.E0[t['codec_pad_id']]]
        c=torch.as_tensor(np.asarray(rc)).long(); e=s.E0[c[:,0]].float()
        for i in range(15): e=e+s.Ei[i][c[:,i+1]].float()
        P.append(torch.cat((s.E0[t['codec_bos_id']][None],e.bfloat16()))+s.pad); return torch.cat(P)
def xvec(path,w):  # 본보기 소리(24 kHz) → 화자 벡터
    from qwen_tts.core.models import modeling_qwen3_tts as M; from qwen_tts.core.models.configuration_qwen3_tts import Qwen3TTSConfig
    cfg=Qwen3TTSConfig.from_pretrained(path); enc=M.Qwen3TTSSpeakerEncoder(cfg.speaker_encoder_config).eval()
    enc.load_state_dict({k[len('speaker_encoder.'):]:v.float() for k,v in load_file(path+'/model.safetensors').items() if k.startswith('speaker_encoder.')})
    class H: speaker_encoder=enc; speaker_encoder_sample_rate=24000; device=torch.device('cpu'); dtype=torch.float32
    with torch.inference_mode(): return M.Qwen3TTSForConditionalGeneration.extract_speaker_embedding(H,np.asarray(w,dtype='float32'),24000)
if __name__=='__main__':
    from qwen_tts import Qwen3TTSTokenizer; from dec import load; from fdec import Dec
    o,r,rt,lst=sys.argv[1:5]; seed=int(sys.argv[5]) if len(sys.argv)>5 else 21; B='models/Qwen3-TTS-12Hz-1.7B-Base'; os.makedirs(o,exist_ok=True); torch.set_num_threads(4); X=json.load(open(lst,encoding='utf-8'))
    y=librosa.load(r,sr=24000)[0]; e=np.sqrt(np.convolve(y**2,np.ones(480)/480,'same')); on=np.nonzero(e>.01*max(.3,np.abs(y).max()))[0]; y=y[max(0,on[0]-1200):on[-1]+3600]; y=(y/np.abs(y).max()*.8).astype('float32')
    t=Qwen3TTSTokenizer.from_pretrained(B+'/speech_tokenizer',device_map='cpu',dtype=torch.float32)
    with torch.inference_mode(): code=t.encode([y],sr=24000).audio_codes[0].cpu().numpy().astype('int16')
    ref=(rt,code,xvec(B,y).float()); J=sorted(((i,x,ref) for i,x in enumerate(X) if not os.path.exists(f'{o}/{i}.wav')),key=lambda j:-len(j[1])); C={}
    m=Clone(B,B=min(32,len(J)),T=1100,seed=seed); print(m.many(J,on=lambda n,c,ok: C.update({n:c.numpy()}) or print(n,round(len(c)*.08,1),'초','' if ok else '안 끝남',flush=True),maxr=6)); del m
    f=Dec(load().decoder); k=code[-40:].astype('int64')  # 본보기의 끝을 앞에 붙여 풀고 그만큼 잘라 낸다(첫 소리가 자연스럽다)
    with torch.inference_mode():
        for n,c in C.items(): sf.write(f'{o}/{n}.wav',f(torch.from_numpy(np.concatenate((k,c.astype('int64')))).T[None])[0].numpy()[len(k)*1920:],24000)
