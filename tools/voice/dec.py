# 코드(.npy [T,16]) → 소리. 24 kHz 단일 채널
import sys,torch,time,numpy as np,glob,os,soundfile as sf
def load(path=next((p for p in (f'models/Qwen3-TTS-12Hz-1.7B-{k}/speech_tokenizer' for k in ('CustomVoice','Base','VoiceDesign')) if os.path.isdir(p)),'')):
    from qwen_tts.core.tokenizer_12hz.modeling_qwen3_tts_tokenizer_v2 import Qwen3TTSTokenizerV2Model
    m=Qwen3TTSTokenizerV2Model.from_pretrained(path,dtype=torch.float32,attn_implementation='sdpa').eval(); m.encoder=None; return m
@torch.inference_mode()
def dec(m,c): return m.decoder.chunked_decode(torch.from_numpy(c.astype('int64')).T[None])[0,0].numpy()
if __name__=='__main__':
    m=load(); fs=sorted(glob.glob(sys.argv[1])); os.makedirs('wav',exist_ok=True); t=time.time(); n=0
    for f in fs:
        w=dec(m,np.load(f)); n+=len(w)/24000; sf.write('wav/'+os.path.basename(f)[:-4]+'.wav',w,24000)
    print('소리',round(n),'초를',round(time.time()-t,1),'초에 풀었음')
