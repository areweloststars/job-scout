# content/{책}/chNN.py → data/{책}/NN.js(장별 데이터)와 data/meta.js(책 목록), data/credits.js(그림 출처)
import gloss, scene_opt, runpy, glob, html, importlib.util, json, os, re, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from books import BOOKS, NAMES
from urllib.parse import quote
# 아티팩트 assets에 올린 그림(12/07부터 새 장 그림. 아티팩트는 버전당 파일 511개까지라): {저장소의 그림 경로: 아티팩트의 /_blob/… 주소}.
# 장 데이터에는 저장소 경로(img)와 함께 ia로 넣고, 페이지는 아티팩트에서 ia를, 내려받은 파일(file://)에서는 img를 쓴다
ASSETS = json.load(open(f'{HERE}/assets.json', encoding='utf-8')) if os.path.exists(f'{HERE}/assets.json') else {}
# 본문 링크는 인용과 같은 개역한글판(저작권 만료)으로, 한국어 위키문헌의 장 제목으로 바로 간다
def han_url(bid, c, v=None): return f'https://ko.wikisource.org/wiki/{quote("개역한글판")}/{quote(NAMES[bid])}#{quote(f"{c}장")}'

def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def mark(s):  # ⟪헬라어⟫, ⟦히브리어|출처⟧ 표시를 글꼴 태그로
    s = re.sub(r'⟪([^⟫]+)⟫', r'<span class="gk" lang="grc">\1</span>', s)
    return re.sub(r'⟦([^|⟧]+)\|[^⟧]+⟧', r'<span class="he" lang="he" dir="rtl">\1</span>', s)

def ref_label(name, r, unit='장'):  # "6:1–6" → "마가복음 6장 1–6절", 시편은 "시편 51편 1–2절"
    m = re.match(r'^(\d+):(\d+)–(\d+):(\d+)$', r)
    if m: return f'{name} {m[1]}{unit} {m[2]}절–{m[3]}{unit} {m[4]}절', int(m[1]), int(m[2])
    c, rest = r.split(':', 1)
    return f"{name} {c}{unit} {'절, '.join(x.strip() for x in rest.split(','))}절", int(c), int(re.match(r'\d+', rest)[0])

def segs(r, lastv):  # 범위 → [(장, [절...])]
    m = re.match(r'^(\d+):(\d+)–(\d+):(\d+)$', r)
    if m:
        c1, v1, c2, v2 = map(int, m.groups())
        return [(c1, list(range(v1, lastv[c1] + 1))), (c2, list(range(1, v2 + 1)))]
    c, rest = r.split(':', 1); out = []
    for part in rest.split(','):
        a, _, b = part.strip().partition('–'); out.append((int(c), list(range(int(a), int(b or a) + 1))))
    return out

def passage(r, tx, lastv, per_verse=False):  # per_verse: 잠언·시편은 절마다 새 줄에서 시작(사용자 요청)
    parts, miss, S = [], [], segs(r, lastv)
    for i, (c, vs) in enumerate(S):
        chunk = []
        if vs and vs[0] == 1 and f'{c}:0' in tx:  # 시편 표제: 1절 앞에 절 번호 없이
            chunk.append(f'<span class="ps-t">{tx[f"{c}:0"]}</span>')
        for v in vs:
            t = tx.get(f'{c}:{v}')
            if t is None: miss.append(f'{c}:{v}'); continue
            chunk.append(f'<sup>{v}</sup>' + re.sub(r'〔(.+?)〕', r'<span class="tn">〔\1〕</span>', t))
        lead = '' if i == 0 else (f'<span class="ch">{c}장</span>' if c != S[i - 1][0] else '<span class="ch">⋯</span>')
        if per_verse and chunk: parts.append(f'<p>{lead}{chunk[0]}</p>' + ''.join(f'<p>{x}</p>' for x in chunk[1:]))
        else: parts.append(f'<p>{lead}{" ".join(chunk)}</p>')
    if miss: parts.append(f'<p class="tn">※ {", ".join(miss)}절은 가장 오래된 사본들에 없어서 싣지 않았습니다.</p>')
    return ''.join(parts), miss

def spoken(t):  # 읽는 데 걸리는 때의 어림(초). 네 복음서를 읽은 소희의 빠르기: (글자 + 어절 × .45) × 0.194초
    t = re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="(tn|ch)">.*?</span>|<sup>.*?</sup>', ' ', t)); return round((len(re.findall('[가-힣]', t)) + .45 * len(t.split())) * .194)

