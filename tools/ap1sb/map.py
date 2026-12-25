# 그림 저장소 주소표(tools/gospels/assets-Ap1Sb.json)를 sha256으로 다시 만든다. 저장소에 없는 그림이 있으면 멈추고 알린다
import json,hashlib,os
L=json.load(open(os.environ['WORK']+'/assets.json'))  # list_assets(limit 5000)의 결과
print(L['usage'],len(L['assets']))
by={}
for a in L['assets']: by.setdefault(a['sha256'],a)
six=json.load(open('tools/gospels/assets.json')); old=json.load(open('tools/gospels/assets-Ap1Sb.json')); new={}; miss=[]
for p in six:
    b=open(p,'rb').read(); h=hashlib.sha256(b).hexdigest(); a=by.get(h)
    if p in old:
        o=next((x for x in L['assets'] if x['url']==old[p]),None); assert o and o['sha256']==h,(p,old[p]); new[p]=old[p]
    elif a: assert a['size_bytes']==len(b); new[p]=a['url']
    else: miss.append(p)
print('mapped',len(new),'missing',miss[:5],len(miss)); assert not miss
# 전의 표와 같은 모양으로 적는다
raw=open('tools/gospels/assets-Ap1Sb.json').read(); print(repr(raw[:80]))
json.dump(dict(sorted(new.items())),open('tools/gospels/assets-Ap1Sb.json','w'),ensure_ascii=False,indent=raw.startswith('{\n ') and (len(raw.split('\n')[1])-len(raw.split('\n')[1].lstrip())) or 0)
open('tools/gospels/assets-Ap1Sb.json','a').write('\n' if raw.endswith('\n') else '')
