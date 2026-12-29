# 구약 남은 책(12/29 사용자 요청: “구약도 그냥 다 만들어줘”)의 원고를 장 파일로 엮고 살핀다. 쓰는 규칙은 docs/OT-GUIDE.md
#   python3 tools/gospels/draft.py show num 5 6     쓸 때 볼 본문: 절마다 개역한글과 히브리어(WLC)
#   python3 tools/gospels/draft.py num 5 6          content/num/src/05.txt … → content/num/ch05.py … 로 엮고, 틀린 곳(!)과 살필 곳(?)을 적는다
#   python3 tools/gospels/draft.py num              그 책에 있는 원고 모두
#   python3 tools/gospels/draft.py review num 5      살필 때: 절마다 히브리어·개역한글·쉬운 번역을 나란히, 그 아래 요점과 장면
# 원고(NN.txt)와 그림(NN.pic)이 원본이고 chNN.py는 여기서 만든 것이다. 고칠 때는 원고를 고치고 다시 엮는다.
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import scene_opt
GROUP = {b: g for g, ids in {'num': 'num', 'jos': 'jdg rut', 'sam': '1sa 2sa', 'kgs': '1ki 2ki', 'chr': '1ch 2ch', 'ezr': 'ezr neh est', 'wis': 'job ecc sng', 'isa': 'isa', 'jer': 'jer lam',
                             'ezk': 'ezk dan', 'min': 'hos jol amo oba jnh mic nam hab zep hag zec mal'}.items() for b in ids.split()}
OSIS = dict(num='Num', jdg='Judg', rut='Ruth', **{'1sa': '1Sam', '2sa': '2Sam', '1ki': '1Kgs', '2ki': '2Kgs', '1ch': '1Chr', '2ch': '2Chr'}, ezr='Ezra', neh='Neh', est='Esth', job='Job', ecc='Eccl', sng='Song', isa='Isa', jer='Jer',
            lam='Lam', ezk='Ezek', dan='Dan', hos='Hos', jol='Joel', amo='Amos', oba='Obad', jnh='Jonah', mic='Mic', nam='Nah', hab='Hab', zep='Zeph', hag='Hag', zec='Zech', mal='Mal')
ABBR = dict(zip('num jdg rut 1sa 2sa 1ki 2ki 1ch 2ch ezr neh est job ecc sng isa jer lam ezk dan hos jol amo oba jnh mic nam hab zep hag zec mal'.split(), '민 삿 룻 삼상 삼하 왕상 왕하 대상 대하 스 느 에 욥 전 아 사 렘 애 겔 단 호 욜 암 옵 욘 미 나 합 습 학 슥 말'.split()))
POEM = set('job ecc sng lam isa jer ezk hos jol amo oba mic nam hab zep zec mal'.split())  # 시와 예언: 따옴표 밖도 ~다로 쓰므로 이야기체(~습니다) 검사를 하지 않는다
RIJKS = 'https://www.rijksmuseum.nl/en/collection/'
LIGHT = 'blackout dark dawn day dusk fire gold lamp night predawn stone storm sun water'.split()
SND = json.load(open(f'{REPO}/tools/sound/sounds.json', encoding='utf-8'))

TIME = dict(dusk='저녁|해가? ?(지|질|졌|저물|기울)|날이 저|저물|어스름|노을', night='밤|잠|꿈|누워|누웠|눕|달빛|별', dawn='새벽|아침|동틀|동이 트|날이 밝|해가 (뜨|돋|떠|솟)|일찍', predawn='새벽|동틀|밤|일찍',
            lamp='집|방|등잔|등불|성전|성막|회막|장막|천막|궁|안에|안으로|상|식탁|침대|침상|잔치|다락|문|먹|마시|등')
