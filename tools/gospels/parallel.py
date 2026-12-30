# 히브리어가 거의 같은 다른 책의 절을 찾아 이미 쓴 쉬운 번역을 보여 준다(역대기·이사야 36–39장·예레미야 52장 따위를 쓸 때 말을 맞춘다)
# python3 tools/gospels/parallel.py 1ch 17 18 [기준 0.5] [-s(짧게: 자리만)]
# 다 쓴 뒤 말이 맞는지 볼 때: parallel.py jer -b [기준 0.75]  (장을 적지 않으면 책 전체. 두 번역을 나란히, 글자가 다른 것만. -self 같은 책 안에서만)
import re, sys, os, glob, math, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import draft
FIN = str.maketrans('ךםןףץ', 'כמנפצ')
def words(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t); t = re.sub('[\u0591-\u05bd\u05bf-\u05c7]', '', t.replace('\u05be', ' ')); return [w for w in re.sub('[^\u05d0-\u05ea ]', ' ', t).translate(FIN).split()]
def tx(b, c, _c={}):
    if (b, c) not in _c:
        f = f'{HERE}/../../content/{b}/ch{c:02d}.py'; g = {}
        if os.path.exists(f): exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), g)
        T = g.get('TX', {}); _c[b, c] = {int(str(k).split(':')[-1]): v for k, v in T.items()}
    return _c[b, c]
def books():  # 참조 글이 있는 구약 책 모두
    import json; R = {}
    for f in sorted(glob.glob(f'{HERE}/../../data/ref/*.js')):
        s = open(f, encoding='utf-8').read(); m = re.search(r'\ngospel(Bible\(|Ref\("(\w+)", )', s)
        if not m or '"hbo"' not in s: continue
        d = json.JSONDecoder().raw_decode(s[s.index('{', m.start()):])[0]
        for b, v in ({m[2]: d} if m[2] else d).items():
            if v.get('lang') == 'hbo': R[b] = v['orig']
    return R
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a not in ('-s', '-b', '-self')]; short = '-s' in sys.argv; both = '-b' in sys.argv; me = '-self' in sys.argv; b = A[0]; chs = [int(a) for a in A[1:] if '.' not in a]; lim = next((float(a) for a in A[1:] if '.' in a), .5)
    R = books(); chs = chs or sorted({int(r.split(':')[0]) for r in R[b]}); V = {(k, r): words(t) for k, o in R.items() for r, t in o.items()}; df = collections.Counter(w for ws in V.values() for w in set(ws)); n = len(V)
    W = {w: math.log(n / d) + .1 for w, d in df.items()}; idx = collections.defaultdict(list)
    for k, ws in V.items():
        for w in set(ws):
            if df[w] < 700: idx[w].append(k)
    seen = set()
    for c in chs:
        if not both: print(f'== {b} {c}')
        m = 0
        for r in sorted((r for r in R[b] if r.startswith(f'{c}:')), key=lambda r: int(r.split(':')[1])):
            S = set(V[b, r]); C = collections.Counter(k for w in S if df[w] < 700 for k in idx[w] if not (k[0] == b and k[1].split(':')[0] == str(c)) and not (me and k[0] != b)); best = []
            for k, _ in C.most_common(60):
                T = set(V[k]); s = sum(W[w] for w in S & T); u = min(sum(W[w] for w in S), sum(W[w] for w in T)); j = sum(W[w] for w in S | T)
                if len(S & T) >= 3 and u and s / u >= lim and s / j >= lim * .55: best.append((s / j, k))
            if best:
                j, (kb, kr) = max(best); kc, kv = map(int, kr.split(':')); t = tx(kb, kc).get(kv, ''); m += 1
                if both:
                    P = lambda x: re.sub(r'<[^>]+>', '', str(x or '')); a, z = P(tx(b, c).get(int(r.split(':')[1]))), P(t); N = lambda x: re.sub(r'[^가-힣]', '', x)
                    if j >= (lim if any('.' in q for q in A[1:]) else .75) and a and z and N(a) != N(z) and frozenset(((b, r), (kb, kr))) not in seen:
                        seen.add(frozenset(((b, r), (kb, kr)))); print(f'{b} {r} ≈ {kb} {kr} ({j:.2f})\n   {a}\n   {z}')
                    continue
                print(f'{r} ≈ {kb} {kr} ({j:.2f})' + ('' if short else ' ' + (re.sub(r'<[^>]+>', '', str(t)) or '(아직 번역 없음)')))
        if not both: print(f'   닮은 절 {m}')
