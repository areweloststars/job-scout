# 장 하나를 쓸 때 볼 자료를 한 번에 보여 준다(12/07, 창세기·출애굽기·레위기·요한계시록 남은 장을 쓰려고 만듦).
#   1) 대한성서공회 누리집의 개역개정 소제목(요점 나누기 기준)
#   2) 공회 개역한글(HAN) 본문과 han-{책}.json(위키문헌)이 다른 절 → 다르면 dl_han.py의 FIX에 넣고 data/ref를 다시 만든다
#   3) 절마다 개역한글과 원문(WLC/SBLGNT, data/ref/{책}.js)
#   4) 그 장의 Tyndale 노트(앞부분만)
# 사용: GOSPEL_REF=<참조 폴더> python3 tools/gospels/chsrc.py 책 장 [--notes 글자수] [--no-orig] [--fix]
#   --fix: 공회 개역한글과 다른 절을 han_fix.json에 적고, han-{책}.json(dl_han.py)과 data/ref/{책}.js(build_ref.py)를 다시 만든 뒤 보여 준다
# 공회 페이지는 참조 폴더에 bsk-{GAE,HAN}-{책}{장}.html로 한 번만 받아 둔다(개역개정은 저작권이 있어 저장소에 넣지 않는다).
import html, json, os, re, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
REF = os.environ.get('GOSPEL_REF') or sys.exit('GOSPEL_REF를 정하세요')
book, ch = sys.argv[1], int(sys.argv[2])
NOTE = int(sys.argv[sys.argv.index('--notes') + 1]) if '--notes' in sys.argv else 260
UA = 'bible-study-page/1.0 (personal Bible study; low-volume)'

def page(ver):
    path = f'{REF}/bsk-{ver}-{book}{ch}.html'
    if not os.path.exists(path):
        u = f'https://www.bskorea.or.kr/bible/korbibReadpage.php?version={ver}&book={book}&chap={ch}'
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()
        try: txt = raw.decode('utf-8')
        except UnicodeDecodeError: txt = raw.decode('cp949', 'replace')
        open(path, 'w', encoding='utf-8').write(txt); time.sleep(1)
    return open(path, encoding='utf-8').read()

def parse(raw):  # 소제목과 절 본문(각주 표시·각주 팝업은 걷어 낸다)
    body = raw[raw.index('id="tdBible1"'):]
    body = body[:body.index('btn_back.gif')] if 'btn_back.gif' in body else body
    body = re.sub(r"<div id='D_[^']*'.*?</div>", '', body, flags=re.S)
    out, titles, last = {}, [], None
    def clean(x):
        t = re.sub(r'<[^>]+>', '', x); t = re.sub(r'\s+', ' ', html.unescape(t)).strip()
        t = re.sub(r'<.*$', '', t)  # 잘린 태그(마지막 절 뒤의 그림 단추)
        return re.sub(r'\s+', ' ', re.sub(r'(?:\d+|[\u3131-\u314e])\)', '', t)).strip()  # 각주 번호(1), 2) …, ㄱ) ㄴ) …)
    for m in re.finditer(r'<font class="smallTitle">(.*?)</font>(.*?)(?=<span class="number">|<font class="smallTitle">|$)|<span class="number">(\d+)&nbsp;&nbsp;&nbsp;</span>(.*?)(?=<span class="number">|<font class="smallTitle">|$)', body, flags=re.S):
        if m[1] is not None:
            titles.append((len(out) + 1, html.unescape(re.sub(r'<[^>]+>', '', m[1])).strip()))
            rest = clean(m[2])  # 절 한가운데 있는 소제목(행 8:1 ‘사울이 교회를 핍박하다’처럼): 소제목 뒤의 글은 앞 절의 나머지(12/17까지는 여기서 절이 잘렸다)
            if rest and last: out[last] = (out[last] + ' ' + rest).strip()
            continue
        out[m[3]] = clean(m[4]); last = m[3]
    return titles, out

if '--fix' in sys.argv:
    _, hv = parse(page('HAN')); hj = json.load(open(f'{REF}/han-{book}.json', encoding='utf-8'))[str(ch)]['verses']
    fx_path = f'{HERE}/han_fix.json'; fx = json.load(open(fx_path, encoding='utf-8')) if os.path.exists(fx_path) else {}
    new = {f'{ch}:{v}': t for v, t in hv.items() if t != hj.get(v)}
    if new:
        fx.setdefault(book, {}).update(new)
        fx[book] = dict(sorted(fx[book].items(), key=lambda kv: tuple(map(int, kv[0].split(':')))))
        json.dump(fx, open(fx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        sys.path.insert(0, HERE); import dl_han
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): dl_han.main(REF, {book: dl_han.ALL[book]})
        subprocess.run([sys.executable, f'{HERE}/build_ref.py', REF, book], check=True, stdout=subprocess.DEVNULL)
        print(f'han_fix.json에 {len(new)}절을 적고 han-{book}.json, data/ref/{book}.js를 다시 만듦:', ', '.join(k for k in new))
js = open(f'{REPO}/data/ref/{book}.js', encoding='utf-8').read()
data = json.loads(js[js.index('{', js.index('gospelRef(')): js.rindex(')')])
han = {int(k.split(':')[1]): v for k, v in data['han'].items() if int(k.split(':')[0]) == ch}
orig = {int(k.split(':')[1]): v for k, v in data['orig'].items() if int(k.split(':')[0]) == ch}
try:
    gt, _ = parse(page('GAE')); print('개역개정 소제목:', ' / '.join(f'{v}절 {t}' for v, t in gt) or '(없음)')
    _, hv = parse(page('HAN'))
    diff = [v for v in hv if hv[v].replace(' ', '') != han.get(int(v), '').replace(' ', '')]
    sp = [v for v in hv if hv[v] != han.get(int(v), '') and v not in diff]
    print(f'공회 개역한글 {len(hv)}절, 참고 자료 {len(han)}절 | 글자가 다른 절 {diff} | 띄어쓰기만 다른 절 {sp}')
    for v in diff + sp: print(f'  {v} 공회: {hv[v]}\n     참고: {han.get(int(v))}')
except Exception as e:
    print('공회 페이지를 읽지 못함:', e)
print()
for v in sorted(han):
    print(f'{ch}:{v} {han[v]}')
    if '--no-orig' not in sys.argv: print(f'    {orig.get(v, "")}')
print('\n노트:')
for c1, v1, c2, v2, label, txt in data['notes']:
    if c1 <= ch <= c2: print(f'[{label}] {txt[:NOTE]}{"…" if len(txt) > NOTE else ""}')
