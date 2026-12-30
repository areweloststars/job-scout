# 구약 새 책의 그림을 적은 손으로 고르게 돕는다(12/30). rijks.py auto가 모아 둔 후보(폴더의 <책>-NN.txt, th/, cache.json)를 쓴다.
# 꾸러미: python3 -I tools/gospels/picpack.py pack <후보폴더> <꾸러미폴더> <책> <장 …>
#   규칙에 걸릴 제목·이미 쓴 작품·같은 그림의 다른 인쇄본을 빼고, 장마다 본문(개역한글)·요점·후보 목록(NAME.txt)과 두 장씩 묶은 시트(NAME-1.jpg …)를 낸다.
# 넣기: python3 -I tools/gospels/picpack.py put <후보폴더> <책> <고른 것.txt> <검토시트.jpg>
#   줄: 장:요점=후보 | 자를 곳 | 만든 이 | 작품 이름 | 보이는 것(한 문장) | 찾을 말 | 설명
#   예: 5:3=5.3-2 | auto | 아브라함 블루마르트 | 마른 나무 곁의 목자와 양 떼 | 네덜란드의 목자가 … 지켜봅니다. | 양, 목자 | 마른 나무 곁의 목자와 양 떼
#   속표지는 ‘plate=5.3-2 | 자를 곳 | 만든 이 | 작품 이름 | 보이는 것 | - | 설명’(images/<책>/plate.webp, content/<책>/plate.txt).
#   찾을 말: 그 요점의 개역한글에 있을 낱말. 그 낱말이 든 마디를 알아서 인용한다. 마음에 안 들면 ‘16:네가 양의 우리 가운데 앉아서’처럼 절과 인용을 적는다.
#   자를 곳: auto(종이 여백과 아래 글씨를 알아서 잘라 냄. 시트에 보이는 그대로), 왼쪽,위,오른쪽,아래(시트에 보이는 그림에서 남길 부분, 0–1), all(여백까지 그대로), all:왼쪽,위,오른쪽,아래(여백까지 있는 온 그림에서). 때와 기법, 인용은 알아서 붙인다. 같은 요점에 다시 넣으면 바뀐다.
# 본문 보기: python3 -I tools/gospels/picpack.py verse <책> 5:16 5:17 …
# 빼기: python3 -I tools/gospels/picpack.py drop <책> 8:2 9:1 …
import io, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from PIL import Image, ImageOps, ImageDraw
import rijks, draft
SAME = os.path.expanduser('~/.cache/bible-same.pkl')  # 앱 그림의 생김새(samepic.py)
def same_all():
    import samepic; os.makedirs(os.path.dirname(SAME), exist_ok=True); return samepic.All(SAME)
def gray(im): import numpy as np; return np.asarray(im.convert('L'))
OUT = re.compile(r"""christus|\bchrist\b|jezus|jesus|\bmaria\b|\bmary\b|madonna|moeder gods|heilige (?!land|stad)|\bsint\b|\bst\. |\bsaints?\b|kruis|\bcross\b|crucif|calvari|golgo|passie|\bpassion|emma[uü]s|opstanding|verrijzenis|hemelvaart|pinkster|laatste oordeel|last judg
|venus|cupid|\bamor\b|\bputt[io]|naakt|\bnude|naked|baden|bathing|bather|\bleda\b|dana[eë]|bacch|satyr|nimf|nymph|susanna|bath?seba|batseba|dochters van lot|lot'?s daughters|\blot en zijn|potifar|potiphar|zondeval|fall of man|adam en eva|adam and eve|ecce homo|aanbidding|adoration|vlucht naar egypte|flight into egypt
|johannes|john the|apostel|apostle|petrus|paulus|evangelist|martel|martyr|onthoofd|behead|executi|terechtstel|moord|murder|\bdood|doden|\bdode |\bdeath|\bdead\b|\blijk|corpse|skelet|skeleton|schedel|skull|vanitas|\bgraf|begraf|\btomb|funer|\bslag\b|battle|beleg|siege|veldslag|oorlog|\bwar\b|solda|soldier|leger|army|ruiter|kanon|cannon|gevecht|\bfight
|slaaf|slave|slaven|neger|negro|hottentot|koelie|inboorling|bedelaar|beggar|kreupel|cripple|melaats|leper|\bziek|\bsick|\bpest\b|plague|dronk|drunk|vrijend|lovers|liefdespaar|bordeel|brothel|\bhoer|prostitu|besnijd|circumcis|\bzog|nursing|suckl|borstvoed|breast|anatom
|portret|portrait|ex libris|titelpagina|title page|titelprent|frontispi|wapen|coat of arms|spotprent|cartoon|satire|reclame|affiche|menukaart|visitekaart|penning|medal|\bmunt|\bcoin|napoleon|willem|oranje|stadhouder|holofernes|judith|jael|jaël|delila|simson en|samson and|speelkaart|catchpenny|centsprent|embleem|drie-eenheid|trinity|god de vader|god the father|\bpaus\b|pope|monnik|\bmonk|\bnon\b|\bnun\b|klooster""".replace('\n', ''), re.I)

