# 고른 토막들을 이어 한 장의 소리로 만들고, 소희의 시각표(content/책/voice.json)와 같은 줄·어절에 새 때를 적는다 → cast/voice/책c-장.mp3, cast/tl/장.json
#   python mix.py mrk [장…] · python mix.py mrk join → content/책/cast.json
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast']; A_,sys.argv=sys.argv,['','mrk','0']
from voices import *; import parts as P, subprocess; from align import load as al_load,align; from fit import fit,hush
import importlib.util as iu; q_=iu.spec_from_file_location('vmix',H+'tools/voice/mix.py'); M=iu.module_from_spec(q_); q_.loader.exec_module(M); sys.argv=A_
SR=24000; TEMPO={'nar':.92,'jes':.97}  # 해설은 사용자가 고른 ‘새 다1’의 빠르기
LOUD={'nar':.105,'jes':.105}; MINDL={'soft':.085,'thought':.075,'long':.08,'plot':.085,'low':.09,'awe':.09,'cmd':.125,'cry':.12,'shout':.12,'panic':.12,'scream':.12,'joy':.115,'preach':.118,'curse':.118,'rage':.118,'rebuke':.115}
def ff(y,af): q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',af,'-f','f32le','-ar','24000','-'],input=y.astype('<f4').tobytes(),capture_output=True,check=True); return np.frombuffer(q.stdout,'<f4').copy()
def room(y,sec,wet,pre=.02,dark=3500,seed=3):  # 울림
    g=np.random.default_rng(seed); n=int(sec*SR); h=g.standard_normal(n)*np.exp(-6.9*np.arange(n)/n); F=np.fft.rfft(h); f=np.fft.rfftfreq(n,1/SR); h=np.fft.irfft(F/(1+(f/dark)**2)*(f/(f+180)),n); h/=np.sqrt((h**2).sum()); h=np.concatenate((np.zeros(int(pre*SR)),h)); m=len(y)+len(h); z=np.fft.irfft(np.fft.rfft(y,m)*np.fft.rfft(h,m),m)[:len(y)+int(sec*.8*SR)]; z[:len(y)]*=1; o=z*wet; o[:len(y)]+=y; f=int(.2*SR); o[-f:]*=np.linspace(1,0,f); return o.astype('float32')
def same(y,n): return np.concatenate((y,np.zeros(max(0,n-len(y)),'float32')))[:n]
def effect(p,x,others):  # 토막 하나에 거는 효과. 길이가 늘어날 수 있다(울림의 꼬리)
    w,m=p['who'],p['mind']
    if w=='god': return room(x,2.6,.55,.03,4200)
    if w in ('leg','dem'):
        n=len(x); lo=same(librosa.effects.pitch_shift(x,sr=SR,n_steps=-5),n); y=.72*x+.62*lo
        if w=='leg':
            for k,(st,d) in enumerate(((-2.5,.028),(3,.045),(-8,.06))): s=librosa.effects.pitch_shift(x,sr=SR,n_steps=st); y=y+.3*same(np.concatenate((np.zeros(int(d*SR),'float32'),s)),n)
        return room(M.level(y).astype('float32'),.7,.16)
    if m in ('thought','long'): return room(ff(x,'highpass=f=180,lowpass=f=6500'),1.1,.3,.01)
    if w=='mob':
        y=x.copy(); n=len(x)
        for k,(st,d,g) in enumerate(((-3,.03,.5),(2.5,.055,.42),(5,.02,.34),(-6,.07,.36),(1,.09,.36))):
            s=librosa.effects.time_stretch(librosa.effects.pitch_shift(x,sr=SR,n_steps=st),rate=1+.02*(k-2)); y=y+g*same(np.concatenate((np.zeros(int(d*SR),'float32'),s)),n)
        for o in others: y=y+.5*same(librosa.effects.time_stretch(o,rate=len(o)/n),n)
        return room(M.level(y).astype('float32'),.9,.2)
    return x
