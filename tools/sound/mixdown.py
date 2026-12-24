# 장면 소리를 소희 목소리와 섞어 본다: 앱(tools/gospels/stage.js)과 같은 크기와 때로. 말소리와 배경의 크기 차이(dB)를 장면마다 재고, 섞은 소리를 wav로 남긴다
#   python mixdown.py <plots.json> <저장소> <나올 폴더> 장 [크기 low|mid|high]     plots.json: 브라우저에서 뽑은 장마다의 연출 시각표
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
P, R, O, ch = sys.argv[1:5]; VOL = {'low': .45, 'mid': 1, 'high': 2}[(sys.argv[5:] or ['mid'])[0]]; BED, HIT, SR = .35, 1, 32000
T = json.load(open(P))[ch]; get = lambda f: (lambda x, r: resample_poly(x if x.ndim == 1 else x.mean(1), SR, r) if r != SR else (x if x.ndim == 1 else x.mean(1)))(*sf.read(f, dtype='float32'))
v = get(f'{R}/voice/mrk-{int(ch):02d}.mp3'); n = len(v); y = np.zeros(n, 'float32'); E = {}
for s in {b[0] for q in T['S'] for b in q['b']} | {c['s'] for c in T['C']}: E[s] = get(f'{R}/sound/{s}.mp3')
S = T['S']; names = sorted({b[0] for q in S for b in q['b']}); step = 320
for s in names:  # 0.01초마다 크기를 따라가게(setTargetAtTime과 같은 식)
    env = np.zeros(n // step + 2); g = 0.; prev = 0; tgt = []; 
    for i, q in enumerate(S):
        w = next((b[1] for b in q['b'] if b[0] == s), 0); a = max(0, q['t']) / 1000
        if w and not prev: tgt += [(a, w * 1.4, 2.6 / 3), (a + 3.2, w, 1.)]
        elif w != prev: tgt.append((a, w, (q.get('cut') or 2.6) / 3))
        prev = w
    tgt.sort(); k = -1; cur = (0, 0, 1)
    for j in range(len(env)):
        t = j * .01
        while k + 1 < len(tgt) and tgt[k + 1][0] <= t: k += 1; cur = tgt[k]
        g += (cur[1] - g) * (1 - np.exp(-.01 / cur[2])); env[j] = g
    L = int(T['loop'][s] * SR); a = int(.25 * SR); x = E[s][a:a + L]; y += np.resize(x, n) * np.interp(np.arange(n) / step, np.arange(len(env)), env).astype('float32') * BED * VOL
hits = np.zeros(n, 'float32')
for c in T['C']: x = E[c['s']] * c['g'] * HIT * VOL; a = int(c['t'] / 1000 * SR); z = min(n, a + len(x)); hits[a:z] += x[:z - a]
B = y + hits; db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12); f = int(.05 * SR); V = np.array([db(v[i:i + f]) for i in range(0, n - f, f)]); act = V > np.percentile(V, 95) - 25
sp = lambda a, z: 10 * np.log10(np.mean(10 ** (V[a:z][act[a:z]] / 10)) + 1e-12) if act[a:z].any() else -99
for i, q in enumerate(S):
    a = max(0, q['t']) / 1000; z = S[i + 1]['t'] / 1000 if i + 1 < len(S) else n / SR; A, Z = int(a * SR), int(z * SR)
    if q['b'] and z - a > 1: print(f'{a:6.1f}초 {sp(int(a * 20), int(z * 20)) - db(y[A + (Z - A) // 3:Z]):5.1f}dB 작음  {" ".join(b[0] + ":" + str(b[1]) for b in q["b"]):36} {q["c"]}')
print('한 번 나는 소리:', ' '.join(f'{c["s"]} {sp(max(0, int(c["t"] / 50) - 60), int(c["t"] / 50) + 60) - max(db(hits[int((c["t"] / 1000 + k * .1) * SR):int((c["t"] / 1000 + k * .1 + .4) * SR)]) for k in range(30)):.0f}' for c in T['C'])); m = v + B; print('꼭대기', round(float(np.abs(m).max()), 2)); sf.write(f'{O}/mix-{ch}.wav', m / max(1, np.abs(m).max()), SR); sf.write(f'{O}/voice-{ch}.wav', v, SR)
