# 어절 시각 다듬기: 맞추기 모델이 준 시각(80 ms 칸)을 실제로 소리가 난 곳에 맞춘다.
# 후보 때(소리 덩이의 시작·끝, 모델이 준 때)들 가운데서 어절마다 시작·끝을 골라, 어절 길이가 음절 수에 맞고, 어절 안에 긴 쉼이 없고,
# 어절 밖에 남는 소리가 없고, 모델이 준 때에서 멀지 않은 것을 찾는다(동적 계획법).
import numpy as np,re
from units import syl
def sounds(w,th=.012):  # 소리 난 곳 [(시작,끝)] ms
    e=np.sqrt(np.convolve(w**2,np.ones(480)/480,'same')[::240])>th; r=[]; s=None
    for i,x in enumerate(list(e)+[False]):
        if x and s is None: s=i
        if not x and s is not None:
            if r and s*10-r[-1][1]<50: r[-1][1]=i*10
            else: r.append([s*10,i*10])
            s=None
    return [(a,b) for a,b in r if b-a>=30]
def fit(w,al):
    D=sounds(w); end=len(w)/24
    if not D or not al: return al
    C={0.,end}
    for a,b in D: C|={float(a),float(b)}
    for x,s,e in al:
        C|={float(s),float(e)}
        if e-s<55*max(1,syl(x)): C|={float(t) for t in range(int(max(0,s-1200)),int(min(end,e+1200)),80)}  # 모델이 때를 못 잡은 어절 둘레는 촘촘히
    big=[(p[1],q[0]) for p,q in zip(D,D[1:]) if q[0]-p[1]>=130]  # 쉼. .26초까지는 된소리·거센소리 앞의 닫힘(‘했|다’, ‘마|태’)일 수 있어 가볍게 본다
    C=np.array(sorted(C)); cum=lambda R: np.sum([np.clip(C-a,0,b-a) for a,b in R],axis=0) if R else np.zeros(len(C))
    Sp=cum(D)/1000; Si=(7*cum([x for x in big if x[1]-x[0]>260])+2.2*cum([x for x in big if x[1]-x[0]<=260]))/1000; n=[max(1,syl(x)) for x,_,_ in al]; m=Sp[-1]*1000/sum(n)
    stop=np.zeros(len(C)); E={float(a) for a,_ in big}|{float(D[-1][1])}
    for i,c in enumerate(C):
        if c in E: stop[i]=1
    K=len(C); L=5.; F=np.full(K,np.inf); F[0]=0; B=[]
    for i,(x,s0,e0) in enumerate(al):
        H=F-L*Sp; g=np.minimum.accumulate(H); src=np.where(H==g,np.arange(K),-1); src=np.maximum.accumulate(src); G=g+L*Sp  # 이 어절이 C[j]에서 시작할 때의 값
        lo,hi=np.searchsorted(C,[s0-3600,e0+3600]); J=np.arange(lo,min(hi+1,K)); c=C[J]; S,T=np.meshgrid(c,c,indexing='ij'); d=T-S; ok=d>=40*min(3,n[i]); q=np.log(np.maximum(d,1)/(m*n[i]+20))
        far=lambda t,t0: np.minimum(np.maximum(np.abs(t-t0)-50,0),450)/450*.8
        cost=1.3*q*q+far(S,s0)+far(T,e0)+(Si[J][None,:]-Si[J][:,None])+(-.35*stop[J][None,:] if re.search(r'[.?!…,][”’]*$',x) else 0)
        A=np.where(ok,G[J][:,None]+cost,np.inf); k=A.argmin(0); N=np.full(K,np.inf); N[J]=A[k,np.arange(len(J))]; B.append((J,k,src)); F=N
    Z=F+L*(Sp[-1]-Sp); j=int(Z.argmin())
    if not np.isfinite(Z[j]): return al
    out=[]
    for i in range(len(al)-1,-1,-1):
        J,k,src=B[i]; s=int(J[k[j-J[0]]]); out.append((al[i][0],float(C[s]),float(C[j]))); j=int(src[s])
    return out[::-1]
def hush(w,al):  # 말과 말 사이의 긴 쉼 한가운데에 남은 숨소리·잡음을 지운다(앞 어절 끝에서 .2초, 뒤 어절 시작에서 .22초 넘게 떨어진 것만)
    G=[(-1e9,al[0][1])]+[(p[2],q[1]) for p,q in zip(al,al[1:])]+[(al[-1][2],1e9)]; w=w.copy(); n=0; f=240
    for a,b in sounds(w,.004):
        if any(a>=p+200 and b<=q-220 for p,q in G):
            i,j=max(0,int(a*24)-480),min(len(w),int(b*24)+480); n+=1
            if j-i>2*f: w[i:i+f]*=np.linspace(1,0,f,dtype='float32'); w[j-f:j]*=np.linspace(0,1,f,dtype='float32'); w[i+f:j-f]=0
    return w,n
if __name__=='__main__':  # 앞뒤 견주기: fit.py 책
    import sys,json,time; from units import book
    b=sys.argv[1]; best=json.load(open(f'bad/{b}-best.json')); t0=time.time(); R={'앞':[0,0,0.,0],'뒤':[0,0,0.,0]}; mv=[]
    for x,t,u in book(b):
        w=np.load(f'wav/{x}.{best[x]}.npy').astype('float32')/32767; A=json.load(open(f'al/{x}.json'))['w']; N=fit(w,A); D=sounds(w); big=[(p[1],q[0]) for p,q in zip(D,D[1:]) if q[0]-p[1]>=200]
        for k,W in (('앞',A),('뒤',N)):
            for y,s,e in W:
                R[k][0]+= (e-s)/max(1,syl(y))<55; R[k][1]+= any(min(e,q)-max(s,p)>=200 for p,q in big)
            cov=sum(max(0,min(e,q)-max(s,p)) for y,s,e in W for p,q in D); R[k][2]+=sum(q-p for p,q in D)-cov; R[k][3]+=sum(q-p for p,q in D)
            assert all(p[2]<=q[1]+1e-6 for p,q in zip(W,W[1:]))
        for p,q in zip(A,N):
            if abs(p[1]-q[1])>300: mv.append((round(q[1]-p[1]),x,p[0]))
    for k,v in R.items(): print(k,'너무 짧은 어절',v[0],'안에 긴 쉼이 든 어절',v[1],'어절 밖에 남은 소리 %.2f%%'%(v[2]/v[3]*100))
    print('.3초 넘게 옮긴 어절',len(mv),mv[:20],round(time.time()-t0),'초')
