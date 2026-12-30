# 같은 작품의 다른 인쇄본이 두 자리에 들어갔는지 찾는다(12/30). 소장품 번호가 달라도 그림이 같으면 잡아낸다.
#   1) 그림마다 24×24 회색 그림(가장자리를 조금씩 다르게 자른 16가지)으로 닮은 후보를 추리고  2) SIFT 점이 한 닮음변환으로 맞는 수를 세어 같은 그림인지 가린다.
#   모두 견주기: python3 -I tools/gospels/samepic.py <저장파일.pkl> [맞은 점 수 15] [책 …(이 책의 그림이 든 짝만)]
#   picpack.py의 pack·put도 이것으로 이미 있는 그림을 걸러 낸다.
import sys, os, glob, pickle, itertools, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); cv2.setNumThreads(2); SF = cv2.SIFT_create(320)
def one(g, l, t, r, b):
    h, w = g.shape; v = cv2.resize(g[int(h * t):h - int(h * b), int(w * l):w - int(w * r)], (24, 24), interpolation=cv2.INTER_AREA).astype(np.float32); v -= v.mean()
    d = v - (np.roll(v, 3, 0) + np.roll(v, -3, 0) + np.roll(v, 3, 1) + np.roll(v, -3, 1)) / 4
    return np.concatenate([v.ravel() / (np.linalg.norm(v) + 1e-6) * .58, d.ravel() / (np.linalg.norm(d) + 1e-6) * .815])  # 밝기 1 : 결 2
def sig(g): return np.stack([one(g, .05, .05, .05, .05)] + [one(g, *c) for c in itertools.product((.01, .13), repeat=4)])  # 0번이 바탕
def feat(g):
    s = 420 / max(g.shape); g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); k, d = SF.detectAndCompute(g, None)
    if d is None: return np.zeros((0, 2), np.float32), np.zeros((0, 128), np.uint8)
    return np.float32([p.pt for p in k]), d.clip(0, 255).astype(np.uint8)
def root(d): d = d.astype(np.float32); return np.sqrt(d / (d.sum(1, keepdims=True) + 1e-6))
def fit(a, b):  # 한 닮음변환(옮김·크기·돌림)으로 맞는 점의 수
    if len(a[0]) < 8 or len(b[0]) < 8: return 0
    m = [x for x, y in cv2.BFMatcher().knnMatch(root(a[1]), root(b[1]), k=2) if x.distance < .78 * y.distance]
    if len(m) < 8: return 0
    M, ok = cv2.estimateAffinePartial2D(a[0][[x.queryIdx for x in m]], b[0][[x.trainIdx for x in m]], ransacReprojThreshold=6)
    if M is None or not .3 < np.hypot(M[0, 0], M[1, 0]) < 3.3 or abs(np.degrees(np.arctan2(M[1, 0], M[0, 0]))) > 12: return 0
    return len({x.trainIdx for x, o in zip(m, ok.ravel()) if o})
def load(cache):  # 앱의 모든 그림. 바뀐 것만 다시 잰다
    D = pickle.load(open(cache, 'rb')) if os.path.exists(cache) else {}; F = {f[len(R) + 8:]: os.path.getmtime(f) for e in ('webp', 'jpg', 'png') for f in glob.glob(f'{R}/images/**/*.{e}', recursive=True)}; new = 0
    for n in [n for n in D if n not in F]: del D[n]; new = 1
    for n, t in F.items():
        if n in D and D[n][0] == t: continue
        g = cv2.imread(f'{R}/images/{n}', 0)
        if g is None: continue
        D[n] = (t, one(g, .05, .05, .05, .05).astype(np.float16), feat(g)); new = 1
    if new: tmp = f'{cache}.{os.getpid()}'; pickle.dump(D, open(tmp, 'wb')); os.replace(tmp, cache)
    return D
class All:
    def __init__(self, cache): self.D = load(cache); self.N = list(self.D); self.B = np.stack([self.D[n][1] for n in self.N]).astype(np.float32)
    def add(self, n, g):  # 방금 넣은 그림도 견줄 수 있게
        v = one(g, .05, .05, .05, .05); new = n not in self.D; self.D[n] = (0, v, feat(g))
        if new: self.N.append(n); self.B = np.vstack([self.B, v])
        else: self.B[self.N.index(n)] = v
    def find(self, g, skip=(), low=.30, top=16, need=14):  # g: 회색 그림. 같은 그림이 앱에 있으면 (이름, 맞은 점 수)
        s = (sig(g) @ self.B.T).max(0); f = None; best = None
        for i in np.argsort(-s)[:top]:
            if s[i] < low or self.N[i] in skip: continue
            f = f or feat(g); k = fit(f, self.D[self.N[i]][2])
            if k >= need and (not best or k > best[1]): best = (self.N[i], k)
        return best
if __name__ == '__main__':
    need = int(sys.argv[2]) if len(sys.argv) > 2 else 15; ONLY = set(sys.argv[3:]); A = All(sys.argv[1]); N = A.N; S = np.stack([(sig(cv2.imread(f'{R}/images/{n}', 0)) @ A.B.T).max(0) for n in N]); S = np.maximum(S, S.T); np.fill_diagonal(S, 0); P = set()
    for i in range(len(N)):
        for j in np.argsort(-S[i])[:8]:
            if S[i, j] > .42: P.add((min(i, int(j)), max(i, int(j))))
    b = lambda n: n.split('/')[0]
    for i, j in sorted(P):
        if ONLY and b(N[i]) not in ONLY and b(N[j]) not in ONLY: continue
        k = fit(A.D[N[i]][2], A.D[N[j]][2])
        if k >= need: print(k, f'{S[i, j]:.2f}', N[i], N[j])
    print('그림', len(N), '견준 짝', len(P))