OKW = '가운데 앞에 위에 아래 사이 소리 냄새 향기 사람 손길 손에 얼굴 눈앞 발걸 걸음 말씀 목소 이름 모습 모인 자리 하늘 땅에 땅을 들판 골짜 산비 산길 광야 무리 백성 온통 가득 멀리 가까 높은 낮은 뜨거 차가 묵직 부드 거친 쓰디 달콤 매캐 울리 퍼지 흔들 번지 스치 늘어 내려 올라 나란 둘러 들려 이어 향한 향해 끝에 끝없 하나 모든 속에 속의 속으 안에 안의 안으 밖에 밖으 옆에 곁에 너머 둘레 줄지 두루 다시 천천 조용 아침 저녁 한낮 새벽 어둠 고요 온기 마음 숨결 숨소 걸음 발소 말들 이들 것들 때의 뒤에 뒤의 뒤로 앞의 앞으 위의 위로 끝의 부르 외치 묻는 듣는 읽는 세는 적힌 새긴 빛나 반짝 어두 밝은 붉은 하얀 푸른 검은 젖은 마른'.split()
EAR = [(r'(?<![가-힣])이 년', "‘두 해’로(‘이 년’은 욕처럼 들린다)"), (r'(달|살) (?:된|이|을)? ?(?:넘|지난)', '‘이상’으로(ומעלה)'), (r'(?<![가-힣“‘])(그는|그들은|그 사람은|사람은|제사장은)(?:(?![.“”‘’!?]).){2,60}(하여라|마라|두어라|드려라)\.', '3인칭 주어에 명령 끝말'), (r'죽겠습니다', '푸념으로 들림'), (r'무기를 데리고|큰 아들 [셋둘넷]', '귀로 헷갈림')]

def bible(b, _c={}):
    if b not in _c:
        js = open(f'{REPO}/data/ref/bible-{GROUP[b]}.js', encoding='utf-8').read(); i = js.index('gospelBible('); _c.update(json.JSONDecoder().raw_decode(js[js.index('{', i):])[0])
    return _c[b]
def verses(b, c, k='han'): return {int(x.split(':')[1]): t for x, t in bible(b)[k].items() if x.startswith(f'{c}:')}
norm = lambda s: re.sub(r'[\W_]', '', s)
cons = lambda s: ''.join(ch for ch in s if 'א' <= ch <= 'ת')

# ── 수: 개역한글의 큰 수가 쉬운 번역에도 있는지 본다
D = dict(zip('일이삼사오육륙칠팔구', (1, 2, 3, 4, 5, 6, 6, 7, 8, 9))); U = {'십': 10, '백': 100, '천': 1000}
TEN = dict(열=10, 스물=20, 스무=20, 서른=30, 마흔=40, 쉰=50, 예순=60, 일흔=70, 여든=80, 아흔=90); ONE = dict(하나=1, 한=1, 둘=2, 두=2, 셋=3, 세=3, 석=3, 넷=4, 네=4, 넉=4, 다섯=5, 여섯=6, 일곱=7, 여덟=8, 아홉=9)
def sino(s):
    tot = sec = n = 0
    for ch in s:
        if ch in D: n = D[ch]
        elif ch in U: sec += (n or 1) * U[ch]; n = 0
        elif ch == '만': tot += (sec + n or 1) * 10000; sec = n = 0
        elif ch == '억': tot += (sec + n or 1) * 10 ** 8; sec = n = 0
    return tot + sec + n
def nums(t):
    out = {}
    for m in re.finditer(r'[일이삼사오육륙칠팔구십백천만억][일이삼사오육륙칠팔구십백천만억 ]*', t):
        s = m[0].strip()
        if s[-1] == '이' and t[m.start() + len(s):][:1] in tuple('니라며요다나고었거'): s = s[:-1].strip()  # ‘오십이니’의 ‘이’는 수가 아니다
        if re.search('[십백천만억]', s) and len(s.replace(' ', '')) > 1 and s not in ('만일', '천만', '일일이') and not re.match('[부인]장', t[m.end():]):
            q = s.replace(' ', ''); out[sino(q)] = s
            for i in range(1, len(q)): out.setdefault(sino(q[:i]), '')  # ‘사만 이 …’처럼 뒤에 낱말이 붙은 때
    for m in re.finditer('(?<![가-힣])(' + '|'.join(TEN) + r') ?(' + '|'.join(ONE) + ')?', t):
        if m[1] == '쉰' and not m[2]: out.setdefault(50, '')  # ‘쉰 살’의 쉰인지 ‘잠깐 쉰’의 쉰인지 모르니 있다고만 적는다
        else: out[TEN[m[1]] + (ONE[m[2]] if m[2] else 0)] = m[0]; out.setdefault(TEN[m[1]], '')
    return out

