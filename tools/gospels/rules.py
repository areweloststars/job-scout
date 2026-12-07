# (12/07 스크래치의 bookcheck.py를 저장소로 옮김. 세션마다 스크래치가 지워질 수 있어서)
# 장 파일의 글 규칙 점검: ‘…’ 인용이 그 장 개역한글에 있는지, d 길이(178자 이하), me가 q 조각 ‘…’로 시작하는지,
# 절 번호 뒤 조사(은/는, 이/가)가 숫자 읽기와 맞는지, q가 핵심 구절과 겹치지 않는지.
# 사용: python3 -I bookcheck.py <저장소> <책> <han-책.json> 장...  (‘…’ 인용이 띄어쓰기까지 같은지도 본다)
import importlib.util, json, re, sys
repo, book, hanp, chs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
H = json.load(open(hanp, encoding='utf-8')); norm = lambda s: re.sub(r'[\W_]', '', s)
VOWEL = set('2459')  # 이, 사, 오, 구로 끝나면 받침 없음
def particle_errs(t):
    out = []
    for m in re.finditer(r'(\d+):(\d+)(?:–(\d+))?(?:절)?(은|는|이|가|을|를|과|와)(?![가-힣])', t):
        last = (m[3] or m[2])[-1]; p = m[4]; vowel = last in VOWEL
        ok = {'은': not vowel, '는': vowel, '이': not vowel, '가': vowel, '을': not vowel, '를': vowel, '과': not vowel, '와': vowel}[p]
        if not ok: out.append(m[0])
    return out
for c in chs:
    spec = importlib.util.spec_from_file_location('m', f'{repo}/content/{book}/ch{int(c):02d}.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    full = norm(''.join(H[str(int(c))]['verses'].values())); raw = ' '.join(H[str(int(c))]['verses'].values())
    ep = m.EP['verse'][1].split()[-1]
    texts = [('EP.' + k, m.EP[k]) for k in ('fun', 'plot', 'mission')] + [(p['r'] + '.' + k, p[k]) for p in m.PTS for k in ('d', 'me', 'cap', 'alt') if p.get(k)]
    print(f'== {c}장: d 길이', [len(p['d']) for p in m.PTS], 'EP', ep)
    for w, t in texts:
        for q in re.findall(r'‘([^’]+)’', t):
            if norm(q) not in full: print('   ? 인용', w, '‘' + q + '’')
            elif q not in raw: print('   ~ 띄어쓰기·문장부호가 다른 인용', w, '‘' + q + '’')
        for e in particle_errs(t): print('   ! 조사', w, e)
    for p in m.PTS:
        if len(p['d']) > 178: print('   ! d 김', p['r'], len(p['d']))
        mm = re.match(r'‘([^’]+)’', p['me'])
        if not mm or mm[1] not in p['q'][1]: print('   ! me 시작', p['r'], p['me'][:40])
        if not p['me'].rstrip().endswith('?'): print('   ! me 질문 아님', p['r'])
        if p['q'][0] == ep or p['q'][0].split('–')[0] in (ep.split('–')[0],): print('   ! q가 핵심 구절과 겹침', p['r'], p['q'][0])
        if p.get('cap'):
            cq = re.findall(r'(\d+:\d+)[은는이가]', p['cap'])
            if p['q'][0] in cq: print('   ! 그림 설명이 q와 같은 절을 인용', p['r'])
