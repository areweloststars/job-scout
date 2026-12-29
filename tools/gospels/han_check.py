# 책 하나의 개역한글 본문(data/ref/책.js, 위키문헌)을 대한성서공회 개역한글(HAN)과 장마다 맞춰 본다(12/22).
# 복음서는 처음에 위키문헌 본문만 써서, 절이 잘리거나 글자가 다른 곳이 남아 있었다(마 20:32·24:42, 막 7:15 등).
# 사용: GOSPEL_REF=<참조 폴더> python3 tools/gospels/han_check.py [--fix] 책…
#   그냥 돌리면 다른 절을 갈래(잘림 / 글자 다름 / 띄어쓰기·부호만)로 세고 앞의 몇 개를 보여 준다. --fix면 han_fix.json에 적고 data/ref/책.js도 고친다.
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import bsk
# 공회 누리집 쪽이 오타로 보이는 절은 그대로 둔다(내어좇아, 저에게 고하매, 참으로서)
KEEP = {('mat', '21:39'), ('mrk', '5:16'), ('luk', '20:21')}
HAND = {('1sa', '30:30'): '홀마에 있는 자와 고라산에 있는 자와 아닥에 있는 자와', ('1sa', '30:31'): '헤브론에 있는 자에게와 다윗과 그의 사람들의 왕래하던 모든 곳에 보내었더라'}  # 공회 쪽에 두 절이 한 절로 붙어 있는 곳
REF = os.environ.get('GOSPEL_REF') or sys.exit('GOSPEL_REF를 정하세요'); fix = '--fix' in sys.argv; bare = lambda s: re.sub(r'[\W_]', '', s)
for b in [a for a in sys.argv[1:] if not a.startswith('--')]:
    p = f'{REPO}/data/ref/{b}.js'
    if not os.path.exists(p): p = next(f for f in glob.glob(f'{REPO}/data/ref/bible-*.js') if f'"{b}":{{"name"' in open(f, encoding='utf-8').read())  # 구약 남은 책은 여러 권이 한 파일(12/29)
    t = open(p, encoding='utf-8').read(); i = t.index('{', t.index('gospel')); d, e = json.JSONDecoder().raw_decode(t[i:]); H = (d.get(b) or d)['han']
    chs = sorted({int(k.split(':')[0]) for k in H}); new, kind = {}, {'잘림': [], '글자 다름': [], '띄어쓰기·부호': []}
    for c in chs:
        _, hv = bsk.parse(bsk.page(REF, 'HAN', b, c))
        if not hv: sys.exit(f'{b} {c}장: 본문을 읽지 못함')
        mine = {int(k.split(':')[1]): v for k, v in H.items() if k.startswith(f'{c}:')}
        for v in sorted(set(mine) | {int(x) for x in hv}):
            o, m = HAND.get((b, f'{c}:{v}')) or hv.get(str(v)), mine.get(v)
            if o is None or m is None: kind['글자 다름'].append((f'{c}:{v}', m, o, '한쪽에만 있음')); continue
            if o == m or (b, f'{c}:{v}') in KEEP: continue
            x, y = bare(m), bare(o); kind['띄어쓰기·부호' if x == y else '잘림' if len(x) < len(y) - 3 and y.startswith(x[:max(6, len(x) - 2)]) else '글자 다름'].append((f'{c}:{v}', m, o)); new[f'{c}:{v}'] = o
    print(f'== {b}: 절 {len(H)}, 다른 절 {len(new)} ·', ', '.join(f'{k} {len(v)}' for k, v in kind.items()))
    if fix and new:
        for k, o in new.items(): H[k] = o
        fp = f'{HERE}/han_fix.json'; fx = json.load(open(fp, encoding='utf-8')); fx.setdefault(b, {}).update(new); fx[b] = dict(sorted(fx[b].items(), key=lambda kv: tuple(map(int, kv[0].split(':')))))
        json.dump(fx, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        open(p, 'w', encoding='utf-8').write(t[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + t[i + e:]); print('   고침')
    else:
        for k in ('잘림', '글자 다름'):
            for x in kind[k][:int(os.environ.get('SHOW', 400))]: print('  ', k, x[0], '|', x[1], '→', x[2], *x[3:])
