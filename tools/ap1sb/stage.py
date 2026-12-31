# 게시 폴더(WORK/pub3) 만들기(v208의 구조): 페이지, 데이터(그림 주소를 Ap1Sb 것으로), 그림 저장소에 없는 그림, 배경 소리, 소희의 소리(32 kbps)와 우리 소리에 맞는 시각표
import json, re, glob, os, shutil, subprocess, sys, hashlib
S = os.environ['WORK'].rstrip('/') + '/'; O = S + 'pub3/'
os.chdir('/home/user/job-scout'); NC = dict(mrk=16, mat=28, luk=24, jhn=21, rom=16)
shutil.rmtree(O, ignore_errors=True); os.makedirs(O); subprocess.run(['python3', 'tools/gospels/assemble.py', O + 'index.html'], check=True)
ix = open(O + 'index.html', encoding='utf-8').read(); assert ix.count('const HOME = "";') == 1  # 이 계정에서는 클로드 앱에서 클로드 목소리가 나오지 않아(12/31) 크롬에서 듣게 이어 준다. 그때 복사해 줄 이 앱의 주소
open(O + 'index.html', 'w', encoding='utf-8').write(ix.replace('const HOME = "";', 'const HOME = "https://claude.ai/artifact/Ap1SbGrqB48JKyswveRDri";'))
six = json.load(open('tools/gospels/assets.json')); ap1 = json.load(open('tools/gospels/assets-Ap1Sb.json')); rm = {six[p]: ap1[p] for p in six if p in ap1}  # 지금 쓰는데 주소가 없는 그림이 있으면 아래에서 멈춘다
CA = 'tools/gospels/cast_assets-Ap1Sb.json'; cast = json.load(open(CA)) if os.path.exists(CA) else None; CUT = re.compile(r'"cast": \{[^{}]*\},?\s*')  # ‘영화처럼’: 이 저장소에 소리가 올라와 주소표가 생길 때까지 뺀다
TL = {b: open(S + f'tl/{b}.json', encoding='utf-8').read().strip() for b in NC}; ref = set(); cr = {a: cast[b][c] for b, x in json.load(open('tools/gospels/cast_assets.json')).items() for c, a in x.items()} if cast else {}; VOICE = re.compile(r'"voice":\s*\{[^{}]*\}'); n = 0
# 깃허브의 자료에 아직 주소가 없는 그림(6AVg에 올리기 전)은 이 저장소의 주소를 적어 넣는다. PT: 요점의 그림, PL: 책의 속표지
STR = r'"(?:[^"\\]|\\.)*"'; PT = re.compile(r'"img": "(images/[^"]+)",\n(?:"i[wh]": \d+,\n|"(?:cap|alt)": ' + STR + r',\n)+(?!"ia")(?="links")'); PL = re.compile(r'("img": "(images/[^"]+)",\n(?:"(?:cap|alt)": ' + STR + r',\n|"w": \d+,\n)+"h": \d+)\n\}')
for d in glob.glob('data/**/*.js', recursive=True):
    if d.endswith('/cast.js') and not cast: continue
    s = open(d, encoding='utf-8').read(); ref |= set(re.findall(r'images/[\w/.\-]+?\.(?:jpg|webp|png)', s)); t = re.sub(r'/_blob/[0-9a-f]{32}', lambda m: (cr if d.endswith('/cast.js') else rm)[m.group(0)], s)
    t = PT.sub(lambda m: m[0] + (f'"ia": "{ap1[m[1]]}",\n' if m[1] in ap1 else ''), t); t = PL.sub(lambda m: m[1] + (f',\n"ia": "{ap1[m[2]]}"' if m[2] in ap1 else '') + '\n}', t)
    if d.endswith('/voice.js'):
        b = d.split('/')[1]; i = t.index(f'gospelVoice("{b}", ') + len(f'gospelVoice("{b}", '); t = t[:i] + TL[b] + ');\n'; n += 1  # 우리가 만든 소리에 꼭 맞는 시각표
    if d == 'data/meta.js':
        parts = re.split(r'(?="id": "\w+",)', t); k = 0
        for i, x in enumerate(parts):
            m = re.match(r'"id": "(\w+)"', x)
            if not m or m[1] not in NC: continue
            D = {c: round(v['d'] / 1000) for c, v in json.loads(TL[m[1]]).items()}; q = VOICE.search(x); new = re.sub(r'"(\d+)": \d+', lambda r: f'"{r[1]}": {D[r[1]]}', q[0]); assert len(D) == NC[m[1]] and '"sound": 1' in x; parts[i] = x[:q.start()] + new + x[q.end():]; k += 1
        t = ''.join(parts); assert k == len(NC)
        if not cast: t, k = CUT.subn('', t); print('‘영화처럼’을 뺀 책', k)
    os.makedirs(os.path.dirname(O + d), exist_ok=True); open(O + d, 'w', encoding='utf-8').write(t)
