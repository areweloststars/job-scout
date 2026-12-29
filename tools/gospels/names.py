# 새 구약 책의 이름 살피기(12/29): 쉬운 번역의 사람·땅 이름이 개역한글과 한두 글자 다르게 적힌 곳을 찾는다
#   python3 tools/gospels/names.py num [jdg …]     개역한글 낱말 → 번역 낱말 | 절  (한 글자만 다르거나, 한 글자가 더 있거나 빠진 짝)
import collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import draft
R = draft.REPO; TAIL = '으로부터 에게서 으로서 이라도 에서는 에게는 이라는 에게로 으로 에게 에서 까지 부터 이며 이요 이라 이니 이나 라도 라는 과의 와의 에는 에도 로서 하고 이든 의 은 는 이 가 을 를 과 와 도 에 로 며 요 라 니 나 만 여 아 야'.split()
END = set('하여되었였겠셨이히리니고며서면다라은는을를의에게도와과가로지기자들한할함해했으사시신실심줄말더나던든대데때마만매못러려르른릴림로소옵까느냐뇨인일임입있없')
def stem(w):
    for t in TAIL:
        if w.endswith(t) and len(w) - len(t) >= 2: return w[:-len(t)]
    return w
words = lambda t: {stem(x) for x in re.findall('[가-힣]{2,}', t)} | set(re.findall('[가-힣]{2,}', t))
def near(a, z):
    if len(a) == len(z) >= 3: d = [i for i in range(len(a)) if a[i] != z[i]]; return len(d) == 1 and not (a[d[0]] in END and z[d[0]] in END)
    if abs(len(a) - len(z)) == 1 and min(len(a), len(z)) >= 3:
        s, l = sorted((a, z), key=len); return any(l[:i] + l[i + 1:] == s and l[i] not in END for i in range(len(l)))
    return False
for b in sys.argv[1:]:
    han = draft.bible(b)['han']; P = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{R}/content/{b}/ch*.py')):
        ns = {}; exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), ns)
        for v, t in ns['TX'].items():
            h = han.get(v, ''); H = {w for w in words(h) if w not in t.replace(' ', '')}; T = {w for w in words(t) if w not in h.replace(' ', '')}
            for a in H:
                for z in T:
                    if near(a, z): P[(a, z)].append(v)
    print('==', b, len(P)); print(' / '.join(f'{a}→{z} {",".join(v[:2])}{"…" if len(v) > 2 else ""}' for (a, z), v in sorted(P.items(), key=lambda x: x[1][0])))
