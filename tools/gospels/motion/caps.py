# 요점 해설(d)을 영상 자막으로 나눈다: 문장마다 끊고, 긴 문장은 쉼표·이음말 뒤에서 나눈다(한 번에 두 줄, 36자까지).
# 자막에서는 괄호 안 헬라어와 그 소리·뜻 풀이를 뺀다(해설 글에는 그대로 있다).
import re
MAX, IDEAL = 36, 25
def plain(d):
    d = re.sub(r'\s*\((?:[^()⟪⟫]|⟪[^⟫]*⟫)*⟪[^⟫]*⟫(?:[^()⟪⟫]|⟪[^⟫]*⟫)*\)', '', d)   # (⟪헬라어⟫, 소리: 뜻)
    d = re.sub(r'\s*\((?:(?:[가-힣]{1,3}\s*)?\d+(?::\d+)?(?:\s*[–,-]\s*\d+(?::\d+)?)*[장절]?(?:;\s*)?)+\)', '', d)   # (5:15), (삼상 21:1–6), (창 1:27; 2:24) 같은 장절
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
NOT = {'그리고', '하고', '보고', '집으로', '모두', '누가', '하나', '나', '서로', '어찌하여', '자', '더러', '다니며', '일어나', '그러나', '뒤', '때', '하나가', '떠나'}
SAY = re.compile(r'(다고|라고|냐고|자고|라며|’라|’|”)$')   # 바로 뒤에 ‘하다·말하다’가 붙는 말
def brk(prev, inq, nxt=''):
    w = prev.rstrip('’”')
    if prev.endswith((',', ':', ';')): c = 0
    elif SOFT.search(w) and w not in NOT: c = 4 if len(w) > 1 else 12
    elif MID.search(w): c = 14
    elif re.search(r'(을|를)$', w): c = 16
    else: c = 22
    if re.match(r'(있|계시|계신|싶|않|못하)', nxt): c += 14                              # ‘먹고 / 있던’처럼 끊지 않게
    if re.match(r'(하시|하며|하자|하고|하십|합니|했|하지만|하니|하는|한다|하신)', nxt): c += 12  # ‘없다고 / 하시며’
    if SAY.search(prev) and re.match(r'(부르|말|묻|외치|대답|물으|간구|생각|전하|답하|이르)', nxt): c += 12
    if re.search(r'(데리고|가지고|들고|타고|메고|안고)$', prev) and re.match(r'(들어|나와|나가|와서|가서|오|가|건너|올라|내려)', nxt): c += 10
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
            c = best[i] + ((L - IDEAL) / 7) ** 2 + (20 if L < 9 else 0) + 6
            if j < n:
                b = brk(ws[j - 1], inq[j - 1], ws[j]); c += b + (12 if b >= 12 and any(w.endswith(',') for w in ws[i:j - 1]) else 0)  # 쉼표를 넘어와 다음 마디 한가운데서 끊지 않게
            if c < best[j]: best[j] = c; prv[j] = i
    if best[n] >= INF: return [s]
    out = []; j = n
    while j: out.append(' '.join(ws[prv[j]:j])); j = prv[j]
    return out[::-1]
def captions(d, b=()):  # b = 끊는 자리를 손으로 알려 줄 때: '때|귀신'은 그 사이에서 끊고, '곁에서+먹고'는 붙여 둔다
    t = plain(d)
    for h in b:
        m = '|' if '|' in h else '+'; l, r = h.split(m)
        if t.count(f'{l} {r}') != 1: raise SystemExit(f'자막 끊는 자리를 찾지 못함: {h} — {t}')
        t = t.replace(f'{l} {r}', l + {'|': '\x01', '+': '\x02'}[m] + r)
    return [c.replace('\x02', ' ') for s in sentences(t.replace('\x01', ' \x01')) for q in s.split('\x01') for c in split(q.strip())]
def same(c, d):  # 손으로 나눈 자막(c)이 요점 해설과 글자까지 같은지
    f = lambda t: re.sub(r'\s', '', t); return f(''.join(c)) == f(plain(d))
def dur(c): return round(min(6.2, max(2.2, 1.0 + .118 * len(c))), 2)
if __name__ == '__main__':
    import sys, glob, importlib.util, os
    R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); b = sys.argv[1]
    for n in map(int, sys.argv[2:]):
        sp = importlib.util.spec_from_file_location('c', f'{R}/content/{b}/ch{n:02d}.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        mv = f'{R}/content/{b}/motion.py'; MV = {}
        if os.path.exists(mv): sp = importlib.util.spec_from_file_location('v', mv); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v); MV = v.MV
        for i, p in enumerate(m.PTS, 1):
            q = MV.get(f'{n}-{i}', {}); cs = q.get('c') or captions(p['d'], q.get('b', ())); print(f'{n}-{i} {p["r"]} {sum(map(dur, cs)):.0f}초')
            for k, c in enumerate(cs): print(f'   {k} {len(c):2d} {c}' + ('  ▲' if not c.endswith(('.', ',', '?', '!')) and brk(c.split(' ')[-1], 0) > 4 else ''))