# ── 원고 읽기
def read(b, c):
    han = verses(b, c); err = []; E, P, TX, S, C = {}, [], {}, [], []; part = 'head'
    def pick(v, s):  # 개역한글에서 따온 말: 절 번호와 ‘앞말 … 뒷말’ 또는 그대로. 비우면 절 전체
        vs = [int(x) for x in re.split('[–-]', v)]; full = ' '.join(han.get(x, '') for x in range(vs[0], vs[-1] + 1)); lab = f'{c}:{vs[0]}' + (f'–{vs[-1]}' if len(vs) > 1 else '')
        if not s: return lab, full.strip()
        a, dots, z = (x.strip() for x in s.partition('…'))
        at = [i for i, ch in enumerate(full) if re.match(r'\w', ch)]; loose = lambda x: re.sub(r'[\W_]', '', x).translate(str.maketrans('찌쌔찐찔', '지새진질'))  # 띄어쓰기와 옛 표기(할찌니라)는 가리지 않고 찾는다
        F, A, Z = loose(full), loose(a), loose(z); i = F.find(A)
        if i < 0 or not A: err.append(f'! {lab} 개역한글에 없는 말: {a[:40]} ⟶ {full[:120]}'); return lab, s
        if not dots: return lab, full[at[i]:at[i + len(A) - 1] + 1]
        j = F.find(Z, i + len(A))
        if j < 0 or not Z: err.append(f'! {lab} 개역한글에 없는 말: … {z[:40]} ⟶ {full[-120:]}'); return lab, s
        return lab, full[at[i]:at[j + len(Z) - 1] + 1]
    for n, l in enumerate(open(f'{REPO}/content/{b}/src/{c:02d}.txt', encoding='utf-8'), 1):
        l = l.rstrip()
        if not l: continue
        if l in ('= 번역', '= 장면'): part = l[2:]; continue
        if part == '번역':
            m = re.match(r'(\d+) (.+)', l)
            if not m: err.append(f'! {n}줄: 번역은 ‘절 글’ 꼴이어야 한다: {l[:50]}'); continue
            if int(m[1]) in TX: err.append(f'! {m[1]}절이 두 번')
            TX[int(m[1])] = m[2].strip(); continue
        if part == '장면':
            a = [x.strip() for x in l.lstrip('! ').split('|')]
            try:
                if l[0] == '!': k, g = a[2].split(); C.append((int(a[0]), a[1], k, int(g)))
                else: v, li, *bed = a[0].split(); S.append((int(v), li, ' '.join(bed), a[1]))
            except (IndexError, ValueError): err.append(f'! {n}줄: 장면 꼴이 아님: {l[:60]}')
            continue
        if l.startswith('# '):
            m = re.match(r'# (\d+)(?:[–-](\d+))? (.+)', l)
            if not m: err.append(f'! {n}줄: 요점 머리는 ‘# 1-6 제목’: {l[:50]}'); continue
            P.append(dict(a=int(m[1]), z=int(m[2] or m[1]), t=m[3].strip())); continue
        k, _, v = l.partition(' '); v = v.strip()
        if k == 'verse' or k == 'q':
            m = re.match(r'(\d+(?:[–-]\d+)?)\s*(?:\|\s*(.*))?$', v)
            if not m: err.append(f'! {n}줄: {k} 꼴이 아님: {l[:50]}'); continue
            lab, txt = pick(m[1], (m[2] or '').strip())
            if k == 'verse': E['verse'] = (txt, f'{ABBR[b]} {lab}')
            elif P: P[-1]['q'] = (lab, txt)
        elif k == 'mission':
            m = re.match(r'(scene|aloud) \| (.+)', v)
            if m: E['m'], E['mission'] = m[1], m[2]
            else: err.append(f'! {n}줄: mission scene | 글')
        elif k in ('title', 'fun', 'plot') and not P: E[k] = v
        elif k in ('d', 'me') and P: P[-1][k] = v
        elif k == 'pic' and P: P[-1]['pic'] = v  # 그림 찾을 낱말(앱에는 나오지 않는다. rijks.py가 이것으로 장마다 후보 시트를 미리 만든다)
        else: err.append(f'! {n}줄: 모르는 머리말 {k!r}')
    heb = lambda s: re.sub(r'⟦([^|⟧]+)\|(\d+:\d+)⟧', rf'⟦\1|{OSIS[b]} \2⟧', s)
    q1 = lambda s: s.replace('“', '‘').replace('”', '’')  # 요점과 줄거리의 인용은 모두 ‘ ’로
    for k in ('title', 'fun', 'plot', 'mission'): E[k] = q1(heb(E.get(k, '')))
    for p in P: p['t'] = q1(p['t']); p['d'] = q1(heb(p.get('d', ''))); p['me'] = q1(p.get('me', ''))
    return E, P, TX, S, C, err

