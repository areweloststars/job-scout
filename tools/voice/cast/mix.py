# 고른 토막들을 이어 한 장의 소리로 만들고, 소희의 시각표(content/책/voice.json)와 같은 줄·어절에 새 때를 적는다 → cast/voice/책c-장.mp4(AAC, 좌우 소리), cast/tl/책/장.json
#   python mix.py mrk [장…] · python mix.py mrk join → content/책/cast.json
# 영화처럼(12/26): 해설자는 가운데 가까이서 울림 없이, 인물의 말에는 그 장면의 울림(연출표의 #house·#hall…)을 엷게, 여럿이 외치는 말은 겹쳐서 넓게. 연출표의 B(쉼)만큼 말을 더 쉰다
import sys; H='/home/user/job-scout/'; sys.path[:0]=['.',H+'tools/voice/cast',H+'tools/gospels']; A_,sys.argv=sys.argv,['','mrk','0']
from voices import *; import parts as P, subprocess, zlib, scene_opt; from align import load as al_load,align; from fit import fit,hush
import importlib.util as iu; q_=iu.spec_from_file_location('vmix',H+'tools/voice/mix.py'); M=iu.module_from_spec(q_); q_.loader.exec_module(M); sys.argv=A_
SR=24000; TEMPO={('nar',''):.92,('nar','tense'):.95,('nar','grave'):.92,('nar','warm'):.92,('nar','bright'):.92,('nar','hush'):.88}  # 해설은 사용자가 고른 ‘새 다1’의 빠르기
LOUD={'nar':.105,'jes':.107}; NARL={'tense':.112,'grave':.098,'warm':.097,'bright':.107,'hush':.086}
MINDL={'soft':.085,'thought':.075,'long':.08,'plot':.085,'low':.09,'awe':.09,'cmd':.125,'cry':.12,'shout':.12,'panic':.12,'scream':.12,'joy':.115,'preach':.118,'curse':.118,'rage':.118,'rebuke':.115}
ROOM={'house':(.4,.07,.008,4200),'hall':(1.7,.15,.02,3600),'cave':(2.4,.22,.025,2600),'court':(1.0,.1,.018,4500),'hills':(1.5,.08,.09,2600)}  # 길이(초), 섞는 만큼, 늦음, 어두움
def ff(y,af): q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',af,'-f','f32le','-ar','24000','-'],input=y.astype('<f4').tobytes(),capture_output=True,check=True); return np.frombuffer(q.stdout,'<f4').copy()
def ir(sec,pre,dark,seed): g=np.random.default_rng(seed); n=int(sec*SR); h=g.standard_normal(n)*np.exp(-6.9*np.arange(n)/n); F=np.fft.rfft(h); f=np.fft.rfftfreq(n,1/SR); h=np.fft.irfft(F/(1+(f/dark)**2)*(f/(f+180)),n); h/=np.sqrt((h**2).sum()); return np.concatenate((np.zeros(int(pre*SR)),h))
def two(y): return y if y.ndim==2 else np.stack((y,y),1)
def room(y,sec,wet,pre=.02,dark=3500):  # 울림: 마른 소리는 그대로, 울림은 왼쪽과 오른쪽이 다르게
    y=two(y); n=len(y)+int(sec*.8*SR); o=np.zeros((n,2)); o[:len(y)]+=y
    for c in (0,1): h=ir(sec,pre,dark,3+c); m=len(y)+len(h); o[:,c]+=np.fft.irfft(np.fft.rfft(y.mean(1),m)*np.fft.rfft(h,m),m)[:n]*wet
    return o.astype('float32')
def pan(y,p): return y*np.array([min(1,1-p*.8),min(1,1+p*.8)],'float32') if y.ndim==2 else np.stack((y*min(1,1-p*.8),y*min(1,1+p*.8)),1)
def same(y,n): return np.concatenate((y,np.zeros(max(0,n-len(y)),'float32')))[:n]
late=lambda y,d,n: same(np.concatenate((np.zeros(int(d*SR),'float32'),y)),n)
def crowd(x,others,V,wet,sec):  # 여럿이 함께: 높이와 때를 조금씩 달리한 겹을 좌우로 벌린다
    n=len(x)+int(.12*SR); y=pan(same(x,n),0)*1.15; f=min(1,2.4*SR/len(x))  # 앞에 선 한 목소리는 또렷하게 두어 말이 들리게. 긴 외침일수록 겹의 때를 바짝 맞춘다(f). 어긋남이 쌓이면 끝말이 뭉개진다
    for k,(st,d,g,p) in enumerate(V): s=librosa.effects.time_stretch(librosa.effects.pitch_shift(x,sr=SR,n_steps=st),rate=1+.015*(k-2)*f); y=y+pan(g*late(s,d*(.45+.55*f),n),p)
    for k,o in enumerate(others): y=y+pan((.32 if f==1 else .13)*late(librosa.effects.time_stretch(o,rate=max(.8,min(1.25,len(o)/len(x)))),.03*k,n),(-.6,.6,.2)[k%3])
    e=np.sqrt((y**2).mean()); return room(y/e*np.sqrt((x**2).mean())*1.05,sec,wet)
