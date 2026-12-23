# 신약 책을 한꺼번에 살피는 자동 점검(12/22, 사용자 요청: “opus 5.6 관점에서 신약성경들 보완할 점 있으면 보완해서 알려줘”).
# data/ref/책.js의 개역한글·헬라어와 content/책/chNN.py를 맞춰 보고, 사람이 볼 후보만 뽑는다(모두 오류라는 뜻은 아님).
# 사용: python3 -I tools/gospels/audit.py <저장소> <결과.json> [책…]   → 책·갈래마다 몇 건인지 찍고, 자세한 것은 JSON에
import collections, importlib.util, json, os, re, sys, unicodedata
from multiprocessing import Pool
R, OUT, BK = sys.argv[1], sys.argv[2], sys.argv[3:]
NT = 'mat mrk luk jhn act rom 1co 2co gal eph php col 1th 2th 1ti 2ti tit phm heb jas 1pe 2pe 1jn 2jn 3jn jud rev'.split(); BK = BK or NT
norm = lambda s: re.sub(r'[\W_]', '', s)
def ref(b):
    t = open(f'{R}/data/ref/{b}.js', encoding='utf-8').read(); return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]
def grk(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)).replace('ς', 'σ')
def bat(ch):  # 받침 번호(0 없음, 8 ㄹ), 한글이 아니면 None
    return (ord(ch) - 0xAC00) % 28 if '가' <= ch <= '힣' else None
JOSA = {'은': 1, '는': 0, '이': 1, '가': 0, '을': 1, '를': 0, '과': 1, '와': 0}
def josa(t):  # 닫는 따옴표·괄호 뒤의 조사. 괄호는 뜻풀이라 조사가 괄호 앞의 낱말을 따른다
    o = []
    for m in re.finditer(r'([가-힣])([’”)〉》]+)(은|는|이|가|을|를|과|와|으로|로)(?=[\s,.’”]|$)', t):
        b, p = bat(m[1]), m[3]
        if m[2][-1] == ')':
            i, dep = m.start(2) + len(m[2]) - 1, 0
            while i >= 0:
                dep += (t[i] == ')') - (t[i] == '(')
                if not dep: break
                i -= 1
            w = re.sub(r'[’”⟫〉》\s]+$', '', t[:i])
            if w and bat(w[-1]) is not None: b = bat(w[-1])
        if p in JOSA: ok = bool(b) == bool(JOSA[p])
        else: ok = (p == '으로') == (b not in (0, 8))
        if not ok: o.append(t[max(0, m.start() - 14):m.end() + 4])
    return o