# ── 살피기
VOWEL = set('2459')
def particles(t):  # 절 번호 뒤의 조사
    for m in re.finditer(r'(\d+):(\d+)(?:–(\d+))?(은|는|이|가|을|를|과|와)(?![가-힣])', t):
        v = (m[3] or m[2])[-1] in VOWEL
        if (m[4] in '는가를와') != v: yield m[0]
FAITH = re.compile('하나님|여호와|주님|믿음|신앙|기도|은혜|구원|예배|찬양|말씀|교회|성경|축복')
def look(b, c, E, P, TX, S, C, err):
    han, orig = verses(b, c), verses(b, c, 'orig'); raw = ' '.join(han.values()); full = norm(raw); last = max(han)
    for k in ('title', 'verse', 'fun', 'plot', 'mission'):
        if not E.get(k): err.append(f'! {k}가 없음')
    miss = [v for v in han if v not in TX]; more = [v for v in TX if v not in han]
    if miss or more: err.append(f'! 번역에 빠진 절 {miss} 없는 절 {more}')
    if list(TX) != sorted(TX): err.append('! 번역의 절 차례가 뒤섞임')
    n = 1
    for p in P:
        if p['a'] != n: err.append(f'! 요점이 {n}절에서 시작하지 않음: {p["a"]}-{p["z"]} {p["t"]}')
        n = p['z'] + 1
        for k in ('q', 'd', 'me'):
            if not p.get(k): err.append(f'! {p["t"]}: {k}가 없음')
        body = ''.join(TX.get(v, '') for v in range(p['a'], p['z'] + 1))
        if body.count('“') != body.count('”') or body.count('‘') != body.count('’'): err.append(f'! {p["a"]}-{p["z"]} 번역의 따옴표 짝이 맞지 않음: “{body.count("“")} ”{body.count("”")} ‘{body.count("‘")} ’{body.count("’")} (요점이 끝날 때 닫고 다음 요점에서 다시 연다)')
        if len(p.get('d', '')) > 190: err.append(f'! {p["t"]}: d가 {len(p["d"])}자(190자까지)')
        if not p.get('me', '?').endswith('?'): err.append(f'! {p["t"]}: me는 물음으로 끝맺는다')
        if FAITH.search(re.sub('‘[^’]*’', '', p.get('me', ''))): err.append(f'? {p["t"]}: me는 믿지 않는 사람도 답할 수 있게: {p["me"][:80]}')
        if E.get('verse') and p.get('q') and p['q'][0] == E['verse'][1].split()[-1]: err.append(f'! {p["t"]}: q가 핵심 구절과 같은 절')
        if len(p.get('q', ('', ''))[1]) > 130: err.append(f'? {p["t"]}: q가 {len(p["q"][1])}자. ‘앞말 … 뒷말’로 줄인다')
    if P and n != last + 1: err.append(f'! 요점이 {n - 1}절에서 끝남(끝 절 {last})')
    if not 1 <= len(P) <= 7: err.append(f'! 요점 {len(P)}개')
    for w, t in [('fun', E.get('fun', '')), ('plot', E.get('plot', '')), ('mission', E.get('mission', ''))] + [(p['t'], p.get(k, '')) for p in P for k in ('d', 'me')]:
        for q in re.findall(r'‘([^’]+)’(?!\(⟦)', t):
            if len(norm(q)) > 3 and norm(q) not in full and norm(q) not in norm(' '.join(TX.values())): err.append(f'? {w}: ‘{q[:50]}’는 이 장의 본문에 없는 말(뜻풀이면 그대로 둔다)')
        for h in re.finditer(r'⟦([^|⟧]+)\|\w+ (\d+):(\d+)⟧', t):
            o = bible(b)['orig'].get(f'{h[2]}:{h[3]}', '')
            if cons(h[1]) not in cons(o): err.append(f'! {w}: 히브리어 {h[1]}가 {h[2]}:{h[3]}에 없음')
        for x in particles(t): err.append(f'! {w}: 조사 {x}')
    for v, t in TX.items():
        o, k = orig.get(v, ''), han.get(v, ''); yh = sum('יהוה' in cons(w) for w in re.split(r'[\s־׀]+', o))
        if yh and '여호와' not in t and '할렐루야' not in t: err.append(f'! {v}절: 히브리어에 하나님 이름(יהוה)이 있는데 번역에 ‘여호와’가 없음')
        if '여호와' in t and not yh and '여호와' not in k: err.append(f'? {v}절: 히브리어에 이름이 없는데 ‘여호와’라 함: {t[:70]}')
        if '주님' in t and not re.search('אדנ', cons(o)) and not re.search(r'(?<![가-힣])주(?![가-힣])|주[께의를는여와]|주님', k): err.append(f'? {v}절: ‘주님’은 하나님께 직접 말할 때나 아도나이에만: {t[:70]}')
        a, z = nums(k), nums(t)
        for x, s in a.items():
            if s and x not in z and s.replace(' ', '') not in t.replace(' ', '') and not re.search(rf'(?<!\d){x}(?!\d)', t): err.append(f'? {v}절: 개역한글의 수 ‘{s}’가 번역에 안 보임')
        if re.search(r'\d', t): err.append(f'? {v}절: 수는 우리말로 적는다: {re.search(r".{0,12}[0-9]+.{0,8}", t)[0]}')
        if '…' in t or '⟦' in t: err.append(f'! {v}절: 번역에 쓰지 않는 부호')
    if b not in POEM:
        t = ' '.join(TX.values()); t = re.sub(r'“[^”]*”', '“”', t)
        bad = [s.strip() for s in re.findall(r'[^.?!“”]+[.?!]', t) if not re.search(r'(니다|니까|시오|소서|아멘|셀라\)?|할렐루야)[)’”]*[.?!]$', s.strip()) and re.search('[가-힣]', s)]
        for s in bad[:6]: err.append(f'? 따옴표 밖은 ~습니다: {s[:70]}')
    long = [(v, len(s)) for v, t in TX.items() for s in re.split(r'(?<=[.?!])["”’]* ', t) if len(s) > 150]
    if long: err.append(f'? 한 문장이 너무 길다(150자 넘음): {long[:6]}')
    if not S or S[0][0] != 1: err.append('! 장면은 1절부터')
    pv = 0; whole = norm(''.join(TX.values()))
    for v, li, bed, x in S:
        if v not in TX: err.append(f'! 장면: 없는 절 {v}'); continue
        if v <= pv: err.append(f'! 장면: 차례 {v}')
        pv = v
        if li not in LIGHT: err.append(f'! 장면 {v}: 빛 이름 {li}')
        if len(x) > 26: err.append(f'! 장면 {v}: 감각 한 줄이 {len(x)}자(26자까지): {x}')
        for w in re.findall('“([^”]*)”', x):
            if norm(w) not in whole: err.append(f'! 장면 {v}: “{w}”가 번역과 다름')
        try: B, o = scene_opt.bed(bed)
        except AssertionError as e: err.append(f'! 장면 {v}: {e}'); continue
        for q in B:
            if q[0] not in SND or not SND[q[0]]['loop']: err.append(f'! 장면 {v}: 이어지는 소리가 아님 {q[0]}')
        for q in o.get('x', []):
            if q[0] not in SND or SND[q[0]]['loop']: err.append(f'! 장면 {v}: 드문드문 소리가 아님 {q[0]}')
            if q[1] < 4 or not -26 <= q[2] <= -8: err.append(f'! 장면 {v}: 드문드문 소리의 때(4초 넘게)·크기(-26…-8) {q}')
        if sum(q[1] for q in B) > (3.1 if li == 'storm' else 1.75) or len(B) > 4: err.append(f'! 장면 {v}: 배경이 많다 {bed}')
    for i, (v, li, bed, x) in enumerate(S):  # 빛과 감각 줄이 그 절들의 글과 맞는지(12/29 살피기에서 가장 많이 나온 잘못)
        z = S[i + 1][0] if i + 1 < len(S) else max(TX) + 1; cov = ' '.join(t for k, t in TX.items() if v <= k < z)
        if li in TIME and not re.search(TIME[li], ' '.join(t for k, t in TX.items() if v - 7 <= k < z)): err.append(f'? 장면 {v}: {v}–{z - 1}절과 앞의 일곱 절에 때나 자리를 말하는 글이 없는데 빛이 {li}(때를 말하지 않으면 day)')
        no = [w for w in re.findall('[가-힣]{2,}', re.sub('“[^”]*”', '', x)) if (ord(w[-1]) - 0xAC00) % 28 not in (4, 20) and w[-1] not in '고며서어아게지면채려여듯러' and w[:2] not in cov and not any(w.startswith(o) for o in OKW)]  # 움직임말(…ㄴ, …고)은 꼴이 바뀌어 견줄 수 없으므로 이름말만 본다
        if no: err.append(f'? 장면 {v}: {v}–{z - 1}절의 번역에 없는 말 {" ".join(no)} ⟵ {x}')
    for v, t in TX.items():  # 귀로 들으면 다른 말이 되거나 규칙과 다른 꼴
        for pat, why in EAR:
            m = re.search(pat, t)
            if m: err.append(f'? {v}절: {why}: {t[max(0, m.start() - 14):m.end() + 14]}')
    for v, w, k, g in C:
        if v not in TX: err.append(f'! 소리: 없는 절 {v}'); continue
        if w.rstrip('>') not in TX[v]: err.append(f'! 소리 {v}: 낱말 ‘{w}’이 번역에 없음 ⟶ {TX[v][:140]}')
        if k not in SND or SND[k]['loop']: err.append(f'! 소리 {v}: 한 번 나는 소리가 아님 {k}')
        if not -26 <= g <= -6: err.append(f'! 소리 {v}: 크기 {g}(-6…-26)')
    return err

