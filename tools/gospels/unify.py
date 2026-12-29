# 같은 것을 두 가지 말로 부르는 곳을 찾아 하나로 맞추는 도구(12/29 전체 점검)
#   python3 tools/gospels/unify.py [책 …]          무엇이 어떻게 바뀔지 보기
#   python3 tools/gospels/unify.py write [책 …]    content/책/chNN.py(새 책은 src/NN.txt)와 scene.py에 적기
# 건드리지 않는 것: 개역한글 인용(q, verse, 요점 글의 ‘…’), 목소리를 녹음해 둔 사복음서·로마서의 쉬운 번역
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import points
R = points.R; VOICE = {'mat', 'mrk', 'luk', 'jhn', 'rom'}
NT = 'mat mrk luk jhn act rom 1co 2co gal eph php col 1th 2th 1ti 2ti tit phm heb jas 1pe 2pe 1jn 2jn 3jn jud rev'.split()
MT = '시내|호렙|세일|에발|그리심|헤르몬|갈멜|시온|모리아|느보|호르|레바논|길보아|다볼|비스가|길르앗|세겜'
RV = '요단|유프라테스|나일|기손|얍복|아르논|아바나|티그리스'
bat = lambda w: (ord(w[-1]) - 0xAC00) % 28  # 받침
PAIR = [('은', '는'), ('이', '가'), ('을', '를'), ('과', '와'), ('으로', '로'), ('이나', '나'), ('이라', '라'), ('이며', '며'), ('이고', '고'), ('이었', '였'), ('아', '야')]
def swap(text, a, z):  # 낱말을 바꾸고 뒤의 조사를 받침에 맞춘다
    def f(m):
        t = m[1]
        for x, y in PAIR:
            for p in (x, y):
                if t == p or (len(p) > 1 and t.startswith(p)) or (t.startswith(p) and t[len(p):] in ('는', '도', '만')):
                    b = bat(z); want = x if b and not (x == '으로' and b == 8) else y; return z + want + t[len(p):]
        return z + t
    return re.sub(re.escape(a) + r'(?!장)([가-힣]{0,3})', f, text)
# (책들 또는 None=모든 책, 앞말, 뒤말)
W = [
  (None, '선지자', '예언자'), (None, '회막 문', '회막 입구'), (None, '회막 어귀', '회막 입구'), (None, '네겝', '네게브'), (None, '술객', '마술사'), (None, '패장(작업반장)', '작업반장'), (None, '패장', '작업반장'),
  (None, '중보자', '중재자'), ({'act'}, '공의회', '공회'), ({'act'}, '의회', '공회'), ({'act'}, '키레네', '구레네'), ({'act', '1co', 'rom'}, '헬라 말', '그리스 말'),
  (None, '문설주(문 양쪽 기둥)', '양쪽 문기둥'), (None, '좌우 문설주', '양쪽 문기둥'), (None, '문설주', '문기둥'), (None, '문 위 인방', '문 위 가로대'), (None, '인방(문 위 가로대)', '문 위 가로대'), (None, '인방', '문 위 가로대'),
  ({'gen', 'exo', 'lev', 'act', 'num', 'jdg', '1sa'}, '광주리', '바구니'), ({'lev'}, '제단 사면에', '제단 둘레에'),
  (None, '피를 갚는 사람', '피의 복수를 하는 사람'), (None, '아세라 상', '아세라 목상'), (None, '늘 차려 두는 빵', '늘 차려 놓는 빵'), (None, '피의 보수자', '피의 복수를 하는 사람'),
  (None, '만주의 주시요 만왕의 왕이시기', '모든 주인의 주인이시요 모든 왕의 왕이시기'), (None, '만왕의 왕, 만주의 주', '모든 왕의 왕, 모든 주인의 주인'),
]
SKIP = [('act', '19:31', '의회')]  # 아시아 의회
def fix(b, t, at=''):
    for bs, a, z in W:
        if bs and b not in bs or a not in t or (b, at, a) in SKIP: continue
        t = swap(t, a, z)
    t = re.sub(rf'(?<![가-힣])({MT}) 산(?=[은을이의과에으도,.) ]|$)', r'\1산', t); return re.sub(rf'(?<![가-힣])({RV}) 강(?=[은을이의과에으도물가까하,.) ]|$)', r'\1강', t)
out = lambda b, t: ''.join(x if x.startswith('‘') else fix(b, x) for x in re.split('(‘[^’]*’)', t))  # ‘…’ 밖만
if __name__ == '__main__':
    a = sys.argv[1:]; wr = a[:1] == ['write']; a = a[1:] if wr else a; N = 0
    for b in a or sorted(os.listdir(f'{R}/content')):
        new = os.path.isdir(f'{R}/content/{b}/src')
        for p in sorted(glob.glob(f'{R}/content/{b}/src/*.txt' if new else f'{R}/content/{b}/ch*.py')) + ([f'{R}/content/{b}/scene.py'] if not new and os.path.exists(f'{R}/content/{b}/scene.py') else []):
            s = open(p, encoding='utf-8').read(); L = s.split('\n'); O = list(L)
            for i, l in enumerate(L):
                if l.lstrip().startswith('#') or new and re.match(r'\s*(q|verse|k) ', l): continue
                if p.endswith('scene.py'): L[i] = fix(b, l) if b not in VOICE else l; continue
                m = re.match(r'\s*"(\d+:\d+)":\s*"', l) if not new else re.match(r'\s*(\d+:\d+|\d+)[ .|]', l)
                if m: L[i] = l if b in VOICE else fix(b, l, m[1]); continue
                h = re.match(r'(.*?\bq=\([^)]*\)|\s*verse=\(.*\),?\s*$)', l)  # 개역한글 인용은 그대로
                if h: L[i] = h[0] + out(b, l[h.end():]) if 'q=(' in h[0] else l; L[i] = out(b, l[:h.start(0) + h[0].index('q=(')]) + h[0][h[0].index('q=('):] + out(b, l[h.end():]) if 'q=(' in h[0] else l
                else: L[i] = out(b, l)
            D = [(i, x, y) for i, (x, y) in enumerate(zip(O, L)) if x != y]; N += len(D)
            for i, x, y in D:
                if not wr:
                    k = next(j for j in range(min(len(x), len(y))) if x[j] != y[j]); print(f'{b} {os.path.basename(p)}:{i + 1} …{x[max(0, k - 16):k + 14]} → {y[max(0, k - 16):k + 14]}')
            if wr and D: open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print('바뀐 줄', N, '적음' if wr else '')