def effect(p,x,others,r,side):  # 토막 하나에 거는 효과. 길이가 늘어날 수 있다(울림의 꼬리)
    w,m=p['who'],p['mind']
    if w=='nar': return x
    if w=='god': return room(x,2.6,.5,.03,4200)
    if w in ('leg','dem'):
        n=len(x); lo=same(librosa.effects.pitch_shift(x,sr=SR,n_steps=-5),n); y=two(.72*x+.6*lo)
        if w=='leg':
            for st,d,g in ((-2.5,.028,-.7),(3,.045,.7),(-8,.06,0)): y=y+pan(.3*late(librosa.effects.pitch_shift(x,sr=SR,n_steps=st),d,n),g)
        return room(y/np.sqrt((y**2).mean())*np.sqrt((x**2).mean()),.8,.16)
    if w=='dev': n=len(x); a=np.concatenate(([0],np.diff(x)))*1.6; y=two(.86*x)+pan(.3*late(librosa.effects.pitch_shift(x,sr=SR,n_steps=-4),.02,n),-.6)+pan(.22*late(a.astype('float32'),.035,n),.6); return room(y,1.4,.16,.03,3000)
    if m in ('thought','long'): return room(ff(x,'highpass=f=180,lowpass=f=6500'),1.1,.3,.01)
    if w=='mob': return crowd(x,others,((-3,.03,.5,-.7),(2.5,.055,.42,.7),(5,.02,.3,-.35),(-6,.07,.34,.4),(1,.09,.36,-.9)),.2,.9)
    if w=='hos': return crowd(x,others,((3,.03,.42,-.7),(-4,.05,.42,.7),(7,.06,.28,.3),(12,.04,.16,-.4)),.2,1.8)
    y=pan(x,side); q=1.5 if m in ('cry','shout','scream','preach','cmd','call') else 1
    if w in ('ang','agl','gab'): return room(y,1.6,.17,.03,5200)
    return room(y,r[0],r[1]*q,r[2],r[3]) if r else y
def scene(b):
    m=iu.module_from_spec(s:=iu.spec_from_file_location('scene_'+b,f'{H}content/{b}/scene.py')); s.loader.exec_module(m); k=lambda v: tuple(map(int,v.split(':')))
    def at(n,v):  # 그 절의 울림
        q=[x for x in m.S.get(int(v.split(':')[0]),[]) if k(x[0])<=k(v)] if ':' in v else []; return ROOM.get(scene_opt.bed(q[-1][2])[1].get('r')) if q else None
    return at,getattr(m,'B',{})
def rests(B,S,n):  # 쉼: {(토막, 어절): 초} 그 어절 뒤에
    o={}
    for v,w,t in B.get(n,[]):
        s='';m=[]; w=w.rstrip('>')
        for i,p in enumerate(S):
            for j,(v_,x,jn) in enumerate(p['T']):
                if v_==v:
                    if s and not jn: s+=' ';m.append(None)
                    s+=x; m+=[(i,j)]*len(x)
        k=s.find(w); assert k>=0,(n,v,w); e=k+len(w)-1
        while m[e] is None: e-=1
        o[m[e]]=t
    return o
def aac(y,p):  # 다른 목소리(M.mp3)와 같은 크기로 고르되, 감정의 세고 여림은 조금 더 남긴다
    q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar','24000','-ac','2','-i','-','-af','acompressor=threshold=0.08:ratio=2.4:attack=6:release=160:knee=4:makeup=3.0,alimiter=limit=0.84:attack=4:release=60:level=false:latency=1','-c:a','aac','-b:a','64k','-movflags','+faststart','-map_metadata','-1',p],input=np.clip(y,-1.5,1.5).astype('<f4').tobytes(),capture_output=True); assert q.returncode==0,q.stderr[-400:]