G = [('예수', r'\bιησου[σνυ]?\b', '예수|여호수아'), ('그리스도', r'\bχριστ(οσ|ου|ω|ον|ε)\b', '그리스도|메시아'), ('하나님', r'\bθε(οσ|ου|ω|ον|οι|ων|οισ|ουσ)\b', '하나님|신'),
     ('영', r'\bπνευμα(τοσ|τι|τα|των|σι|σιν)?\b', '영|령|바람|숨|귀신|마음|입김|신령'), ('주', r'\bκυρι(οσ|ου|ω|ον|ε|οι|ων|οισ|ουσ)\b', '주|선생|상전|어른|여호와'),
     ('베드로', r'\bπετρ(οσ|ου|ω|ον|ε)\b', '베드로'), ('게바', r'\bκηφ(ασ|α|αν)\b', '게바'), ('바울', r'\bπαυλ(οσ|ου|ω|ον|ε)\b', '바울'), ('사울', r'\bσαυλ(οσ|ου|ω|ον)\b|\bσαουλ\b', '사울'),
     ('시몬', r'\bσιμων(οσ|ι|α)?\b', '시몬'), ('요한', r'\bιωανν?(ησ|ου|η|ην|ει)\b', '요한'), ('야고보', r'\bιακωβ(οσ|ου|ω|ον)\b', '야고보'), ('야곱', r'\bιακωβ\b', '야곱'),
     ('모세', r'\bμωυσ(ησ|εωσ|ει|η|ην|εα)\b', '모세'), ('아브라함', r'\bαβρααμ\b', '아브라함'), ('이삭', r'\bισαακ\b', '이삭'), ('다윗', r'\bδαυιδ\b', '다윗'), ('엘리야', r'\bηλι(ασ|αν)\b', '엘리야'),
     ('이사야', r'\bησαι(ασ|ου|α|αν)\b', '이사야'), ('예루살렘', r'\bιερουσαλημ\b|\bιεροσολυμ', '예루살렘'), ('갈릴리', r'\bγαλιλαι(α|ασ|αν)\b', '갈릴리'), ('유대', r'\bιουδαι', '유대|유다'),
     ('유다', r'\bιουδ(ασ|α|αν)\b', '유다'), ('바리새', r'\bφαρισαι', '바리새'), ('사두개', r'\bσαδδουκαι', '사두개'), ('헤롯', r'\bηρωδ', '헤롯|헤로디아'), ('빌라도', r'\bπιλατ', '빌라도'), ('마리아', r'\bμαρι(α|ασ|αν|αμ)\b', '마리아'),
     ('이스라엘', r'\bισραηλ', '이스라엘'), ('디모데', r'\bτιμοθε', '디모데'), ('디도', r'\bτιτ(οσ|ου|ω|ον)\b', '디도'), ('바나바', r'\bβαρναβ', '바나바'), ('사탄', r'\bσαταν', '사탄'), ('마귀', r'\bδιαβολ(οσ|ου|ω|ον|ε)\b', '마귀|헐뜯'),
     ('천사', r'\bαγγελ(οσ|ου|ω|ον|οι|ων|οισ|ουσ)\b', '천사|사자|심부름|보낸|사람'), ('교회', r'\bεκκλησι', '교회|모임|집회|회중|민회'), ('아버지', r'\bπατ(ηρ|ροσ|ρι|ερα|ερ)\b', '아버지|아비|조상|아빠|부친'), ('아들', r'\bυι(οσ|ου|ω|ον|ε|οι|ων|οισ|ουσ)\b', '아들|자손|자녀|자식|사람|새끼|손님|백성|독생자|인자'),
     ('열두', r'\bδωδεκα\b', '열두|열둘|12'), ('일곱', r'\bεπτα\b', '일곱|7|이레'), ('셋', r'\bτρ(εισ|ια|ισι|ισιν|ιων)\b', '세|셋|사흘|3|석|삼|서 말|트레스'), ('믿음', r'\bπιστ(ισ|εωσ|ει|ιν)\b', '믿|신실|약속|신앙|성실|증거'), ('사랑', r'\bαγαπ(η|ησ|ην)\b', '사랑|애찬'),
     ('은혜', r'\bχαρι(σ|τοσ|τι|ν|τα)\b', '은혜|감사|위하|때문|까닭|호의|선물|은총|칭찬|인정|아름다|기쁨|호감|마음|구제|헌금'), ('소망', r'\bελπι(σ|δοσ|δι|δα)\b', '소망|희망|바라|바랄'), ('율법', r'\bνομ(οσ|ου|ω|ον)\b', '법'), ('성전', r'\b(ιερ(ον|ου|ω)|να(οσ|ου|ω|ον))\b', '성전|신전|성소|신당|거룩'),
     ('피', r'\bαιμα(τοσ|τι)?\b', '피|혈|핏'), ('십자가', r'\bσταυρ(οσ|ου|ω|ον)\b', '십자가'), ('하늘', r'\bουραν(οσ|ου|ω|ον|οι|ων|οισ|ουσ)\b', '하늘|천국|공중')]