def build_book(b, warn):
    files = sorted(glob.glob(f'{REPO}/content/{b["id"]}/ch*.py'))
    mods = {int(re.search(r'ch(\d+)\.py$', f)[1]): load(f) for f in files}
    tx = {}; [tx.update(m.TX) for m in mods.values()]
    lastv = {}
    for k in tx: c, v = map(int, k.split(':')); lastv[c] = max(lastv.get(c, 0), v)
    unit = b.get('unit', '장'); bundle = []
    os.makedirs(f'{REPO}/data/{b["id"]}', exist_ok=True); credits = []; titles = {}; covered = set(); secs = {}
    for n, m in sorted(mods.items()):
        e = m.EP; pts = []; *D, fun, plot = gloss.add([p['d'] for p in m.PTS] + [e['fun'], e['plot']], b['id'])  # 어려운 말의 짧은 풀이(12/29). 끄려면 gloss.add(…)를 그 안의 목록으로 바꾼다
        for p, d in zip(m.PTS, D):
            lab, c, v = ref_label(b['name'], p['r'], unit)
            links = [{'t': lab, 'u': han_url(b['id'], c, v)}]
            if p.get('also'):
                ob, oc, ov, ol = p['also']; links.append({'t': f'그림 속 장면: {NAMES[ob]} {ol}', 'u': han_url(ob, oc, ov)})
            bt, miss = passage(p['r'], tx, lastv, b.get('lines', False))
            for sc, vs in segs(p['r'], lastv): covered.update(f'{sc}:{x}' for x in vs)
            rec = {'r': p['r'], 't': p['t'], 'd': mark(d), 'me': p['me']}
            if p.get('q'): rec['q'] = list(p['q'])
            if p.get('img'):
                w, h = Image.open(f'{REPO}/{p["img"]}').size; cm = re.search(r'〈([^〉]+)〉', p['cap'])
                rec.update(img=p['img'], iw=w, ih=h, cap=p['cap'], alt=p.get('alt') or (cm[1] if cm else p['cap'].split('.')[0]))
                if p['img'] in ASSETS: rec['ia'] = ASSETS[p['img']]
                if p.get('credit'):
                    u, lic = p['credit']
                    credits.append(f'<li>{html.escape(p["cap"].split(". ")[0].rstrip("."))} · <a href="{html.escape(u)}" target="_blank" rel="noopener">출처</a> · {html.escape(lic)}</li>')
            rec['links'] = links; rec['bt'] = bt; pts.append(rec)
            if not re.search(r'\?( \([^()]*절\))?$', p['me']): warn.append(f'{b["id"]} {p["r"]}: 나에게가 질문이 아님')
        ep = {'n': n, 'v': lastv.get(n, 0), 'title': e['title'], 'verse': list(e['verse']), 'fun': mark(fun)}
        ep['plot'] = mark(plot)  # 줄거리: 10/28부터 모든 장이 예전 ‘저자의 의도’ 칸 대신 쓴다
        ep.update(m=e['m'], mission=mark(e['mission']), points=pts)
        call = f'gospelChapter({json.dumps(b["id"])}, {n}, ' + json.dumps(ep, ensure_ascii=False, indent=0) + ');\n'
        if b.get('bundle'): bundle.append(call)
        else: open(f'{REPO}/data/{b["id"]}/{n:02d}.js', 'w', encoding='utf-8').write(f'// {b["name"]} {n}{unit}. tools/gospels/build.py가 content/{b["id"]}/ch{n:02d}.py에서 만듭니다.\n' + call)
        titles[n] = e['title']; secs[n] = spoken(e['title'] + ' ' + ' '.join(p['bt'] for p in pts))
    if b.get('bundle'):  # 장이 많은 책은 한 파일에(아티팩트 파일 수 한도 511 때문). 예전 장 파일은 지운다
        open(f'{REPO}/data/{b["id"]}/all.js', 'w', encoding='utf-8').write(f'// {b["name"]} 모든 {unit}. tools/gospels/build.py가 content/{b["id"]}/에서 만듭니다.\n' + ''.join(bundle))
        for old in glob.glob(f'{REPO}/data/{b["id"]}/[0-9][0-9].js'): os.remove(old)
    gap = [k for k in tx if k not in covered and not k.endswith(':0')]  # :0은 시편 표제
    if gap: warn.append(f'{b["id"]}: 요점이 덮지 않는 절 {gap}')
    return titles, credits, secs, len([k for k in tx if not k.endswith(':0')])  # 시편 표제(:0)는 절로 세지 않는다