def load(work):
    for i in range(20):
        try: return json.load(open(f'{work}/cache.json', encoding='utf-8'))
        except json.JSONDecodeError: time.sleep(.5)  # 후보를 모으는 프로그램이 적는 가운데
    raise SystemExit('! cache.json을 읽지 못함')
def dh(im):
    p = im.convert('L').resize((9, 8)).tobytes(); return sum((p[r * 9 + c] > p[r * 9 + c + 1]) << (r * 8 + c) for r in range(8) for c in range(8))
def rows(work, b, c):  # 후보 목록: (요점, 번호, 소장품 번호)
    for l in open(f'{work}/{b}-{c:02d}.txt', encoding='utf-8'):
        m = re.match(r'\s+(\d+)-(\d+) (\S+) \|', l)
        if m: yield int(m[1]), int(m[2]), m[3]

def sheet(tiles, f, W=152, tall=150, wide=1560):  # 줄마다 높이를 맞추어 빈 데를 줄인다
    L, x, row = [], 0, []
    for n, im in tiles:
        k = min(tall / im.height, tall * 1.75 / im.width); im = im.resize((max(40, round(im.width * k)), max(20, round(im.height * k))), Image.LANCZOS)
        if x + im.width + 6 > wide and row: L.append(row); row, x = [], 0
        row.append((x, n, im)); x += max(im.width, 44) + 6
    L += [row] if row else []; Y = [max(i.height for _, _, i in r) + 15 for r in L]; sh = Image.new('RGB', (wide, sum(Y)), 'white'); d = ImageDraw.Draw(sh); y = 0
    for r, h in zip(L, Y):
        for x, n, im in r: sh.paste(im, (x, y + 13)); d.text((x + 2, y + 1), n, fill='black')
        y += h
    sh.save(f, quality=82)

def short(d, n=115):  # 요점 글은 그림을 고를 만큼만
    o = ''
    for t in re.split(r'(?<=[.?!]) ', re.sub(r'[⟦⟧]', '', d)):
        o += (' ' if o else '') + t
        if len(o) >= n: break
    return o[:260]

