# data/ref의 개역한글 본문을 고친 뒤(han_check.py --fix), 옛 본문을 그대로 옮긴 인용(‘…’, 제목·구절·소제목)을 새 본문에 맞춘다(12/22).
# 사용: python3 tools/gospels/requote.py [--write] 책…   옛 본문은 git의 HEAD에서, 새 본문은 지금 파일에서 읽는다. 안 바뀐 인용은 건드리지 않는다.
import difflib, json, os, re, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); write = '--write' in sys.argv
def han(t): return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]['han']
L = re.compile(r'[0-9A-Za-z가-힣]')
def idx(s): return [i for i, c in enumerate(s) if L.match(c)]
def chapters(b):
    o = han(subprocess.run(['git', 'show', f'HEAD:data/ref/{b}.js'], capture_output=True, text=True, cwd=REPO, check=True).stdout); n = han(open(f'{REPO}/data/ref/{b}.js', encoding='utf-8').read())
    out = {}
    for k in o:
        c = int(k.split(':')[0]); C = out.setdefault(c, dict(ob='', nb='', ns='', np=[], m=[]))  # ob/nb: 글자만 이은 옛/새 본문, m: 옛 글자 → 새 글자 자리
        x, y = [''.join(s[i] for i in idx(s)) for s in (o[k], n[k])]; base = len(C['nb']); mp = [None] * (len(x) + 1)
        for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
            for i in range(a1, a2): mp[i] = base + (b1 + (i - a1) if op == 'equal' or b2 - b1 == a2 - a1 else min(b1 + (i - a1), max(b2 - 1, b1)))
        C['m'] += mp[:len(x)]; C['ob'] += x; C['nb'] += y; off = len(C['ns']) + (1 if C['ns'] else 0); C['ns'] += (' ' if C['ns'] else '') + n[k]; C['np'] += [off + i for i in idx(n[k])]
    return out
CH = {b: chapters(b) for b in [a for a in sys.argv[1:] if not a.startswith('--')]}
bare = lambda s: ''.join(L.findall(s))
def fix(q, C):  # 인용 조각 하나: 새 본문에 있으면 그대로, 옛 본문에만 있으면 새 본문의 같은 자리로
    lead, tail = re.match(r'\s*', q)[0], re.search(r'[\s,.?!]*$', q)[0]; core = q[len(lead):len(q) - len(tail)] if tail else q[len(lead):]
    w = bare(core)
    if len(w) < 2 or core in C['ns']: return q
    i = C['ob'].find(w)
    if i < 0: return q
    a, z = C['m'][i], C['m'][i + len(w) - 1]
    if w in C['nb']: a = C['nb'].find(w); z = a + len(w) - 1
    return lead + C['ns'][C['np'][a]:C['np'][z] + 1] + tail
tot = 0
for b in CH:
    for f in sorted(os.listdir(f'{REPO}/content/{b}')):
        if not re.fullmatch(r'ch\d+\.py', f): continue
        c = int(f[2:-3]); p = f'{REPO}/content/{b}/{f}'; s = open(p, encoding='utf-8').read(); C = CH[b].get(c)
        if not C: continue
        hits = []
        def one(q):
            r = '…'.join(fix(x, C) for x in q.split('…'))
            if r != q: hits.append((q, r))
            return r
        i = s.find('\nTX = '); head, tx = (s[:i], s[i:]) if i > 0 else (s, '')
        head = re.sub(r'‘([^‘’\n]+)’', lambda m: '‘' + one(m[1]) + '’', head)
        head = re.sub(r'\b((?:title|t)=")([^"\n]+)(")', lambda m: m[1] + one(m[2]) + m[3], head)
        head = re.sub(r'\b((?:verse=\(|q=\("[\d:–-]+",\s*)")([^"\n]+)(")', lambda m: m[1] + one(m[2]) + m[3], head)
        if hits:
            tot += len(hits)
            for q, r in hits: print(f'{b}{c}: {q} → {r}')
            if write: open(p, 'w', encoding='utf-8').write(head + tx)
print('고친 인용', tot, '' if write else '(보기만 함)')
