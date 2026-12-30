# 올린 그림의 주소를 기록에서 읽어(sha256으로 맞춤) assets.json에 적는다: python3 -I blobs.py <그림 목록.json>
import json,re,sys,hashlib,glob
T='/root/.claude/projects/-home-user-job-scout/994516b7-6db5-5528-99fd-98d7f06f74c4.jsonl'
U={}
L=[T]+glob.glob(T[:-6]+'/subagents/workflows/*/agent-*.jsonl')
for l in (l for t in L for l in open(t,encoding='utf-8')):
    if 'source_sha256' not in l: continue
    for i,s in re.findall(r'opaque_id\\*":\\*"([0-9a-f]{32})\\*".{0,300}?sha256\\*":\\*"([0-9a-f]{64})',l): U[s]=i
p='/home/user/job-scout/tools/gospels/assets.json'; A=json.load(open(p,encoding='utf-8')); n=miss=0
for f in json.load(open(sys.argv[1])):
    h=hashlib.sha256(open('/home/user/job-scout/'+f,'rb').read()).hexdigest()
    if h in U: A[f]='/_blob/'+U[h]; n+=1
    else: miss+=1; print('없음',f)
json.dump(dict(sorted(A.items())),open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=0); print('적음',n,'없음',miss,'모두',len(A))
