# 아직 저장소에 없는 새 그림 목록을 25개씩 묶어 $S/up/list-N.json(한 파일에 100개까지)으로, 전체는 $S/up/all.json으로: python3 uplist.py 책 …
import json,sys,glob,os
R='/home/user/job-scout/'; S='/tmp/claude-0/s/026919356553/scratchpad/up/'; os.makedirs(S,exist_ok=True)
A=json.load(open(R+'tools/gospels/assets.json',encoding='utf-8')); F=[]
for b in sys.argv[1:]: F+=[f[len(R):] for f in sorted(glob.glob(R+f'images/{b}/*.webp')) if f[len(R):] not in A]
for f in glob.glob(S+'list-*.json'): os.remove(f)
json.dump(F,open(S+'all.json','w')); n=0
for i in range(0,len(F),100):
    n+=1; g=F[i:i+100]; json.dump([[{'path':R+x,'name':'a.webp'} for x in g[j:j+25]] for j in range(0,len(g),25)],open(S+f'list-{n}.json','w'),separators=(',',':'))
print('올릴 그림',len(F),'목록',n,'크기 %.1fMB'%(sum(os.path.getsize(R+f) for f in F)/1e6))
