# 배역의 목소리. 작업 폴더(venv와 models가 있는 tts/)에서 돌린다. 실제 사람의 목소리를 흉내 내지 않고, 글로 적은 설명으로 새 목소리를 만든다(Qwen3-TTS VoiceDesign).
#   design(묶음, 씨앗, 폴더): [(이름, 글, 설명)] → 폴더/이름.wav      rate(파일들, 글들, 본보기): 높이·닮음·자연스러움·받아쓰기
import sys,os,re,json,warnings,numpy as np,torch,soundfile as sf,librosa; warnings.filterwarnings('ignore')
CH_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=['.',CH_,CH_+'/..',CH_+'/../pick']
from fast import *
from clone import Clone,xvec
MD='models/Qwen3-TTS-12Hz-1.7B-'
class Design(TTS):  # 화자 자리가 없고, 목소리 설명이 지시로 들어간다
    def prompt(s,text,spk,lang,instruct):
        t=s.t; ids=s.tok(f'<|im_start|>assistant\n{text}<|im_end|>\n<|im_start|>assistant\n',return_tensors='pt').input_ids[0]
        pre=torch.tensor([t['codec_think_id'],t['codec_think_bos_id'],t['codec_language_id'][lang],t['codec_think_eos_id'],t['codec_pad_id']])
        P=[s.text(s.tok(f'<|im_start|>user\n{instruct}<|im_end|>\n',return_tensors='pt').input_ids[0]),s.text(ids[:3]),torch.cat((s.pad.expand(len(pre)-1,-1),s.bos[None]))+s.E0[pre]]
        P.append(torch.cat((s.text(ids[3:-5]),s.eos[None]))+s.E0[t['codec_pad_id']]); P.append((s.pad+s.E0[t['codec_bos_id']])[None]); return torch.cat(P)
def desc(w,m):  # 배역(WHO의 값)과 마음(MIND의 값) → 모델이 배운 모양의 설명
    _,g,p,a,t,c=w; _,e,o,s,v=m
    return f'gender: {g}.\npitch: {p}.\nspeed: {s}.\nvolume: {v}.\nage: {a}.\nclarity: Highly articulate and distinct pronunciation.\nfluency: Highly fluent.\naccent: Standard Seoul Korean.\ntexture: {t}.\nemotion: {e}.\ntone: {o}, like a skilled voice actor in an audio drama.\npersonality: {c}.'
def dec():
    from dec import load; from fdec import Dec; f=Dec(load().decoder)
    def g(c,k=None):
        c=np.asarray(c).astype('int64'); c=c if k is None else np.concatenate((k,c))
        with torch.inference_mode(): return f(torch.from_numpy(c).T[None])[0].numpy()[0 if k is None else len(k)*1920:]
    return g
def design(J,seed,out,maxr=6,B=32,T=700):
    os.makedirs(out,exist_ok=True); J=sorted((j for j in J if not os.path.exists(f'{out}/{j[0]}.npy')),key=lambda j:-len(j[1]))
    if not J: return
    m=Design(MD+'VoiceDesign',B=min(B,len(J)),T=T,seed=seed); n=[0,0]
    def on(k,c,ok): np.save(f'{out}/{k}.npy',c.numpy().astype('int16')); n[0]+=1; n[1]+=not ok
    t,d=m.many(J,on=on,maxr=maxr); print(f'만듦 {n[0]}개 {d:.0f}초 분량 / {t:.0f}초, 안 끝난 것 {n[1]}',flush=True); del m
def shape(y,r=24000):  # 말이 든 길이, 가장 긴 가운데 쉼과 그 자리, 끝에 붙은 쉿 소리의 길이(초)
    w=r//50; k=range(0,max(1,len(y)-w),w); e=np.array([np.sqrt((y[i:i+w]**2).mean()) for i in k])+1e-7; on=e>.06*np.percentile(e,95); i=np.where(on)[0]; a,z=i[0],i[-1]+1; q=m=at=h=0
    for j in range(a,z):
        q=0 if on[j] else q+1
        if q>m: m,at=q,j
    zc=np.array([np.mean(np.abs(np.diff(np.sign(y[i:i+w])))>0) for i in k])
    for j in range(z-1,a,-1):
        if on[j] and zc[j]<.22: break
        h+=1
    return (z-a)/50,m/50,at/50,h/50
def odd(y,syl):  # 길이가 이상한 토막의 벌점: 끝에 숨소리·쉿 소리가 길게 붙거나, 가운데서 오래 멈추거나, 너무 느리거나 빠르거나
    d,m,_,h=shape(y); v=syl/max(.3,d-max(0,m-.5)); return .6*(m>1.6)+.9*(h>.7)+.5*(syl>8 and not 3<=v<=8.8)
