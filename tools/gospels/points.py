# 요점 글(제목·설명·물음·재밌는 포인트·줄거리·미션)을 한꺼번에 읽고 고치는 도구(12/29 전체 점검: 어려운 옛말을 쉬운 말로, 틀린 곳 고치기)
#   python3 tools/gospels/points.py dump gen 1 2 3        칸마다 이름표를 달아 보여 준다: [gen 3 d2] …
#   python3 tools/gospels/points.py read gen 1 2 3        그 장의 쉬운 번역까지 함께 보여 준다
#   python3 tools/gospels/points.py check 고칠것.txt       한 줄에 하나: gen 3 d2 | 그 칸에서 하나뿐인 앞말 | 새 말  → 틀린 줄만 알려 준다
#   python3 tools/gospels/points.py apply 고칠것.txt …     content/책/chNN.py에 넣는다. ‘…’ 인용, ⟦히브리어⟧ ⟪헬라어⟫, 장·절 번호가 바뀌는 줄은 넣지 않고 알려 준다
import glob, importlib.util, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def path(b, c): return f'{R}/content/{b}/ch{int(c):02d}.py'
def load(b, c):
    s = importlib.util.spec_from_file_location('m', path(b, c)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    F = {'title': m.EP['title']}
    for i, p in enumerate(m.PTS, 1): F.update({f't{i}': p['t'], f'd{i}': p['d'], f'me{i}': p['me']})
    F.update({k: m.EP[k] for k in ('fun', 'plot', 'mission')}); return m, F
def chapters(b): return sorted(int(re.search(r'ch(\d+)\.py$', f)[1]) for f in glob.glob(f'{R}/content/{b}/ch*.py'))
KEEP = re.compile(r'⟦[^⟧]*⟧|⟪[^⟫]*⟫|\d+:\d+(?:[–-]\d+)?')
def han(b, c):  # 인용을 견줄 본문(개역한글과 쉬운 번역)
    import json
    p = f'{R}/data/ref/{b}.js'; t = open(p, encoding='utf-8').read(); H = json.JSONDecoder().raw_decode(t[t.index('{', t.index('gospel')):])[0]['han']
    return re.sub(r'[\W_]', '', ' '.join(v for k, v in H.items() if k.startswith(f'{c}:')))
def read(files):
    out, bad = [], []
    for f in files:
        for n, l in enumerate(open(f, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l.strip() or l.startswith('#'): continue
            a = l.split(' | ')
            if len(a) != 3 or len(a[0].split()) != 3: bad.append((n, '꼴이 아님', l[:90])); continue
            out.append((n, *a[0].split(), a[1], a[2]))
    return out, bad
def plan(files):
    L, bad = read(files); C, H, good = {}, {}, {}
    for n, b, c, k, old, new in L:
        try: c = int(c); m, F = C.setdefault((b, c), None) or load(b, c)
        except Exception as e: bad.append((n, f'없는 장 {b} {c}', '')); continue
        C[b, c] = (m, F)
        if k not in F: bad.append((n, f'없는 칸 {b} {c} {k}', old[:50])); continue
        if F[k].count(old) != 1: bad.append((n, f'{b} {c} {k}: 앞말이 {F[k].count(old)}번 있음', old[:70])); continue
        v = F[k].replace(old, new)
        if KEEP.findall(F[k]) != KEEP.findall(v): bad.append((n, f'{b} {c} {k}: 원어 표시나 절 번호가 바뀜', new[:70])); continue
        qa, qb = re.findall('‘([^’]*)’', F[k]), re.findall('‘([^’]*)’', v); lost = [q for q in qb if q not in qa]
        if lost:
            H.setdefault((b, c), None) or H.update({(b, c): han(b, c)}); tx = re.sub(r'[\W_]', '', ' '.join(m.TX.values()))
            wrong = [q for q in lost if len(re.sub(r'[\W_]', '', q)) > 4 and re.sub(r'[\W_]', '', q) not in H[b, c] and re.sub(r'[\W_]', '', q) not in tx]
            if wrong: bad.append((n, f'{b} {c} {k}: 바뀐 인용이 본문에 없음', wrong[0][:60])); continue
        for a, z in ('‘’', '“”', '()'):
            if v.count(a) != v.count(z): bad.append((n, f'{b} {c} {k}: {a}{z} 짝이 맞지 않음', new[:60])); break
        else: F[k] = v; good.setdefault((b, c), {})[k] = v
    return good, bad, len(L)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'read':  # 그 장의 쉬운 번역을 먼저, 그 아래 칸마다 이름표를 단 요점 글
        for c in [int(x) for x in a[2:]] or chapters(a[1]):
            m, F = load(a[1], c); print(f'==== {a[1]} {c}장 쉬운 번역\n' + ' '.join(f'({k.split(":")[1]}) {v}' for k, v in m.TX.items()) + '\n---- 요점 글')
            for k, v in F.items(): print(f'[{a[1]} {c} {k}] {v}')
        sys.exit()
    if a[0] == 'dump':
        for c in [int(x) for x in a[2:]] or chapters(a[1]):
            for k, v in load(a[1], c)[1].items(): print(f'[{a[1]} {c} {k}] {v}')
        sys.exit()
    good, bad, n = plan(a[1:])
    for x in bad: print('!', *x)
    if a[0] == 'apply':
        for (b, c), F in good.items():
            _, O = load(b, c); s = open(path(b, c), encoding='utf-8').read()
            for k, v in F.items():  # 이름표(t= d= me=)까지 붙여 바꾼다: 제목과 똑같은 인용(q)이 함께 바뀌지 않게(12/29)
                nm = re.sub(r'\d+$', '', k); old = [f'{nm}="{O[k]}"', f'"{nm}": "{O[k]}"', f"'{nm}': \"{O[k]}\""]; hit = [x for x in old if x in s]; assert hit, (b, c, k); s = s.replace(hit[0], hit[0].replace(f'"{O[k]}"', f'"{v}"'))
            open(path(b, c), 'w', encoding='utf-8').write(s)
    print(f'줄 {n}, 되는 것 {n - len(bad)}, 안 되는 것 {len(bad)}, 장 {len(good)}' + (' 넣음' if a[0] == 'apply' else ''))
