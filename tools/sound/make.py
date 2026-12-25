# 듣기의 배경 소리와 한 번 나는 소리 만들기(12/24 사용자 요청: “그 장면에 대해서 배경소리 … 오감으로 생생하게”).
# 재료: 미국 국립공원관리청의 녹음(공공 저작물)과 FSD50K의 CC0 녹음(아래 번호는 freesound의 번호), 나머지는 여기서 만든 소리. 출처는 sounds.json에 적힌다.
# 쓰는 법: python make.py <재료 폴더> <나올 폴더> [이름…]   (재료 폴더: fsd/a/<번호>.wav, web/nps/*.mp3, web/yl/a/*.mp3. numpy, scipy, ffmpeg)
import sys, os, re, json, glob, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, stft, istft
SR = 32000; SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(7); USED = set()
db = lambda x: 10 ** (x / 20)
def raw(k):  # 숫자: CC0 녹음, 글자: 국립공원 녹음
    if str(k).isdigit(): p = f'{SRC}/fsd/a/{k}.wav'
    elif re.match(r'(wail|howl|hos|nail)\d', str(k)): p = f'{SRC}/voice/{k}.wav'  # 설계한 목소리(tools/sound/crowd.py)
    else: p = (glob.glob(f'{SRC}/web/nps/{k}.mp3') + glob.glob(f'{SRC}/web/yl/a/*{k}*.mp3'))[0]
    USED.add(str(k)); return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').astype(float)