def wavs(out,names):
    g=None; W={}
    for n in names:
        p=f'{out}/{n}.wav'
        if not os.path.exists(p): g=g or dec(); sf.write(p,g(np.load(f'{out}/{n}.npy')),24000)
        W[n]=librosa.load(p,sr=24000)[0]
    return W
def feats(W,T,ref=None,asr=True,quick=False):  # {이름: 소리(24k)}, {이름: 글} → {이름: {hz, st(억양의 폭), sps(음절/초), db, mos, sim, err, x}}
    A,sys.argv=sys.argv,['','mrk','0']; from post import pho,dist,reads,syl; sys.argv=A
    O={}; N=list(W); u,X=(None,None) if quick else (mos_model(),xvec_many([W[n] for n in N]+[ref]) if ref is not None else None)  # quick: 본보기를 따라 읽힌 해설·예수님은 목소리가 늘 같아서(닮음 .97–.98) 자연스러움과 닮음을 재지 않는다(시간의 셋 가운데 둘)
    for i,n in enumerate(N):
        y=librosa.resample(W[n],orig_sr=24000,target_sr=16000); f=librosa.yin(y,fmin=60,fmax=500,sr=16000,frame_length=1024,hop_length=320); r=librosa.feature.rms(y=y,frame_length=1024,hop_length=320)[0]; k=min(len(f),len(r)); on=r[:k]>.25*np.percentile(r,95); g=f[:k][on]
        z=(np.clip(y/max(.05,np.abs(y).max())*.7,-1,1)*32767).astype('int16')
        with torch.inference_mode(): q=3.8 if quick else float(u(torch.from_numpy(np.resize(z,80000))[None]))  # 길이를 5초로 맞춘다(길이가 바뀔 때마다 모델이 새로 짜여 느려진다)
        O[n]={'hz':float(np.median(g)),'st':float(12*np.log2(np.percentile(g,90)/np.percentile(g,10))),'sps':syl(T[n])/(on.sum()*.02),'sec':len(y)/16000,'db':float(20*np.log10(np.sqrt((r[:k][on]**2).mean())+1e-6)),'mos':q,'sim':.97 if quick else float(X[i]@X[-1]) if ref is not None else 0}
    if asr:
        from qwen_asr import Qwen3ASRModel
        m=Qwen3ASRModel.from_pretrained('models/Qwen3-ASR-0.6B',dtype=torch.bfloat16,device_map='cpu',max_inference_batch_size=24,max_new_tokens=400)
        for n,r in zip(N,m.transcribe(audio=[(W[n],24000) for n in N],language=['Korean']*len(N))):
            e,run=min(dist(pho(T[n]),pho(x)) for x in reads(r.text)); O[n]|={'err':e/max(8,len(pho(T[n]))),'run':run,'asr':r.text}
    return O
_u=None
def mos_model():  # 자연스러움 점수(UTMOS). 저장된 장치 이름(cuda)을 cpu로 바꿔 부른다
    global _u
    if _u is None:
        from torch.jit._serialization import load as jl; _u=jl('models/utmos/utmos.jit',map_location='cpu').eval()
        for mod in _u.modules():
            gs=[mod._c._get_method(k).graph for k in mod._c._method_names()]
            for g in gs:
                for n in g.findAllNodes('prim::Constant'):
                    if 'value' in n.attributeNames() and n.kindOf('value')=='s' and str(n.s('value')).startswith('cuda'): n.s_('value','cpu')
    return _u
_e=None
def xvec_many(L,unit=True):  # Qwen의 화자 벡터(unit: 길이 1로). 본보기로 넣는 데 쓴다. 사람을 가리는 데는 sv.py를 쓴다
    global _e
    from qwen_tts.core.models import modeling_qwen3_tts as M; from qwen_tts.core.models.configuration_qwen3_tts import Qwen3TTSConfig
    if _e is None:
        p=MD+'Base'; c=Qwen3TTSConfig.from_pretrained(p); _e=M.Qwen3TTSSpeakerEncoder(c.speaker_encoder_config).eval(); _e.load_state_dict({k[len('speaker_encoder.'):]:v.float() for k,v in load_file(p+'/model.safetensors').items() if k.startswith('speaker_encoder.')})
    class Q: speaker_encoder=_e; speaker_encoder_sample_rate=24000; device=torch.device('cpu'); dtype=torch.float32
    with torch.inference_mode(): X=np.stack([np.asarray(M.Qwen3TTSForConditionalGeneration.extract_speaker_embedding(Q,np.asarray(w,dtype='float32'),24000).float()).reshape(-1) for w in L])
    return X/np.linalg.norm(X,axis=1,keepdims=True) if unit else X
