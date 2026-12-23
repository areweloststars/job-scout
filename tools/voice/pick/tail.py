# 읽다가 끝 낱말이 잘리는 목소리는 뒤에 문장을 하나 더 붙여 읽히고, 그 문장을 잘라 낸다. 작업 폴더에서: python 저장소/tools/voice/pick/tail.py 들어갈.wav 나올.wav "앞 글" "붙인 글"
import sys,subprocess,numpy as np,soundfile as sf; sys.path[:0]=['.',__file__.rsplit('/',2)[0]]; import align
a,b,x,y=sys.argv[1:]; w=np.frombuffer(subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',a,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').copy(); m=align.load()
al=align.align(m,[w],[x+' '+y])[0]; n=len(x.split()); e,s=al[n-1][2],al[n][1]; c=min(e+320,s-40); print(b.split('/')[-1],'끝 낱말',al[n-1],'다음',al[n],'자른 곳',c,'ms'); r,sr=sf.read(a); r=r[:int(c/1000*sr)].copy(); k=int(.03*sr); r[-k:]*=np.linspace(1,0,k); sf.write(b,r,sr)
i=int(.02*sr); print('끝 0.4초',' '.join(f'{20*np.log10(np.sqrt(np.mean(r[len(r)-i*(q+1):len(r)-i*q]**2))+1e-6):.0f}' for q in range(19,-1,-1)))
