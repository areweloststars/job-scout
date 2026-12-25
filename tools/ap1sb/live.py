# 올라간 판(list_files의 결과)을 WORK/pub3와 견주고, 다음에 쓸 WORK/live.json을 적는다: live.py <list_files 결과 파일> <pub3> <live.json>
import json,sys,hashlib,os
txt=open(sys.argv[1]).read(); d,_=json.JSONDecoder().raw_decode(txt[txt.index('{'):]); live={f['path']:f['sha256'] for f in d['files']}
base=sys.argv[2]; mine={}
for r,_,fs in os.walk(base):
    for f in fs:
        p=os.path.join(r,f); mine[os.path.relpath(p,base)]=hashlib.sha256(open(p,'rb').read()).hexdigest()
print('version',d.get('version'),'live',len(live),'mine',len(mine),'다름',[p for p in mine if live.get(p)!=mine[p]][:5],'더 있음',[p for p in live if p not in mine][:5])
json.dump({'version':d.get('version'),'files':d['files']},open(sys.argv[3],'w'),ensure_ascii=False)
