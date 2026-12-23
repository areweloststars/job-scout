# 풀기 → 받아쓰기 → 원문과 발음으로 견주기. 결과 res/이름.시도.json, 소리 wav/이름.시도.npy(int16)
import sys,os,json,time,torch,re,glob,numpy as np
from units import *; from dec import load; from fdec import Dec
from qwen_asr import Qwen3ASRModel
b,tr=sys.argv[1],int(sys.argv[2]); torch.set_num_threads(4)
for d in ('wav','res','bad'): os.makedirs(d,exist_ok=True)
V='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; VM=dict(zip('ㅔㅖㅒㅚㅞㅢ','ㅐㅐㅐㅙㅙㅣ')); I='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; IM=dict(zip('ㄲㅋㄸㅌㅃㅍㅆㅉㅊ','ㄱㄱㄷㄷㅂㅂㅅㅈㅈ')); F=['','ㄱ','ㄱ','ㄱㅅ','ㄴ','ㄴㅈ','ㄴ','ㄷ','ㄹ','ㄹㄱ','ㄹㅁ','ㄹㅂ','ㄹㅅ','ㄹㄷ','ㄹㅂ','ㄹ','ㅁ','ㅂ','ㅂㅅ','ㅅ','ㅅ','ㅇ','ㅈ','ㅈ','ㄱ','ㄷ','ㅂ','']
def pho(s):  # 소리 나는 대로 견주기 위한 느슨한 자모열(된소리·거센소리·ㅐㅔ·ㅎ·받침 이어짐을 같게 본다)
    o=''
    for c in s:
        n=ord(c)-0xAC00
        if not 0<=n<11172: continue
        i=I[n//588]; i=IM.get(i,i); v=V[n%588//28]; o+=('' if i in 'ㅇㅎ' else i)+VM.get(v,v)+F[n%28]
    return re.sub('ㅅ','ㄷ',re.sub('ㅈ','ㄷ',o))
def dist(a,b):  # 편집 거리와 가장 길게 이어진 어긋남
    n,m=len(a),len(b); D=np.zeros((n+1,m+1),int); D[:,0]=range(n+1); D[0]=range(m+1)
    for i in range(1,n+1):
        for j in range(1,m+1): D[i,j]=min(D[i-1,j]+1,D[i,j-1]+1,D[i-1,j-1]+(a[i-1]!=b[j-1]))
    i,j,run,best,ok=n,m,0,0,0
    while i or j:
        if i and j and D[i,j]==D[i-1,j-1]+(a[i-1]!=b[j-1]): bad=a[i-1]!=b[j-1]; i-=1; j-=1
        elif i and D[i,j]==D[i-1,j]+1: bad=1; i-=1
        else: bad=1; j-=1
        if bad: run+=1; ok=0; best=max(best,run)
        else:
            ok+=1
            if ok>=3: run=0
    return int(D[n,m]),best
def sino(n):
    u=['','일','이','삼','사','오','육','칠','팔','구']; o=''
    if n>=10000: q,n=divmod(n,10000); o=('' if q==1 else sino(q))+'만'
    for v,w in ((1000,'천'),(100,'백'),(10,'십')):
        q,n=divmod(n,v)
        if q: o+=('' if q==1 else u[q])+w
    return o+u[n]
def nat(n): return sino(n) if n>99 or n<1 else '스무' if n==20 else ['','열','스물','서른','마흔','쉰','예순','일흔','여든','아흔'][n//10]+['','한','두','세','네','다섯','여섯','일곱','여덟','아홉'][n%10]
def reads(s): return [re.sub(r'\d[\d,]*',lambda m:f(int(m.group().replace(',',''))),s) for f in (sino,nat)]  # 받아쓰기가 숫자로 적은 것(‘30배’)은 두 가지로 읽어 가까운 쪽으로
if __name__=='__main__':
    T={n:t for n,t,_ in book(b)}; N=[n for n in T if os.path.exists(f'codes/{n}.{tr}.npy') and not os.path.exists(f'res/{n}.{tr}.json')]
    f=Dec(load().decoder); W={}; t0=time.time()
    with torch.inference_mode():
        for n in N:
            c=np.load(f'codes/{n}.{tr}.npy'); p=f'wav/{n}.{tr}.npy'
            try:  # 멈췄다 다시 할 때 이미 푼 소리는 그대로 쓴다(길이가 맞을 때만)
                w=np.load(p); W[n]=w.astype('float32')/32767
                if abs(len(w)-len(c)*1920)<1920: continue
            except Exception: pass
            w=f(torch.from_numpy(c.astype('int64')).T[None])[0].numpy(); np.save(p,(w*32767).round().astype('int16')); W[n]=w
    dur=sum(map(len,W.values()))/24000 or 1; print(b,tr,len(N),'묶음 풀기',round(time.time()-t0),'초 / 소리',round(dur),flush=True)
    if N:
        m=Qwen3ASRModel.from_pretrained('models/Qwen3-ASR-0.6B',dtype=torch.bfloat16,device_map='cpu',max_inference_batch_size=24,max_new_tokens=600); O=sorted(N,key=lambda k:-len(W[k])); t0=time.time()
        for s in range(0,len(O),48):
            K=O[s:s+48]
            for n,r in zip(K,m.transcribe(audio=[(W[k],24000) for k in K],language=['Korean']*len(K))):
                e,run=min(dist(pho(T[n]),pho(x)) for x in reads(r.text)); json.dump({'t':T[n],'asr':r.text,'e':e,'n':len(pho(T[n])),'run':run,'sec':round(len(W[n])/24000,2),'syl':syl(T[n])},open(f'res/{n}.{tr}.json','w'),ensure_ascii=False)
            print(' 받아쓰기',s+len(K),'/',len(O),round(time.time()-t0),'초',flush=True)
    best={}; bad=[]
    for n in T:
        R=[(json.load(open(p)),int(p.split('.')[-2])) for p in glob.glob(f'res/{n}.*.json')]
        if not R: bad.append(n); continue
        sc=lambda r: r['e']/max(20,r['n'])+(.1 if r['run']>=5 else 0)+(.5 if not 2.6<r['syl']/r['sec']<7 else 0)
        r,k=min(R,key=lambda x:sc(x[0])); best[n]=k
        if r['run']>=5 or r['e']/max(20,r['n'])>.06 or not 2.6<r['syl']/r['sec']<7: bad.append(n)
    json.dump(bad,open(f'bad/{b}.json','w')); json.dump(best,open(f'bad/{b}-best.json','w')); print(b,tr,'다시 만들 묶음',len(bad),'/',len(T),flush=True)
