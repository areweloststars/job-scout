# 아티팩트에 올라가 있는 파일(list_files 결과)과 작업 폴더를 sha256으로 대조해, 올려야 할 파일을 뽑는다.
#   python3 tools/gospels/live_diff.py <list_files 결과를 저장한 파일> [기준 커밋]
# 기준 커밋을 주면, 라이브 파일이 그 커밋과 같은지(다른 곳에서 고친 것이 없는지)도 본다.
import sys, os, json, glob, hashlib, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
t = open(sys.argv[1], encoding='utf-8').read()
live = {f['path']: f.get('sha256') for f in json.JSONDecoder().raw_decode(t[t.index('{'):])[0]['files']}
sha = lambda b: hashlib.sha256(b).hexdigest()
if len(sys.argv) > 2:
    odd = []
    for p, h in live.items():
        if p == 'index.html' or p.startswith('voice/') or not h: continue  # 소리(voice/*.mp3)는 저장소에 없다. 아래에서 작업 폴더의 것과 견준다
        r = subprocess.run(['git', '-C', ROOT, 'show', f'{sys.argv[2]}:{p}'], capture_output=True)
        if r.returncode or sha(r.stdout) != h: odd.append(p)
    print(f'기준 커밋 {sys.argv[2]}과 다른 라이브 파일', odd)
local = [os.path.relpath(p, ROOT) for g in ('data/**/*.js', 'voice/*.mp3', 'sound/*.mp3') for p in glob.glob(os.path.join(ROOT, g), recursive=True)]
change = [p for p in local if p in live and sha(open(os.path.join(ROOT, p), 'rb').read()) != live[p]]
new = [p for p in local if p not in live]
gone = [p for p in live if p != 'index.html' and not os.path.exists(os.path.join(ROOT, p))]
bundled = {os.path.dirname(p) for p in local if p.endswith('/all.js')}
new = [p for p in new if os.path.dirname(p) not in bundled or p.endswith(('/all.js', '/voice.js', '/scene.js', '/cast.js'))]  # 장 파일은 all.js로 묶어 올린다
print('라이브', len(live), '| 바뀐 파일', sorted(change)); print('새 파일', sorted(new)); print('작업 폴더에 없는 파일', gone[:20])
