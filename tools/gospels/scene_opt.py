# 연출표(content/책/scene.py)의 소리 적는 법을 읽는다. build.py와 scene_check.py가 함께 쓴다
#   장면의 소리 줄: 이름:크기      양옆으로 넓게 깔리는 배경          wind:.6
#                  이름:크기@자리  한쪽에서만 나는 배경(-1 왼쪽 … 1 오른쪽)  fire:.5@-.4
#                  이름*초:dB      그 장면 동안 몇 초마다 드문드문 나는 작은 소리(때·자리·멀기는 저절로 달라진다)  lambs*14:-16
#                  #자리           울림: house 집·작은 방  hall 회당·성전의 넓은 방  cave 굴·무덤  court 돌로 된 뜰  hills 산과 골짜기
#   한 번 나는 소리의 다섯째 칸(띄어서 여럿): L R(보통) LL RR(끝) l r(조금) C(가운데) · L>R 움직임 · near mid far 멀기 · +400 -250 낱말에서 몇 ms 뒤·앞 · x3/600 세 번을 0.6초쯤마다 · r.9 빠르기(높이도 함께)
import re
ROOMS = ('house', 'hall', 'cave', 'court', 'hills'); P = {'LL': -.9, 'L': -.6, 'l': -.3, 'C': 0, 'r': .3, 'R': .6, 'RR': .9}; D = {'near': 0, 'mid': .4, 'far': .8}
def bed(q):  # 장면의 소리 줄 → (배경 [[이름, 크기, 자리?]…], {r: 울림, x: [[이름, 초, dB]…]})
    B, o = [], {}
    for t in q.split():
        if t[0] == '#': assert t[1:] in ROOMS, f'모르는 울림 {t}'; o['r'] = t[1:]; continue
        m = re.fullmatch(r'([\w-]+)\*(\d+(?:\.\d+)?):(-\d+)', t)
        if m: o.setdefault('x', []).append([m[1], float(m[2]), int(m[3])]); continue
        m = re.fullmatch(r'([\w-]+)(?::(\d*\.?\d+))?(?:@(-?\d*\.?\d+))?', t); assert m, f'소리 줄을 못 읽음 {t}'
        B.append([m[1], float(m[2] or 1)] + ([float(m[3])] if m[3] else []))
    return B, o
def opt(s):  # 다섯째 칸 → {p, q, d, w, n, e, r}
    o = {}
    for t in s.split():
        if t in P: o['p'] = P[t]
        elif re.fullmatch(r'(LL?|l|C|r|RR?)>(LL?|l|C|r|RR?)', t): a, b = t.split('>'); o['p'], o['q'] = P[a], P[b]
        elif t in D: o['d'] = D[t]
        elif re.fullmatch(r'[+-]\d+', t): o['w'] = int(t)
        elif re.fullmatch(r'x\d+(/\d+)?', t): a, _, b = t[1:].partition('/'); o['n'] = int(a); o['e'] = int(b or 500)
        elif re.fullmatch(r'r\d?\.\d+', t): o['r'] = float(t[1:])
        else: raise ValueError(f'모르는 말 {t}')
    return {k: v for k, v in o.items() if not (k == 'd' and v == 0)}