assert n == len(NC)
for p in sorted(ref - set(ap1)): os.makedirs(os.path.dirname(O + p), exist_ok=True); shutil.copyfile(p, O + p)
shutil.copytree('sound', O + 'sound', ignore=lambda d, f: [x for x in f if not x.endswith('.mp3')]); os.makedirs(O + 'voice')
live = {f['path']: f for f in json.load(open(S + 'live.json'))['files']}; keep = []  # keep: 바뀌지 않아 올라가 있는 것을 그대로 두는 소희 소리
for b in NC:
    for c in range(1, NC[b] + 1):
        v = f'voice/{b}-{c:02d}.mp3'
        if os.path.exists(S + v): shutil.copyfile(S + v, O + v)
        else: assert v in live, v; keep.append(v)
F = [os.path.relpath(os.path.join(a, f), O) for a, _, fs in os.walk(O) for f in fs]
bad = set(six.values()) - set(ap1.values()); left = sum(len(set(re.findall(r'/_blob/[0-9a-f]{32}', open(O + f, encoding='utf-8').read())) & bad) for f in F if f.endswith(('.js', '.html')))
own = set(ap1.values()) | {a for x in (cast or {}).values() for a in x.values()}; alien = {x for f in F if f.endswith('.js') for x in re.findall(r'/_blob/[0-9a-f]{32}', open(O + f, encoding='utf-8').read())} - own
live = {p: f['sha256'] for p, f in live.items()}; sha = lambda f: hashlib.sha256(open(O + f, 'rb').read()).hexdigest()
send = sorted(f for f in F if live.get(f) != sha(f)); gone = sorted(set(live) - set(F) - set(keep)); size = lambda L: sum(os.path.getsize(O + f) for f in L); import collections
print('파일', len(F) + len(keep), '(한도 511, 그대로 두는 소리', len(keep), ') |', round(size(F) / 2**20, 1), 'MiB (한도 256, 그대로 두는 것 빼고) | 6AVg 주소', left, '모르는 주소', len(alien), '| 보낼 것', len(send), round(size(send) / 2**20, 1), 'MiB | 지울 것', len(gone)); print('종류', collections.Counter(f.split('/')[0] for f in F)); print('보낼 종류', collections.Counter(f.split('/')[0] for f in send), '지울 종류', collections.Counter(f.split('/')[0] for f in gone))
json.dump({'send': send, 'gone': gone}, open(S + 'plan.json', 'w'))

# 올릴 순서: 한 번에 올림+지움 256개, 64 MiB까지, 한 판에 511개·256 MiB까지. 화면이 바뀌는 묶음(페이지와 데이터) 앞뒤로 되도록 짧게
live={f['path']:f['size'] for f in json.load(open(S+'live.json'))['files']}; sz=lambda f:os.path.getsize(O+f)
v=lambda *b:[f for f in send if f.startswith('voice/') and f[6:9] in b]; dv=lambda b:[f for f in send if f==f'data/{b}/voice.js']; page=[f for f in send if f=='index.html' or (f.startswith('data/') and f not in dv('luk')+dv('jhn')+dv('rom'))]
steps=[('마가·마태 소리(가볍게)',v('mrk','mat'),[]),('배경 소리와 앱 안의 그림',[f for f in send if f.startswith(('sound/','images/'))],[]),('페이지와 데이터',page,[]),('누가 소리와 시각표',v('luk')+dv('luk'),[]),('요한 소리와 시각표',v('jhn')+dv('jhn'),[]),('로마서 소리와 시각표, 쓰지 않는 파일 지우기',v('rom')+dv('rom'),gone)]; steps=[('한 번에',send,gone)] if len(send)+len(gone)<=256 and size(send)<=64*2**20 else [x for x in steps if x[1] or x[2]]  # 새 소리를 먼저 올려야 새 연출표가 없는 소리를 부르지 않는다
cur=dict(live); out=[]; done=set()
for t,a,g in steps:
    done|=set(a); [cur.__setitem__(f,sz(f)) for f in a]; [cur.pop(f,None) for f in g]; m=sum(map(sz,a))/2**20; out.append(dict(title=t,send=a,remove=g)); print(f'{t}: 올림 {len(a)}, 지움 {len(g)}, {m:.1f} MiB → 판 {len(cur)}개 {sum(cur.values())/2**20:.1f} MiB', '' if len(a)+len(g)<=256 and m<=64 and len(cur)<=511 and sum(cur.values())<=256*2**20 else '★넘침')
assert done==set(send),set(send)-done; json.dump(out,open(S+'steps.json','w'),ensure_ascii=False)
