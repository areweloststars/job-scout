# 저장소에 올린 ‘영화처럼’ 목소리의 자리를 적는다: 이 대화 기록에 남은 올리기 결과(sha256 → /_blob/…)를 파일의 sha256과 맞춘다
#   python3 -I tools/gospels/cast_put.py <대화기록.jsonl> <소리 폴더> mrk …   → tools/gospels/cast_assets.json
import sys, re, json, os, hashlib
log, D, B = sys.argv[1], sys.argv[2], sys.argv[3:]; H = os.path.dirname(os.path.abspath(__file__)) + '/cast_assets.json'
u = {}
for l in open(log, encoding='utf-8'):
    if 'opaque_id' in l:
        for a, s in re.findall(r'\\?"url\\?":\\?"(/_blob/[0-9a-f]{32})\\?",\\?"size_bytes\\?":\d+,\\?"content_type\\?":\\?"video/mp4\\?",\\?"sha256\\?":\\?"([0-9a-f]{64})', l): u[s] = a
A = json.load(open(H)) if os.path.exists(H) else {}
for b in B:
    A[b] = {}; no = []
    for f in sorted(x for x in os.listdir(D) if re.fullmatch(b + r'c-\d\d\.mp4', x)):
        s = hashlib.sha256(open(f'{D}/{f}', 'rb').read()).hexdigest(); n = str(int(f[-6:-4]))
        if s in u: A[b][n] = u[s]
        else: no.append(n)
    print(b, '자리 있음', len(A[b]), '아직', no)
json.dump(A, open(H, 'w'), indent=0)
