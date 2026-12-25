# 묶음 소리들을 장 하나로 잇고(MP3), 가사처럼 볼 줄과 어절 시각(ms)을 만든다 → voice/책-장.mp3, tl/책.json
import sys,os,json,re,subprocess,numpy as np
from units import *
from fit import fit,hush
SR=24000
def env(w): return np.sqrt(np.convolve(w**2,np.ones(480)/480,'same')[::240])  # 10 ms마다의 크기
def trim(w):  # 앞뒤 조용한 곳을 잘라 낸 구간(표본)
    on=np.nonzero(env(w)>.008)[0]
    return (0,len(w)) if not len(on) else (max(0,(on[0]-6)*240),min(len(w),(on[-1]+16)*240))
def level(w,ref=.105):  # 말하는 부분의 크기를 고르게
    e=env(w); a=e[e>max(.02,.25*np.percentile(e,95))]; g=ref/np.sqrt((a**2).mean()) if len(a) else 1; x=w*min(g,4)
    p=np.abs(x); return np.where(p>.8,np.sign(x)*(.8+.18*np.tanh((p-.8)/.18)),x)
def tighten(w,al):  # 묶음 안의 긴 쉼을 줄인다: 문장 끝 .5초·쉼표 .38초·그 밖 .32초를 넘는 만큼은 35%만. 어절 시각도 함께 당긴다
    q=env(w)<.007; D=[]; s=None
    for i,x in enumerate(list(q)+[False]):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>=20: D.append((s*10,i*10))
            s=None
    cut=[]
    for a,b in D:  # 조용한 곳이 걸친 어절 사이를 찾아 쉼의 갈래를 정한다
        k=max(range(len(al)-1),key=lambda j: min(b,al[j+1][1]+80)-max(a,al[j][2]-80),default=None)
        if k is None or min(b,al[k+1][1]+80)-max(a,al[k][2]-80)<=0: continue
        t=al[k][0]; base=500 if re.search(r'[.?!…][”’]*$',t) else 380 if re.search(r',[”’]*$',t) else 320; L=b-a; n=min(1150,base+.35*(L-base)) if L>base else L
        if L-n>=40: m=a+L*.45; cut.append((m-(L-n)*.45,m+(L-n)*.55))
    if not cut: return w,al
    out=[]; p=0; f=240
    for a,b in cut:
        i,j=int(a*24),int(b*24); x=w[p:i].copy()
        if len(x)>f and j+f<len(w): h=np.linspace(1,0,f); x[-f:]=x[-f:]*h+w[j-f:j]*(1-h)
        out.append(x); p=j
    out.append(w[p:]); mp=lambda t: t-sum(min(max(t-a,0),b-a) for a,b in cut)
    return np.concatenate(out),[(x,mp(s),mp(e)) for x,s,e in al]
CONN=re.compile(r'(고|며|서|니|면|자|여|때|뒤|데|려고|도록|면서|지만|니까|해|러|아|어|와|과|은|는|이|가|을|를|에게|에서|으로|로|에)$')
def lines(ws,gap=None):  # 어절들 → 줄(어절 번호 구간). 문장 끝에서 끊고, 긴 문장은 목소리가 쉬는 곳(gap: 어절 뒤의 쉼 ms)·쉼표·이어 주는 말에서 나눈다
    n=[max(1,syl(w)) for w in ws]; S=[]; a=0
    for i,w in enumerate(ws):
        if re.search(r'[.?!…][”’]*$',w) or i==len(ws)-1: S.append((a,i+1)); a=i+1
    out=[]
    for a,b in S:
        def cut(a,b):
            t=sum(n[a:b])
            if t<=24: return [(a,b)]
            best=None
            for k in range(a+1,b):
                l=sum(n[a:k]); r=t-l
                if min(l,r)<6: continue
                w=ws[k-1]; c=abs(l-r)/t; c+= -.55 if re.search(r',[”’]*$',w) else (0 if re.search(r'(고|며|서|니|면|자|여|때|뒤|데|려고|도록|면서|지만|니까)$',w) else (.45 if CONN.search(w) else .9)); c-= .7*min(1,(gap[k-1] if gap else 0)/300)
                if best is None or c<best[0]: best=(c,k)
            return [(a,b)] if best is None else cut(a,best[1])+cut(best[1],b)
        out+=cut(a,b)
    m=[]  # 아주 짧은 줄은 앞줄과 합친다
    for a,b in out:
        if m and sum(n[a:b])<=2 and sum(n[m[-1][0]:b])<=20: m[-1]=(m[-1][0],b)
        else: m.append((a,b))
    return m
