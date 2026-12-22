# content/{책}/chNN.py → data/{책}/NN.js(장별 데이터)와 data/meta.js(책 목록, 그림 출처)
import glob, html, importlib.util, json, os, re, sys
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

# 움직이는 그림(12/22, 마가복음): content/책/motion.py의 카메라·효과와 motion/maps.json의 지도 판을 장 데이터에 넣는다
MAPS = json.load(open(f'{HERE}/motion/maps.json', encoding='utf-8')) if os.path.exists(f'{HERE}/motion/maps.json') else {}
def motion_of(bid):
    f = f'{REPO}/content/{bid}/motion.py'
    if not os.path.exists(f): return None
    sys.path.insert(0, f'{HERE}/motion'); from caps import captions, same
    return load(f).MV, json.load(open(f'{HERE}/motion/inner-{bid}.json')), captions, same
def motion_rec(MO, bid, n, i, p, warn):
    MV, IN, captions, same = MO; k = f'{n}-{i}'; J = MAPS.get(f'{bid}-{n}')
    if k not in MV or not J or k not in J['cells'] or not p.get('img'): return None
    v = MV[k]; c = v.get('c') or captions(p['d'], v.get('b', ())); d, m = J['cells'][k]
    if any(len(x) > 38 for x in c): warn.append(f'{bid} {k}: 자막이 38자를 넘음 {[x for x in c if len(x) > 38]}')
    if v.get('c') and not same(c, p['d']): warn.append(f'{bid} {k}: 손으로 나눈 자막이 요점 해설과 다름')
    if any(not (0 <= a <= len(c) and 0 <= x <= 1 and 0 <= y <= 1 and .9 <= z <= 3) for a, x, y, z in v['k']) or [a[0] for a in v['k']] != sorted(a[0] for a in v['k']): warn.append(f'{bid} {k}: 카메라 자리 확인')
    r = {'a': IN[k], 'c': c, 'k': [list(x) for x in v['k']], 'fx': v.get('fx', {}), 'i': d, 'j': m}
    if 'p' in v: r['p'] = v['p']
    return r

def build_book(b, warn):
    files = sorted(glob.glob(f'{REPO}/content/{b["id"]}/ch*.py'))
    mods = {int(re.search(r'ch(\d+)\.py$', f)[1]): load(f) for f in files}
    tx = {}; [tx.update(m.TX) for m in mods.values()]
    lastv = {}
    for k in tx: c, v = map(int, k.split(':')); lastv[c] = max(lastv.get(c, 0), v)
    unit = b.get('unit', '장'); bundle = []
    os.makedirs(f'{REPO}/data/{b["id"]}', exist_ok=True); credits = []; titles = {}; covered = set()
    MO = motion_of(b['id'])
    for n, m in sorted(mods.items()):
        e = m.EP; pts = []
        for pi, p in enumerate(m.PTS, 1):
            lab, c, v = ref_label(b['name'], p['r'], unit)
            links = [{'t': lab, 'u': han_url(b['id'], c, v)}]
            if p.get('also'):
                ob, oc, ov, ol = p['also']; links.append({'t': f'그림 속 장면: {NAMES[ob]} {ol}', 'u': han_url(ob, oc, ov)})
            bt, miss = passage(p['r'], tx, lastv, b.get('lines', False))
            for sc, vs in segs(p['r'], lastv): covered.update(f'{sc}:{x}' for x in vs)
            rec = {'r': p['r'], 't': p['t'], 'd': mark(p['d']), 'me': p['me']}
            if p.get('q'): rec['q'] = list(p['q'])
            if p.get('img'):
                w, h = Image.open(f'{REPO}/{p["img"]}').size; cm = re.search(r'〈([^〉]+)〉', p['cap'])
                rec.update(img=p['img'], iw=w, ih=h, cap=p['cap'], alt=p.get('alt') or (cm[1] if cm else p['cap'].split('.')[0]))
                if p['img'] in ASSETS: rec['ia'] = ASSETS[p['img']]
                mv = motion_rec(MO, b['id'], n, pi, p, warn) if MO else None
                if mv: rec['mv'] = mv
                if p.get('credit'):
                    u, lic = p['credit']
                    credits.append(f'<li>{html.escape(p["cap"].split(". ")[0].rstrip("."))} · <a href="{html.escape(u)}" target="_blank" rel="noopener">출처</a> · {html.escape(lic)}</li>')
            rec['links'] = links; rec['bt'] = bt; pts.append(rec)
            if not re.search(r'\?( \([^()]*절\))?$', p['me']): warn.append(f'{b["id"]} {p["r"]}: 나에게가 질문이 아님')
        ep = {'n': n, 'v': lastv.get(n, 0), 'title': e['title'], 'verse': list(e['verse']), 'fun': mark(e['fun'])}
        ep['plot'] = mark(e['plot'])  # 줄거리: 10/28부터 모든 장이 예전 ‘저자의 의도’ 칸 대신 쓴다
        ep.update(m=e['m'], mission=mark(e['mission']), points=pts)
        if any('mv' in x for x in pts):
            J = MAPS[f'{b["id"]}-{n}']; ep['mvs'] = {'img': J['img'], 's': J['s'], 'n': J['n']}
            if J['img'] in ASSETS: ep['mvs']['ia'] = ASSETS[J['img']]
        call = f'gospelChapter({json.dumps(b["id"])}, {n}, ' + json.dumps(ep, ensure_ascii=False, indent=0) + ');\n'
        if b.get('bundle'): bundle.append(call)
        else: open(f'{REPO}/data/{b["id"]}/{n:02d}.js', 'w', encoding='utf-8').write(f'// {b["name"]} {n}{unit}. tools/gospels/build.py가 content/{b["id"]}/ch{n:02d}.py에서 만듭니다.\n' + call)
        titles[n] = e['title']
    if b.get('bundle'):  # 장이 많은 책은 한 파일에(아티팩트 파일 수 한도 511 때문). 예전 장 파일은 지운다
        open(f'{REPO}/data/{b["id"]}/all.js', 'w', encoding='utf-8').write(f'// {b["name"]} 모든 {unit}. tools/gospels/build.py가 content/{b["id"]}/에서 만듭니다.\n' + ''.join(bundle))
        for old in glob.glob(f'{REPO}/data/{b["id"]}/[0-9][0-9].js'): os.remove(old)
    gap = [k for k in tx if k not in covered and not k.endswith(':0')]  # :0은 시편 표제
    if gap: warn.append(f'{b["id"]}: 요점이 덮지 않는 절 {gap}')
    return titles, credits, len([k for k in tx if not k.endswith(':0')])  # 시편 표제(:0)는 절로 세지 않는다

