# 장 하나씩 적은 연출표 파일(책-NN.py: S, C, B 목록)을 모아 content/책/scene.py를 새로 쓴다. 적지 않은 장은 지금 것을 그대로 둔다
#   python3 tools/gospels/scene_merge.py mrk <파일이 든 폴더>      쓰는 법은 docs/SCENE-GUIDE.md
import sys, re, os, json, runpy
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); b, D = sys.argv[1:3]; p = f'{R}/content/{b}/scene.py'
s = open(p, encoding='utf-8').read(); head = s[:re.search(r'^S, C(, B)? = ', s, re.M).start()]; m = runpy.run_path(p); T = {k: dict(m.get(k, {})) for k in 'SCB'}
new = [f for f in sorted(os.listdir(D)) if re.fullmatch(rf'{b}-\d+\.py', f)]
for f in new:
    q = runpy.run_path(f'{D}/{f}'); n = int(re.search(r'(\d+)\.py$', f)[1])
    for k in 'SCB': T[k][n] = [tuple(x) for x in q.get(k, [])]
a = '# B[장] = [(절, \'문장 끝 낱말>\', 초)…]  그 문장 뒤에 말을 더 쉬는 곳(영화의 숨 고르기). 자리·멀기·움직임·울림을 적는 법은 docs/SCENE-GUIDE.md에 있다\n'
if a not in head: head += a
row = lambda r: '  (' + ', '.join(json.dumps(x, ensure_ascii=False) if isinstance(x, str) else repr(x) for x in r) + '),\n'
o = head + 'S, C, B = {}, {}, {}\n'
for n in sorted(T['S']):
    for k in 'SCB':
        if T[k].get(n): o += f'{k}[{n}] = [\n' + ''.join(map(row, T[k][n])) + ']\n'
open(p, 'w', encoding='utf-8').write(o); print(b, '새로 쓴 장', len(new), '장면', sum(map(len, T['S'].values())), '효과음', sum(map(len, T['C'].values())), '쉼', sum(map(len, T['B'].values())))