QUICK=set('cmd scream beg shout panic wow eager vow huh mock angry rage demand protest curse deny coy cheer order'.split()); DEEP=set('sad ang cry solemn grave shame fear awe hope long thought grim love soft believe low plot lure'.split()); NARG={'tense':.72,'hush':1.25,'grave':1.3,'warm':1.08,'bright':.9}
def beat(q,p,g):  # 말과 말 사이의 쉼을 마음에 맞춘다: 놀람·다급함·호통은 바로 받아치고, 슬픔·두려움·엄숙함은 앞뒤로 머문다. 늘 같은 길이로 들리지 않게 토막마다 조금씩 다르게
    f=NARG.get(p['mind'],1) if p['who']=='nar' else .6 if p['mind'] in QUICK else 1.45 if p['mind'] in DEEP else 1
    if q['who']!='nar': f*=1.35 if q['mind'] in DEEP else .9 if q['mind'] in QUICK else 1
    return max(.16,min(1.5,g*f*(.9+.2*(zlib.crc32(p['id'].encode())%1000)/1000)))
def ride(w,al):  # 긴 말의 뒤로 갈수록 목소리가 잦아드는 것을 바로잡는다: 어절마다 크기를 재어, 큰 데보다 3dB 넘게 작은 만큼의 9할을 올린다(22dB까지). 전체 크기도 -17dB로 맞추어 뒤의 쉼 줄이기·잡음 지우기가 작은 말을 쉼으로 잘못 보지 않게 한다
    e=np.convolve(w**2,np.ones(480)/480,'same')[::240]; c=np.array([(s+z)/2 for _,s,z in al]); d=np.array([max(40,z-s) for _,s,z in al]); P_=[np.sort(e[int(s//10):max(int(s//10)+4,int(z//10))]) for _,s,z in al]
    l=np.array([10*np.log10(max(1e-9,float(q[len(q)//3:].mean()) if len(q) else 1e-9)) for q in P_]); K=d*np.exp(-.5*((c[:,None]-c)/700)**2); L=(K*l).sum(1)/K.sum(1); R=float(np.percentile(L,80)); g=np.clip((R-L-3)*.9,0,22)-17-R
    x=np.interp(np.arange(0,len(w)+240,240)/24,c,g); f=np.hanning(27); x=np.convolve(np.pad(x,13,'edge'),f/f.sum(),'valid'); return (w*10**(np.interp(np.arange(len(w)),np.arange(len(x))*240,x)/20)).astype('float32')
def chapter(b,n,pick,m,at,B):
    L0=json.load(open(f'{H}content/{b}/voice.json'))[str(n)]; S=P.parts(b,n); W=[]; Q=rests(B,S,n); D={}
    for p in S:
        k=pick[p['id']]; d='cast/ln' if p['who'] not in ('nar','jes') else 'cast/sy'; w=wavs(d,[k])[k]; t=TEMPO.get((p['who'],p['mind']),.97 if p['who']=='jes' else 1); W.append(ff(w,f'atempo={t}') if t!=1 else w)
        if p['who'] in ('mob','hos'): o=[f[:-4] for f in sorted(os.listdir(d)) if f.startswith(p['id']+'.') and f.endswith('.npy') and f[:-4]!=k][:3]; D[p['id']]=list(wavs(d,o).values())
    os.makedirs('cast/al',exist_ok=True); ap=lambda j: f"cast/al/{pick[S[j]['id']]}.json"; AL=[json.load(open(ap(j))) if os.path.exists(ap(j)) else None for j in range(len(S))]; o=sorted((j for j in range(len(S)) if AL[j] is None),key=lambda i:-len(W[i]))  # 어절의 때는 토막마다 적어 두어 다시 섞을 때 쓴다
    for i in range(0,len(o),12):
        k=o[i:i+12]
        for j,a in zip(k,align(m,[W[j] for j in k],[S[j]['txt'] for j in k])): AL[j]=a; json.dump(a,open(ap(j),'w'),default=float,ensure_ascii=False)
    pos=int(.35*SR); X=[]; T=[]; side={}
    for i,(p,w,al) in enumerate(zip(S,W,AL)):
        w=ride(w,al); al=fit(w,al); w=hush(w,al)[0]; w,al=M.tighten(w,al); a,z=M.trim(w); nar=p['who']=='nar'; x=M.level(w[a:z],NARL.get(p['mind'],LOUD['nar']) if nar else MINDL.get(p['mind'],LOUD.get(p['who'],.105))).astype('float32'); q=S[i-1] if i else None
        if i:
            j=p['T'][0][2]; end=re.search(r'[.?!…]$',q['txt']); nq=q['who']=='nar'
            gap=1.3 if q['st']==0 and i==1 else 1.25 if p['st'] else .1 if j else beat(q,p,(.6 if end else .3) if nq and nar else .42 if nq and end else .22 if nq else .55 if nar else .5)
            pos+=int((gap+Q.get((i-1,len(q['T'])-1),0))*SR)
        # 토막 안의 쉼에서는 소리를 나눠 놓는다(앞 토막의 울림이 쉼 위로 이어지게)
        C=[(int(round((al[j][2]+al[j+1][1])/2*24))-a,int(Q[i,j]*SR),j) for j in range(len(al)-1) if i and (i,j) in Q]; ends=[0]+[c[0] for c in C]+[len(x)]; r=at(n,p['T'][0][0]) if not nar else None
        if not nar and p['who']!='jes': side.setdefault(p['who'],(.16,-.16)[len(side)%2])
        t0=[]; add=0
        for k in range(len(ends)-1):
            s=x[ends[k]:ends[k+1]].copy(); f=int(.012*SR); s[:f]*=np.linspace(0,1,f); f=min(len(s)//2,int(.09*SR) if k==len(ends)-2 else int(.03*SR)); s[-f:]*=np.linspace(1,0,f); X.append((pos+ends[k]+add,effect(p,s,D.get(p['id'],[]),r,side.get(p['who'],0)),i)); t0.append((C[k-1][2]+1 if k else 0,add)); add+=C[k][1] if k<len(C) else 0
        ofs=lambda j: next(d for q_,d in reversed(t0) if j>=q_); ms=lambda t,j: int(round((pos-a+ofs(j)+t*24)/24)); R=[[t,ms(s,j),ms(e,j)] for j,(t,s,e) in enumerate(al)]
        if i==0: R=[[None,R[0][1],R[1][1]],[None,R[1][1],R[2][2]]]+R[3:]
        else: assert len(R)==len(p['T']),(p['id'],len(R),len(p['T']))
        if i and p['T'][0][2]: T[-1][2]=R[0][2]; R=R[1:]  # 말끝에 붙은 ‘라고’는 앞 어절과 한 덩이
        T+=R; pos+=len(x)+add
    y=np.zeros((pos+int(1.6*SR),2),'float32')
    for s,x,_ in X: x=two(x); e=min(len(y),s+len(x)); y[s:e]+=x[:e-s]
    c=0; O=[]
    for v,t,w in L0['L']: k=len(w)-1; assert len(t.split())==k; q=T[c:c+k]; O.append([a[1] for a in q]+[q[-1][2]]); c+=k
    assert c==len(T),(n,c,len(T)); flat=[t for w in O for t in w]; assert all(a<=b_ for a,b_ in zip(flat,flat[1:])),n
    f=f'cast/voice/{b}c-{n:02d}.mp4'; aac(y,f); json.dump({'d':len(y)*1000//SR,'T':O},open(f'cast/tl/{b}/{n}.json','w'),separators=(',',':'),default=int); json.dump([[S[i]['id'],S[i]['who'],s*1000//SR,len(x)*1000//SR] for s,x,i in X],open(f'cast/tl/{b}/{n}-s.json','w'),default=int); print(b,n,'장',round(len(y)/SR/60,1),'분',len(S),'토막 쉼',len(Q),round(os.path.getsize(f)/1e6,2),'MB',flush=True)
if __name__=='__main__':
    b=sys.argv[1]; os.makedirs('cast/voice',exist_ok=True); os.makedirs(f'cast/tl/{b}',exist_ok=True)
    if sys.argv[2:]==['join']: json.dump({str(n):json.load(open(f'cast/tl/{b}/{n}.json')) for n in range(1,P.NCH[b]+1)},open(f'{H}content/{b}/cast.json','w'),separators=(',',':'))
    else:
        pick={}; [pick.update(json.load(open(f'cast/{f}-{b}.json'))) for f in ('nar','jes','lines')]; m=al_load(); at,B=scene(b)
        for n in list(map(int,sys.argv[2:])) or range(1,P.NCH[b]+1): chapter(b,n,pick,m,at,B)
