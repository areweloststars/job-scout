# template.html → 저장소의 index.html, 그리고 아티팩트용(문서 뼈대를 뺀) 파일
import glob, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
t = open(f'{HERE}/template.html', encoding='utf-8').read()
t = t.replace('const root = document.documentElement;\n', 'const root = document.documentElement;\nroot.lang = "ko";\n', 1)
assert t.count('/*PEN*/') == 1; t = t.replace('/*PEN*/', open(f'{HERE}/pen.js', encoding='utf-8').read().rstrip())  # 손으로 긋는 밑줄(목소리 고르기 화면과 함께 쓴다)
assert t.count('/*DEVICE*/') == 1; t = t.replace('/*DEVICE*/', open(f'{HERE}/device.js', encoding='utf-8').read().rstrip())  # 기기에 들어 있는 목소리(클로드가 없는 화면)
assert t.count('/*STAGE*/') == 1; t = t.replace('/*STAGE*/', open(f'{HERE}/stage.js', encoding='utf-8').read().rstrip())  # 듣기의 장면 연출(소리·빛·감각 한 줄)
assert '@@' not in t
# 저장소의 index.html은 누구나 여는 무료 사이트(깃허브 페이지)다. 아티팩트용(pub)과 다른 것은 SITE 하나와 머리의 꼬리표들(site_head.html: 링크 미리보기, 아이콘, 설치)뿐이다
assert t.count('const SITE = false;') == 1; site = t.replace('const SITE = false;', 'const SITE = true;')
h = open(f'{HERE}/site_head.html', encoding='utf-8').read(); k = '<link rel="preconnect" href="https://fonts.googleapis.com">'; assert site.count(k) == 1; site = site.replace(k, h + k)
assert site.count('<title>사복음서와 잠언</title>') == 1; site = site.replace('<title>사복음서와 잠언</title>', '<title>성경 66권, 그림과 함께 하루 한 장</title>')  # 아티팩트의 이름은 그대로 둔다(이름은 사용자가 정한다)
v = hashlib.sha256(); [v.update(open(f, 'rb').read()) for f in sorted(glob.glob(f'{REPO}/data/**/*.js', recursive=True))]; v = v.hexdigest()[:10]  # 글 자료의 판. 주소에 붙여(?v=) 판이 바뀌면 새로 받게 한다
assert site.count('const DV = "",') == 1 and site.count('"data/meta.js"') == 1; site = site.replace('const DV = "",', f'const DV = "?v={v}",').replace('"data/meta.js"', f'"data/meta.js?v={v}"')
open(f'{REPO}/sw.js', 'w', encoding='utf-8').write(open(f'{HERE}/sw.js', encoding='utf-8').read().replace('"@V@"', f'"{v}"'))
open(f'{REPO}/index.html', 'w', encoding='utf-8').write(site)
pub = t
for a in ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n', '</head>\n<body>\n', '</body>\n</html>\n'):
    assert pub.count(a) == 1, a[:30]; pub = pub.replace(a, '')
# 아티팩트용 파일(12/22): 아티팩트 도구가 publish_files로 바뀌어 파일을 그대로 올리므로,
# 예전 Artifact 도구가 씌우던 문서 뼈대(아래 SKEL, 아티팩트 v141에서 읽은 그대로)를 여기서 씌운다.
SKEL = ('<!doctype html><html lang="ko"><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
        'html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}'
        'img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>\n')
if len(sys.argv) > 1:
    os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); open(sys.argv[1], 'w', encoding='utf-8').write(SKEL + pub + '\n</body></html>')
print('index.html', len(t), 'publish', len(pub))