open(f'{REPO}/data/motion.js', 'w', encoding='utf-8').write(open(f'{HERE}/motion/motion.js', encoding='utf-8').read())  # 움직이는 그림 재생기(마가복음을 열 때 불러온다)
warn, books, credits, total = [], [], [], {}
for b in BOOKS:
    titles, cr, nv = build_book(b, warn); credits += cr; total[b['id']] = (len(titles), nv)
    meta = {k: b[k] for k in ('id', 'name', 'author', 'kicker', 'chapters', 'abbr')}
    meta.update({k: b[k] for k in ('klang', 'src_lang', 'src_text', 'wide', 'half', 'lede', 'unit', 'lines', 'bundle', 'only_ready') if k in b})  # 잠언·시편: 히브리어 표제, WLC, 단추 모양, 편, 절마다 줄, 한 파일, 준비된 편만
    if b['plate']:
        w, h = Image.open(f'{REPO}/{b["plate"]["img"]}').size; meta['plate'] = {k: v for k, v in b['plate'].items() if k != 'credit'} | {'w': w, 'h': h}
        if b['plate']['img'] in ASSETS: meta['plate']['ia'] = ASSETS[b['plate']['img']]
        if b['plate'].get('credit'):  # 속표지 그림 출처(잠언 도레 판화처럼 위키미디어에서 가져온 것)
            u, lic = b['plate']['credit']; credits.append(f'<li>{html.escape(b["plate"]["cap"].split(". ")[0].rstrip("."))} · <a href="{html.escape(u)}" target="_blank" rel="noopener">출처</a> · {html.escape(lic)}</li>')
    meta['why'] = [list(x) for x in b['why']]; meta['titles'] = titles; books.append(meta)
js = '// 책 목록과 장 제목, 그림 출처. tools/gospels/build.py가 만듭니다.\nconst META = ' + json.dumps({'books': books, 'credits': ''.join(credits)}, ensure_ascii=False, indent=0) + ';\n'
open(f'{REPO}/data/meta.js', 'w', encoding='utf-8').write(js)
print('built', {k: f'{c}장 {v}절' for k, (c, v) in total.items()}, '| meta.js', len(js))
for w in warn: print('WARN', w)