def chapter(items,st):  # items: [(묶음 u, 소리, 어절 시각)], 첫째는 장 제목. st: 요점 {시작 절 'c:v': (제목, 차례)}, st[0]은 장 번호
    Y=[np.zeros(int(.35*SR),'float32')]; pos=len(Y[0]); L=[]; P=[]; seen=set()
    for i,(u,w,al) in enumerate(items):
        al=fit(w,al); w=hush(w,al)[0]; w,al=tighten(w,al); a,b=trim(w); x=level(w[a:b]).astype('float32'); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); f=int(.09*SR); x[-f:]*=np.linspace(1,0,f)
        v0=u[0][0]; new=v0 in st and v0 not in seen
        if i: gap=1.3 if items[i-1][0][0][0]=='0' else 1.25 if new else .7; g=int(gap*SR); Y.append(np.zeros(g,'float32')); pos+=g
        off=pos-a; ms=lambda t: int(round((off+t*24)/24)); W=[(t,ms(s),ms(e)) for t,s,e in al]; j=0
        for k,t in u:
            ws=t.split(); n=len(ws); assert k=='0' or [x[0] for x in W[j:j+n]]==ws,(k,ws,W[j:j+n])
            if k=='0':  # 장 제목: ‘마가복음 1장’과 제목 두 줄로(읽기는 ‘일 장’)
                m=len(W)-n; assert m==3,(W,ws)
                L.append(['',f'{W[0][0]} {st[0]}장',[W[0][1],W[1][1],W[2][2]]]); L.append(['',t,[x[1] for x in W[m:]]+[W[-1][2]]]); continue
            c0,v=map(int,k.split(':')); v=v if c0==st[0] else k  # 다음 장에서 이어지는 절(8:34–9:1)은 '9:1'로
            if k in st and k not in seen: seen.add(k); P.append([len(L),*st[k]])
            G=[max(0,W[j+z+1][1]-W[j+z][2]) if z+1<n else 0 for z in range(n)]
            for q,(c,d) in enumerate(lines(ws,G)): L.append([v if q==0 else '',' '.join(ws[c:d]),[x[1] for x in W[j+c:j+d]]+[W[j+d-1][2]]])
            j+=n
        Y.append(x); pos+=len(x)
    Y.append(np.zeros(int(1.2*SR),'float32')); y=np.concatenate(Y); return y,{'d':len(y)*1000//SR,'L':L,'P':P}
def points(b,n):
    O={0:n}
    for k,p in enumerate(mod(b,n).PTS,1):
        c=n
        for x in p['r'].split(','):  # ‘3:20–21, 31–35’처럼 떨어진 절들은 다시 시작하는 곳마다. 앞 장에서 이어지는 요점은 1절부터
            g=re.match(r'\s*(?:(\d+):)?(\d+)',x); c=int(g.group(1) or c); O.setdefault(f'{n}:{int(g.group(2)) if c==n else 1}',(p['t'],k))
    return O
PAGE={'mrk','jhn','rom'}  # 본문 안에서 듣는 책(12/22 밤 사용자 요청, 요한·로마서는 12/24): 절 차례가 아니라 화면에 놓인 요점 차례로 읽는다(3:20–21은 뒤의 31–35절과 함께, 4:13–20은 9절 바로 뒤에, 9:1은 8장 끝에)
def part(I,z):  # 묶음이 절 z에서 시작하지 않고 가운데에 품고 있으면, 그 앞 문장 끝의 쉼 한가운데에서 둘로 나눈다
    for y in [y for y in I if y[0]==z[0] and y[1] and y<z]:
        u,w,al=I[y]; j=next((j for j,(k,_) in enumerate(u) if k==f'{z[0]}:{z[1]}'),0)
        if j: m=sum(len(t.split()) for _,t in u[:j]); c=(al[m-1][2]+al[m][1])/2; i=int(c*24); I[y]=(u[:j],w[:i],al[:m]); I[z]=(u[j:],w[i:],[(t,a-c,b-c) for t,a,b in al[m:]])
def paged(b,n,I):  # I: {(장, 절): (묶음, 소리, 시각)} 묶음의 첫 절로 → 화면 차례의 묶음들과 요점 시작 절
    it=[I[n,0]]; O={0:n}; R=re.compile(r'\s*(?:(\d+):)?(\d+)(?:–(?:(\d+):)?(\d+))?\s*')
    for p in mod(b,n).PTS:
        c=n
        for x in p['r'].split(','): g=R.fullmatch(x); c=int(g[1] or c); part(I,(c,int(g[2]))); c=int(g[3] or c); part(I,(c,int(g[4] or g[2])+1))
    for k,p in enumerate(mod(b,n).PTS,1):
        c=n; o=[]
        for x in p['r'].split(','):
            g=R.fullmatch(x); c=int(g[1] or c); a=(c,int(g[2])); c=int(g[3] or c); z=(c,int(g[4] or g[2]))
            q=[y for y in sorted(I) if a<=y<=z and y[1]]; assert q and q[0]==a,(p['r'],q[:2]); last=tuple(map(int,I[q[-1]][0][-1][0].split(':'))); nx=[y for y in sorted(I) if y>q[-1] and y[1]]
            assert last<=z and (not nx or nx[0]>z),(p['r'],last,nx[:1]); o+=q
        O[f'{o[0][0]}:{o[0][1]}']=(p['t'],k); it+=[I[y] for y in o]
    return it,O
RATE={}  # kbps. 앱 한 버전의 한도가 256 MiB라서 모두 32로 줄인다(12/24. 네 복음서는 전에 48이었다)
def mp3(y,p,rate=32):
    q=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','s16le','-ar','24000','-ac','1','-i','-','-af','acompressor=threshold=0.08:ratio=3:attack=6:release=160:knee=4:makeup=3.4,alimiter=limit=0.84:attack=4:release=60:level=false:latency=1','-ar','24000','-c:a','libmp3lame','-b:a',f'{rate}k','-write_xing','1','-id3v2_version','0','-map_metadata','-1',p],input=(np.clip(y,-1,1)*32767).astype('<i2').tobytes(),capture_output=True); assert q.returncode==0,q.stderr
def main(b):
    os.makedirs('voice',exist_ok=True); os.makedirs('tl',exist_ok=True); A=book(b); best=json.load(open(f'bad/{b}-best.json')); O={}
    for n in range(1,NCH[b]+1):
        get=lambda x,u: (u,np.load(f'wav/{x}.{best[x]}.npy').astype('float32')/32767,json.load(open(f'al/{x}.json'))['w']); ch=lambda x: int(x.split('-')[1])
        if b in PAGE: it,st=paged(b,n,{(ch(x),int(u[0][0].split(':')[1]) if ':' in u[0][0] else 0): get(x,u) for x,t,u in A if ch(x) in (n,n+1)})
        else: it,st=[get(x,u) for x,t,u in A if ch(x)==n],points(b,n)
        y,o=chapter(it,st); mp3(y,f'voice/{b}-{n:02d}.mp3',RATE.get(b,32)); O[n]=o
    json.dump(O,open(f'tl/{b}.json','w'),ensure_ascii=False,separators=(',',':')); d=sum(o['d'] for o in O.values())/60000; print(b,'장',len(O),'소리',round(d),'분','MP3',round(sum(os.path.getsize(f'voice/{b}-{n:02d}.mp3') for n in O)/1e6,1),'MB','시각표',os.path.getsize(f'tl/{b}.json')//1000,'KB','줄',sum(len(o['L']) for o in O.values()),flush=True)
if __name__=='__main__': main(sys.argv[1])
