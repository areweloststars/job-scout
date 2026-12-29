# 장면 소리의 크기를 앱(tools/gospels/stage.js)과 같은 식으로 셈해 말소리와 견준다. 막대는 가운데(50)
#   python mixdown.py <plots.json> <sound 폴더> [장…] [wav=나올 폴더 voice=목소리 파일]     plots.json: PLOTS=… node tools/voice/check/stage.js plan
#   말소리는 -20dB(소희·클로드가 나오는 크기)로 보고, 장면마다 말하는 동안과 쉬는 동안 배경이 몇 dB 아래인지, 효과음마다 가장 큰 0.4초가 말소리보다 몇 dB 아래인지 적는다
#   말하는 동안: 배경 14dB 안쪽, 효과음 4dB 안쪽이면 ‘!’. ‘영화처럼’ 목소리일 때는 소리 전체가 2.5배, 소희는 1.6배다(목소리의 크기가 달라서)
import sys, json, subprocess, numpy as np
from scipy.signal import iirpeak, lfilter, butter, sosfilt
P, D = sys.argv[1:3]; A = [a for a in sys.argv[3:] if a.isdigit()]; O = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a); SR = 32000; BED, HIT, LV, VOICE = .35, .7, .32, -20
ROOM = dict(house=(.45, .16), hall=(1.9, .3), cave=(2.6, .42), court=(.9, .2), hills=(1.8, .16)); PL = json.load(open(P)); got = {}
def peq(x, f=2000, q=.6, g=-8):  # 말소리 자리를 비우는 거르개(peaking)
    a = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 / q; b = np.array([1 + al * a, -2 * np.cos(w), 1 - al * a]); c = np.array([1 + al / a, -2 * np.cos(w), 1 - al / a]); return lfilter(b / c[0], c / c[0], x)
def get(s, g=-8):  # g: 말소리 자리를 비우는 만큼(말하는 동안 -8, 짧은 틈 -4, 길게 쉴 때 -1)
    if (s, g) not in got: got[s, g] = peq(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{s}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').astype(float), g=g)
    return got[s, g]
db = lambda p: 10 * np.log10(p + 1e-12); pw = {}
def power(s, L):  # 배경 하나의 평균 힘(귀에 맞춘 낮은 소리 덜기: 100Hz 아래)
    if s not in pw: x = get(s)[int(.25 * SR):int((.25 + L) * SR)]; pw[s] = float(np.mean(sosfilt(butter(2, 100, 'high', fs=SR, output='sos'), x) ** 2))
    return pw[s]
bad = 0
for ch in A or sorted(PL, key=int):
    T = PL[ch]; S, V, E = T['S'], T['V'], T['V'][-1][1]; talk = lambda t: any(a - 190 <= t < z + 90 for a, z in V); far = lambda t: min([a - t for a, _ in V if a > t] or [1e9]) > 900; out = []  # 엔진의 breathe()와 같은 셈
    for i, q in enumerate(S):
        if not q['b']: continue
        p = sum((g * BED * LV * (.72 if pn is None else .8)) ** 2 * power(s, T['loop'][s]) for s, g, pn in [(b + [None])[:3] if len(b) < 3 else b[:3] for b in q['b']]); d = VOICE - db(p); f = d < 14; bad += f
        if f or O.get('all'): out.append(f"  {'!' if f else ' '} 배경 말할 때 {d:4.1f} 쉴 때 {d - 10:4.1f}  {' '.join(b[0] + ':' + format(b[1], '.2f') for b in q['b']):44} {q['c']}")
    hits = []
    for c in T['C']:
        if c['s'][0] == '=': continue
        o = c.get('o') or {}; on = talk(c['t'] + 250); fr = far(c['t']); x = get(c['s'], -8 if on else -1 if fr else -4); up = 1 if on else 2.2 if fr else 1.4; r = o.get('r') or 1; d = o.get('d') or 0
        if d: a = 1 - np.exp(-2 * np.pi * 9500 * .13 ** d / SR); x = lfilter([a], [1, a - 1], lfilter([a], [1, a - 1], x))
        w = int(.1 * SR); e = np.array([np.mean(x[k:k + 4 * w] ** 2) for k in range(0, max(1, len(x) - 4 * w), w)]); q = next((s for s in reversed(S) if s['t'] <= c['t']), S[0]).get('r'); g = (c['g'] * (1 - .25 * d) * HIT * LV * up) ** 2 * (1 + ROOM.get(q, (0, 0))[1]) * .6; pk = VOICE - db(e.max() * g); t = c['t'] + (int(e.argmax()) + 2) * 100 / r; on = talk(t); f = on and pk < 4; bad += f; hits.append((pk, on, c['s']))
        if f or O.get('all') and pk < 8: out.append(f"  {'!' if f else ' '} 효과음 {c['s']:9} {pk:4.1f} {'말 위' if on else '쉴 때'} {c['t'] / 1000:.1f}초")
    h = np.array([x[0] for x in hits]) if hits else np.array([99.]); print(f"{ch}장 효과음 {len(hits)}개: 말소리보다 {np.percentile(h, 10):.0f}…{np.percentile(h, 50):.0f}…{np.percentile(h, 90):.0f}dB 아래" + ('\n' + '\n'.join(out) if out else ''))
print('살필 곳', bad)
