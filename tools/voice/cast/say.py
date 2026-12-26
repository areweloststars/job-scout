# 해설(새 다1, 마음은 narrator.py)과 예수님의 대사를 본보기 목소리로 따라 읽힌다(Qwen3-TTS Base). 예수님은 마음마다 다른 본보기(keep.py jespick이 고른 것. 본목소리 하나에서 나와 서로 닮았다)를 쓰되 화자 벡터는 하나로 둔다.
#   python say.py mrk nar|jes 씨앗 몇번 [장…] → cast/sy/토막.씨앗-번호.npy (ONLY=@cast/nar-mrk-bad.json 이면 그 토막만)
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']
from voices import *; import parts as P
D='cast/sy'; NAR=('/home/user/job-scout/tools/voice/pick/ref/d2.flac','그날 저녁이 되자 예수님께서 제자들에게 말씀하셨습니다. “호수 건너편으로 가자.” 제자들은 사람들을 남겨 두고, 배에 타고 계신 예수님을 그대로 모시고 떠났습니다. 다른 배들도 함께 갔습니다.')
def codes(y):
    from qwen_tts import Qwen3TTSTokenizer
    t=Qwen3TTSTokenizer.from_pretrained(MD+'Base/speech_tokenizer',device_map='cpu',dtype=torch.float32)
    with torch.inference_mode(): return t.encode([y],sr=24000).audio_codes[0].cpu().numpy().astype('int16')
def refs(who):  # {마음: (글, 부호, 화자 벡터)}
    if who=='nar':
        y=librosa.load(NAR[0],sr=24000)[0]; e=np.sqrt(np.convolve(y**2,np.ones(480)/480,'same')); on=np.nonzero(e>.01*max(.3,np.abs(y).max()))[0]; y=y[max(0,on[0]-1200):on[-1]+3600]; y=(y/np.abs(y).max()*.8).astype('float32'); xv=xvec(MD+'Base',y).float(); R={'':(NAR[1],codes(y),xv)}
        if os.path.exists('cast/nar-ref.json'):  # 해설자의 마음마다의 본보기(narrator.py). 화자 벡터는 하나로 둔다
            from narrator import REF; R|={m:(REF[m],np.load(f'cast/nar/{n}.npy'),xv) for m,n in json.load(open('cast/nar-ref.json')).items()}
        return R
    from jesus import REF; S=json.load(open('cast/jes-ref3.json')); xv=xvec(MD+'Base',librosa.load('cast/jes1/b0.wav',sr=24000)[0]).float()
    return {m:(REF[m],np.load(f'cast/jes3/{n}.npy'),xv) for m,n in S.items()}
if __name__=='__main__':
    b,who,sd,k=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); N=list(map(int,sys.argv[5:])) or range(1,P.NCH[b]+1); os.makedirs(D,exist_ok=True); R=refs(who)
    ON=os.environ.get('ONLY','')  # ONLY=토막,토막… 또는 @파일(pick.py가 적은 다시 만들 것): 그 토막만
    ON=set(json.load(open(ON[1:])) if ON.startswith('@') else ON.split(',')) if ON else None
    J=sorted(((f"{p['id']}.{sd}-{i}",p['txt'],R[p['mind']]) for n in N for p in P.parts(b,n) if p['who']==who and (ON is None or p['id'] in ON) for i in range(k) if not os.path.exists(f"{D}/{p['id']}.{sd}-{i}.npy")),key=lambda j:-len(j[1])); print(who,len(J),'토막',flush=True)
    if J:
        m=Clone(MD+'Base',B=min(28,len(J)),T=1100,seed=sd); bad=[]
        def on(n,c,ok): np.save(f'{D}/{n}.npy',c.numpy().astype('int16')); ok or bad.append(n)
        t,d=m.many(J,on=on,maxr=6); print(f'{d:.0f}초 분량 / {t:.0f}초, 안 끝난 것 {len(bad)}',bad[:9],flush=True)
