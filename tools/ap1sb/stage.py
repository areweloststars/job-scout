# 게시 폴더(WORK/pub3) 만들기(v208의 구조): 페이지, 데이터(그림 주소를 Ap1Sb 것으로), 그림 저장소에 없는 그림, 배경 소리, 소희의 소리(32 kbps)와 우리 소리에 맞는 시각표
import json, re, glob, os, shutil, subprocess, sys, hashlib
S = os.environ['WORK'].rstrip('/') + '/'; O = S + 'pub3/'
os.chdir('/home/user/job-scout'); NC = dict(mrk=16, mat=28, luk=24, jhn=21, rom=16)
shutil.rmtree(O, ignore_errors=True); os.makedirs(O); subprocess.run(['python3', 'tools/gospels/assemble.py', O + 'index.html'], check=True)
six = json.load(open('tools/gospels/assets.json')); ap1 = json.load(open('tools/gospels/assets-Ap1Sb.json')); assert not [p for p in six if p not in ap1], '주소가 없는 그림'; rm = {six[p]: ap1[p] for p in six}
TL = {b: open(S + f'tl/{b}.json', encoding='utf-8').read().strip() for b in NC}; ref = set(); VOICE = re.compile(r'"voice":\s*\{[^{}]*\}'); n = 0
for d in glob.glob('data/**/*.js', recursive=True):
    s = open(d, encoding='utf-8').read(); ref |= set(re.findall(r'images/[\w/.\-]+?\.jpg', s)); t = re.sub(r'/_blob/[0-9a-f]{32}', lambda m: rm[m.group(0)], s)
    if d.endswith('/voice.js'):
        b = d.split('/')[1]; i = t.index(f'gospelVoice("{b}", ') + len(f'gospelVoice("{b}", '); t = t[:i] + TL[b] + ');\n'; n += 1  # 우리가 만든 소리에 꼭 맞는 시각표
    if d == 'data/meta.js':
        parts = re.split(r'(?="id": "\w+",)', t); k = 0
        for i, x in enumerate(parts):
            m = re.match(r'"id": "(\w+)"', x)
            if not m or m[1] not in NC: continue
            D = {c: round(v['d'] / 1000) for c, v in json.loads(TL[m[1]]).items()}; q = VOICE.search(x); new = re.sub(r'"(\d+)": \d+', lambda r: f'"{r[1]}": {D[r[1]]}', q[0]); assert len(D) == NC[m[1]] and '"sound": 1' in x; parts[i] = x[:q.start()] + new + x[q.end():]; k += 1
        t = ''.join(parts); assert k == len(NC)
    os.makedirs(os.path.dirname(O + d), exist_ok=True); open(O + d, 'w', encoding='utf-8').write(t)
assert n == len(NC)
for p in sorted(ref - set(six)): os.makedirs(os.path.dirname(O + p), exist_ok=True); shutil.copyfile(p, O + p)
shutil.copytree('sound', O + 'sound', ignore=lambda d, f: [x for x in f if not x.endswith('.mp3')]); os.makedirs(O + 'voice')
for b in NC:
    for c in range(1, NC[b] + 1): shutil.copyfile(S + f'voice/{b}-{c:02d}.mp3', O + f'voice/{b}-{c:02d}.mp3')
F = [os.path.relpath(os.path.join(a, f), O) for a, _, fs in os.walk(O) for f in fs]
bad = set(six.values()) - set(ap1.values()); left = sum(len(set(re.findall(r'/_blob/[0-9a-f]{32}', open(O + f, encoding='utf-8').read())) & bad) for f in F if f.endswith(('.js', '.html')))
own = set(ap1.values()); alien = {x for f in F if f.endswith('.js') for x in re.findall(r'/_blob/[0-9a-f]{32}', open(O + f, encoding='utf-8').read())} - own
live = {f['path']: f['sha256'] for f in json.load(open(S + 'live.json'))['files']}; sha = lambda f: hashlib.sha256(open(O + f, 'rb').read()).hexdigest()
send = sorted(f for f in F if live.get(f) != sha(f)); gone = sorted(set(live) - set(F)); size = lambda L: sum(os.path.getsize(O + f) for f in L); import collections
print('파일', len(F), '(한도 511) |', round(size(F) / 2**20, 1), 'MiB (한도 256) | 6AVg 주소', left, '모르는 주소', len(alien), '| 보낼 것', len(send), round(size(send) / 2**20, 1), 'MiB | 지울 것', len(gone)); print('종류', collections.Counter(f.split('/')[0] for f in F)); print('보낼 종류', collections.Counter(f.split('/')[0] for f in send), '지울 종류', collections.Counter(f.split('/')[0] for f in gone))
json.dump({'send': send, 'gone': gone}, open(S + 'plan.json', 'w'))

# 올릴 순서: 한 번에 올림+지움 256개, 64 MiB까지, 한 판에 511개·256 MiB까지. 화면이 바뀌는 묶음(페이지와 데이터) 앞뒤로 되도록 짧게
live={f['path']:f['size'] for f in json.load(open(S+'live.json'))['files']}; sz=lambda f:os.path.getsize(O+f)
v=lambda *b:[f for f in send if f.startswith('voice/') and f[6:9] in b]; dv=lambda b:[f for f in send if f==f'data/{b}/voice.js']; page=[f for f in send if f=='index.html' or (f.startswith('data/') and f not in dv('luk')+dv('jhn')+dv('rom'))]
steps=[('마가·마태 소리(가볍게)',v('mrk','mat'),[]),('페이지·데이터·여호수아 그림',page+[f for f in send if f.startswith('images/')],[]),('누가 소리와 시각표',v('luk')+dv('luk'),[]),('요한 소리와 시각표',v('jhn')+dv('jhn'),[]),('로마서 소리, 옛 그림 지우기',v('rom')+dv('rom'),gone),('배경 소리',[f for f in send if f.startswith('sound/')],[])]
cur=dict(live); out=[]; done=set()
for t,a,g in steps:
    done|=set(a); [cur.__setitem__(f,sz(f)) for f in a]; [cur.pop(f,None) for f in g]; m=sum(map(sz,a))/2**20; out.append(dict(title=t,send=a,remove=g)); print(f'{t}: 올림 {len(a)}, 지움 {len(g)}, {m:.1f} MiB → 판 {len(cur)}개 {sum(cur.values())/2**20:.1f} MiB', '' if len(a)+len(g)<=256 and m<=64 and len(cur)<=511 and sum(cur.values())<=256*2**20 else '★넘침')
assert done==set(send),set(send)-done; json.dump(out,open(S+'steps.json','w'),ensure_ascii=False)
