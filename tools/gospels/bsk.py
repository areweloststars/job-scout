# 대한성서공회 누리집의 장 하나를 받아(참조 폴더에 한 번만) 소제목과 절 본문을 뽑는다. chsrc.py와 han_check.py가 쓴다.
# 개역개정(GAE)은 저작권이 있어 소제목을 볼 때만 쓰고 저장소에는 넣지 않는다. 개역한글(HAN)은 보호기간이 끝났다.
import html, os, re, time, urllib.request
UA = 'bible-study-page/1.0 (personal Bible study; low-volume)'

def page(ref, ver, book, ch):
    path = f'{ref}/bsk-{ver}-{book}{ch}.html'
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
