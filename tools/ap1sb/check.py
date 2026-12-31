# 올릴 묶음(WORK/pub3)이 깃허브의 내용과 같은지: 그림 주소를 경로로 되돌려 견주고, 가리키는 파일이 다 있는지, 소리의 길이가 시각표와 맞는지, 새어 나갈 것이 없는지
import json,re,glob,os,hashlib,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
S=os.environ['WORK'].rstrip('/')+'/'; P=S+'pub3/'; R=os.getcwd()+'/'; LA=S+'assets.json'
six=json.load(open(R+'tools/gospels/assets.json')); ap=json.load(open(R+'tools/gospels/assets-Ap1Sb.json')); b6={}; ba={}; [b6.setdefault(v,set()).add(k) for k,v in six.items()]; [ba.setdefault(v,set()).add(k) for k,v in ap.items()]
CAST=os.path.exists(R+'tools/gospels/cast_assets-Ap1Sb.json'); live={f['path']:f for f in json.load(open(S+'live.json'))['files']}  # CAST: ‘영화처럼’의 소리가 이 저장소에 있는지
if CAST: [b6.setdefault(a,set()).add(f'{b}/{c}') for b,x in json.load(open(R+'tools/gospels/cast_assets.json')).items() for c,a in x.items()]; [ba.setdefault(a,set()).add(f'{b}/{c}') for b,x in json.load(open(R+'tools/gospels/cast_assets-Ap1Sb.json')).items() for c,a in x.items()]
bad=[]; sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest(); H={a['url']:a['sha256'] for a in json.load(open(LA))['assets']}
# 1 데이터: 그림 주소만 다르고 나머지는 글자까지 같다
canon=lambda t,M:re.sub(r'/_blob/[0-9a-f]{32}',lambda m:'|'.join(sorted(M.get(m[0],{'?'+m[0]}))),t); same=0; diff=[]
IA=re.compile(r',\n"ia": "[^"]*"(?=\n\})|"ia": "[^"]*",\n'); bare=lambda t:IA.sub('',t)  # 그림 주소 줄은 떼고 견준다(주소는 아래에서 그림마다 따로 본다)
def pics(o):  # 그림이 든 칸들: (그림, 주소)
    if isinstance(o,dict):
        if 'img' in o: yield o['img'],o.get('ia')
        for v in o.values(): yield from pics(v)
    elif isinstance(o,list):
        for v in o: yield from pics(v)
np=0; J=lambda t:json.loads(t[t.index('{'):t.rindex('}')+1])
def every(t):  # 파일에 든 자료를 모두(책 한 권이 한 파일이면 장마다 하나씩 들어 있다)
    D=json.JSONDecoder(); i=0
    for m in re.finditer(r'\(|, ',t):
        if m.end()>i and t[m.end():m.end()+1]=='{': o,i=D.raw_decode(t,m.end()); yield o
rd=lambda p:open(p,encoding='utf-8').read(); fs=sorted(os.path.relpath(f,R) for f in glob.glob(R+'data/**/*.js',recursive=True) if CAST or not f.endswith('/cast.js')); ps=sorted(os.path.relpath(f,P) for f in glob.glob(P+'data/**/*.js',recursive=True))
if fs!=ps: bad.append(('데이터 파일 목록',set(fs)^set(ps)))
pair=lambda t:re.findall(r'"ia": ?"(/_blob/[0-9a-f]{32})"',t)
for f in fs:
    a,b=bare(rd(R+f)),bare(rd(P+f))
    if '"img"' in b: W=[*pics([*every(rd(P+f))])]; np+=len(W); w=[(p,u) for p,u in W if ap.get(p)!=u]; w and bad.append(('그림과 주소가 어긋남',f,w[:2]))
    if a==b: same+=1
    else: diff.append(f)
print('그림과 주소를 맞춰 본 칸',np); print('글자까지 같은 데이터',same,'/',len(fs),'| 다른 것',diff)
# meta.js는 다섯 책의 장 길이(초)만 다르다
a,b=J(bare(rd(R+'data/meta.js'))),J(bare(rd(P+'data/meta.js'))); mx=0
for x,y in zip(a['books'],b['books']):
    if not CAST: x.pop('cast',None); 'cast' in y and bad.append(('소리가 없는 영화처럼',y['id']))
    u,v=x.pop('voice',{}),y.pop('voice',{}); d=[abs(u[k]-v[k]) for k in u]; mx=max(mx,max(d)); (u!=v and not x.get('sound')) and bad.append(('meta voice',x['id']))
