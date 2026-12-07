# 아티팩트 그림 저장소에 올린 그림의 주소를 assets.json에 적는다(12/07).
# 사용: python3 tools/gospels/add_assets.py images/gen/04-1.jpg=/_blob/<id> ...
import json, os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets.json')
a = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
for arg in sys.argv[1:]:
    k, _, v = arg.partition('=')
    assert k.startswith('images/') and v.startswith('/_blob/'), arg
    a[k] = v
json.dump(dict(sorted(a.items())), open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('assets.json', len(a))
