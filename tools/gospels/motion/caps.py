# 요점 해설(d)을 영상 자막으로 나눈다: 문장마다 끊고, 긴 문장은 쉼표·이음말 뒤에서 나눈다(한 번에 두 줄, 36자까지).
# 자막에서는 괄호 안 헬라어와 그 소리·뜻 풀이를 뺀다(해설 글에는 그대로 있다).
import re
MAX, IDEAL = 36, 25
def plain(d):
    d = re.sub(r'\s*\((?:[^()⟪⟫]|⟪[^⟫]*⟫)*⟪[^⟫]*⟫(?:[^()⟪⟫]|⟪[^⟫]*⟫)*\)', '', d)   # (⟪헬라어⟫, 소리: 뜻)
    d = re.sub(r'\s*\((?:\d+:)?\d+(?:[–,]\s*\d+)*절?\)', '', d)                        # (5:15) 같은 장절
    return re.sub(r'\s+', ' ', re.sub(r'[⟪⟫]', '', d)).strip()
def sentences(t):
    out, buf, q = [], '', 0
    for i, ch in enumerate(t):
        buf += ch
        if ch == '‘' or ch == '“': q += 1
        if ch == '’' or ch == '”': q = max(0, q - 1)
        nxt = t[i + 1] if i + 1 < len(t) else ' '
        if ch in '.?!' and q == 0 and nxt == ' ': out.append(buf.strip()); buf = ''
    if buf.strip(): out.append(buf.strip())
    return out
SOFT = re.compile(r'(고|며|자|면|서|지만|는데|은데|ㄴ데|니|되|도록|려고|때|뒤|후|나|듯|거나|려|채|므로|까지|부터|처럼|라며|다며|시고|시며)$')
MID = re.compile(r'(에게|에서|으로|로|와|과|에|은|는|이|가|께서|도)$')
def brk(prev, inq):
    w = prev.rstrip('’”')
    if prev.endswith((',', ':', ';')): c = 0
    elif SOFT.search(w): c = 3 if len(w) > 1 else 9
    elif MID.search(w): c = 9
    elif re.search(r'(을|를)$', w): c = 12
    else: c = 16
    return c + (7 if inq else 0)
def split(s):
    if len(s) <= MAX: return [s]
    ws = s.split(' '); n = len(ws); q, inq = 0, []
    for w in ws:
        q += len(re.findall('[‘“]', w)) - len(re.findall('[’”]', w)); inq.append(q > 0)
    INF = 1e9; best = [INF] * (n + 1); prv = [0] * (n + 1); best[0] = 0
    for j in range(1, n + 1):
        for i in range(j):
            L = len(' '.join(ws[i:j]))
            if L > MAX: continue
            c = best[i] + ((L - IDEAL) / 6) ** 2 + (22 if L < 9 else 0) + 6
            if j < n: c += brk(ws[j - 1], inq[j - 1])
            if c < best[j]: best[j] = c; prv[j] = i
    if best[n] >= INF: return [s]
    out = []; j = n
    while j: out.append(' '.join(ws[prv[j]:j])); j = prv[j]
    return out[::-1]
def captions(d): return [c for s in sentences(plain(d)) for c in split(s)]
def dur(c): return round(min(6.2, max(2.2, 1.0 + .118 * len(c))), 2)
if __name__ == '__main__':
    import sys, glob, importlib.util, os
    R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); b = sys.argv[1]
    for n in map(int, sys.argv[2:]):
        sp = importlib.util.spec_from_file_location('c', f'{R}/content/{b}/ch{n:02d}.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for i, p in enumerate(m.PTS, 1):
            cs = captions(p['d']); print(f'{n}-{i} {p["r"]} {sum(map(dur, cs)):.0f}초'); [print(f'   {k} {len(c):2d} {c}') for k, c in enumerate(cs)]