def chapter(b,n,pick,m):
    L0=json.load(open(f'{H}content/{b}/voice.json'))[str(n)]; S=P.parts(b,n); W=[]
    for p in S:
        k=pick[p['id']]; d='cast/ln' if p['who'] not in ('nar','jes') else 'cast/sy'; w=wavs(d,[k])[k]; t=TEMPO.get(p['who'],1); W.append(ff(w,f'atempo={t}') if t!=1 else w)
    AL=[None]*len(S); o=sorted(range(len(S)),key=lambda i:-len(W[i]))
    for i in range(0,len(o),12):
        k=o[i:i+12]
        for j,a in zip(k,align(m,[W[j] for j in k],[S[j]['txt'] for j in k])): AL[j]=a
    Y=np.zeros(int(.35*SR),'float32'); pos=len(Y); X=[]; T=[]
    for i,(p,w,al) in enumerate(zip(S,W,AL)):
        al=fit(w,al); w=hush(w,al)[0]; w,al=M.tighten(w,al); a,z=M.trim(w); x=M.level(w[a:z],MINDL.get(p['mind'],LOUD.get(p['who'],.105))).astype('float32'); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); f=int(.09*SR); x[-f:]*=np.linspace(1,0,f); q=S[i-1] if i else None
        if i:
            j=p['T'][0][2]; end=re.search(r'[.?!…]$',q['txt']); nq,np_=q['who']=='nar',p['who']=='nar'
            gap=1.3 if q['st']==0 and i==1 else 1.25 if p['st'] else .1 if j else (.62 if nq and np_ else .4 if nq and end else .22 if nq else .52 if np_ else .5)
            pos+=int(gap*SR)
        off=pos-a; ms=lambda t: int(round((off+t*24)/24)); R=[[t,ms(s),ms(e)] for t,s,e in al]
        if i==0: R=[[None,R[0][1],R[1][1]],[None,R[1][1],R[2][2]]]+R[3:]
        else: assert len(R)==len(p['T']),(p['id'],len(R),len(p['T']))
        if i and p['T'][0][2]: T[-1][2]=R[0][2]; R=R[1:]  # 말끝에 붙은 ‘라고’는 앞 어절과 한 덩이
        T+=R; X.append((pos,effect(p,x,[]))); pos+=len(x)
    y=np.zeros(pos+int(1.4*SR),'float32')
    for s,x in X: e=min(len(y),s+len(x)); y[s:e]+=x[:e-s]
    c=0; O=[]
    for v,t,w in L0['L']: k=len(w)-1; assert len(t.split())==k; q=T[c:c+k]; O.append([a[1] for a in q]+[q[-1][2]]); c+=k
    assert c==len(T),(n,c,len(T)); flat=[t for w in O for t in w]; assert all(a<=b_ for a,b_ in zip(flat,flat[1:])),n
    M.mp3(y,f'cast/voice/{b}c-{n:02d}.mp3',32); json.dump({'d':len(y)*1000//SR,'T':O},open(f'cast/tl/{n}.json','w'),separators=(',',':')); json.dump([[p['id'],p['who'],s*1000//SR,len(x)*1000//SR] for p,(s,x) in zip(S,X)],open(f'cast/tl/{n}-s.json','w')); print(n,'장',round(len(y)/SR/60,1),'분',len(S),'토막',flush=True)
if __name__=='__main__':
    b=sys.argv[1]; os.makedirs('cast/voice',exist_ok=True); os.makedirs('cast/tl',exist_ok=True)
    if sys.argv[2:]==['join']: json.dump({str(n):json.load(open(f'cast/tl/{n}.json')) for n in range(1,P.NCH[b]+1)},open(f'{H}content/{b}/cast.json','w'),separators=(',',':'))
    else:
        pick={}; [pick.update(json.load(open(f'cast/{f}-{b}.json'))) for f in ('nar','jes','lines')]; m=al_load()
        for n in list(map(int,sys.argv[2:])) or range(1,P.NCH[b]+1): chapter(b,n,pick,m)
