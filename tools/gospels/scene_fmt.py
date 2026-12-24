# 장면 연출을 한 줄에 하나씩 적는 짧은 꼴을 읽는다(시편과 편지. content/<책>/scene.py가 부른다)
#   '@장'   '절 빛 이어지는소리:크기 … | 감각 한 줄'   '! 절 | 쉬운 번역의 낱말(끝에 >를 붙이면 끝날 때) | 한 번 나는 소리 dB'
# → S[장] = [(절, 빛, 이어지는 소리, 감각 한 줄)…], C[장] = [(절, 낱말, 소리, 크기 dB)…]
def read(T):
    S, C, n = {}, {}, 0
    for x in T.strip().split('\n'):
        if x[0] == '@': n = int(x[1:]); S[n], C[n] = [], []; continue
        a = [q.strip() for q in x.lstrip('! ').split('|')]
        if x[0] == '!': k, g = a[2].split(); C[n].append((f'{n}:{a[0]}', a[1], k, int(g)))
        else: v, l, *b = a[0].split(); S[n].append((f'{n}:{v}', l, ' '.join(b), a[1]))
    return S, C
