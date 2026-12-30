# 레이크스미술관(퍼블릭 도메인 표시·CC0) 그림을 찾고 가져온다(12/07, 많은 장의 그림을 빨리 고르려고 만듦).
# 찾기: python3 -I tools/gospels/rijks.py find <작업폴더> <시트.jpg> <쿼리마다 개수> 'A:Ark van Noach' 'B:title=Abraham&type=prent' ...
#   쿼리는 제목 낱말, 또는 레이크스미술관 검색 항목(title, description, creator, type …)을 k=v&k=v로. 결과마다 번호(A1, A2 …)를 붙여
#   시트 한 장과 목록(소장품 번호 | 제목 | 만든 이 | 때)을 낸다. 이미 content/에 쓴 소장품 번호는 *로 표시한다.
# 미리 모으기: python3 -I tools/gospels/rijks.py auto <작업폴더> <책> <장 …>  (원고의 pic 줄로 장마다 후보 시트를 만든다. 뒤에서 천천히 돌린다)
# 가져오기: python3 -I tools/gospels/rijks.py take <작업폴더> <검토시트.jpg> 'images/gen/01-1.jpg=RP-P-OB-1234[@l,t,r,b[@대비[@채도]]]' ...
#   이용 조건을 확인하고(퍼블릭 도메인 표시나 CC0가 없거나 CC BY 계열이면 멈춘다) IIIF로 받아 l,t,r,b(0–1 비율)로 잘라
#   긴 변 800px로 줄이고 대비(autocontrast cutoff %, 0이면 그대로)·채도(1이면 그대로)를 고쳐 저장한다. 출처는 작업폴더/take_log.json
import io, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
UA = 'bible-reading-images/1.0'