def flt(x, hp=0, lp=0, o=4):
    if hp: x = sosfiltfilt(butter(o // 2, hp, 'high', fs=SR, output='sos'), x)
    if lp: x = sosfiltfilt(butter(o // 2, min(lp, SR / 2 - 200), 'low', fs=SR, output='sos'), x)
    return x
def cut(k, a=0, b=None, hp=40, lp=0, fi=.01, fo=.08, g=0):  # 잘라서 다듬기
    x = raw(k); x = x[int(a * SR):int(b * SR) if b else None]; x = flt(x, hp, lp).copy(); n, m = min(len(x) // 2, int(fi * SR)), min(len(x) // 2, int(fo * SR))
    if n: x[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    if m: x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return x / (np.abs(x).max() + 1e-9) * db(g)
def loud(x, w=.4):  # 짧은 때의 크기(가장 큰 0.4초, 사람 귀의 느낌에 맞춘 거름)
    y = sosfilt(butter(1, 150, 'high', fs=SR, output='sos'), x); y = y + .6 * sosfilt(butter(1, 1500, 'high', fs=SR, output='sos'), x); n = max(1, int(w * SR)); c = np.cumsum(np.r_[0, y ** 2]); m = (c[n:] - c[:-n]) / n if len(y) > n else np.array([np.mean(y ** 2)]); return 10 * np.log10(m + 1e-12)
def level(x, to, how='mean'): L = loud(x); return x * db(to - (10 * np.log10(np.mean(10 ** (L / 10))) if how == 'mean' else L.max()))
def even(x, w=2.0, k=.7):  # 오래 이어지는 소리의 크기를 고르게
    n = min(int(w * SR), len(x) - 1); c = np.cumsum(np.r_[0, np.pad(x ** 2, (n // 2, n - n // 2 - 1), 'reflect')]); e = np.sqrt((c[n:] - c[:-n]) / n) + 1e-6; return x * (np.median(e) / e) ** k
def tame(x, k=4): r = np.sqrt(np.mean(x ** 2)) * k; return np.tanh(x / r) * r  # 튀는 것을 누그러뜨리기
def loop(x, L, xf=2.5):  # 끝과 처음이 이어지는 고리
    n, m = int(L * SR), int(xf * SR)
    while len(x) < n + m:
        k = min(m, len(x) // 3); t = np.linspace(0, np.pi / 2, k); x = np.r_[x[:-k], x[-k:] * np.cos(t) + x[:k] * np.sin(t), x[k:]]
    t = np.linspace(0, np.pi / 2, m); y = x[:n].copy(); y[:m] = y[:m] * np.sin(t) + x[n:n + m] * np.cos(t); return y
def mix(L, *P):  # [(소리, 때(초), 크기 dB)…]
    y = np.zeros(int(L * SR))
    for x, t, g in P:
        a = int(t * SR); m = min(len(x), len(y) - a)
        if m > 0: y[a:a + m] += x[:m] * db(g)
    return y
def loopy(x): m = int(.5 * SR); t = np.linspace(0, np.pi / 2, m); y = x.copy(); y[:m] = y[:m] * np.sin(t); y[-m:] = y[-m:] * np.cos(t); return y  # 이은 자리를 부드럽게
def around(x, k): return np.roll(x, int(k * SR))
def room(x, rt=1.2, wet=.35, pre=.015, lp=5000, wrap=False):  # 울림. wrap: 고리
    n = int(rt * SR); ir = rng.standard_normal(n) * 10 ** (-3 * np.arange(n) / n); ir = flt(ir, 120, lp); ir /= np.sqrt(np.sum(ir ** 2)); z = np.r_[np.zeros(int(pre * SR)), ir]
    w = fftconvolve(np.r_[x, x] if wrap else np.r_[x, np.zeros(n)], z); w = w[len(x):2 * len(x)] if wrap else w[:len(x) + n]; d = x if wrap else np.r_[x, np.zeros(n)]; return d * (1 - wet) + w * wet
def lfo(n, f, lo=0, hi=1):  # 느리게 오르내리는 값(f: 1초에 몇 번쯤)
    m = max(4, int(n / SR * f) + 4); p = rng.random(m); t = np.linspace(0, m - 1.001, n); i = t.astype(int); u = t - i; u = u * u * (3 - 2 * u); return lo + (hi - lo) * (p[i] * (1 - u) + p[np.minimum(i + 1, m - 1)] * u)
def paint(L, shape):  # 때마다 달라지는 빛깔의 바람 소리: shape(f, t) → 크기
    n = int(L * SR); f, t, Z = stft(rng.standard_normal(n), SR, nperseg=1024); M = shape(f[:, None], t[None, :]); return istft(Z * M, SR, nperseg=1024)[1][:n]
def bump(f, c, w): return np.exp(-.5 * (np.log2((f + 1) / c) / w) ** 2)

def wind(L, c=(180, 420), howl=0, hiss=.15):
    g = lambda f, lo, hi: np.interp(np.linspace(0, 1, 4000), np.linspace(0, 1, 4000), lfo(4000 * 8, 0, 0, 1)[:4000])
    T = np.linspace(0, L, 400); e = np.interp(T, np.linspace(0, L, int(L * .45) + 2), .35 + .65 * rng.random(int(L * .45) + 2)); q = np.interp(T, np.linspace(0, L, int(L * .7) + 2), rng.random(int(L * .7) + 2))
    U = np.linspace(0, L, int(L * 60)); w = sum(a * np.interp(U, np.linspace(0, L, int(L * f) + 2), rng.standard_normal(int(L * f) + 2)) for f, a in ((1.3, .20), (3.1, .15), (7, .10)))  # 바람은 큰 숨결 위에 잔 떨림이 얹힌다
    E = lambda t: np.interp(t, T, e) * np.exp(np.interp(t, U, w)); Q = lambda t: np.interp(t, T, q)
    def s(f, t):
        a = E(t); m = a * bump(f, c[0] + (c[1] - c[0]) * a, .9) + hiss * a ** 2 * bump(f, 2600, .8)
        if howl:
            for b, k in ((430, .09), (690, .07), (1040, .06)): h = b * (.82 + .36 * Q(t)); m = m + howl * a ** 2 * bump(f, h, k)
        return m
    return flt(paint(L, s), 70)
def ring(n, F, D): t = np.arange(n) / SR; return sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t) for f, d, a in zip(F, D, np.linspace(1, .4, len(F))))
def creak(L, f0=26, f1=48, seed=1):  # 나무가 뒤틀리며 삐걱거리는 소리: 붙었다 미끄러지는 짧은 두드림을 나무의 울림에 통과시킨다
    r = np.random.default_rng(seed); n = int(L * SR); p = np.zeros(n); t = .0
    while t < L - .02:
        u = t / L; f = f0 + (f1 - f0) * np.sin(np.pi * u) ** 1.2; p[int(t * SR)] = (.4 + .6 * r.random()) * np.sin(np.pi * min(1, u * 1.02)) ** .6; t += (1 + .22 * r.standard_normal()) / f
    y = fftconvolve(p, ring(int(.06 * SR), [310, 540, 870, 1310, 2150], [.012, .010, .007, .005, .003]))[:n]; return y / np.abs(y).max()
def pluck(f, L=2.6, b=.5, s=0):  # 줄 뜯는 소리(칼플러스–스트롱)
    r = np.random.default_rng(int(f * 10) + s); N = int(SR / f); d = flt(np.r_[r.uniform(-1, 1, N), np.zeros(200)], 0, 4500)[:N]; y = np.zeros(int(L * SR)); y[:N] = d
    for i in range(N, len(y), N): e = min(N, len(y) - i); a = y[i - N:i]; y[i:i + e] = (.996 * (b * a + (1 - b) * np.r_[y[i - N - 1] if i > N else 0, a[:-1]]))[:e]
    return y * np.exp(-np.arange(len(y)) / SR / 1.6)
def drum(f=92, L=.7, s=0): t = np.arange(int(L * SR)) / SR; r = np.random.default_rng(s); return (np.sin(2 * np.pi * (f * t + 5 * (1 - np.exp(-t * 28)) / 4)) * np.exp(-t * 7) + .25 * flt(r.standard_normal(len(t)), 700, 3500) * np.exp(-t * 60))
def voice(f, L, F=(400, 780, 2300), vib=5.1, s=0, dep=.006):  # 사람 목소리 같은 긴 음(노래하듯). f: 높이의 길(배열이나 수)
    r = np.random.default_rng(s); n = int(L * SR); t = np.arange(n) / SR; f = np.interp(t, np.linspace(0, L, len(f)), f) if np.ndim(f) else np.full(n, float(f)); f = f * (1 + dep * np.sin(2 * np.pi * vib * t + r.random() * 6) + .003 * np.interp(t, np.linspace(0, L, int(L * 3) + 2), r.standard_normal(int(L * 3) + 2)))
    ph = 2 * np.pi * np.cumsum(f) / SR; y = np.zeros(n)
    for k in range(1, 40):
        h = f * k; A = sum(a / (1 + ((h - c) / w) ** 2) for c, w, a in zip(F, (90, 120, 260), (1, .55, .12))); y += np.where(h < 6000, A / k ** .55, 0) * np.sin(k * ph + r.random() * 6)
    return y + .02 * flt(r.standard_normal(n), 800, 4000) * np.std(y) * 6
def swell(n, a, r): e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2; e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2; return e

BED, HIT = {}, {}
bed = lambda f: BED.setdefault(f.__name__, f); hit = lambda f: HIT.setdefault(f.__name__, f)
# ── 이어지는 소리 ──
@bed
def lake(): x = even(flt(raw(376796), 90), 3, .5); return loop(x, 21)
@bed
def surf(): a = loop(even(flt(raw(222468), 60), 3, .6), 12); b = loop(even(flt(raw(376799), 60), 3, .4), 18); return level(b, -20) + np.resize(level(a, -24), len(b))
@bed
def gale():  # 거센 바람: 큰 숲을 지나는 바람(녹음) 위에 만든 바람
    x = raw('WindInTrees')[100 * SR:124 * SR]; x = even(flt(x, 180), 3, .3); a = loop(wind(21, (230, 560), .45, .34), 18); return level(a, -20) + level(loop(x, 18) * lfo(18 * SR, .6, .5, 1.2), -21)
@bed
def wind_(): return loop(wind(24, (170, 380), .25, .16), 21)
@bed
def breeze(): x = raw('WindInTrees'); return loop(even(flt(x[60 * SR:86 * SR], 220), 4, .4), 20)
@bed
def river(): a = loop(flt(raw(215709), 120), 12); b = loop(flt(raw(349388), 80, 6000), 12 * 1); return level(a, -20) + level(b, -23)
@bed
def night(): a = loop(even(flt(raw(210585), 1500), 2, .5), 12); b = loop(even(flt(raw('crickets'), 1200), 2, .5), 24, 2); return level(np.resize(a, len(b)), -20) + level(b, -25)
@bed
def birds(): x = tame(raw(392635), 6); return loop(flt(x, 1100, 12000), 18, 2)
@bed
def dawn(): x = raw('DawnChorus'); return loop(even(flt(x[4 * SR:32 * SR], 900), 3, .4), 23, 3)
@bed
def fire():  # 모닥불: 타닥타닥 튀는 장작(실제 녹음) 아래로 낮게 너울대는 불길
    x = flt(raw(410404), 60); a = loop(tame(even(x, 3, .5), 7), 15, 1.6); n = len(a); r = np.random.default_rng(4); f = loopy(flt(r.standard_normal(n), 60, 420) * np.clip(lfo(n, 6, .25, 1) * lfo(n, .8, .6, 1), 0, 1)); return level(a, -21) + level(f, -27)
def many():  # 바깥의 사람들: 여러 녹음을 겹친다
    a = loop(even(flt(raw(199340), 160, 6000), 1.5), 20); b = loop(even(flt(raw(23640), 180, 5000), 1.5), 13); c = loop(even(flt(raw(244947), 180, 5000), 1.5), 14); return a, np.resize(b, 20 * SR), np.resize(c, 20 * SR)
@bed
def crowd(): a, b, c = many(); return level(a + around(a, 8.3) * .7, -20) + level(loopy(b), -23) + level(loopy(c), -23)
def murmur(): a = loop(even(flt(raw(17123), 200, 4200), 1.2), 14); b = loop(even(flt(raw(267251), 200, 4200), 1.2, .8), 14); c = loop(even(flt(raw(333395), 200, 4200), 1.2), 14); return level(a, -20) + level(around(b, 4), -22) + level(around(c, 7), -21) + level(around(a, 6.1), -23)
@bed
def people(): return flt(room(murmur(), .5, .4, wrap=True), 180, 3200)  # 집 안의 사람들
@bed
def temple():  # 돌로 된 넓은 뜰: 사람들과 비둘기
    a, b, c = many(); y = room(level(a + around(a, 7) * .8, -20) + level(loopy(c), -22), 1.7, .4, .03, 4200, wrap=True); d = loop(flt(raw(319512), 250, 2500), 10); return y + level(room(np.resize(d, len(y)), 1.5, .5, wrap=True), -30)
@bed
def feast():  # 왕의 잔치: 사람들, 뜯는 줄, 손북
    L = 16; h = room(murmur(), 1.1, .4, wrap=True); h = np.resize(h, int(L * SR)); S = [146.8, 164.8, 174.6, 196, 220, 233.1, 261.6, 293.7]; M = [0, 4, 3, 4, 5, 4, 3, 2, 1, 3, 2, 1, 0, 2, 1, 0, 4, 7, 6, 5, 4, 5, 3, 4, 2, 3, 1, 2, 0, 1, 0, 0]; b = L / 32
    y = np.zeros(int((L + 3) * SR))
    for i, m in enumerate(M):
        for f, g in ((S[m] * 2, 1), (S[0] if i % 8 == 0 else S[4] if i % 8 == 4 else 0, .7)):
            if f: p = pluck(f, 2.6, .5, i); a = int(i * b * SR); y[a:a + len(p)] += p * g * .5
        if i % 4 in (0, 3) or i % 8 == 6: p = drum(92 if i % 4 == 0 else 135, .7, i); a = int(i * b * SR); y[a:a + len(p)] += p * (.75 if i % 4 == 0 else .4)
        if i % 2: p = cut(375715, 0, .5, 1200); a = int(i * b * SR); y[a:a + len(p)] += p * .16
    n = int(L * SR); y[:len(y) - n] += y[n:]; return level(room(y[:n], .9, .3, wrap=True), -20) + level(h, -23) + level(np.resize(loop(flt(raw(403058)[:int(5.6 * SR)], 200, 4500), 4), n) * lfo(n, .3), -34)
@bed
def boat():  # 배 안: 뱃머리에 댄 마이크로 잡은 나무 소리, 뱃전에 찰싹이는 물, 낮게 늦춘 나무 삐걱임
    a = loop(even(flt(raw(100400), 60, 7000), 2, .4), 22); b = loop(even(flt(raw(376796), 200), 3, .5), 22); slow = lambda x, r: np.interp(np.arange(0, len(x), r), np.arange(len(x)), x)
    k = [slow(cut(398746, 1, 5, 150, 4000, fi=.3, fo=.6), .5), slow(cut(275471, .9, 4, 150, 4000, fi=.2, fo=.5), .42)]; C = mix(22, (k[0], 1, 0), (k[1], 12, -4)); return level(a, -21) + level(b, -23) + level(room(flt(C, 90, 2600), .3, .25, wrap=True), -31)
@bed
def wail():  # 여럿이 슬피 우는 소리: 설계한 목소리의 통곡이 엇갈린다
    L = 24; f = lambda k, a, b, lp=6500: tame(flt(raw(k)[int(a * SR):int(b * SR)], 160, lp), 4); y = np.zeros(L * SR)
    for k, a, b, t, d in (('wail2.5', 0, 8.6, 0, 0), ('wail0.5', .5, 7.8, 9.5, 0), ('wail5.5', 0, 8.6, 5, -2), ('wail2.5', 4, 8.6, 18.5, -2), ('wail0.5', 1.8, 5, 3.6, -4), ('wail1.5', 2, 8, 15, -2), ('wail3.5', 0, 6, 11, -5), ('wail5.5', 1, 8, 19, -4), ('wail1.5', 2, 7, 7.5, -4)):  # 흐느끼는 녹음은 웃음처럼 들려서 쓰지 않는다
        x = level(f(k, a, b), -20) * db(d); x = x * swell(len(x), .15, .5); i = (np.arange(len(x)) + int(t * SR)) % len(y); np.add.at(y, i, x)
    return room(y, .7, .3, .015, 4500, wrap=True)
@bed
def mob(): x = loop(flt(raw(316640), 150, 5500), 9, 1.5); return level(x, -20) + level(around(x, 4.1), -23)
@bed
def dark():  # 어둠: 낮은 울림
    L = 20; n = int(L * SR); t = np.arange(n) / SR; y = sum(a * np.sin(2 * np.pi * round(f * L) / L * t + p) * (1 + .4 * np.sin(2 * np.pi * k / L * t + p)) for f, a, p, k in ((55, 1, 0, 2), (82.5, .55, 1, 3), (110.2, .35, 2, 1), (164.6, .12, 3, 4), (58.1, .3, 4, 2))); return level(y, -22) + level(loop(wind(23, (110, 190), .0, .05), L), -24)
@bed
def flock(): return loop(flt(raw(362283), 200, 7000), 12, 1.5)
@bed
def hogs(): x = tame(raw(233179), 5); return level(loop(flt(x, 90), 17, 2), -20) + level(around(loop(flt(x, 90, 4000), 17, 2), 8), -25)
@bed
def heaven():  # 하늘이 열림: 멀리서 여럿이 부르는 듯한 긴 음
    L = 16; y = sum(voice(f, L + 4, (620, 1050, 2600), 4.6 + .2 * i, i, .005) * g for i, (f, g) in enumerate(((146.8, .7), (220, .9), (221.1, .6), (293.7, .9), (294.9, .6), (370, .55), (440, .5), (441.6, .35), (587.3, .22)))); return room(loop(flt(y, 120, 5000), L, 3), 3.0, .65, .03, wrap=True)
@bed
def whisper(): x = tame(raw(193812)[int(1.6 * SR):int(8.6 * SR)], 4); a = loop(flt(x, 300, 7000), 5.5, 1.2); return level(np.resize(a, 11 * SR), -20) + level(np.resize(loop(flt(x[SR:], 300, 5000), 11 / 3, 1.0), 11 * SR), -25)
@bed
def hens(): return loop(flt(raw('chickens'), 200, 9000), 12, 2)
def shouts(K, L, seed, spread, lp=4500, times=3):  # 설계한 목소리 여럿이 저마다 외치는 무리. 조금씩 다른 높이와 때로 거듭 겹친다
    r = np.random.default_rng(seed); y = np.zeros(int(L * SR))
    for k in K:
        x = tame(flt(raw(k), 160, lp), 4); x = level(x, -20)
        for _ in range(times): q = r.uniform(.9, 1.12); z = np.interp(np.arange(0, len(x), q), np.arange(len(x)), x) * db(-r.uniform(0, spread)); a = int(r.random() * len(y)); i = (np.arange(len(z)) + a) % len(y); np.add.at(y, i, z)
    return y
@bed
def hosanna(): return room(shouts([f'hos{i}.5' for i in range(6)], 14, 3, 9), 1.0, .4, .02, wrap=True)
@bed
def nailcry(): return room(shouts([f'nail{i}.5' for i in range(6)], 12, 4, 9), 1.3, .45, .02, wrap=True)
# 12/24 저녁에 더한 것(마태복음부터 다른 책의 연출에)
@bed
def rain(): a = loop(flt(raw(323427), 150), 11, .4); b = loop(even(flt(raw(398739)[int(.8 * SR):int(15.5 * SR)], 250), 2, .5), 11, 3); a = np.resize(a, 22 * SR); return level(a, -20) + level(np.resize(b, 22 * SR), -28)
@bed
def flood(): a = loop(flt(raw(348826)[int(1.5 * SR):int(25 * SR)], 60, 5000), 18, 3); b = np.resize(loop(flt(raw(44880), 40, 900), 9, .8), 18 * SR); return level(a, -21) + level(b * lfo(18 * SR, .5, .6, 1.2), -23)
@bed
def frogs(): a = loop(flt(raw(391520), 250, 9000), 3.5, .6); b = loop(flt(raw(396491), 250, 9000), 2.6, .7); n = 14 * SR; return room(level(np.resize(a, n), -20) + level(np.resize(b, n), -22) + level(around(np.resize(a, n), 1.7), -25), .8, .25, wrap=True)
@bed
def flies(): x = tame(flt(raw(237039), 180, 7000), 3); return level(loop(x, 18, 2.5), -20) + level(around(loop(x, 18, 2.5), 7.3), -23)
@bed
def hail(): a = loop(even(flt(raw(232288)[int(.6 * SR):int(16.5 * SR)], 300), 2, .5), 13, 2.5); return level(a, -20) + level(around(a, 5.1), -23) + level(loop(tame(flt(raw(178571)[int(12 * SR):int(26 * SR)], 400), 5), 13, .9), -26)
@bed
def herd():  # 소와 염소와 양의 떼
    n = 20 * SR; f = np.resize(loop(flt(raw(362283), 200, 7000), 12, 1.5), n); y = level(f, -23); far = lambda k, a, b, lp: room(cut(k, a, b, 120, lp, fi=.1, fo=.4), .8, .35, .02)
    for x, t, g in ((far(233145, .7, 2.3, 4000), 1.0, -3), (far(401636, 1.0, 3.8, 4500), 6.2, -5), (far(233145, 3.2, 5.0, 3500), 12.4, -5), (far(380042, .25, 1.7, 6000), 4.0, -8), (far(414541, 1.2, 2.9, 6000), 9.8, -8), (far(385913, 2.3, 4.5, 6000), 16.0, -10)):
        i = (np.arange(len(x)) + int(t * SR)) % n; np.add.at(y, i, x * db(g) * .32)
    return y
# ── 한 번 나는 소리 ──
@hit
def rooster(): return room(cut(391313, 0, 2.3, 200), .8, .22)
@hit
def rooster2(): return room(cut(429706, 4.4, 7.6, 200), 1.0, .3)
@hit
def bees(): return cut(273214, 3, 9, 150, fi=1.2, fo=2)
@hit
def locust(): return cut('grasshopper', 0, 2.9, 600, fi=.1, fo=.3)
@hit
def wings(): return mix(3, (cut(207387, .15, 2.6, 150), 0, 0), (cut(153277, 0, .9, 120, 7000), .1, -8))
@hit
def flurry(): x = cut(207387, .15, 2.4, 150); return mix(4.6, *[(x[int(j * .11 * SR):], .1 + .33 * j, -j % 5 - 1) for j in range(8)], (cut(138029, 1, 5, 300, fi=.4), .3, -6))
@hit
def lambs(): return mix(3.4, (cut(380042, .25, 1.7, 200), 0, -2), (cut(414541, 1.2, 2.9, 200), 1.6, -5))
@hit
def stampede():  # 비탈을 내리닫는 떼와 물에 빠지는 소리
    x = cut('horsebackriders', 2, 14, 90, 6000, fi=.3, fo=.3); q = np.interp(np.arange(0, len(x), 1.7), np.arange(len(x)), x)[:int(5 * SR)]; q = q * swell(len(q), .8, 1.0); s = cut(417752, 0, 5, 80)
    return mix(7.8, *[(q[int(i * .17 * SR):], .02 * i, -i) for i in range(5)], (s, 4.0, 0), (s[2000:], 4.7, -2), (cut(212143, 0, 2, 80), 4.3, -3), (cut(233178, 0, 3.6, 100), .4, -4), (cut(233178, .3, 3.6, 100), 1.9, -5), (cut(233183, 0, 1.6, 100), 3.4, -7))
@hit
def dog(): return cut(344955, 0, 2.7, 150, fo=.3)
@hit
def hooves(): return cut('horsebackriders', 6, 12, 90, 9000, fi=.5, fo=1.4)
@hit
def steps(): return cut(431893, .2, 5.6, 80, 9000, .3, .9)  # 흙길을 걷는 발
@hit
def gravel(): return cut(419931, 1, 6, 120, fi=.3, fo=.8)
@hit
def flee(): x = cut(174936, .3, 5.4, 120); return mix(6.2, (x * np.linspace(1, .25, len(x)), 0, 0), (x[int(.13 * SR):] * np.linspace(1, .2, len(x) - int(.13 * SR)), .35, -5), (cut(316924, 0, 1.6, 100), .1, -6))
@hit
def march():  # 칼과 몽둥이를 든 무리: 여럿의 발소리와 쇠붙이
    r = np.random.default_rng(5); a = flt(raw(431893), 70, 9000); c = cut(386213, 0, None, 900, 9000, .004, .2); P = [(shift(a, .86 + .06 * j)[int((.1 + .23 * j) * SR):], .05 * j, -j) for j in range(6)]
    y = mix(6.4, *P); y *= swell(len(y), .5, 1.4); return y / np.abs(y).max() + mix(6.4, *[(shift(c, r.uniform(.8, 1.4)), .4 + 5 * r.random(), -13 - 5 * r.random()) for _ in range(10)])
@hit
def splash(): return cut(212143, 0, 1.9, 70, fo=.3)
@hit
def rise(): return mix(4.2, (cut(417752, .1, 3.0, 90, fi=.1, fo=.8), 0, 0), (cut(399577, .4, 3, 200), 1.1, -8))  # 물에서 올라옴
@hit
def net(): return mix(3.4, (flt(rng.standard_normal(int(.5 * SR)), 900, 6000) * swell(int(.5 * SR), .35, .12) * .25, 0, 0), (cut(425314, 2.2, 3.3, 300, fi=.02, fo=.4), .5, -2), (cut(399577, .45, 3, 200), .62, -6))  # 그물 던지기
@hit
def oars(): return mix(7.5, (cut(316579, 0, 1.7, 90), 0, 0), (cut(316580, 0, 1.3, 90), 2.3, -1), (cut(316579, .05, 1.7, 90), 4.6, -2))  # 노 젓기
@hit
def wave(): return cut(222468, 2, 7, 60, fi=.6, fo=1.6)
@hit
def pour(): return cut(419738, 1.3, 5.2, 150, fi=.08, fo=.5)
@hit
def ooze(): return mix(4.2, (cut(214336, 0, .9, 300, 9000), 0, -3), (cut(162894, 5.2, 8.6, 120, 4500, fi=.3, fo=.9), .7, -4))  # 옥합이 깨지고 향유가 흐름
@hit
def wine(): return room(shift(cut(386439, 3.2, 7.4, 120, 7000, .15, .7), .92), .4, .12)  # 잔에 따름
@hit
def bread(): return mix(2.6, (cut(235905, .15, 1.3, 300), 0, 0), (cut(400653, 8.7, 9.3, 500), 1.1, -10))  # 빵을 뗌
@hit
def eat(): return cut(175279, 1.0, 5.6, 200, fi=.2, fo=.6)
@hit
def tear(): return mix(2.3, (cut(378297, 0, 1.7, 150, 9000, .02, .3), 0, 0), (cut(389805, .1, .95, 200, 9000, .01, .1), .62, -2))  # 겉옷을 찢는다(실제 천)
@hit
def veil():  # 큰 휘장이 위에서 아래까지 찢어짐: 두꺼운 천을 느리고 낮게, 뒤에 낮은 울림
    a, b = cut(378297, 0, 1.7, 90, 8000, .02, .3), cut(389805, .1, .95, 90, 8000, .01, .1); n = int(5 * SR); w = flt(np.random.default_rng(6).standard_normal(n), 34, 150) * swell(n, 1.2, 2.6); return room(mix(6.6, (shift(a, .5), .1, -2), (shift(b, .45), 1.7, -1), (shift(a, .42), 2.4, 0), (w / np.abs(w).max(), .6, -7)), 1.8, .34, .03)
@hit
def coin(): a = cut(423331, 0, None, 500, 0, .003, .2); return room(mix(2, (shift(a, 1.22), 0, 0), (shift(a, 1.36), .72, -2)), 1.6, .28)  # 렙돈 두 닢
@hit
def coins(): return room(mix(4.4, (cut(235480, 0, 3.2, 300), 0, 0), (cut(349278, 0, .7, 500), .5, -6), (cut(349275, 0, .7, 500), 1.0, -8)), 1.6, .25)
@hit
def tables():  # 탁자를 둘러엎음
    w = cut('SplitLogs', 24, 26.4, 60); return room(mix(5.0, (w, 0, -2), (cut(400653, 0, .8, 80), .1, -4), (cut(237937, 0, .8, 60), .25, -4), (cut(235480, 0, 3.4, 300), .3, 0), (cut(235480, 0, 3, 300, 9000), 1.1, -2), (cut(349278, 0, .7, 500), 1.7, -6), (cut(235480, .1, 3, 300), 2.2, -6)), 1.0, .22)
@hit
def roof(): return mix(5.4, (cut(400653, .1, 2.2, 90), 0, 0), (cut(354099, 0, 2.2, 100), 1.6, -1), (cut(400653, 7.8, 10.6, 90), 2.6, -3), (cut(411070, 0, 2.2, 300, fo=.8), 3.0, -14))  # 지붕을 뜯음
@hit
def chains(): a = cut(386213, 0, None, 200, 0, .004, .2); return room(mix(3.8, (a, 0, 0), (shift(a, 1.13), .5, -7), (shift(a, .92), 1.15, -3), (shift(a, 1.25), 1.6, -9), (shift(a, 1.05), 2.3, -5), (shift(a, .86), 2.75, -8)), .9, .25)  # 쇠사슬
@hit
def howl(): return room(cut('howl1.5', 0, 3.9, 200, 3600, fi=.1, fo=.8), 1.9, .55, .06, 2800)  # 산에서 들리는 먼 부르짖음
@hit
def blade(): return cut(387957, .35, 2.2, 700, fi=.01, fo=.7)
@hit
def lash(): return room(cut(149897, 0, 1.6, 500, fo=.3), .5, .15)
@hit
def nails(): return room(cut(420105, 25.3, 29.3, 150, 7000, .02, .3), 1.6, .3, .03, 4200)  # 멀리서 못 박는 소리
@hit
def knock(): return cut(237937, 0, .8, 80)
@hit
def thunder(): return cut(399326, 0, 9, 25, fi=.2, fo=3)
@hit
def crack(): return cut(397952, 0, 9, 25, fi=.05, fo=3)
@hit
def quake():  # 땅이 흔들림
    L = 7; n = int(L * SR); e = swell(n, 1.6, 3.2); y = flt(rng.standard_normal(n), 24, 95) * lfo(n, 5, .5, 1) * e; r = np.random.default_rng(9); g = [(flt(r.standard_normal(int(.12 * SR)), 300, 3000) * np.exp(-np.arange(int(.12 * SR)) / SR * r.uniform(25, 60)), 1 + 5 * r.random() ** .8, -16 - 10 * r.random()) for _ in range(70)]; return level(y, -18) + mix(L, *g) * .35
@hit
def stone():  # 큰 돌이 굴러감: 돌끼리 부딪고 긁히는 소리(실제)를 낮추고 바닥의 울림을 깐다
    L = 5.2; n = int(L * SR); r = np.random.default_rng(3); a = shift(cut(363114, 0, None, 60, 5000, .3, .8), .68)[:n]; b = shift(cut(390858, 0, None, 60, 5000, .1, .1), .55); low = flt(r.standard_normal(n), 30, 130) * lfo(n, 2.2, .3, 1) * swell(n, .6, 1.4)
    return room(mix(L, (a / np.abs(a).max() * swell(len(a), .4, 1.2), 0, 0), (np.resize(b, int(4.4 * SR)) * swell(int(4.4 * SR), .5, 1.2), .3, -4), (low / np.abs(low).max(), 0, -2)), 1.3, .26)
@hit
def leaves(): return cut(411070, .1, 5.2, 400, fi=.3, fo=.9)
@hit
def wheat(): return cut(411070, 1.4, 6.4, 1200, fi=.6, fo=1.2)
@hit
def sickle(): x = flt(rng.standard_normal(int(.42 * SR)), 1500, 8000) * swell(int(.42 * SR), .3, .1); return mix(3.6, *[(x, .15 + 1.15 * i, 0) for i in range(3)], *[(cut(411070, .3 + i, .9 + i, 900), .4 + 1.15 * i, -3) for i in range(3)])
@hit
def sigh(): return cut(389651, .15, 2.0, 150, fi=.03, fo=.4)
@hit
def heart(): t = np.arange(int(.22 * SR)) / SR; h = np.sin(2 * np.pi * 52 * t) * np.exp(-t * 22) * np.clip(t * 220, 0, 1); return mix(6.2, *[(h, .1 + .95 * i, -i * .8) for i in range(6)], *[(h, .1 + .95 * i + .3, -4 - i * .8) for i in range(6)]) + 0
@hit
def kids(): return mix(6, (cut(416703, 0, 5.6, 200, fi=.4, fo=1.4), 0, 0))
@hit
def scoff(): a = cut(399089, 0, None, 150, 6000, .1, .6); return room(mix(5.2, (shift(a, .88), 0, 0), (shift(a, .8), 1.5, -4), (shift(a, .95), 2.3, -7)), 1.0, .3)  # 여럿이 비웃음
@hit
def hush(): return cut(193812, 1.4, 8.6, 400, fi=.8, fo=1.6)  # 수군거림
@hit
def cheer(): return room(cut(184416, .4, 9, 180, fi=.5, fo=2.6), 1.0, .25)
@hit
def shout(): return room(cut(316640, 1, 7, 150, fi=.12, fo=1.8), .9, .25)
@hit
def hymn():  # 남자들이 낮게 부르는 찬송
    N = [(146.8, 1.4), (174.6, .7), (196, 1.4), (174.6, .7), (164.8, .9), (146.8, 1.9), (130.8, .9), (146.8, 2.6)]; f = np.concatenate([np.full(int(d * 50), a) for a, d in N]); k = np.hanning(9); f = np.convolve(np.pad(f, 4, 'edge'), k / k.sum(), 'valid'); L = sum(d for _, d in N)
    y = sum(voice(f * m * (1 + .004 * (i - 3)), L, (430, 800, 2300), 4.8 + .13 * i, 20 + i) * g for i, (m, g) in enumerate(((1, 1), (1, .9), (1, .8), (.5, .7), (.5, .6), (.749, .45), (1, .7)))); return room(y * swell(len(y), .35, 1.4), 1.8, .5)
@hit
def gale1(): x = wind(6, (200, 520), .5, .3); return x * swell(len(x), 1.8, 2.8)
@hit
def beast(): return room(cut(380156, 1.9, 7.9, 150, 3500, fi=.2, fo=1), 1.6, .4)  # 멀리서 우는 들짐승
@hit
def birds1(): x = raw(392635); return cut(392635, 0, 5, 1100, fi=.4, fo=1.2)
@hit
def boat1(): return cut(31006, 4.0, 8.6, 60, 7000, .4, 1)  # 배가 삐걱
@hit
def creak1(): return shift(cut(31006, 1.2, 4.6, 150, 6000, .15, .6), .85)  # 나무가 삐걱
@hit
def burst(): return mix(3.2, (cut(262583, 7.0, 7.9, 150, fi=.005, fo=.1), 0, 0), (cut(417752, .5, 3, 120), .35, -3))  # 가죽 부대가 터지고 포도주가 쏟아짐
@hit
def saw(): return cut(319640, 0, 4.2, 150, fi=.1, fo=.6)
@hit
def shake(): x = cut(207387, .15, 1.0, 150, 5000); return mix(2.4, (x, 0, 0), (x, .5, -2), (cut(422758, 0, .9, 200), 1.0, -4))  # 먼지를 떨어냄
@hit
def tamb(): return mix(5.6, *[(cut(375715, 0, .55, 900), .5 * i + (.25 if i % 4 == 3 else 0), -2 - (i % 2) * 4) for i in range(9)], *[(drum(105, .6, i), 1.0 * i, -5) for i in range(5)])
@hit
def gasp(): return room(cut(333412, 0, None, 200, fo=.3), .8, .25)
@hit
def bowl(): return room(mix(2.2, (cut(164581, 0, None, 200, fo=.3), 0, 0), (cut(164581, 0, None, 300, fo=.3), .7, -7)), .8, .2)
@hit
def branch(): return mix(4.4, (cut(164472, 0, .6, 150), 0, 0), (cut(183453, 0, 1.4, 150), .9, -3), (cut(354099, .3, 2.2, 200), 1.6, -2), (cut(411070, 0, 2.6, 400, fo=.8), .3, -12))
@hit
def coin1(): return room(cut(423331, 0, None, 300, 0, .003, .3), .9, .18)  # 동전 하나
@hit
def drag(): return mix(6, *[(cut(221650, 1.0 + 1.1 * i, 2.1 + 1.1 * i, 100, fi=.05, fo=.2), 1.45 * i, -i) for i in range(3)], *[(cut(104006, 0, 1.4, 80, 3000), .3 + 1.45 * i, -2 - i) for i in range(4)])  # 나무를 지고 발을 끎
@hit
def echo(): return room(cut(431893, .2, 5.6, 80, 8000, .05, 1), 1.6, .12, .03, 5000)  # 넓은 돌 건물에 울리는 발소리
@hit
def fall(): return mix(2, (cut(346692, 0, None, 50, fo=.2), 0, 0), (cut(422758, 0, .9, 200), .3, -9))
@hit
def flame(): x = flt(rng.standard_normal(3 * SR), 60, 1400) * lfo(3 * SR, 9, .3, 1) * swell(3 * SR, .25, 1.6); return mix(3.4, (x * .3, 0, 0), (cut(370938, 3, 6, 300, fo=.5), .1, -6))
@hit
def plunge(): return mix(5, (cut(399577, .4, 3, 60), 0, -2), (cut(417752, .3, 4.5, 50), .02, 0), (cut(212143, 0, 1.9, 50), 0, -1))  # 깊은 물에 떨어짐
@hit
def rubble():  # 돌이 무너져 내림
    r = np.random.default_rng(12); L = 6; P = []
    for _ in range(60): d = r.uniform(.08, .35); n = int(d * SR); P.append((flt(r.standard_normal(n), r.uniform(50, 160), r.uniform(500, 2600)) * np.exp(-np.arange(n) / SR * r.uniform(12, 40)), 3.6 * r.random() ** 1.3, -r.uniform(0, 12)))
    w = cut('SplitLogs', 24, 26.4, 40, 1800); return room(mix(L, *P, (w, .1, -2), (w, 1.0, -5)), 1.8, .35)
@hit
def battle(): x = flt(raw(316640), 120, 1100); return mix(7, (x[:7 * SR] / np.abs(x).max() * swell(7 * SR, 1.5, 3), 0, 0), *[(drum(62, .8, i) , .6 + .72 * i, -4 - 2 * (i % 3)) for i in range(8)])  # 먼 곳의 함성과 북
@hit
def sob(): return room(cut(154428, 0, 6, 150, 5000, fi=.2, fo=1), .6, .2)
@hit
def tiptoe(): return cut(397332, 2, 6.6, 150, fi=.1, fo=.6)

# 12/24 저녁에 더한 것
@hit
def rain1(): x = np.resize(loop(flt(raw(323427), 150), 11, .4), 6 * SR); return x * swell(6 * SR, 1.4, 2.6)
@hit
def storm1(): return cut(345032, 1.5, 8.3, 40, fi=.8, fo=2)
@hit
def baby(): return room(cut(151081, 6.2, 9.6, 250, 5000, fi=.15, fo=.6), .5, .2)
@hit
def horn():  # 양각 나팔: 낮게 시작해 다섯째 음으로 솟는 긴 소리
    L = 3.4; n = int(L * SR); t = np.linspace(0, L, n); f = np.interp(t, [0, .06, 1.0, 1.12, 3.1, L], [262, 294, 294, 440, 443, 425]) * (1 + .004 * np.sin(2 * np.pi * 5.5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.interp(t, [0, .05, .9, 1.02, 1.14, 2.6, L], [0, .8, .85, .6, 1, .9, 0]); y = sum(np.sin(k * ph + k) * (e ** (1 + .22 * k)) / k ** .75 * np.exp(-((f * k - 900) / 1500) ** 2 * .5) for k in range(1, 14)); return room(y + .015 * flt(rng.standard_normal(n), 900, 5000) * e, 2.2, .4, .04, 4500)
@hit
def pipe():  # 피리로 부는 슬픈 가락(리코더 한 음의 녹음을 높이만 바꾸어)
    x = raw(242025); x = x[int(.3 * SR):int(8.1 * SR)]; x = flt(x, 250, 6500); x /= np.abs(x).max(); note = lambda s, d: (lambda q: (lambda z: z * swell(len(z), .05, min(.18, d / 3)))(np.interp(np.arange(int(d * SR)) * q, np.arange(len(x)), x)))(2 ** (s / 12)); M = [(5, .7), (4, .35), (5, .35), (1, 1.1), (0, .4), (1, .4), (-2, .5), (-4, 1.7)]; P, a = [], 0
    for s, d in M: P.append((note(s, d + .08), a, 0)); a += d
    return room(mix(a + .4, *P), 1.4, .35, .02, 5000)
@hit
def door(): return room(cut(402464, 1.3, 3.8, 60, 7500, .15, .6), .9, .2)  # 나무 문이 삐걱이며 닫힘
@hit
def gate(): return room(mix(5.6, (shift(cut(389698, 0, 2.6, 80, 5000, .05, .3), .6), 0, -3), (shift(cut(402464, 1.4, 3.4, 40, 5000, .1, .6), .62), 2.2, 0), (flt(np.random.default_rng(2).standard_normal(SR), 35, 140) * np.exp(-np.arange(SR) / SR * 6) * .6, 3.3, -2)), 1.8, .3, .03)  # 성문이 닫힘
@hit
def hen(): return cut('chickens', 1, 4.2, 200, 9000, fi=.1, fo=.6)
@hit
def dig():  # 땅을 파는 소리
    r = np.random.default_rng(8); P = []
    for i in range(3): n = int(.34 * SR); P += [(flt(r.standard_normal(n), 500, 5200) * swell(n, .1, .2) * .5, .1 + 1.35 * i, 0), (cut(422758, 0, .9, 90, 5000), .3 + 1.35 * i, -1), (flt(r.standard_normal(int(.5 * SR)), 250, 3000) * np.exp(-np.arange(int(.5 * SR)) / SR * 9) * .4, .85 + 1.35 * i, -3)]
    return mix(4.6, *P)
@hit
def mill():  # 맷돌
    L = 5.6; n = int(L * SR); t = np.arange(n) / SR; q = .45 + .55 * np.clip(np.sin(2 * np.pi * .85 * t), 0, 1) ** 1.2; return room((flt(rng.standard_normal(n), 160, 600) * .5 + flt(rng.standard_normal(n), 900, 4200) * .55 * lfo(n, 60, .1, 1)) * q * swell(n, .5, 1.2), .5, .2)
@hit
def lion(): return room(cut(69571, 1.6, 9.4, 70, 8000, fi=.15, fo=.9), 1.0, .15)
@hit
def wolf(): return room(cut(380156, 19.6, 25.6, 160, 5500, .2, 1.2), 1.2, .16, .05, 4500)  # 멀리서 우는 이리
@hit
def cow(): return room(cut(401636, 1.0, 4.0, 90, 6000, fi=.1, fo=.4), .8, .25)
@hit
def cart(): return mix(6.5, (cut(388391, .8, 4.8, 80, 7000, fi=.6, fo=1), .4, 0), (cut(53488, 2, 8.4, 100, 4000, fi=.8, fo=1.4), 0, -8))  # 수레
@hit
def neigh(): return room(cut(347036, 1.1, 4.4, 150, fi=.05, fo=.6), .9, .25)
@hit
def anvil(): return room(mix(4.4, *[(cut(434339, a, a + .8, 200), .1 + 1.3 * i, -i) for i, a in enumerate((8.15, 0, 3.9))]), 1.2, .3)
@hit
def chisel(): return room(tame(cut(389692, .4, 5.4, 300, fi=.05, fo=.4), 7), .8, .25)
@hit
def pots(): return room(cut(214191, 0, .85, 200), .7, .25)
@hit
def shatter(): return room(mix(3, (cut(214336, 0, .9, 200), 0, 0), (cut(214191, 0, .8, 300), .16, -3), (cut(214336, .1, .9, 500), .5, -9)), .9, .25)  # 그릇이 깨짐
@hit
def arrow(): return cut(394180, 0, None, 100, fo=.05)
@hit
def fly(): return cut(352075, .15, 3.0, 150, fi=.1, fo=.8)
@hit
def surge(): x = flt(raw(44880), 40, 3500)[:8 * SR]; return room(x * swell(len(x), 3.0, 3.6), 1.6, .3)  # 물이 밀려듦

@hit
def scroll():  # 두루마리를 펴고 마는 소리: 가죽이 구르는 낮은 결과 잔 바스락거림
    n = int(2.4 * SR); r = np.random.default_rng(21); e = swell(n, .25, .7) * (.55 + .45 * lfo(n, 4, 0, 1)); y = flt(r.standard_normal(n), 250, 1400) * e * .5 + flt(r.standard_normal(n), 1800, 6500) * e * .16; k = np.zeros(n)
    for i in np.cumsum(r.exponential(.028, 90)): j = int(i * SR); m = int(.006 * SR); k[j:j + m] += (r.standard_normal(m) * np.exp(-np.arange(m) / m * 5) * r.uniform(.2, 1))[:max(0, n - j)] if j + m < n else 0
    return room(y + flt(k, 900, 7000) * e, .4, .15)
@hit
def sweep():  # 비질
    n = int(3.4 * SR); r = np.random.default_rng(5); t = np.arange(n) / SR; q = np.zeros(n)
    for a, d in ((.1, .55), (.95, .5), (1.7, .6), (2.5, .5)): i = int(a * SR); m = int(d * SR); q[i:i + m] += np.sin(np.pi * np.linspace(0, 1, m) ** .7) ** 1.6
    return room((flt(r.standard_normal(n), 1200, 6500) + flt(r.standard_normal(n), 350, 1200) * .5) * q * (.75 + .25 * lfo(n, 40, 0, 1)), .35, .12)
@hit
def drip():  # 굴의 물방울(실제 녹음에서 방울만 도드라지게)
    x = flt(raw(392668)[int(3.75 * SR):int(6.35 * SR)], 600); w = int(.012 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')); g = np.clip(e / np.percentile(e, 99.5), 0, 1) ** 1.5; return room(x * g * swell(len(x), .02, .2), 1.6, .4, .02)
# ── 영화관처럼(12/26 사용자 요청): 더 다양하고 정교한 소리 ──
def made(k):  # 앞서 만든 소리를 재료로(고리의 덧댄 앞뒤 0.25초는 떼어 낸다)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{os.path.dirname(os.path.abspath(__file__))}/../../sound/{k}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').astype(float); M = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/sounds.json'))[k]; USED.update(M['src'])
    return x[int(.25 * SR):int((.25 + M['loop']) * SR)] if M['loop'] else x
fit = lambda x, L: np.resize(x, int(L * SR))
def clicks(L, T, F, D=.02, s=0, hp=0):  # 때(초)마다 짧은 두드림. T: [(때, 크기 dB, 높이 배)…], F: 울리는 높이들
    r = np.random.default_rng(s); y = np.zeros(int(L * SR))
    for t, g, k in T: n = int(D * 6 * SR); x = ring(n, [f * k * (1 + .02 * r.standard_normal()) for f in F], [D * (1 - .12 * i) for i in range(len(F))]) + .5 * r.standard_normal(n) * np.exp(-np.arange(n) / SR / .0018); a = int(t * SR); m = min(n, len(y) - a); y[a:a + m] += (x * db(g))[:max(0, m)]
    return flt(y, hp) if hp else y
def shift(x, k):  # 빠르기와 높이를 함께(k배)
    n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)
def flick(L, f=9, c=(140, 800), s=0):  # 바람을 받아 푸르르 떠는 불길
    n = int(L * SR); r = np.random.default_rng(s); e = np.clip(lfo(n, f, 0, 1) ** 2 * lfo(n, .7, .4, 1), 0, 1); return flt(r.standard_normal(n), *c, o=2) * e
def wood(d, k=1): x = cut(31006, 1.2, 1.2 + d * k, 150, 5000, .1, .3); return shift(x, k)  # 나무가 삐걱(실제 녹음)
def hide(d, k=1): x = cut(127555, 5.6, 5.6 + d * k, 200, 5200, .05, .2); return shift(x, k)  # 가죽끈이 죄이는 소리
def cloth(d, k, seed, B):  # 천이 스치는 소리(실제 녹음에서 튀는 소리를 눌러 고르게 한 뒤 움직임대로 부풀린다). B: [(때, 길이, 크기)…]
    x = flt(raw(280205), 380, 7800); w = int(.02 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')); x = x / (e + .15 * np.median(e)) ** .85; r = np.random.default_rng(seed); n = int(d * SR); a = int(r.random() * (len(x) - n * k - SR)); y = shift(x[a:a + int(n * k) + 9], k)[:n]; t = np.arange(n) / SR; v = np.zeros(n)
    for a, l, g in B: u = np.clip((t - a) / l, 0, 1); v = np.maximum(v, g * np.sin(np.pi * u ** .7) ** 1.6)
    return y * v * (.75 + .5 * lfo(n, 14))
@bed
def coals():  # 숯불: 낮은 불기운 위에 타닥이는 숯
    L = 20; f = fit(made('fire'), L); T = [(t, -g, k) for t, g, k in zip(np.sort(rng.random(26)) * (L - .3), rng.random(26) * 14, .7 + rng.random(26) * .9)]; return level(flt(f, 60, 420), -26) + level(flt(f, 1100), -23) + level(clicks(L, T, [2400, 3900, 5600], .004, 3), -27, 'max')
@bed
def grill(): L = 18; x = loop(tame(even(flt(raw(417995)[int(1.6 * SR):int(7 * SR)], 900, 9500), 1, .5), 5), 3.2, 1.2); return level(fit(loopy(x), L) * lfo(L * SR, .4, .6, 1.1), -24) + level(fit(made('fire'), L) * swell(L * SR, .4, .4), -27)  # 숯불 위에서 생선이 지글거린다
@bed
def noon(): x = even(flt(raw(268955), 1800, 9500), 3, .6); y = loop(x, 18); return level(y * lfo(18 * SR, .25, .55, 1), -21) + level(fit(made('flies'), 18), -36)  # 한낮의 매미
@bed
def brook(): return loop(even(flt(raw(412748), 160, 7500), 3, .6), 20, 3)  # 골짜기의 시내
@bed
def tomb():  # 굴 안: 낮은 공기와 먼 물방울
    L = 20; n = L * SR; a = fit(made('dark'), L); P = []
    for t, f, g in ((2.2, 940, 0), (7.9, 800, -5), (12.1, 1010, -3), (16.8, 870, -7)): m = int(.14 * SR); u = np.arange(m) / SR; P.append((np.sin(2 * np.pi * np.cumsum(f * (1 + u / .14)) / SR) * np.exp(-u * 36) * np.minimum(1, u / .002), t, g))
    return level(a, -23) + level(flt(room(mix(L, *P), 2.8, .7, .03, 2600, wrap=True), 200), -27, 'max') + level(flt(rng.standard_normal(n), 40, 170) * lfo(n, .2, .5, 1), -27)
@bed
def hall(): return level(flt(room(made('people'), 1.9, .62, .03, 2600, wrap=True), 160, 2600), -20)  # 회당·공회: 돌방에 울리는 낮은 술렁임
@bed
def torch():  # 횃불을 든 무리: 펄럭이는 불길, 많은 발소리, 이따금 쇠붙이
    L = 18; f = fit(made('fire'), L); a = flick(L, 9, (110, 700), 1); w = flt(made('march'), 90, 3200); w = loop(np.r_[w, w, w, w], L, 1); c = flt(made('chains'), 900); return level(f, -22) + level(a, -29) + level(w, -23) + level(mix(L, (c, 1.4, 0), (shift(c, 1.15), 7.2, -4), (shift(c, .9), 12.6, -2)), -27, 'max')
@bed
def pool(): L = 20; a = fit(made('lake'), L); return level(room(flt(a, 220), 1.3, .24, .03, 3800, wrap=True), -21) + level(fit(room(flt(made('drip'), 300), 1.6, .5, wrap=True), L), -25, 'max')  # 돌로 둘러싼 못
@bed
def wick(): L = 16; return level(flick(L, 6, (180, 900), 5), -27) + level(clicks(L, [(t, -g, 1) for t, g in zip(np.sort(rng.random(9)) * 15, rng.random(9) * 10)], [3100, 4700], .003, 2), -34, 'max')  # 등잔불
@bed
def bells():  # 양 떼의 방울: 저마다 높이가 다른 작은 쇠방울이 걸음마다 댕그랑
    L = 18; y = np.zeros(int((L + 1) * SR)); r = np.random.default_rng(12)
    for f, gap, g in ((610, 1.9, -3), (742, 1.5, -5), (905, 2.3, -7), (1130, 1.7, -10), (520, 2.9, -6)):
        t = r.random() * gap
        while t < L:
            for j in range(r.integers(1, 4)):
                m = int(.5 * SR); q = ring(m, [f, f * 1.47, f * 2.09, f * 2.56, f * 3.9], [.17, .11, .07, .05, .03]) * db(g - 4 * j - 4 * r.random()); a = int((t + j * (.13 + .08 * r.random())) * SR)
                if a + m < len(y): y[a:a + m] += q
            t += gap * (.6 + .9 * r.random())
    y[:SR] += y[L * SR:]; return level(room(flt(y[:L * SR], 380, 6500), .5, .18, wrap=True), -21) + level(fit(made('flock'), L) * swell(L * SR, .3, .3), -31)
@bed
def street():  # 돌로 된 좁은 거리: 사람들, 발소리, 나귀 발굽, 닭
    L = 20; a = room(flt(made('crowd'), 170, 5200), .8, .34, .02, 4200, wrap=True); h = shift(flt(made('hooves'), 200, 5000), 1.25); return level(a, -21) + level(mix(L, (h, 2.5, 0), (shift(h, 1.1), 12.4, -4)), -23, 'max') + level(mix(L, (made('steps'), 6, 0), (made('steps'), 15.2, -3)), -24, 'max') + level(mix(L, (made('hen'), 9.5, 0)), -27, 'max')
@bed
def olive():  # 밤의 올리브 나무 사이: 작고 단단한 잎이 바람에 사각거린다
    L = 20; n = L * SR; e = lfo(n, .3, .1, 1) ** 1.6; g = np.clip(lfo(n, 23, -.5, 1), 0, 1) ** 2; return level(flt(rng.standard_normal(n), 2300, 7800, 2) * e * (.35 + g), -23) + level(fit(made('wind'), L) * (.3 + e), -28) + level(fit(made('night'), L) * swell(n, .3, .3), -33)
@bed
def dread():  # 조여 오는 낮은 울림(긴장)
    L = 24; n = L * SR; t = np.arange(n) / SR; y = sum(a * np.sin(2 * np.pi * round(f * L) / L * t + 1.7 * i) for i, (f, a) in enumerate(((41.2, 1), (43.6, .8), (61.7, .55), (82.5, .4), (87.3, .3), (123.6, .16), (174.8, .07)))); return level(y * (.7 + .3 * np.sin(2 * np.pi * t / 12)) + 1.2 * flt(rng.standard_normal(n), 45, 210) * lfo(n, .25, .2, 1), -21)
@bed
def sick():  # 행각에 누운 병자들: 신음과 기침이 멀고 가깝게
    L = 22; G = [cut(218894, a, b, 90, 5200, .03, .2) for a, b in ((0, .9), (1.6, 2.6), (3.7, 4.6), (6.2, 7.0), (7.4, 8.1))] + [cut(166124, .3, 4.0, 90, 5000, .1, .4)]; r = np.random.default_rng(4); P = []; t = .3
    while t < L - 3.4: P.append((shift(G[r.integers(0, len(G))], r.uniform(.72, 1.05)), t, -9 * r.random())); t += r.uniform(.9, 2.3)
    P += [(shift(cut(432380, .95, 2.05, 120, 6000), .93), 5.1, -7), (shift(cut(432380, .95, 2.05, 120, 6000), 1.07), 15.7, -9)]; return level(room(flt(mix(L, *P), 100, 4200), 1.0, .42, .02, 3400, wrap=True), -21) + level(fit(made('people'), L) * swell(L * SR, .4, .4), -30)
@hit
def dice():  # 제비: 뼈 조각을 흔들다가 돌바닥에 던진다
    a = cut(249319, 0, 1.0, 700, 9000, .02, .1); T = [(1.12, 0, 1), (1.19, -3, 1.12), (1.27, -4, .94), (1.33, -7, 1.2), (1.42, -8, 1.05), (1.5, -12, 1.15), (1.62, -15, 1.0)]; return room(mix(2.3, (a, 0, -7)) + clicks(2.3, T, [1850, 3150, 4900], .011, 6) * .8, .5, .18)
@hit
def basin(): x = tame(cut(347915, 1.6, 8.4, 150, 7500, .2, .6), 5); return room(mix(7.2, (x, 0, 0), (made('drip'), 5.2, -10)), .5, .2)  # 대야의 물에 발을 씻긴다
@hit
def well(): k = shift(cut(389698, .1, 3, 200, 6000, .1, .5), .66); return room(mix(6.4, (k, 0, -5), (flt(made('splash'), 160, 4600), 2.0, 0), (cut(162888, 1, 3.4, 150, 5000, .2, .6), 2.5, -7), (shift(k, 1.12)[:int(2 * SR)] * swell(int(2 * SR), .1, .7), 4.1, -8), (made('drip'), 4.5, -14)), .9, .2, .02, 3800)  # 우물: 줄이 삐걱거리고 두레박이 물에 잠겨 차오른다
@hit
def draw(): return room(cut(387957, .3, 2.3, 300, 11000, .02, .7), .8, .2)  # 칼을 뽑는다
@hit
def sow():  # 손으로 씨를 흩뿌린다: 휙, 그리고 흙에 떨어지는 낟알
    P = np.zeros(int(2.4 * SR))
    for a, s in ((0, 1), (1.15, 2)):
        r = np.random.default_rng(s); T = [(a + .2 + .45 * x ** .8, -6 - 12 * r.random(), .7 + .8 * r.random()) for x in np.sort(r.random(46))]; n = int(.32 * SR); P += clicks(2.4, T, [900, 1700, 3300], .004, s) * .5; i = int(a * SR); P[i:i + n] += flt(r.standard_normal(n), 700, 5000) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * .22
    return P
@hit
def drop1(): t = made('fall'); return room(mix(1.2, (shift(t, 1.45)[:int(.55 * SR)] * np.exp(-np.arange(int(.55 * SR)) / SR / .16), 0, 0), (made('gravel')[:int(.35 * SR)] * swell(int(.35 * SR), .01, .3), .03, -9)), .35, .12)  # 돌 하나를 흙바닥에 떨어뜨린다
@hit
def flop():  # 배 바닥에서 물고기가 퍼덕인다
    y = np.zeros(int(3.4 * SR)); r = np.random.default_rng(21); t = .05
    while t < 3.0:
        n = int(.09 * SR); u = np.arange(n) / SR; x = flt(r.standard_normal(n), 250, 3800) * np.exp(-u * 60) + .8 * np.sin(2 * np.pi * 135 * u) * np.exp(-u * 45); a = int(t * SR); y[a:a + n] += x * db(-9 * r.random()); t += r.choice([.06, .07, .09, .3, .45], p=[.3, .25, .2, .15, .1])
    return room(y, .3, .1)
@hit
def rope():  # 밧줄을 죄어 묶는다
    return mix(2.1, (hide(.9, 1), 0, 0), (hide(.8, 1.12), 1.05, -1), (cut(280205, 3, 3.6, 500, 7000, .1, .3), .1, -10), (cut(280205, 4, 4.6, 500, 7000, .1, .3), 1.1, -9))
@hit
def deep():  # 바닥에서 밀려오는 낮은 울림
    n = int(6 * SR); t = np.arange(n) / SR; e = np.where(t < 1.3, np.sin(np.pi / 2 * np.clip(t / 1.3, 0, 1)) ** 3, np.exp(-(t - 1.3) / 1.4)); w = np.cumsum(1 + .05 * (lfo(n, 3, -1, 1))) / SR; r = rng.standard_normal(n); return room((.55 * np.sin(2 * np.pi * 44 * w) + .3 * np.sin(2 * np.pi * 67 * w)) * e + (1.5 * flt(r, 38, 130) + 1.1 * flt(r, 110, 380) * lfo(n, 7, .5, 1)) * e, 1.6, .2, .03, 700)
@hit
def tie(): return mix(1.6, (cloth(1.5, 1.05, 5, ((.0, .45, .7), (.5, .3, .6), (.85, .28, 1))), 0, 0), (hide(.35, 1.15), .82, -12))  # 띠나 천을 동여맨다
@hit
def run1(): return tame(cut(273112, 4.2, 7.6, 120, 7000, .5, .7), 3.4)  # 한 사람이 돌길을 달린다
@hit
def walk1(): return room(cut(431893, .2, 5.0, 80, 9000, .05, .6), .5, .08)  # 집 안을 걷는 한 사람
@hit
def robe(): return cloth(1.5, 1, 11, ((.05, .5, .8), (.42, .6, 1)))  # 옷자락
@hit
def robe2(): return cloth(1.7, .92, 23, ((.0, .7, 1), (.75, .5, .6), (1.15, .4, .4)))
@hit
def robe3(): return cloth(1.3, 1.07, 37, ((.0, .35, .5), (.25, .8, 1)))
@hit
def slap(): return room(cut(326954, 0, .42, 120, 6500, .002, .2), .4, .16)
@hit
def scuffle():  # 붙잡고 몸싸움: 옷이 스치고 발이 밀리고 짧은 신음
    g = cut(399626, .5, 1.1, 90, 5000, .02, .15); t = cut(389999, .65, 1.6, 50, 6000, .02, .3); c = cut(280205, 3, 5.4, 250, 8000, .1, .4); return mix(3.4, (c, 0, -9), (t, .15, -3), (g, .3, -5), (shift(t, .85), 1.1, -1), (shift(cut(218894, 3.7, 4.6, 90, 5200, .03, .2), .85), 1.25, -7), (shift(t, 1.12), 1.9, -4), (made('gravel')[:int(2.4 * SR)], .5, -10))
@hit
def axe(): x = cut(386223, 0, .55, 60, 8000, .002, .25); return room(mix(3.2, (x, 0, 0), (shift(x, .93), 1.2, -1), (shift(x, 1.04), 2.4, -2)), .9, .22)  # 도끼질 세 번
@hit
def gulp(): return cut(418853, 0, 3, 100, 6000, .05, .4)  # 물을 마신다
@hit
def cough(): return room(mix(3.2, (shift(cut(432380, .95, 2.05, 120, 6000), .93), 0, 0), (shift(cut(432380, 2.3, 3.4, 120, 6000), .93), 1.4, -3)), .6, .18)
@hit
def weep(): return room(cut(172738, 6.8, 12.4, 170, 5200, .3, 1.0), .8, .2)  # 여자가 흐느껴 운다
@hit
def clash(): x = cut(326800, 0, 1.0, 350, 9000, .002, .5); return room(mix(1.7, (x, 0, 0), (shift(x, .88), .42, -5)), .9, .25)  # 칼이 부딪친다
@hit
def bolt(): return room(mix(1.5, (cut(402465, 0, .5, 80, 7000), 0, -4), (cut(402465, 2.72, 3.4, 45, 7000, .005, .3), .42, 0)), .9, .24)  # 빗장
@hit
def door2(): return room(mix(3.6, (cut(399449, .1, 2.1, 60, 4200, .15, .4), 0, -9), (cut(402465, 2.72, 3.5, 35, 6000, .005, .4), 1.75, 0), (cut(402465, 0, .5, 80, 7000), 2.6, -7)), 1.6, .32)  # 빗장 걸린 무거운 문이 닫힌다
@hit
def cup(): return room(cut(418523, 1.97, 2.6, 250, 9000, .003, .25), .4, .14)
@hit
def dishes(): c = cut(418523, 1.97, 2.6, 250, 9000, .003, .25); return room(mix(2.9, (shift(c, .82), 0, 0), (shift(c, 1.22), .55, -5), (c, 1.25, -3), (shift(c, 1.4), 1.6, -9), (shift(c, .92), 2.15, -4)), .5, .16)
@hit
def dove(): return cut(271038, .4, 5.4, 220, 3600, .4, 1)
@hit
def flutter(): return cut(415019, 0, 2.6, 220, 9500, .02, .6)  # 비둘기 날갯짓
@hit
def owl(): return room(cut(398734, 0, 5, 180, 2600, .2, .8), 1.4, .3)
@hit
def coo(): return cut(395197, 4.3, 7.0, 200, 7000, .05, .5)  # 아기가 웃는다
@hit
def breath(): return cut(398944, 0, None, 120, 6500, .1, .4)
@hit
def pant(): return cut(317478, 0, 4, 120, 6000, .1, .6)
@hit
def cross():  # 멀리서 나무 기둥이 세워진다
    x = cut(332668, 0, None, 40, 1900, .003, .4); return room(mix(3.2, (wood(1.4, .8), 0, -11), (x, 1.3, 0), (wood(1.0, .7), 1.7, -13)), 1.1, .16, .02, 2600)
@hit
def pen():  # 갈대 붓으로 쓴다: 짧은 획들
    y = np.zeros(int(3.2 * SR)); r = np.random.default_rng(23); t = .05
    while t < 2.8: d = r.uniform(.09, .3); n = int(d * SR); y[int(t * SR):int(t * SR) + n] += flt(r.standard_normal(n), 1300, 6200) * lfo(n, 55, .2, 1) * np.sin(np.pi * np.linspace(0, 1, n)) ** .5 * r.uniform(.5, 1); t += d + r.choice([.05, .09, .3])
    return room(y[:int(3.2 * SR)], .3, .08)
@hit
def dust():  # 손가락으로 땅에 쓴다
    y = np.zeros(int(3.6 * SR)); r = np.random.default_rng(14); t = .05
    for d in (.42, .3, .55, .26, .48, .36): n = int(d * SR); y[int(t * SR):int(t * SR) + n] += flt(r.standard_normal(n), 380, 3600) * lfo(n, 34, .25, 1) * np.sin(np.pi * np.linspace(0, 1, n)) ** .7 * r.uniform(.7, 1); t += d + r.uniform(.08, .22)
    return y
@hit
def snip(): return room(mix(2.2, (cut(426268, 0, .7, 300, 9000), 0, 0), (made('branch')[int(1.6 * SR):int(2.4 * SR)], .35, -10)), .3, .08)  # 가지를 자른다
@hit
def dive(): return cut(320330, 2.0, 6.1, 45, 8000, .02, 1.0)  # 사람이 물에 뛰어든다
@hit
def stir(): w = flt(made('rise'), 90, 2600); return room(mix(5, (shift(w, .8)[:int(4.6 * SR)] * swell(int(4.6 * SR), .7, 1.6), 0, 0), (made('drip'), 3.2, -11)), 1.4, .3, .02, 3400)  # 돌 못의 물이 움직인다
@hit
def straw(): return cut(319206, .2, 2.6, 300, 8000, .1, .5)
@hit
def snuff(): return cut(204531, 0, 1.7, 60, 6500, .02, .7)  # 등불이 꺼진다

@hit
def flask(): c = cut(418523, 1.97, 2.6, 250, 9000, .003, .25); return room(mix(1.7, (shift(flt(made('shatter'), 600), 1.35)[:int(.8 * SR)], 0, 0), (shift(c, 1.6), .02, -5)), .4, .14)  # 작은 돌 옥합의 목이 깨진다
@hit
def share(): b = made('bread'); return mix(4, (b, 0, 0), (shift(b, 1.13), .75, -4), (shift(b, .9), 1.35, -6), (shift(b, 1.22), 2.0, -5), (cut(280205, 4, 6, 300, 8000, .2, .5), .4, -13))  # 여러 손이 빵을 떼어 나눈다
@hit
def sit():  # 여럿이 풀밭에 앉는다
    r = np.random.default_rng(9); n = int(.16 * SR); t = np.arange(n) / SR; th = lambda f: flt(r.standard_normal(n), 50, 260) * np.exp(-t * 32) + .8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 26)
    return mix(4.4, *[(cloth(1.6, k, i + 40, ((.0, .5, .6), (.45, .7, 1))), a, g) for i, (k, a, g) in enumerate(((1, 0, 0), (.9, .7, -3), (1.1, 1.3, -4), (.95, 2.0, -5), (1.05, 2.6, -7)))], *[(th(f) * .5, a, g) for f, a, g in ((88, .85, -9), (76, 1.55, -12), (92, 2.2, -13), (80, 2.9, -15))], (flt(made('straw'), 300, 6000), .6, -11), (flt(made('straw'), 300, 6000), 1.9, -14))
@hit
def sleep():  # 잠든 사람들의 고른 숨
    b = cut(398944, 0, None, 140, 2600, .3, .5); o = shift(b, .74); i = flt(shift(b[::-1].copy(), .95), 500, 3600); return mix(8, (i, 0, -9), (o, 1.7, 0), (shift(i, .9), 3.1, -14), (i, 4.3, -10), (shift(o, 1.06), 4.6, -7), (o, 6.0, -1))
@hit
def offer(): c, k = made('coin1'), made('coin'); return room(mix(3.4, (c, 0, 0), (shift(c, 1.18), .38, -4), (k, .8, -2), (shift(c, .9), 1.7, -6), (shift(c, 1.3), 1.95, -9)), 1.9, .34)  # 헌금함에 동전이 굴러 들어간다
@hit
def climb(): b = cut(390858, 0, None, 200, 5000, .05, .2); return mix(4, (cut(411070, .1, 3.6, 300, 8000, .3, .8), .1, -3), (made('branch')[:int(.6 * SR)], .6, -8), (b, .9, -7), (made('branch')[:int(.6 * SR)], 2.1, -6), (shift(b, .85), 2.2, -9), (cloth(1.5, 1, 3, ((.0, .6, .7), (.6, .7, 1))), 1.2, -7))  # 나무에 오른다
@hit
def hiss(): x = cut(417995, 2.2, 5.2, 1200, 10000, .22, 1.6); return mix(3.4, (x * np.linspace(1, .25, len(x)) ** 1.5, 0, 0), (made('fire')[:int(3 * SR)] * swell(3 * SR, .4, 1.4), 0, -12))  # 숯불에 향을 뿌린다
@hit
def mat(): r = cut(319206, .1, 2.3, 300, 8000, .1, .4); return mix(2.6, (r, 0, 0), (cut(389999, .65, 1.6, 50, 6000, .02, .3), 1.5, -8), (cut(280205, .5, 2.0, 250, 8000, .15, .5), .7, -7))  # 자리(깔개)를 걷어 든다
@hit
def wade(): x = flt(raw(249911), 80, 3200)[int(1.2 * SR):int(5.4 * SR)]; return room(x * swell(len(x), .3, .9), .9, .18)  # 물 위를 고요히 걷는다
@hit
def wow(): return room(cut(333412, 0, None, 160, 6000, .05, .6), .9, .25)  # 여럿이 놀라 숨을 들이켜고 술렁인다
@hit
def mud(): x = flt(raw(249911), 100, 2800); return shift(x[int(2.7 * SR):int(4.5 * SR)] * swell(int(1.8 * SR), .05, .4), .78)  # 흙을 이긴다
@hit
def fill(): return room(cut(162888, 0, 7, 90, 7000, .2, 1.2), .6, .18)  # 돌항아리에 물을 채운다
@hit
def soak(): return cut(79390, 0, 2.0, 200, 3800, .05, .5)  # 해면(천)을 적신다
@hit
def spring(): return cut(394304, 0, 5.4, 120, 9000, .5, 1.2)  # 솟아나는 샘물
@hit
def rub(): return cut(361673, 0, 3.2, 200, 9000, .1, .5)  # 추워서 손을 비빈다
@hit
def pick(): x = cut(245674, 0, 1.3, 150, 9000, .03, .3); return mix(1.7, (x, 0, 0), (shift(cut(390858, .2, .8, 200, 6000, .02, .2), .8), .5, -6))  # 돌을 집어 든다
@hit
def linen(): return cloth(4, .9, 7, ((.0, .9, .7), (.9, .8, 1), (1.8, .7, .6), (2.4, 1.2, .8)))  # 베를 푼다
@hit
def basket(): return mix(3.4, (made('straw'), 0, 0), (shift(made('straw'), 1.2), 1.0, -4), (flt(made('bread'), 200, 5000), .5, -5), (shift(cut(127555, 5.6, 6.4, 400, 6000, .05, .2), 1.5), 1.7, -11))  # 바구니에 담는다

@hit
def open1(): return room(cut(389698, 0, 3.1, 120, 7500, .05, .8), .5, .14)  # 나무 문이 조용히 열린다
@hit
def crow(): x = cut(387543, .1, 1.9, 300, 8000, .02, .2); return room(mix(3.4, (x, 0, 0), (shift(x, .93), 1.7, -4)), 1.2, .2)  # 까마귀
@hit
def choir():  # 하늘의 찬양: 여러 목소리의 화음을 두 옥타브로 겹쳐 길게 울린다
    x = flt(raw(34614), 160, 7000); a = x[:int(4.2 * SR)] * swell(int(4.2 * SR), .8, 1.6); y = mix(9.5, (a, 0, 0), (a, 2.6, -1), (a, 5.0, -4), (shift(a, 2), .7, -9), (shift(a, 2), 2.9, -9), (shift(a, 2), 4.6, -11)); return room(y, 3.2, .42, .04, 6500)
@hit
def chest():  # 가슴을 친다
    r = np.random.default_rng(14); n = int(.3 * SR); t = np.arange(n) / SR; h = np.sin(2 * np.pi * (96 - 60 * t) * t) * np.exp(-t * 24) + 1.1 * flt(r.standard_normal(n), 60, 420) * np.exp(-t * 34); c = cloth(.5, 1, 8, ((.0, .3, 1),)); return room(mix(2.4, (h, .05, 0), (c, 0, -13), (h * .8, .85, -1), (c, .8, -14), (h * .7, 1.6, -3)), .35, .12)

def save(k, x, to, how, br):
    x = level(np.nan_to_num(x), to, how); p = np.abs(x).max(); x = x * max(.45, min(1, .8 / p)); q = np.abs(x).max(); x = x if q < .82 else np.where(np.abs(x) < .6, x, np.sign(x) * (.6 + .28 * np.tanh((np.abs(x) - .6) / .28)))  # 꼭대기가 넘치면 조금 줄이고, 그래도 넘치는 것만 둥글린다
    if k in BED or k.rstrip('_') in BED: n = int(.25 * SR); x = np.r_[x[-n:], x, x[:n]]  # 압축기의 앞뒤 빈틈이 고리에 들지 않게 양쪽에 덧댄다
    f = k.rstrip('_'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, '-write_xing', '0', '-id3v2_version', '0', '-map_metadata', '-1', f'{OUT}/{f}.mp3'], input=x.astype('<f4').tobytes(), check=True); return len(x) / SR, float(20 * np.log10(p + 1e-9))
if __name__ == '__main__':
    J = f'{OUT}/sounds.json'; R = json.load(open(J)) if os.path.exists(J) else {}
    for k in sys.argv[3:] or [*BED, *HIT]:
        USED.clear(); f = (BED.get(k) or HIT.get(k))(); b = k in BED; L = len(f) / SR; d, p = save(k, f, -20 if b else -16, 'mean' if b else 'max', '56k' if b else '48k')
        R[k.rstrip('_')] = dict(loop=round(L, 4) if b else 0, d=round(d, 2), src=sorted(USED)); print(k, f'{L:.1f}s', f'{os.path.getsize(f"{OUT}/{k.rstrip("_")}.mp3") // 1000}KB', f'꼭대기 {p:.0f}', sorted(USED), flush=True)
        json.dump(R, open(J, 'w'), ensure_ascii=False, indent=0, sort_keys=True)
