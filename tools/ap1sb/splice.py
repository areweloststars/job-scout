# 제목만 다시 읽힌 장: 전의 소리에서 제목을 떼어 내고 새 제목을 잇는다(1.3초의 고요 한가운데에서). 나머지 장은 48 → 32 kbps로만 줄인다
#   python splice.py title        → 새 제목의 소리와 옮길 때(new/tl/책.json)와 voice32/책-장.mp3
#   python splice.py rest K       → 제목이 그대로인 장들(둘로 나눠 K=0|1)
import sys,os,json,subprocess,numpy as np
import mix as M; from units import *
SR=24000; os.makedirs('voice32',exist_ok=True); os.makedirs('new/tl',exist_ok=True); GH=lambda b: json.load(open(f'{R}/content/{b}/voice.json'))
FF=['ffmpeg','-hide_banner','-loglevel','error','-y']; raw=['-f','s16le','-ar','24000','-ac','1']; CHAIN='acompressor=threshold=0.08:ratio=3:attack=6:release=160:knee=4:makeup=3.4,alimiter=limit=0.84:attack=4:release=60:level=false:latency=1'  # mix.py의 mp3()와 같은 다듬기
def run(a,inp=None): q=subprocess.run(FF+a,input=inp,capture_output=True); assert q.returncode==0,q.stderr; return q.stdout
def pcm(p): return np.frombuffer(run(['-i',p]+raw+['-']),'<i2')
def polish(y): return np.frombuffer(run(raw+['-i','-','-af',CHAIN]+raw+['-'],(np.clip(y,-1,1)*32767).astype('<i2').tobytes()),'<i2')
def enc(x,p): run(raw+['-i','-','-ar','24000','-c:a','libmp3lame','-b:a','32k','-write_xing','1','-id3v2_version','0','-map_metadata','-1',p],x.astype('<i2').tobytes())
def head(u,w,al,n): y,o=M.chapter([(u,w,al)],{0:n}); return y[:len(y)-int(1.2*SR)],o['L']  # 앞의 고요 .35초 + 제목
if __name__=='__main__':
    B={b:json.load(open(f'bad/{b}-best.json')) for b in ('jhn','luk')}; new=lambda b: [n for n in range(1,NCH[b]+1) if B[b][f'{b}-{n:02d}-000']!=1]
    if sys.argv[1]=='rest':
        J=[(b,n) for b in ('mrk','mat','luk','jhn') for n in range(1,NCH[b]+1) if not (b in B and n in new(b))]
        for b,n in J[int(sys.argv[2])::2]: x=pcm(f'voice/{b}-{n:02d}.mp3'); enc(x,f'voice32/{b}-{n:02d}.mp3')
        print('줄인 장',len(J[int(sys.argv[2])::2]),flush=True); sys.exit()
    import torch,fdec; from dec import load; fdec.HP=torch.bfloat16; f=fdec.Dec(load().decoder); rep=[]
    for b in ('mrk','mat','luk','jhn'):
        T=json.load(open(f'old/tl/{b}.json')); G=GH(b); O={}; A={x:u for x,t,u in book(b)} if b in B else {}
        for n in range(1,NCH[b]+1):
            t,g=T[str(n)],G[str(n)]; assert len(t['L'])==len(g['L']) and all(p[1]==q[1] and p[0]==q[0] and (i==1 or len(p[2])==len(q[2])) for i,(p,q) in enumerate(zip(t['L'],g['L']))if i!=1),(b,n); assert [p[0] for p in t['P']]==[p[0] for p in g['P']],(b,n)
            L=[[q[0],q[1],p[2]] for p,q in zip(t['L'],g['L'])]; o={'d':t['d'],'L':L,'P':g['P']}
            if b in B and n in new(b):
                x=f'{b}-{n:02d}-000'; k=B[b][x]
                with torch.inference_mode(): w0=f(torch.from_numpy(np.load(f'codes/{x}.1.npy').astype('int64')).T[None])[0].numpy()
                w0=(w0*32767).round().astype('int16').astype('float32')/32767; a0=json.load(open(f'old/al/{x}.json'))['w']; u0=[('0',' '.join(z[0] for z in a0[3:]))]; h0,l0=head(u0,w0,a0,n)
                w1=np.load(f'wav/{x}.{k}.npy').astype('float32')/32767; a1=json.load(open(f'al/{x}.json'))['w']; h1,l1=head(A[x],w1,a1,n); assert [z[1] for z in l1]==[z[1] for z in L[:2]],(l1,L[:2])
                off=max(abs(i-j) for p,q in zip(l0,t['L']) for i,j in zip(p[2],q[2])); y=pcm(f'voice/{b}-{n:02d}.mp3'); half=int(.65*SR); c=len(h0)+half; q=np.abs(y[c-int(.3*SR):c+int(.3*SR)]).max()
                z=np.concatenate([polish(np.concatenate([h1,np.zeros(half,'float32')])),y[c:]]); enc(z,f'voice32/{b}-{n:02d}.mp3'); d=(len(h1)-len(h0))/24
                o['L']=[[*p] for p in l1]+[[p[0],p[1],[int(round(s+d)) for s in p[2]]] for p in L[2:]]; o['d']=int(round(t['d']+d)); rep.append((b,n,k,round(d),off,int(q)))
            O[n]=o
        json.dump(O,open(f'new/tl/{b}.json','w'),ensure_ascii=False,separators=(',',':'))
    print('이은 장',len(rep)); [print(' ',*r) for r in rep]
