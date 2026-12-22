# 움직이는 그림에 쓰는 지도 판을 만든다: 한 장의 그림마다 깊이(밝을수록 가까움) 한 칸, 물·하늘·나뭇잎 영역(R·G·B) 한 칸씩 바둑판으로 모아 images/mv/책-장.jpg로.
#   python3 tools/gospels/motion/maps.py <깊이·영역 자료 폴더> mrk 1 [2 …]
# 자료 폴더: depth/1-1.npy(Depth Anything V2 Small, Apache-2.0), seg/1-1.npz(OneFormer ADE20K, MIT). 손으로 그린 영역은 content/책/motion.py의 MASK.
import sys, os, json, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(f'{HERE}/../../..')
SZ = 256
def load(p):
    s = importlib.util.spec_from_file_location('mm', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def im(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def arr(i): return np.asarray(i, dtype=np.float32) / 255
def poly(ps):
    k = 4; i = Image.new('L', (SZ * k, SZ * k)); d = ImageDraw.Draw(i)
    for p in ps: d.polygon([(x * SZ * k, y * SZ * k) for x, y in p], fill=255)
    return arr(i.resize((SZ, SZ), Image.LANCZOS))
def depth(f):
    a = np.load(f); i = im(a).resize((SZ * 2, SZ * 2), Image.LANCZOS)
    i = i.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6)).resize((SZ, SZ), Image.LANCZOS)  # 앞사람 윤곽을 조금 넓혀, 윤곽선이 사람과 함께 움직이게
    return i
def main(src, bid, chs):
    mp = f'{HERE}/maps.json'; J = json.load(open(mp)) if os.path.exists(mp) else {}
    M = load(f'{REPO}/content/{bid}/motion.py'); MASK = getattr(M, 'MASK', {})
    os.makedirs(f'{REPO}/images/mv', exist_ok=True)
    for ch in chs:
        ks = sorted((k for k in M.MV if k.startswith(f'{ch}-')), key=lambda k: int(k.split('-')[1])); cells, pos = [], {}
        for k in ks:
            d = depth(f'{src}/depth/{k}.npy'); fx = M.MV[k].get('fx', {}); pos[k] = [len(cells), -1]; cells.append(d.convert('RGB'))
            want = [('water', 'water'), ('sky', 'sky'), ('tree', 'tree')]; chn = []
            if not any(n in fx for n, _ in want): continue
            z = np.load(f'{src}/seg/{k}.npz'); g = lambda n: arr(im(z[n]).resize((SZ, SZ), Image.LANCZOS)); da = arr(d)
            for n, s in want:
                if n not in fx: chn.append(np.zeros((SZ, SZ), np.float32)); continue
                h = MASK.get(k, {}).get(n)
                if h:
                    a = poly(h['p']);
                    if h.get('not'): a = a * (1 - poly(h['not']))
                    if 'near' in h: a = a * np.clip((h['near'] - da) / .06 + .5, 0, 1)      # 이보다 가까운 것(앞사람)은 뺀다
                    if h.get('seg'): a = a * np.clip((g(s) - .2) / .5, 0, 1)
                else: a = np.clip((g(s) - .35) / .4, 0, 1)
                if h is None or h.get('person', 1): a = a * (1 - np.clip((g('person') - .25) / .4, 0, 1))
                er = {'sky': 7, 'water': 3, 'tree': 3}[n]
                a = arr(im(a).filter(ImageFilter.MinFilter(er)).filter(ImageFilter.GaussianBlur({'sky': 5, 'water': 2.2, 'tree': 4}[n]))); chn.append(a)
            pos[k][1] = len(cells); cells.append(Image.merge('RGB', [im(a) for a in chn]))
        n = 4 if len(cells) > 6 else 3; rows = -(-len(cells) // n); out = Image.new('RGB', (n * SZ, rows * SZ))
        for i, c in enumerate(cells): out.paste(c, ((i % n) * SZ, (i // n) * SZ))
        f = f'images/mv/{bid}-{ch:02d}.jpg'; out.save(f'{REPO}/{f}', quality=86, subsampling=0, optimize=True)
        J[f'{bid}-{ch}'] = {'img': f, 's': SZ, 'n': n, 'cells': pos}; print(f, out.size, f'{os.path.getsize(f"{REPO}/{f}") // 1024}KB', len(cells), '칸')
    json.dump(J, open(mp, 'w'), ensure_ascii=False, indent=0, sort_keys=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]])
