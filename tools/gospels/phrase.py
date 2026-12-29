# 히브리어 말마디(모음 없이, 정규식)가 이미 쓴 책들에서 어떻게 옮겨졌는지 보여 준다
# python3 tools/gospels/phrase.py 'נאם יהוה' [개수 12] [책 …]
import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parallel as P
def bare(t): return re.sub('[\u0591-\u05bd\u05bf-\u05c7]', '', t.replace('\u05be', ' ')).replace('׃', '')
if __name__ == '__main__':
    A = sys.argv[1:]; pat = re.compile(A[0]); n = int(A[1]) if len(A) > 1 and A[1].isdigit() else 12; only = [a for a in A[1:] if not a.isdigit()]; k = 0; m = 0
    for b, o in P.books().items():
        if only and b not in only: continue
        for r, t in o.items():
            if not pat.search(bare(t)): continue
            c, v = map(int, r.split(':')); x = P.tx(b, c).get(v)
            if not x: continue
            k += 1
            if m < n: m += 1; print(f'{b} {r} {re.sub(r"<[^>]+>", "", str(x))[:230]}')
    print('번역이 있는 곳 모두', k)
