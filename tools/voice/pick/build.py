# 목소리 견본 모으기: 조각 소리(wav)들을 고르게 다듬어 잇고 어절 시각을 재서 site/(소리 mp3와 index.html)를 만든다.
# 작업 폴더(venv와 models가 있는 tts/)에서: python 저장소/tools/voice/pick/build.py 목록.json 나올폴더
#   목록.json: [{"k":"na","n":"나","t":"50대 남성","old":1(앞서 들어 본 목소리로 접어 둠),"s":"한 줄 설명","tempo":0.83,"gap":0.65,"wav":["조각0.wav",…],"chunks":["조각0의 글",…],"i":["나","VoxCPM2","54","128"]}, …]. 이미 이은 소리는 wav·chunks 대신 "f"(나올폴더에 둔 mp3)와 "T"(줄마다 어절 시각). 클로드 목소리("cl":1)는 소리 없이 "T"만(다1의 것)
import sys,os,re,json,subprocess,warnings,numpy as np; warnings.filterwarnings('ignore'); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=['.',HERE+'/..']
from mix import level,trim,env; from fit import fit,hush; import align; SR=24000
J=json.load(open(sys.argv[1],encoding='utf-8')); O=sys.argv[2]; os.makedirs(O,exist_ok=True); D=json.load(open(HERE+'/../compare/mrk1.json',encoding='utf-8')); L=[[a,b] for a,b,_ in D['L']]; W=[w for _,b in L for w in b.split()]
def read(p,tempo=1):  # 어떤 소리든 24 kHz 한 줄로, 빠르기를 바꿔(음높이는 그대로)
    f=['-af',f'atempo={tempo}'] if tempo!=1 else []  # rubberband는 음질이 크게 떨어졌다(UTMOS 3.3 → 1.8, atempo는 3.3 그대로)
    b=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',p,'-ac','1',*f,'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout; return np.frombuffer(b,'<f4').copy()
def soften(w,al,g=.35):  # 낱말 사이의 쉼에 남은 숨소리와 바탕 잡음을 9 dB 줄인다(낱말에는 손대지 않음)
    k=np.ones(len(w),'f4'); f=int(.04*SR)
    for (_,_,e),(_,s,_) in zip(al,al[1:]):
        a,b=int((e+40)*24),int((s-50)*24)
        if b-a>3*f: k[a:b]=g; k[a:a+f]=np.linspace(1,g,f); k[b-f:b]=np.linspace(g,1,f)
    return w*k
def save(x,f,want=-17.5):  # 앱의 소리와 같은 다듬기(mix.py)를 거치고, 귀에 들리는 크기(LUFS)를 모두 같게
    g=0
    for k in range(3):
        a=f'acompressor=threshold=0.08:ratio=3:attack=6:release=160:knee=4:makeup=3.4,volume={g:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=false:latency=1'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',a,'-ar',str(SR),'-codec:a','libmp3lame','-b:a','64k',f],input=x.astype('<f4').tobytes(),check=True)
        e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s*(-?[\d.]+) LUFS',e)[-1])
        if abs(I-want)<.3: break
        g+=want-I
    return I
m=None; V=[]
for v in J:
    if 'T' in v: V.append(v); continue
    m=m or align.load(); ps=v['wav']; C=v['chunks']; o=[np.zeros(int(.35*SR),'f4')]; at=len(o[0]); times=[]
    for p,t in zip(ps,C):
        w=read(p,v.get('tempo',1)); a,b=trim(w); w=level(w[a:b]).astype('f4'); al=align.align(m,[w],[t])[0]; al=fit(w,al); w,_=hush(w,al); w=soften(w,al).astype('f4'); assert [x for x,_,_ in al]==t.split()
        n=int(.02*SR); w[:n]*=np.linspace(0,1,n); w[-n:]*=np.linspace(1,0,n); times+=[(x,at/24+s,at/24+e) for x,s,e in al]; g=np.zeros(int(v.get('gap',.6)*SR),'f4'); o+=[w,g]; at+=len(w)+len(g)
    x=np.concatenate(o); assert [w for w,_,_ in times]==W,'낱말이 다름'; f=v['k']+'.mp3'
    I=save(x,f'{O}/{f}')
    T=[]; q=0
    for _,b in L: n=len(b.split()); T.append([round(times[q+j][1]) for j in range(n)]+[round(times[q+n-1][2])]); q+=n
    v['T']=T; v['f']=f; V.append(v); print(v['n'],v['t'],'길이',round(len(x)/SR,1),'초, 말하는 빠르기',round(206/((times[-1][2]-times[0][1])/1000),2),'음절/초, 크기',I,'LUFS',flush=True)
K=('k','n','t','s','f','T','i','old','cl'); H=['목소리','모델','들리는 나이','높이(Hz)']
h=open(HERE+'/src.html',encoding='utf-8').read().replace('/*PEN*/',open(HERE+'/../../gospels/pen.js',encoding='utf-8').read().rstrip()).replace('/*DATA*/0',json.dumps(dict(L=L,V=[{k:v[k] for k in K if k in v} for v in V],H=H),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')); open(O+'/index.html','w',encoding='utf-8').write(h)
