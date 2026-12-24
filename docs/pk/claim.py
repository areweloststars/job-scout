# 다른 묶음과 같은 작품을 쓰지 않게 소장품 번호를 맡는다: python3 claim.py <묶음> RP-… RP-…   (놓을 때는 python3 claim.py <묶음> drop RP-…)
import sys,fcntl,re,glob
D='/tmp/claude-0/-home-user-job-scout/994516b7-6db5-5528-99fd-98d7f06f74c4/scratchpad/pk/'; g,*N=sys.argv[1:]
used=set(re.findall(r'collection/([A-Za-z0-9.\-_()]+)',''.join(open(f,encoding='utf-8').read() for f in glob.glob('/home/user/job-scout/content/*/*.py'))))
with open(D+'claims.txt','a+') as f:
    fcntl.flock(f,fcntl.LOCK_EX); f.seek(0); C=dict(l.split() for l in f if l.strip())
    if N and N[0]=='drop': [C.pop(n,None) for n in N[1:] if C.get(n)==g]
    else:
        for n in N:
            if n in used: print(n,'앱에서 이미 쓰는 작품')
            elif C.get(n,g)!=g: print(n,'다른 묶음이 맡음')
            else: C[n]=g; print(n,'맡음')
    f.seek(0); f.truncate(); f.writelines(f'{k} {v}\n' for k,v in C.items())