def pack(work, out, b, chs, most=27, per=6):
    os.makedirs(out, exist_ok=True); by = {v['no']: v for v in load(work).values() if isinstance(v, dict)}; used = rijks.used_numbers() | never(); name = f'{b}-{chs[0]:02d}'
    th = lambda no: f'{work}/th/{by[no]["iiif"]}.jpg'
    H = [dh(Image.open(th(n))) for n in used if n in by and by[n]['iiif'] and os.path.exists(th(n))]
    T, S, cut = [], [], 0; A = same_all()
    for c in chs:
        E, P, _, _, _, _ = draft.read(b, c); tiles = []; C = {}
        for n, k, no in rows(work, b, c):
            x = by.get(no)
            if not x or no in used or not os.path.exists(th(no)) or OUT.search(x['title'] + ' ' + x['nl']): cut += 1; continue
            im = Image.open(th(no)).convert('RGB'); h = dh(im)
            if any(bin(h ^ o).count('1') <= 4 for o in H) or not .3 < im.width / im.height < 3.4: cut += 1; continue
            if len(C.get(n, [])) >= max(4, min(per, most // len(P))): continue
            r = box(im); im = im.crop((round(r[0] * im.width), round(r[1] * im.height), round(r[2] * im.width), round(r[3] * im.height)))
            if A.find(gray(im)): H.append(h); cut += 1; continue  # 앱에 이미 있는 그림의 다른 인쇄본
            H.append(h); C.setdefault(n, []).append((k, x)); tiles.append((f'{c}.{n}-{k}', im))
        T.append(f'\n# {c}장 {E["title"]}')
        for n, p in enumerate(P, 1):
            T.append(f'== {c}:{n} ({p["a"]}–{p["z"]}절) {p["t"]}: {short(p["d"])}')
            for k, x in C.get(n, []): T.append(f'{c}.{n}-{k} {x["title"][:70]} / {re.split("[;(]", x["who"])[0].strip()[:26]} / {x["when"]}')
        S.append(tiles)
    files = []
    for i in range(0, len(S), 2):
        f = f'{out}/{name}-{i // 2 + 1}.jpg'; sheet(sum(S[i:i + 2], []), f); files.append(f)
    open(f'{out}/{name}.txt', 'w', encoding='utf-8').write('\n'.join(T).strip() + '\n')
    print(f'{out}/{name}.txt', os.path.getsize(f'{out}/{name}.txt'), '바이트, 후보', sum(map(len, S)), '뺀 것', cut); print('\n'.join(files))

def box(im):  # 종이 여백과 아래 글씨를 잘라 낼 자리(0–1)
    g = im.convert('L'); g.thumbnail((400, 400)); W, H = g.size; px = g.load()
    edge = sorted([px[x, y] for x in range(W) for y in (0, 1, H - 2, H - 1)] + [px[x, y] for y in range(H) for x in (0, 1, W - 2, W - 1)]); bg = edge[len(edge) // 2]
    if bg < 150 or edge[len(edge) * 9 // 10] - edge[len(edge) // 10] > 60: return 0, 0, 1, 1  # 여백이 없는 그림
    def block(d):  # 짙은 줄이 이어지는 가장 긴 토막
        s = sorted(d); t = max(.1, s[int(len(s) * .7)] * .42); best = (0, 0); a = None; gap = 0; lim = max(2, len(d) // 60)
        for i, v in enumerate(d + [0] * (lim + 1)):
            if v >= t: a = i if a is None else a; z = i; gap = 0
            elif a is not None:
                gap += 1
                if gap > lim:
                    if z + 1 - a > best[1] - best[0]: best = (a, z + 1)
                    a = None
        return best
    x0, x1 = 0, W
    for _ in range(2):
        y0, y1 = block([sum(px[x, y] < bg - 28 for x in range(x0, x1)) / max(1, x1 - x0) for y in range(H)])
        if y1 - y0 < H * .3: return 0, 0, 1, 1
        x0, x1 = block([sum(px[x, y] < bg - 28 for y in range(y0, y1)) / (y1 - y0) for x in range(W)])
        if x1 - x0 < W * .3: return 0, 0, 1, 1
    ink = [(x, y) for y in range(H) for x in range(W) if px[x, y] < bg - 45 and W * .015 < x < W * .985 and H * .015 < y < H * .985]
    if sum(x0 <= x < x1 and y0 <= y < y1 for x, y in ink) < .86 * len(ink):  # 바탕이 밝은 그림: 짙은 데만 잡혔으면 선이 있는 곳을 모두 담는다
        ys = [y for y in range(H) if sum(1 for x in range(W) if px[x, y] < bg - 45) > W * .015]; xs = [x for x in range(W) if sum(1 for y in range(H) if px[x, y] < bg - 45) > H * .015]
        if xs and ys: x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
    i = .006; return max(0, x0 / W + i), max(0, y0 / H + i), min(1, x1 / W - i), min(1, y1 / H - i)

def when(s):
    y = sorted(re.findall(r'\d{4}', s or '')); a = '경' if re.search(r'\bc\.', s or '') else ''
    if not y: return '때 모름'
    if len(y) > 1 and y[0] != y[-1]: return f'{y[0]}–{y[-1]}년{a}'
    return y[0] + '년' + (' 이전' if 'before' in s else ' 이후' if 'after' in s else a)
KIND = {'RP-P': '판화', 'RP-T': '소묘', 'RP-F': '사진', 'SK-A': '유화', 'SK-C': '유화', 'BI-F': '사진', 'NG-': '사진', 'BK-': '조각·공예품'}
FIN = re.compile(r'(?:하사|더라|니라|리라|노라|이라|으라|하라|지라|도다|이다|소서|느냐|뇨|거늘|거든|면서|하여|[가-힣](?:고|며|니|매|되|즉))[,.]?$'); NOT = re.compile(r'(?:아니|어머니|에스라)$')
def quote(han, a, z, words):  # 찾을 말이 가장 많이 든 절에서 그 말이 있는 마디를 따온다
    best = None
    for v in range(a, z + 1):
        t = han.get(v, '').split(); hit = [i for i, w in enumerate(t) if any(k in w for k in words)]
        fin = [i for i, w in enumerate(t) if FIN.search(w) and not NOT.search(w)]
        for i in hit:
            s = max([j + 1 for j in fin if j < i], default=0); e = min([j for j in fin if j >= i], default=len(t) - 1); q = ' '.join(t[s:e + 1])
            if len(q) < 14 and e + 1 < len(t): e = min([j for j in fin if j > e], default=len(t) - 1); q = ' '.join(t[s:e + 1])
            while len(q) > 56 and s < i - 1: s += 1; q = ' '.join(t[s:e + 1])
            k = sum(w in q for w in words) - (len(q) > 60) - (len(q) < 8)
            if best is None or k > best[0]: best = (k, v, q)
    return best and best[1:]
def end(q): ch = q.rstrip('.,!? ')[-1]; return '라고' if '가' <= ch <= '힣' and (ord(ch) - 0xAC00) % 28 == 0 else '이라고'

def never():  # 살피면서 뺀 작품은 다른 자리에도 다시 쓰지 않는다
    f = f'{HERE}/pic_no.txt'
    return {l.split('|')[0].strip() for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'} if os.path.exists(f) else set()

def put(work, b, src, review):
    cache = load(work); by = {v['no']: v for v in cache.values() if isinstance(v, dict)}; used = rijks.used_numbers() | never(); tiles, bad, chs, mine, PS = [], [], set(), set(), {}; A = same_all(); now = []
    for l in open(src, encoding='utf-8'):
        if not l.strip() or l[0] == '#': continue
        a = [x.strip() for x in l.strip().split('|')]; pl = a[0].startswith('plate='); m = re.fullmatch(r'(\d+):(\d+)=(?:(\d+)\.(\d+)-(\d+)|([A-Z]{2}-\S+))', a[0].replace('plate=', '0:0='))
        if len(a) != 7 or not m: bad.append(f'! 줄의 꼴(칸 {len(a)}, 일곱이어야 한다): {l[:80]}'); continue
        c, n = int(m[1]), int(m[2]); no = m[6] or next((x for i, k, x in rows(work, b, int(m[3])) if (i, k) == (int(m[4]), int(m[5]))), None); _, cut, who, title, see, key, alt = a
        f = f'{REPO}/content/{b}/src/{c:02d}.pic'; old, han, P = {}, {}, []
        if not pl: old = draft.pics(b, c); han = draft.verses(b, c); P = PS.setdefault(c, draft.read(b, c)[1])
        pf = f'{REPO}/content/{b}/plate.txt'; pn = open(pf, encoding='utf-8').read().split('|')[1].strip() if pl and os.path.exists(pf) else ''
        if not no: bad.append(f'! {a[0]}: 없는 후보'); continue
        if not pl and not 1 <= n <= len(P): bad.append(f'! {a[0]}: 없는 요점'); continue
        if no in mine or (no in used and no not in (old.get(n, (0, 0))[1], pn)): bad.append(f'! {a[0]}: {no}는 이미 쓴 작품'); continue
        w = re.fullmatch(r'(?:\d+:)?(\d+):(.+)', key); vq = (1, '') if pl else (int(w[1]), w[2].strip(' ‘’')) if w else quote(han, P[n - 1]['a'], P[n - 1]['z'], [k.strip() for k in key.split(',') if k.strip()])
        if not pl and (not vq or draft.norm(vq[1]) not in draft.norm(han.get(vq[0], ''))): bad.append(f'! {a[0]}: ‘{key}’를 개역한글에서 찾지 못함 ⟶ ' + ' '.join(f'{v} {han[v]}' for v in range(P[n - 1]['a'], P[n - 1]['z'] + 1))[:700]); continue
        v, q = str(vq[0]), vq[1]
        if not see.endswith(('다.', '요.')) or '. ' in who + title: bad.append(f'! {a[0]}: ‘보이는 것’은 ~다.로 끝나는 한 문장, 만든 이·이름에는 마침표 없이'); continue
        x = by.get(no) or rijks.by_number(no, cache)
        if not any('publicdomain/' in r for r in x['rights']) or any('creativecommons.org/licenses' in r or 'rightsstatements.org' in r for r in x['rights']): bad.append(f'! {no}: 퍼블릭 도메인·CC0가 아님'); continue
        try: im = Image.open(io.BytesIO(rijks.get(f'https://iiif.micr.io/{x["iiif"]}/full/!1800,1800/0/default.jpg', raw=True))).convert('RGB')
        except Exception as e: bad.append(f'! {a[0]}: 받지 못함 {str(e)[:60]}'); continue
        time.sleep(.3); W, H = im.size; r = (0, 0, 1, 1) if cut.startswith('all') else box(im); g = cut.split(':')[-1]
        if ',' in g: l, t, z, u = map(float, g.split(',')); r = (r[0] + l * (r[2] - r[0]), r[1] + t * (r[3] - r[1]), r[0] + z * (r[2] - r[0]), r[1] + u * (r[3] - r[1]))
        im = im.crop((round(r[0] * W), round(r[1] * H), round(r[2] * W), round(r[3] * H))); im.thumbnail((720, 720), Image.LANCZOS); im = ImageOps.autocontrast(im, cutoff=.3, preserve_tone=True)
        dst = f'images/{b}/plate.webp' if pl else f'images/{b}/{c:02d}-{n}.webp'; tw = A.find(gray(im), skip={dst[7:]} | set(now))
        if tw: bad.append(f'! {a[0]}: {no}는 앱의 {tw[0]}와 같은 그림(다른 인쇄본). 다른 후보를 고른다'); continue
        now.append(dst[7:]); os.makedirs(f'{REPO}/images/{b}', exist_ok=True); im.save(f'{REPO}/{dst}', quality=50, method=6); mine.add(no)
        head = f'{who}, 〈{title}〉({when(x["when"])}, {next((k for p, k in KIND.items() if no.startswith(p)), "작품")}). {see}'
        if pl: open(pf, 'w', encoding='utf-8').write(f'{dst} | {no} | {head} | {alt}\n'); tiles.append(('plate', im)); continue
        chs.add(c); cap = head + f' {c}:{v}{"는" if v[-1] in "2459" else "은"} ‘{q}’{end(q)} 합니다.'
        old[n] = (dst, no, cap, alt); open(f, 'w', encoding='utf-8').write(''.join(f'{i} | {" | ".join(old[i])}\n' for i in sorted(old)))
        tiles.append((f'{c}:{n}', im)); print(f'{c}:{n} {c}:{v} ‘{q}’')
    if tiles: sheet(tiles, review, tall=250, wide=1560); print('검토 시트', review, '그림', len(tiles))
    if chs: print('\n'.join(l for l in subprocess.run([sys.executable, f'{HERE}/draft.py', b, *map(str, sorted(chs))], capture_output=True, text=True).stdout.split('\n') if '!' in l or '? 그림' in l or '틀린 곳' in l))
    print('\n'.join(bad))

def drop(b, items, why=''):
    for it in items:
        c, n = map(int, it.split(':')); f = f'{REPO}/content/{b}/src/{c:02d}.pic'; old = draft.pics(b, c); x = old.pop(n, None)
        if not x: print(it, '없음'); continue
        open(f, 'w', encoding='utf-8').write(''.join(f'{i} | {" | ".join(old[i])}\n' for i in sorted(old)))
        if re.fullmatch(rf'images/{b}/\d+-\d+\.webp', x[0]) and os.path.exists(f'{REPO}/{x[0]}'): os.remove(f'{REPO}/{x[0]}')
        subprocess.run([sys.executable, f'{HERE}/draft.py', b, str(c)], capture_output=True); print(it, '뺌', x[1])
        if why: open(f'{HERE}/pic_no.txt', 'a', encoding='utf-8').write(f'{x[1]} | {b} {it} | {why}\n')

if __name__ == '__main__':
    k, a = sys.argv[1], sys.argv[2:]
    if k == 'pack': pack(a[0], a[1], a[2], [int(x) for x in a[3:]])
    elif k == 'put': put(*a[:4])
    elif k == 'drop': drop(a[0], a[1:])
    elif k == 'no': drop(a[0], a[2:], a[1])  # no <책> <까닭> 장:요점 … : 빼고 다시 못 쓰게 적는다
    elif k == 'verse':
        for x in a[1:]: print(x, draft.verses(a[0], int(x.split(':')[0])).get(int(x.split(':')[1])))
