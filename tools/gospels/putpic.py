# 요점에 그림 찾을 낱말(pic 줄)을 넣는다: python3 tools/gospels/putpic.py <파일>   파일의 줄: ‘책 장 요점번호 | 낱말, 낱말’
import re, sys, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); D, bad = {}, []
for l in open(sys.argv[1], encoding='utf-8'):
    m = re.match(r'(\w+) (\d+) (\d+) \| (.+)', l.strip())
    if m: D.setdefault((m[1], int(m[2])), {})[int(m[3])] = m[4].strip()
    elif l.strip(): bad.append(l.strip()[:60])
n = miss = 0
for (b, c), P in sorted(D.items()):
    f = f'{R}/content/{b}/src/{c:02d}.txt'; h, t = open(f, encoding='utf-8').read().split('= 번역\n', 1); X = re.split(r'(?m)^(?=# )', h)
    for i, w in P.items():
        if i >= len(X): bad.append(f'{b} {c} {i}'); continue
        if re.search(r'(?m)^pic ', X[i]): X[i] = re.sub(r'(?m)^pic .*$', 'pic ' + w, X[i])
        else: X[i] = X[i].rstrip('\n') + '\npic ' + w + '\n'
        n += 1
    miss += sum(not re.search(r'(?m)^pic ', x) for x in X[1:]); open(f, 'w', encoding='utf-8').write(''.join(X) + '= 번역\n' + t)
print('넣음', n, '낱말 없는 요점', miss, '틀린 줄', bad[:10])