warn, books, credits, total, SOUNDS, FOLDS = [], [], [], {}, set(), {}
BIBLE = 'mat mrk luk jhn act rom 1co 2co gal eph php col 1th 2th 1ti 2ti tit phm heb jas 1pe 2pe 1jn 2jn 3jn jud rev gen exo lev num deu jos jdg rut 1sa 2sa 1ki 2ki 1ch 2ch ezr neh est job psa pro ecc sng isa jer lam ezk dan hos jol amo oba jnh mic nam hab zep hag zec mal'.split()  # 출처를 놓는 차례(화면의 책 단추와 같다)
for b in BOOKS:
    titles, cr, secs, nv = build_book(b, warn); credits = list(cr); total[b['id']] = (len(titles), nv)
    meta = {k: b[k] for k in ('id', 'name', 'author', 'kicker', 'chapters', 'abbr')}
    meta.update({k: b[k] for k in ('klang', 'src_lang', 'src_text', 'wide', 'half', 'lede', 'unit', 'lines', 'bundle', 'only_ready') if k in b})  # 잠언·시편: 히브리어 표제, WLC, 단추 모양, 편, 절마다 줄, 한 파일, 준비된 편만
    if b['plate']:
        w, h = Image.open(f'{REPO}/{b["plate"]["img"]}').size; meta['plate'] = {k: v for k, v in b['plate'].items() if k != 'credit'} | {'w': w, 'h': h}
        if b['plate']['img'] in ASSETS: meta['plate']['ia'] = ASSETS[b['plate']['img']]
        if b['plate'].get('credit'):  # 속표지 그림 출처(잠언 도레 판화처럼 위키미디어에서 가져온 것)
            u, lic = b['plate']['credit']; credits.append(f'<li>{html.escape(b["plate"]["cap"].split(". ")[0].rstrip("."))} · <a href="{html.escape(u)}" target="_blank" rel="noopener">출처</a> · {html.escape(lic)}</li>')
    FOLDS[b['id']] = f'<li><details><summary>{b["name"]}</summary><ul>{"".join(credits)}</ul></details></li>'  # 책마다 접어 둔다(12/31: 3,667줄을 한꺼번에 펼치면 화면 300개 길이라 휴대폰이 4초 멈췄고, 찾을 수도 없었다)
    vp = f'{REPO}/content/{b["id"]}/voice.json'  # 듣기(12/22): 장마다 줄과 어절 시각(tools/voice/mix.py가 만든다). 소리는 아티팩트의 voice/책-장.mp3
    if os.path.exists(vp):
        raw = open(vp, encoding='utf-8').read().strip(); meta['voice'] = {n: round(v['d'] / 1000) for n, v in json.loads(raw).items()}
        open(f'{REPO}/data/{b["id"]}/voice.js', 'w', encoding='utf-8').write(f'// {b["name"]} 듣기: 장마다 읽는 줄과 어절 시각(ms). tools/gospels/build.py가 content/{b["id"]}/voice.json에서 만듭니다.\ngospelVoice("{b["id"]}", {raw});\n')
        meta['sound'] = 1  # 소희의 소리 파일이 있는 책. 나머지 책은 클로드 목소리로만 듣고, 시각은 화면의 본문에서 그 자리에서 셈한다(template.html의 reckon)
        cp = f'{REPO}/content/{b["id"]}/cast.json'  # 영화처럼: 등장인물마다 다른 목소리(tools/voice/cast/mix.py가 만든다). 줄과 어절은 voice.json과 같고 때만 다르다. 소리는 아티팩트 assets에 있고 그 자리는 cast_assets.json에 적는다(크기 때문에 버전의 파일로 두지 않는다). CAST=local로 만들면 시험용으로 voice/책c-장.mp4를 튼다
        reel = json.load(open(f'{HERE}/cast_assets.json', encoding='utf-8')).get(b['id'], {}) if os.environ.get('CAST') != 'local' else {str(n): f'voice/{b["id"]}c-{n:02d}.mp4' for n in range(1, len(meta["voice"]) + 1)}
        if os.path.exists(cp) and len(reel) == len(meta["voice"]):
            raw = open(cp, encoding='utf-8').read().strip(); D = json.loads(raw); V = json.load(open(vp, encoding='utf-8')); meta['cast'] = {n: round(v['d'] / 1000) for n, v in D.items()}
            for n in V: assert [len(x[2]) for x in V[n]['L']] == [len(t) for t in D[n]['T']], f'{cp}: {n}장의 어절 수가 voice.json과 다름'
            open(f'{REPO}/data/{b["id"]}/cast.js', 'w', encoding='utf-8').write(f'// {b["name"]} 듣기 ‘영화처럼’: 장마다 줄의 어절 시각(ms). tools/gospels/build.py가 content/{b["id"]}/cast.json에서 만듭니다.\ngospelCast("{b["id"]}", {raw}, {json.dumps(reel, separators=(",", ":"))});\n')
    else: meta['voice'] = secs  # 단추의 ‘약 몇 분’에 쓰는 어림(초)
    sp = f'{REPO}/content/{b["id"]}/scene.py'  # 장면 연출(12/24): 절마다 배경 소리·빛·감각 한 줄. 소리는 아티팩트의 sound/이름.mp3
    if os.path.exists(sp):
        m = runpy.run_path(sp); SND = json.load(open(f'{REPO}/tools/sound/sounds.json', encoding='utf-8')); used = set()
        def bed(q):
            B, o = scene_opt.bed(q)
            for x in B: assert SND[x[0]]['loop'], f'{sp}: 이어지는 소리가 아님 {x}'; used.add(x[0])
            for x in o.get('x', []): assert not SND[x[0]]['loop'], f'{sp}: 한 번 나는 소리가 아님 {x}'; used.add(x[0])
            return B, o
        def row(v, l, q, t): B, o = bed(q); return [v, l, B, t] + ([o] if o else [])
        def cue(c): assert c[2][0] == '=' or not SND[c[2]]['loop'], f'{sp}: 한 번 나는 소리가 아님 {c}'; used.add(c[2]); return list(c[:4]) + ([scene_opt.opt(c[4])] if len(c) > 4 else [])
        def turn(L):  # 옷자락 소리는 자주 나므로 셋을 돌려 쓴다
            R = [c for c in L if c[2] == 'robe']
            for i, c in enumerate(R): c[2] = ('robe', 'robe2', 'robe3')[i % 3]; used.add(c[2])
            return L
        X = {ch: {'s': [row(*x) for x in m['S'][ch]], 'c': turn([cue(c) for c in m['C'].get(ch, [])])} | ({'b': [list(x) for x in m['B'][ch]]} if m.get('B', {}).get(ch) else {}) for ch in m['S']}
        cp = f'{REPO}/content/{b["id"]}/cast.py'  # 배역표(12/24): 화면 차례의 따옴표마다 누가 어떤 마음으로 말하는지. w: ['이름|마음' 또는 0…], h: 작은따옴표 안의 속말 {절: '이름|마음'}
        if os.path.exists(cp):
            c = runpy.run_path(cp); tag = lambda s: 0 if s == '-' else (lambda a, l: f"{c['WHO'][a[0]][0]}|{l or c['MIND'][a[1]][0]}")(s.split('/')[0].split(), s.partition('/')[2])
            for ch in X: X[ch]['w'] = [tag(q) for q in c['CAST'][ch]]; h = {v: tag(q) for v, q in c['THINK'].items() if v.split(':')[0] == str(ch)}; X[ch] |= {'h': h} if h else {}
        X['loop'] = {k: SND[k]['loop'] for k in sorted(used) if k in SND and SND[k]['loop']}
        open(f'{REPO}/data/{b["id"]}/scene.js', 'w', encoding='utf-8').write(f'// {b["name"]} 듣기의 장면 연출: s [절, 빛, 이어지는 소리와 크기, 감각 한 줄], c [절, 낱말, 한 번 나는 소리, dB]. tools/gospels/build.py가 content/{b["id"]}/scene.py에서 만듭니다.\ngospelScene("{b["id"]}", {json.dumps(X, ensure_ascii=False, separators=(",", ":"))});\n'); meta['stage'] = 1; SOUNDS |= used
    meta['why'] = [list(x) for x in b['why']]; meta['titles'] = titles; books.append(meta)
js = '// 책 목록과 장 제목. tools/gospels/build.py가 만듭니다.\nconst META = ' + json.dumps({'books': books}, ensure_ascii=False, indent=0) + ';\n'
open(f'{REPO}/data/meta.js', 'w', encoding='utf-8').write(js)
# 그림 출처(수천 줄, 580KB)는 맨 아래 ‘그 밖의 그림 출처’를 펼칠 때만 불러온다(12/30: 처음 여는 것이 느려지지 않게)
open(f'{REPO}/data/credits.js', 'w', encoding='utf-8').write('// 그림 출처. tools/gospels/build.py가 만듭니다.\ngospelCredits(' + json.dumps(''.join(FOLDS[k] for k in sorted(FOLDS, key=BIBLE.index)), ensure_ascii=False) + ');\n')
for k in sorted(SOUNDS):
    if k[0] != '=' and not os.path.exists(f'{REPO}/sound/{k}.mp3'): warn.append(f'소리 없음 sound/{k}.mp3')
print('built', {k: f'{c}장 {v}절' for k, (c, v) in total.items()}, '| meta.js', len(js))
for w in warn: print('WARN', w)