G = [(k, re.compile(g), re.compile(h)) for k, g, h in G]
CX = re.compile(r'\bχριστ\w+ ιησου'), re.compile(r'\bιησου\w* χριστ')
def load(b, n):
    s = importlib.util.spec_from_file_location(f'{b}{n}', f'{R}/content/{b}/ch{n:02d}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def rng(r, n):
    m = re.match(r'(?:(\d+):)?(\d+)(?:[–-](?:(\d+):)?(\d+))?', r); a = int(m[2]); return a, int(m[4] or a)
ALL = {}
def everywhere():
    if not ALL:
        for f in sorted(os.listdir(f'{R}/data/ref')):
            if re.fullmatch(r'[0-9a-z]{3}\.js', f):
                try: ALL[f[:3]] = norm(''.join(ref(f[:3])['han'].values()))
                except Exception: pass
    return ALL
def book(b):
    D = ref(b); H, O = D['han'], D['orig']; F = collections.defaultdict(list); nums = sorted(int(f[2:4]) for f in os.listdir(f'{R}/content/{b}') if re.fullmatch(r'ch\d\d\.py', f)); bk = norm(''.join(H.values())); words = collections.Counter(); where = {}; ratio = []
    for n in nums:
        m = load(b, n); hv = {int(k.split(':')[1]): v for k, v in H.items() if k.startswith(f'{n}:')}; ch = norm(''.join(hv.values())); og = grk(' '.join(v for k, v in O.items() if k.startswith(f'{n}:'))); TX = getattr(m, 'TX', {}) or {}
        # 1 절이 빠지거나 남는지
        tv = set()
        for k in TX:
            a, z = rng(k, n); tv |= set(range(a, z + 1))
        if tv ^ set(hv): F['절'].append((n, f'없는 절 {sorted(set(hv) - tv)} 남는 절 {sorted(tv - set(hv))}'))
        seen = []
        for p in m.PTS:
            a, z = rng(p['r'], n); seen += range(a, z + 1)
        if sorted(seen) != sorted(hv) and sorted(set(seen)) != sorted(hv): F['요점 범위'].append((n, f'{[p["r"] for p in m.PTS]}'))
        if len(seen) != len(set(seen)): F['요점 범위'].append((n, '겹침 ' + str([v for v, c in collections.Counter(seen).items() if c > 1])))
        T = [('EP.' + k, m.EP.get(k) or '') for k in ('fun', 'plot', 'mission')] + [(p['r'] + ' ' + k, p.get(k) or '') for p in m.PTS for k in ('d', 'me', 'cap')]
        # 2 구절 그대로인지
        for w, (r, q) in [('EP.verse', (m.EP['verse'][1].split()[-1], m.EP['verse'][0]))] + [(p['r'] + ' q', p['q']) for p in m.PTS if p.get('q')]:
            a, z = rng(r, n); t = norm(''.join(hv.get(v, '') for v in range(a, z + 1)))
            if norm(q) not in t: F['구절 본문'].append((n, w, r, q))
        for w, t in T:
            for q in re.findall(r'‘([^’]+)’', t):
                x = norm(q)
                if not x or x in ch: continue
                e = '책' if x in bk else next((o for o, s in everywhere().items() if x in s), '')
                F['인용 ' + ('다른 장' if e == '책' else '다른 책' if e else '없음')].append((n, w, q, e))
            for r, q in re.findall(r'(\d+:\d+(?:[–-]\d+)?)(?:절)?(?:의|은|는|이|가|에서|에는|에서는|에)? ‘([^’]+)’', t):
                if int(r.split(':')[0]) != n: continue
                a, z = rng(r, n); x = norm(q)
                if x in ch and x not in norm(''.join(hv.get(v, '') for v in range(a, z + 1))): F['인용 절 번호'].append((n, w, r, q))
            for r in re.findall(r'(?<![가-힣] )(?<!\d)(\d+:\d+(?:[–-]\d+)?)', t):
                c = int(r.split(':')[0])
                if c == n:
                    a, z = rng(r, n)
                    if z > max(hv) or a > z: F['인용 절 번호'].append((n, w, r, '없는 절'))
            for x in josa(t): F['조사'].append((n, w, x))
            for g in re.findall(r'⟪([^⟫]+)⟫', t):
                s = [grk(x)[:4] for x in re.findall(r'[^\W\d_]+', g) if re.match(r'[\u0370-\u03ff\u1f00-\u1fff]', x)]
                if s and not all(x in og for x in s): F['헬라어'].append((n, w, g))
            if t.count('‘') != t.count('’') or t.count('“') != t.count('”') or t.count('(') != t.count(')') or t.count('⟪') != t.count('⟫'): F['따옴표 짝'].append((n, w, t[:50]))
        # 3 쉬운 번역
        dep = []
        for k, t in TX.items():
            for x in josa(t): F['조사'].append((n, k, x))
            for c in re.findall(r'[‘’“”]', t):
                if c in '‘“':
                    if dep and dep[-1] == c: F['따옴표 짝'].append((n, k, '같은 따옴표가 겹쳐 열림', t[:60])); dep = []
                    dep.append(c)
                else:
                    if not dep or dep[-1] != {'’': '‘', '”': '“'}[c]: F['따옴표 짝'].append((n, k, '열지 않고 닫힘', t[:60])); dep = []
                    else: dep.pop()
            g = grk(O.get(f'{n}:{rng(k, n)[0]}', '') if rng(k, n)[0] == rng(k, n)[1] else ' '.join(O.get(f'{n}:{v}', '') for v in range(rng(k, n)[0], rng(k, n)[1] + 1)))
            for nm, a, h in G:
                if a.search(g) and not h.search(t): F['이름·낱말'].append((n, k, nm, t))
            if CX[0].search(g) and not CX[1].search(g) and '예수 그리스도' in t and '그리스도 예수' not in t: F['칭호 순서'].append((n, k, '헬라어는 그리스도 예수', t[:80]))
            if CX[1].search(g) and not CX[0].search(g) and '그리스도 예수' in t and '예수 그리스도' not in t: F['칭호 순서'].append((n, k, '헬라어는 예수 그리스도', t[:80]))
            if g: ratio.append((len(norm(t)) / max(8, len(norm(g))), n, k, t))
        if dep: F['따옴표 짝'].append((n, '장 끝', '닫히지 않음', ''.join(dep)))
        for w, t in T + list(TX.items()):
            if re.search(r'(?<![가-힣])([가-힣]{1,}) \1(?![가-힣])', t): 
                for x in re.finditer(r'(?<![가-힣])([가-힣]{1,}) \1(?![가-힣])', t): F['같은 말 겹침'].append((n, w, t[max(0, x.start() - 12):x.end() + 12]))
            if re.search(r'  | [,.?!’”]|[,.]{2}(?!\.)|[가-힣][.?!][가-힣]|‘ |“ ', t): F['띄어쓰기'].append((n, w, re.search(r'.{0,14}(  | [,.?!’”]|[,.]{2}(?!\.)|[가-힣][.?!][가-힣]|‘ |“ ).{0,14}', t)[0]))
            for x in re.findall(r'[가-힣]+', t):
                words[x] += 1; where.setdefault(x, (b, n, w, t[max(0, t.find(x) - 18):t.find(x) + len(x) + 14]))
    if ratio:
        import statistics as S
        v = [r[0] for r in ratio]; mu, sd = S.mean(v), S.pstdev(v)
        for r, n, k, t in ratio:
            if abs(r - mu) > 3.2 * sd: F['길이'].append((n, k, round(r / mu, 2), t))
    return b, dict(F), dict(words), where
if __name__ == '__main__':
    with Pool(4) as P: L = P.map(book, BK, chunksize=1)
    cats = sorted({c for _, F, _, _ in L for c in F}); W = collections.Counter(); wh = {}
    for b, F, w, h in L:
        print(f'{b:4s}', ' '.join(f'{c} {len(F[c])}' for c in cats if F.get(c))); W.update(w)
        for k, v in h.items(): wh.setdefault(k, v)
    json.dump(dict(find={b: F for b, F, _, _ in L}, words=W, where=wh), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