# ── 엮기
def pics(b, c):  # NN.pic: ‘요점 번호 | 그림 파일 | 소장품 번호 | 캡션 | 설명’
    f = f'{REPO}/content/{b}/src/{c:02d}.pic'; out = {}
    for l in open(f, encoding='utf-8') if os.path.exists(f) else []:
        if l.strip(): i, img, no, cap, alt = (x.strip() for x in l.split('|')); out[int(i)] = (img, no, cap, alt)
    return out
def look_pics(b, c, P):  # 그림 줄: 파일·번호·캡션의 꼴과 인용, 다른 곳에 이미 쓴 작품인지
    err = []; h = verses(b, c); G = pics(b, c); used = {}
    for f in glob.glob(f'{REPO}/content/*/ch*.py') + glob.glob(f'{REPO}/content/*/plate.txt'):
        if f != f'{REPO}/content/{b}/ch{c:02d}.py':
            for no in re.findall(r'collection/([^"\s]+)|\| ([A-Z]{2}-[A-Z0-9][^ |]*) \|', open(f, encoding='utf-8').read()): used[no[0] or no[1]] = os.path.relpath(f, REPO)
    for i, (img, no, cap, alt) in G.items():
        t = f'그림 {i}'
        if not 1 <= i <= len(P): err.append(f'! {t}: 없는 요점'); continue
        if not os.path.exists(f'{REPO}/{img}'): err.append(f'! {t}: 파일 없음 {img}')
        if not re.fullmatch(rf'images/{b}/{c:02d}-{i}\.webp', img): err.append(f'! {t}: 파일 이름은 images/{b}/{c:02d}-{i}.webp')
        if no in used: err.append(f'! {t}: {no}는 이미 {used[no]}에 쓴 작품')
        m = re.fullmatch(r'([^〈]+), 〈[^〉]+〉\([^)]+\)\. (.+[다요])\. (\d+):(\d+)(은|는) ‘([^’]+)’(이라고|라고|고) 합니다\.', cap)
        if not m: err.append(f'! {t}: 캡션의 꼴 ‘만든 이, 〈이름〉(때, 기법). 보이는 것. {c}:절은 ‘인용’이라고 합니다.’ ⟶ {cap[:80]}'); continue
        if '. ' in m[1]: err.append(f'! {t}: 만든 이에 마침표와 빈칸이 있음')
        v = int(m[4])
        if int(m[3]) != c or v not in h: err.append(f'! {t}: 없는 절 {m[3]}:{v}')
        elif norm(m[6]) not in norm(h[v]): err.append(f'! {t}: 인용이 개역한글 {c}:{v}와 다름 ‘{m[6]}’')
        elif not P[i - 1]['a'] <= v <= P[i - 1]['z']: err.append(f'? {t}: {c}:{v}는 이 요점의 절이 아님')
        if not 12 <= len(alt) <= 70: err.append(f'! {t}: 설명(alt)의 길이 {len(alt)}')
    if len({x[1] for x in G.values()}) < len(G): err.append('! 그림: 같은 작품을 두 번 씀')
    return err
