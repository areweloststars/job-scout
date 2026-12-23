# VoxCPM2로 목소리를 글로 설명해 새로 만들고(새로), 정한 목소리로 글을 읽는다(읽기). GPU 없이 CPU 네 개, 메모리 11 GB, 소리 1초에 4–5초쯤.
#   python vox.py 새로 나올.wav 씨앗 "설명(영어)" "읽을 글"
#   python vox.py 읽기 나올폴더 목소리키 글목록.json [씨앗]     목소리키: voices.json에서 engine이 VoxCPM2인 것(ga·na·da·d1–d5·ra). 글목록은 문장 두셋짜리 글의 목록
# 준비: 폴더 models/VoxCPM2(huggingface openbmb/VoxCPM2, Apache-2.0)와 voxcpm 2.0.3, torch 2.x(cpu)
import sys,os,re,json,time,torch,soundfile as sf; HERE=os.path.dirname(os.path.abspath(__file__))
if not hasattr(torch.jit,'script'): torch.jit.script=lambda f:f
from voxcpm import VoxCPM
torch.set_num_threads(4); m=VoxCPM.from_pretrained(os.environ.get('VOX','models/VoxCPM2'),load_denoiser=False,optimize=False,device='cpu',local_files_only=True)
def out(p,seed,n,**k):
    # RATIO=12로 두면, 느린 목소리를 잘못 읽은 것으로 보고 세 번까지 다시 만드는 일을 막는다(견본들은 6으로 만들었다)
    torch.manual_seed(seed); t=time.time(); w=m.generate(cfg_value=2.0,inference_timesteps=10,retry_badcase_ratio_threshold=float(os.environ.get('RATIO','6')),**k); d=len(w)/48000; sf.write(p,w,48000); print(os.path.basename(p),round(d,1),'초',round(n/d,2),'음절/초, 만드는 데',round(time.time()-t),'초',flush=True)
syl=lambda s: len(re.findall('[가-힣]',s))
if sys.argv[1]=='새로': _,_,p,s,desc,x=sys.argv; out(p,int(s),syl(x),text=f'({desc}){x}',max_len=220)
else:
    o,k,f=sys.argv[2:5]; s=int(sys.argv[5]) if len(sys.argv)>5 else 1; v=json.load(open(HERE+'/voices.json',encoding='utf-8'))[k]; r=f'{HERE}/ref/{v.get("prompt",k)}.flac'; b=f'{HERE}/ref/{v.get("timbre",k)}.flac'; os.makedirs(o,exist_ok=True)
    for i,x in enumerate(json.load(open(f,encoding='utf-8'))):
        p=f'{o}/{k}_{i}.wav'
        if os.path.exists(p): continue
        if v['mode']=='이어': a=dict(text=x,prompt_wav_path=r,prompt_text=v['ref'],reference_wav_path=b)  # 본보기(r)에 이어 읽기: 빠르기와 말투까지 닮는다. 목소리는 b
        else: a=dict(text='(slow, calm and clear narration, unhurried)'+x,reference_wav_path=b)  # 목소리만 닮고 말투는 지시대로
        out(p,s*10+i,syl(x),max_len=170,**a)
