# 화자 인식 벡터: 두 소리가 같은 사람 목소리로 들리는지 잰다(WeSpeaker VoxCeleb ResNet34-LM, CC-BY-4.0, 재는 데만 쓰고 앱에는 들어가지 않는다)
#   같은 사람 .7–.9, 다른 사람 .1–.4. 전에 쓰던 Qwen의 화자 벡터(voices.xvec_many)는 누구끼리든 .97–.99라서 사람을 가리지 못했다(12/26에 알아냄)
#   모델: huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM 의 voxceleb_resnet34_LM.onnx → models/spk/m.onnx
import os,numpy as np,torch,torchaudio,onnxruntime as ort
_s=None
def emb(y,sr=24000):  # 말이 든 부분만으로 잰다
    global _s
    if _s is None: o=ort.SessionOptions(); o.intra_op_num_threads=torch.get_num_threads(); _s=ort.InferenceSession('models/spk/m.onnx',o,providers=['CPUExecutionProvider'])
    y=torchaudio.functional.resample(torch.from_numpy(np.asarray(y,'float32')),sr,16000); e=y.unfold(0,400,160).pow(2).mean(1).sqrt(); on=torch.nn.functional.max_pool1d((e>.08*torch.quantile(e,.95)).float()[None,None],9,1,4)[0,0]>0
    f=torchaudio.compliance.kaldi.fbank((y*32768)[None],num_mel_bins=80,frame_length=25,frame_shift=10,sample_frequency=16000,window_type='hamming',dither=0.); n=min(len(f),len(on)); f=f[:n][on[:n]]; f=f-f.mean(0)
    if len(f)<40: f=f.repeat(int(40/max(1,len(f)))+1,1)
    v=_s.run(None,{_s.get_inputs()[0].name:f[None].numpy()})[0][0]; return (v/np.linalg.norm(v)).astype('float32')
def vecs(D,names):  # 이미 잰 것은 cast/sv.npz에서 꺼낸다
    from voices import wavs
    f='cast/sv.npz'; O=dict(np.load(f)) if os.path.exists(f) else {}; key=lambda n: n if D=='cast/ln' else os.path.basename(D)+'/'+n; new=[n for n in names if key(n) not in O]
    for i in range(0,len(new),100):
        for n,w in wavs(D,new[i:i+100]).items(): O[key(n)]=emb(w)
    if new: np.savez(f,**O)
    return {n:O[key(n)] for n in names}