def write(b, c, E, P, TX):
    q = lambda s: json.dumps(s, ensure_ascii=False); G = pics(b, c); L = [f'# content/{b}/src/{c:02d}.txt(글)와 {c:02d}.pic(그림)에서 tools/gospels/draft.py가 만든다. 고칠 때는 그 파일을 고친다']
    L += ['EP = dict('] + [f'  {k}={q(E[k])},' if k != 'verse' else f'  verse=({q(E[k][0])}, {q(E[k][1])}),' for k in ('title', 'verse', 'fun', 'plot', 'm', 'mission')] + [')', 'PTS = [']
    for i, p in enumerate(P, 1):
        r = f'{c}:{p["a"]}' + (f'–{p["z"]}' if p['z'] != p['a'] else ''); x = f'  dict(r={q(r)}, t={q(p["t"])}, q=({q(p["q"][0])}, {q(p["q"][1])}),\n       d={q(p["d"])},\n       me={q(p["me"])}'
        if i in G: img, no, cap, alt = G[i]; x += f',\n       img={q(img)}, cap={q(cap)},\n       alt={q(alt)}, credit=({q(RIJKS + no)}, "퍼블릭 도메인(레이크스미술관, CC0)")'
        L.append(x + '),')
    L += [']', 'TX = {'] + [f'  "{c}:{v}": {q(t)},' for v, t in sorted(TX.items())] + ['}', '']
    open(f'{REPO}/content/{b}/ch{c:02d}.py', 'w', encoding='utf-8').write('\n'.join(L))