a!=b and bad.append(('meta 다름',)); print('meta: 장 길이 차이 최대',mx,'초, 나머지 같음',a==b)
# 2 그림 주소의 그림이 저장소의 그 그림인지
urls={u for f in ps for u in re.findall(r'/_blob/[0-9a-f]{32}',rd(P+f))}; w=[u for u in urls if u not in ba or H.get(u)!=sha(R+sorted(ba[u])[0])]; print('그림 주소',len(urls),'원본과 다른 것',len(w)); w and bad.append(('그림',w[:3]))
# 3 앱 안의 그림, 배경 소리, 읽는 소리
loc={x for f in ps for x in re.findall(r'"img": ?"(images/[^"]+)"',rd(P+f))}-set(ap); m=[x for x in loc if not os.path.exists(P+x)]; m and bad.append(('없는 그림',m[:3])); snd=set()
for f in ps:
    if f.endswith('/scene.js'): t=rd(P+f); d=json.loads(t[t.index('{',t.index('gospelScene(')):t.rindex('}')+1]); snd|=set(re.findall(r'[\w-]+',' '.join(re.findall(r'"([a-z][\w=|:. ,-]*)"',json.dumps(d,ensure_ascii=False)))))
have={os.path.basename(x)[:-4] for x in glob.glob(P+'sound/*.mp3')}; repo={os.path.basename(x)[:-4] for x in glob.glob(R+'sound/*.mp3')}; print('앱 안 그림',len(loc),'배경 소리',len(have),'저장소와 같음',have==repo and all(sha(P+f'sound/{x}.mp3')==sha(R+f'sound/{x}.mp3') for x in have),'안 쓰이는 소리',len(have-snd))
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)*1000
vs=[]; keep=[]; tx=0  # keep: 올라가 있는 소리를 시각표까지 그대로 두는 장
for bk in b['books']:
    if not bk.get('sound'): continue
    T=lambda p:(lambda t:json.loads(t[t.index('{'):t.rindex('}')+1]))(rd(p)); g,h=T(R+f'data/{bk["id"]}/voice.js'),T(P+f'data/{bk["id"]}/voice.js'); ks=lambda z:[[q[0],q[1],len(q[2])] for q in z['L']]
    for n in g:
        tx+=1; (ks(g[n])!=ks(h[n]) or g[n]['P']!=h[n]['P']) and bad.append(('읽을 글',bk['id'],n)); v=f'voice/{bk["id"]}-{int(n):02d}.mp3'; vs.append((P+v,h[n]['d'],bk['id'],n)) if os.path.exists(P+v) else keep.append(v) if v in live and live[f'data/{bk["id"]}/voice.js']['sha256']==sha(P+f'data/{bk["id"]}/voice.js') else bad.append(('소희 소리가 없음',v))
        z=[t for q in h[n]['L'] for t in q[2]]; any(j<i for i,j in zip(z,z[1:])) and bad.append(('때가 거꾸로',bk['id'],n))
with ThreadPoolExecutor(4) as ex: D=list(ex.map(lambda x:abs(dur(x[0])-x[1]),vs))
print('읽는 소리: 그대로 두는 장',len(keep),'| 새로 올리는 장',len(vs),*(['시각표와 길이 차이 최대',round(max(D)),'ms'] if D else [])); D and max(D)>80 and bad.append(('소리 길이',[v[2:] for v,d in zip(vs,D) if d>80]))
# 4 페이지, 새어 나갈 것, 한도
ix=rd(P+'index.html'); ix.count('const HOME = "https://claude.ai/artifact/Ap1SbGrqB48JKyswveRDri";')==1 or bad.append(('크롬에서 듣기의 주소',)); print('목소리',re.findall(r'VOICE = "\w+"',ix),'| 권한',sorted(set(re.findall(r'claude\.use\("(\w+)"\)',ix))))
for f in ['index.html']+ps:
    t=rd(P+f); e=[x for x in re.findall(r'[\w.+-]+@[\w-]+\.[a-z]{2,}',t)]; k=re.findall(r'sk-[A-Za-z0-9]{12,}|AKIA[0-9A-Z]{12,}|ghp_\w{20,}|/home/user|/root/|scratchpad',t); (e or k) and bad.append(('연락처·키·경로',f,e[:2],k[:2]))
F=[os.path.join(a,f) for a,_,x in os.walk(P) for f in x]; N=len(F)+len(keep); Z=sum(map(os.path.getsize,F))+sum(live[v]['size'] for v in keep); print('파일',N,'크기',round(Z/2**20,1),'MiB'); (N>511 or Z>256*2**20) and bad.append(('한도',))
print('★ 살필 것' if bad else '모두 맞음',bad[:8])