def save(d, f):  # 다른 프로그램이 읽는 가운데 반쯤 적힌 파일이 보이지 않게 새로 적어 바꿔 끼운다
    t = f'{f}.{os.getpid()}.tmp'; json.dump(d, open(t, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(t, f)

def get(url, ld=False, raw=False):
    h = {'User-Agent': UA}
    if ld: h['Accept'] = 'application/ld+json'
    for wait in (0, 3, 10):
        time.sleep(wait)
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60).read()
            return b if raw else json.loads(b)
        except Exception as e:
            err = e
    raise err

def label(o): return o.get('_label') or o.get('content') or ''

def info(lid, cache):
    if lid in cache: return cache[lid]
    o = get(lid, ld=True)
    names = [(i['content'], ','.join(l.get('_label', '') or l.get('id', '') for l in i.get('language', [])))
             for i in o.get('identified_by', []) if i.get('type') == 'Name' and i.get('content')]
    title = next((c for c, l in names if 'English' in l or '/en' in l.lower()), names[0][0] if names else '?')
    nl = next((c for c, l in names if 'Dutch' in l or '/nl' in l.lower()), '')
    prod = o.get('produced_by', {}); prod = prod[0] if isinstance(prod, list) and prod else prod if isinstance(prod, dict) else {}
    who = []
    for p in [prod] + prod.get('part', []):
        for c in p.get('referred_to_by', [])[:1]: who.append(label(c)[:70])
    ts = prod.get('timespan', {}); ts = ts[0] if isinstance(ts, list) and ts else ts if isinstance(ts, dict) else {}
    when = next((label(i) for i in ts.get('identified_by', [])), '')
    ids = [i for i in o.get('identified_by', []) if i.get('type') == 'Identifier']  # 소장품 번호(AAT 300312355)를 먼저, 없으면 첫 번호
    acc = [i.get('content') for i in ids if any('300312355' in (c.get('id') or '') for c in i.get('classified_as', []))]
    no = (acc or [i.get('content') for i in ids] or [''])[0]
    iid, dig = '', []
    for s in o.get('shows', [])[:1]:
        try:
            v = get(s['id'], ld=True)
            for d in v.get('digitally_shown_by', [])[:1]:
                dd = get(d['id'], ld=True); dig.append(dd)
                for a in dd.get('access_point', []):
                    m = re.search(r'iiif\.micr\.io/([^/]+)/', a.get('id', '')); iid = m[1] if m else iid
        except Exception: pass
    rights = sorted({v for x in [o] + dig for v in walk(x) if re.search(r'publicdomain|creativecommons|rightsstatements', v)})
    cache[lid] = r = {'no': no, 'title': title, 'nl': nl, 'who': '; '.join(w for w in who if w), 'when': when, 'iiif': iid, 'rights': rights}
    return r

def walk(o):
    if isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
    elif isinstance(o, str): yield o

def thumb(iid, w=240):
    return Image.open(io.BytesIO(get(f'https://iiif.micr.io/{iid}/full/{w},/0/default.jpg', raw=True))).convert('RGB')

def sheet(tiles, out, W=0, cols=0):
    W, cols = W or int(os.environ.get('SHEET_W', 240)), cols or int(os.environ.get('SHEET_COLS', 6))  # 12/23: 한 번에 많이 볼 때는 SHEET_W=150 SHEET_COLS=10처럼 작게
    if W < 240: tiles = [(n, ImageOps.contain(im, (W, int(W * 1.15)))) for n, im in tiles]
    H = max((im.height for _, im in tiles), default=100) + 18; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * (W + 6), max(1, rows) * H), 'white'); d = ImageDraw.Draw(sh)
    for i, (name, im) in enumerate(tiles):
        x, y = (i % cols) * (W + 6), (i // cols) * H
        im = im.copy(); im.thumbnail((W, H - 18)); sh.paste(im, (x, y + 16)); d.text((x + 3, y + 2), name, fill='black')
    sh.save(out, quality=80)

def used_numbers():  # 12/09: 공예품·유물 번호(BK-, NG-, AK-, KOG-)도 잡는다(BK-NM-5783-119를 못 잡아 다시 쓸 뻔함)
    # 12/09: 번호 끝의 (R)·(V)도 잡는다(RP-P-OB-4511H(V)를 못 잡아 출애굽기 25장의 홀바인 목판화를 다시 쓸 뻔함)
    out = subprocess.run(['grep', '-rhoE', '--include=*.py', '--include=*.pic', '--include=plate.txt', r'(RP-[A-Z]-[A-Z0-9-]+\.?[0-9A-Z.-]*(\([A-Z0-9]+\))?|SK-[A-Z]-[0-9]+|BI-[0-9A-Z-]+|(BK|NG|AK|KOG)-[A-Z0-9.-]+)', f'{REPO}/content'], capture_output=True, text=True).stdout
    return set(out.split())

def find(work, out, n, queries):
    os.makedirs(work, exist_ok=True); cp = f'{work}/cache.json'
    cache = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else {}
    used, tiles = used_numbers(), []
    for q in queries:
        lab, _, term = q.partition(':')
        params = dict(urllib.parse.parse_qsl(term)) if '=' in term else {'title': term}
        params['imageAvailable'] = 'true'
        try: r = get('https://data.rijksmuseum.nl/search/collection?' + urllib.parse.urlencode(params))
        except Exception as e: print('검색 실패', q, e); continue
        ids = [x['id'] for x in r.get('orderedItems', [])][:n]
        print(f'== {lab} {term}: {r.get("partOf", {}).get("totalItems", "?")}건')
        def one(lid):  # 12/25: 넷씩 함께 받아 기다리는 때를 줄인다
            try: x = info(lid, cache)
            except Exception as e: return None, str(e)
            try: return x, thumb(x['iiif']) if x['iiif'] else None
            except Exception: return x, None
        with ThreadPoolExecutor(4) as ex: got = list(ex.map(one, ids))
        for i, (x, im) in enumerate(got, 1):
            if not x: print(f'   {lab}{i} 오류 {im}'); continue
            mark = '*' if x['no'] in used else ''
            print(f'   {lab}{i}{mark} {x["no"]} | {x["title"][:70]} | {x["who"][:60]} | {x["when"]}')
            if im: tiles.append((f'{lab}{i}{mark} {x["no"]}', im))
        save(cache, cp)
    sheet(tiles, out); print('시트', out, len(tiles))

def by_number(no, cache):
    for v in cache.values():  # 12/24: 찾기에서 이미 본 작품은 다시 묻지 않는다(번호가 같은 머리로 시작하는 앨범은 첫 20개 안에 없을 때가 있음)
        if isinstance(v, dict) and v.get('no') == no: return v
    r = get('https://data.rijksmuseum.nl/search/collection?' + urllib.parse.urlencode({'objectNumber': no}))
    ids = [x['id'] for x in r.get('orderedItems', [])]
    if not ids: raise SystemExit(f'{no}: 찾지 못함')
    # 검색은 번호가 비슷한 다른 작품도 돌려주므로(12/08: RP-P-H-H-27이 첫 결과로 다른 작품을 돌려줌) 번호가 똑같은 것을 고른다.
    for i in ids[:100]:
        x = info(i, cache)
        if x['no'] == no: return x
    raise SystemExit(f'{no}: 번호가 똑같은 작품을 찾지 못함(첫 결과 {info(ids[0], cache)["no"]})')

def take(work, out, items):
    os.makedirs(work, exist_ok=True); cp, lp = f'{work}/cache.json', f'{work}/take_log.json'
    cache = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else {}
    log = json.load(open(lp, encoding='utf-8')) if os.path.exists(lp) else {}
    tiles = []
    for it in items:
        dst, _, rest = it.partition('='); parts = rest.split('@'); no = parts[0]
        box = tuple(map(float, parts[1].split(','))) if len(parts) > 1 and parts[1] else (0, 0, 1, 1)
        ac = float(parts[2]) if len(parts) > 2 else 0.3; sat = float(parts[3]) if len(parts) > 3 else 1
        x = by_number(no, cache)
        ok = any('publicdomain/zero' in v or 'publicdomain/mark' in v for v in x['rights'])
        bad = [v for v in x['rights'] if 'creativecommons.org/licenses' in v or 'rightsstatements.org' in v]  # 저작권 있음(InC) 등은 뺀다
        print(f'{dst} ← {no} | {x["title"][:60]} | {x["who"][:50]} | {x["when"]} | 이용 조건 {x["rights"]}')
        if not ok or bad: raise SystemExit(f'{no}: 퍼블릭 도메인/CC0가 아니어서 멈춤')
        try: b = get(f'https://iiif.micr.io/{x["iiif"]}/full/!1800,1800/0/default.jpg', raw=True)
        except Exception: b = get(f'https://iiif.micr.io/{x["iiif"]}/full/1200,/0/default.jpg', raw=True)
        im = Image.open(io.BytesIO(b)).convert('RGB'); W, H = im.size
        im = im.crop((round(box[0] * W), round(box[1] * H), round(box[2] * W), round(box[3] * H)))
        if max(im.size) < 800 and box != (0, 0, 1, 1):  # 작게 자른 그림은 그 부분만 크게 다시 받는다
            try:
                pct = ','.join(f'{v * 100:.3f}' for v in (box[0], box[1], box[2] - box[0], box[3] - box[1]))
                big = Image.open(io.BytesIO(get(f'https://iiif.micr.io/{x["iiif"]}/pct:{pct}/!1600,1600/0/default.jpg', raw=True))).convert('RGB')
                if max(big.size) > max(im.size) and abs(big.width / big.height - im.width / im.height) < 0.03: im = big
            except Exception as e: print('  부분만 다시 받지 못함', str(e)[:80])
        path = f'{REPO}/{dst}'; os.makedirs(os.path.dirname(path), exist_ok=True); webp = path.endswith('.webp')
        s = (720 if webp else 800) / max(im.size)  # 새 구약 책들은 webp·긴 변 720(12/29: 그림 저장소 자리를 아끼려고. 눈에는 거의 같고 크기는 절반쯤. avif는 저장소가 받지 않는다)
        if s < 1: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        if ac: im = ImageOps.autocontrast(im, cutoff=ac, preserve_tone=True)
        if sat != 1: im = ImageEnhance.Color(im).enhance(sat)
        im.save(path, quality=50, method=6) if webp else im.save(path, quality=84, optimize=True, progressive=True)
        log[dst] = {'no': no, 'title': x['title'], 'nl': x['nl'], 'who': x['who'], 'when': x['when'], 'size': list(im.size),
                    'url': f'https://www.rijksmuseum.nl/en/collection/{no}'}
        tiles.append((f'{os.path.basename(dst)} {im.size[0]}x{im.size[1]}', im))
        save(cache, cp)
        json.dump(log, open(lp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    sheet(tiles, out, W=300, cols=4); print('검토 시트', out)

def never():  # 살피면서 뺀 작품(pic_no.txt)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pic_no.txt')
    return {l.split('|')[0].strip() for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'} if os.path.exists(f) else set()

def auto(work, book, chs, per=6, most=45):
    """원고의 ‘pic’ 줄(요점마다 그림 찾을 낱말)로 장마다 후보 시트를 미리 만든다(12/29). 시트 <작업폴더>/<책>-NN.jpg, 목록 <작업폴더>/<책>-NN.txt.
    이미 쓴 작품, 퍼블릭 도메인·CC0가 아닌 것, 1930년 뒤의 것은 뺀다. 작은 그림은 폴더에 두어 다시 받지 않는다."""
    os.makedirs(f'{work}/th', exist_ok=True); cp, qp = f'{work}/cache.json', f'{work}/search.json'
    cache = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else {}
    found = json.load(open(qp, encoding='utf-8')) if os.path.exists(qp) else {}
    for c in chs:
        out = f'{work}/{book}-{c:02d}'
        P, n = [], 0
        for l in open(f'{REPO}/content/{book}/src/{c:02d}.txt', encoding='utf-8'):
            if l.startswith('= 번역'): break
            m = re.match(r'# (\S+) (.+)', l)
            if m: n += 1; P.append([n, m[1], m[2].strip(), []])
            elif l.startswith('pic ') and P: P[-1][3] = [x.strip() for x in l[4:].split(',') if x.strip()]
        used, seen, tiles, rows = used_numbers() | never(), set(), [], []
        room = max(5, most // max(1, len(P)))  # 요점마다 몇 점
        for n, vs, t, terms in P:
            rows.append(f'== {n} ({vs}) {t} ⟵ {", ".join(terms)}'); L = []
            for term in terms:
                if term not in found:
                    try: r = get('https://data.rijksmuseum.nl/search/collection?' + urllib.parse.urlencode({'title': term, 'imageAvailable': 'true'}))
                    except Exception as e: rows.append(f'   검색 실패 {term} {e}'); continue
                    found[term] = [r.get('partOf', {}).get('totalItems', 0), [x['id'] for x in r.get('orderedItems', [])][:40]]; time.sleep(.3)
                ids = [i for i in found[term][1] if i not in seen][:per * 4]; seen.update(ids)  # 이미 쓴 것이 많으면 더 뒤의 것까지 본다
                def one(lid):
                    try: x = info(lid, cache)
                    except Exception: return None
                    y = [int(v) for v in re.findall(r'\b(1[4-9]\d\d|20\d\d)\b', x['when'] or '')]
                    if not x['iiif'] or x['no'] in used or (y and min(y) > 1930): return None
                    if not any('publicdomain/' in v for v in x['rights']) or any('creativecommons.org/licenses' in v or 'rightsstatements.org' in v for v in x['rights']): return None
                    f = f'{work}/th/{x["iiif"]}.jpg'
                    try:
                        if not os.path.exists(f): thumb(x['iiif'], 200).save(f, quality=70)
                        return x, Image.open(f).convert('RGB')
                    except Exception: return None
                got = []
                with ThreadPoolExecutor(3) as ex:
                    for k in range(0, len(ids), per):
                        if len(got) >= per: break
                        for g in ex.map(one, ids[k:k + per]):  # 같은 판화의 다른 인쇄본(제목이 같은 것)은 한 점만
                            key = g and re.sub(r'\W', '', g[0]['title'].lower())[:60]
                            if g and key not in seen: seen.add(key); got.append((g, term))
                L.append(got)
            mix = [q for r in range(per) for g in L for q in g[r:r + 1]][:room]  # 낱말마다 번갈아
            for k, ((x, im), term) in enumerate(mix, 1):
                rows.append(f'   {n}-{k} {x["no"]} | {x["title"][:80]} | {x["who"][:50]} | {x["when"]}'); tiles.append((f'{n}-{k} {x["no"]}'[:27], im))
            save(cache, cp); save(found, qp)
        os.environ['SHEET_W'], os.environ['SHEET_COLS'] = '160', '9'; sheet(tiles, out + '.jpg'); open(out + '.txt', 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
        print(out, '요점', len(P), '후보', len(tiles), flush=True)

if __name__ == '__main__':
    cmd, work, out = sys.argv[1], sys.argv[2], sys.argv[3]
    if cmd == 'find': find(work, out, int(sys.argv[4]), sys.argv[5:])
    elif cmd == 'take': take(work, out, sys.argv[4:])
    elif cmd == 'auto': auto(work, out, [int(x) for x in sys.argv[4:]])  # auto <작업폴더> <책> <장 …>