def scenes(b):  # content/<책>/scene.py가 부른다
    S, C = {}, {}
    for f in sorted(glob.glob(f'{REPO}/content/{b}/src/[0-9]*.txt')):
        c = int(re.search(r'(\d+)\.txt$', f)[1]); _, _, _, s, k, _ = read(b, c)
        S[c], C[c] = [(f'{c}:{v}', li, bed, x) for v, li, bed, x in s], [(f'{c}:{v}', w, n, g) for v, w, n, g in k]
    return S, C

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'show':
        for c in map(int, a[2:]):
            h, o = verses(a[1], c), verses(a[1], c, 'orig'); print(f'## {a[1]} {c}장 {max(h)}절'); [print(f'{v} {h[v]}\n  {o.get(v, "(히브리어 사본에 없음)")}') for v in sorted(h)]
        sys.exit()
    if a[0] == 'review':  # 살필 때 볼 것: 절마다 히브리어 · 개역한글 · 쉬운 번역, 그 아래 요점과 장면
        for c in map(int, a[2:]):
            h, o = verses(a[1], c), verses(a[1], c, 'orig'); E, P, TX, S, C, err = read(a[1], c); print(f'## {a[1]} {c}장 “{E.get("title")}”')
            for v in sorted(h): print(f'{v} {o.get(v, "(히브리어 사본에 없음)")}\n  [개역] {h[v]}\n  [번역] {TX.get(v, "(없음)")}')
            print('-- 요점\n핵심 구절', *E.get('verse', ('', ''))[::-1]); [print(k, E.get(k)) for k in ('fun', 'plot', 'mission')]
            for p in P: print(f'# {p["a"]}-{p["z"]} {p["t"]}\n  q {" ".join(p.get("q", ("", "")))}\n  d {p.get("d")}\n  me {p.get("me")}')
            print('-- 장면'); [print(f'{v} {li} {bed} | {x}') for v, li, bed, x in S]; [print(f'! {v} | {w} | {k} {g}') for v, w, k, g in C]; [print('  ', x) for x in err]
        sys.exit()
    b = a[0]; bad = 0; os.makedirs(f'{REPO}/content/{b}/src', exist_ok=True)
    if not os.path.exists(f'{REPO}/content/{b}/scene.py'): open(f'{REPO}/content/{b}/scene.py', 'w', encoding='utf-8').write(f'# 장면 연출은 content/{b}/src/NN.txt의 ‘= 장면’에 적는다(소리·빛·감각 한 줄. 원칙은 docs/OT-GUIDE.md)\nimport draft\nS, C = draft.scenes("{b}")\n')
    for c in [int(x) for x in a[1:]] or sorted(int(re.search(r'(\d+)\.txt$', f)[1]) for f in glob.glob(f'{REPO}/content/{b}/src/[0-9]*.txt')):
        E, P, TX, S, C, err = read(b, c); look(b, c, E, P, TX, S, C, err); err += look_pics(b, c, P); hard = [x for x in err if x[0] == '!']; bad += len(hard)
        if all(E.get(k) for k in ('title', 'verse', 'fun', 'plot', 'm', 'mission')) and P and all(p.get(k) for p in P for k in ('q', 'd', 'me')): write(b, c, E, P, TX)
        print(f'{b} {c}장 요점 {len(P)} 절 {len(TX)} 장면 {len(S)} 소리 {len(C)} | 틀린 곳 {len(hard)} 살필 곳 {len(err) - len(hard)}'); [print('  ', x) for x in err]
    print('틀린 곳 모두', bad)
