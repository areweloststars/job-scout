# template.html → 저장소의 index.html, 그리고 아티팩트용(문서 뼈대를 뺀) 파일
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
t = open(f'{HERE}/template.html', encoding='utf-8').read()
t = t.replace('const root = document.documentElement;\n', 'const root = document.documentElement;\nroot.lang = "ko";\n', 1)
assert t.count('/*PEN*/') == 1; t = t.replace('/*PEN*/', open(f'{HERE}/pen.js', encoding='utf-8').read().rstrip())  # 손으로 긋는 밑줄(목소리 고르기 화면과 함께 쓴다)
assert t.count('/*STAGE*/') == 1; t = t.replace('/*STAGE*/', open(f'{HERE}/stage.js', encoding='utf-8').read().rstrip())  # 듣기의 장면 연출(소리·빛·감각 한 줄)
assert '@@' not in t
open(f'{REPO}/index.html', 'w', encoding='utf-8').write(t)
pub = t
for a in ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n', '</head>\n<body>\n', '</body>\n</html>\n'):
    assert pub.count(a) == 1, a[:30]; pub = pub.replace(a, '')
# 아티팩트용 파일(12/22): 아티팩트 도구가 publish_files로 바뀌어 파일을 그대로 올리므로,
# 예전 Artifact 도구가 씌우던 문서 뼈대(아래 SKEL, 아티팩트 v141에서 읽은 그대로)를 여기서 씌운다.
SKEL = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
        'html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}'
        'img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>\n')
if len(sys.argv) > 1:
    os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); open(sys.argv[1], 'w', encoding='utf-8').write(SKEL + pub + '\n</body></html>')
print('index.html', len(t), 'publish', len(pub))
