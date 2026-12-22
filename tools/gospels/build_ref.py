# AI 질문에 함께 보낼 성경 본문을 묶는다. 페이지는 AI에게 처음 물을 때만 불러온다(읽기 화면에는 쓰지 않는다).
# 12/22 사용자 요청(“tyndale 노트 기반으로 하지 말고 … 공신력있는 성경 원본 kingjames 같은 성경들만을 출처로 … 히브리어, 헬라어 원본일수록 더 좋아”)으로
# 66권 모두에 원문과 킹제임스 성경을 넣고, 연구 노트는 뺐다.
#   data/ref/{책}.js          — 앱에 장이 있는 26권, 책마다 하나
#   data/ref/bible-{묶음}.js  — 나머지 40권, 12묶음(아티팩트 파일 수 한도 때문에 책마다 따로 두지 않는다)
#     han : 개역한글판(1961, 대한성서공회, 저작권 만료). 이미 있는 data/ref의 본문을 그대로 쓰고 han_fix.json을 덧입힌다(새로 받은 han-{책}.json은 data/ref에 그 책이 없을 때만)
#     orig: 원문 — 신약은 SBLGNT, 구약은 WLC(Open Scriptures morphhb). 구약은 morphhb의 KJV 대응 표시로 개역한글 절 번호에 맞춘다
#           (시편 표제는 첫 절 앞에, 번호가 다르면 히브리어 번호를 함께. 절 한가운데서 나뉘는 왕상 22:21, 사 63:19 등은 그 자리에서 나눈다)
#     kjv : 킹제임스 성경(1769년 본문, 퍼블릭 도메인). [ ]는 원문에 없어 번역자가 보탠 말
#     tr  : 신약만. 헬라어 공인본문(Textus Receptus, 킹제임스 신약의 바탕)이 SBLGNT와 다른 절만(부호·철자만 다른 곳은 뺀다)
#   data/ref/notes-{ot,nt}.js — 12/22까지의 답이 가리키던 Tyndale Open Study Notes. 저장된 옛 대화의 출처를 보여 줄 때만 부른다. 새 답에는 쓰지 않으며 다시 만들지 않는다
# python3 tools/gospels/dl_bib.py <참조 폴더>            (원문과 킹제임스 성경 받기)
# python3 tools/gospels/build_ref.py <참조 폴더>         (모두)
# python3 tools/gospels/build_ref.py <참조 폴더> deu min  (적은 책·묶음만)
import json, os, re, sys, unicodedata, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from dl_han import ALL
OSIS = dict(zip('gen exo lev num deu jos jdg rut 1sa 2sa 1ki 2ki 1ch 2ch ezr neh est job psa pro ecc sng isa jer lam ezk dan hos jol amo oba jnh mic nam hab zep hag zec mal'.split(),
                ('Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan '
                 'Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal').split()))
SBL = dict(zip('mat mrk luk jhn act rom 1co 2co gal eph php col 1th 2th 1ti 2ti tit phm heb jas 1pe 2pe 1jn 2jn 3jn jud rev'.split(),
               ('Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev').split()))
EBIBLE = {'sng': 'SOL', 'ezk': 'EZE', 'jol': 'JOE', 'jnh': 'JON', 'nam': 'NAH', 'mrk': 'MAR', 'jhn': 'JOH', 'php': 'PHI', 'jas': 'JAM', '1jn': '1JO', '2jn': '2JO', '3jn': '3JO'}
OWN = 'gen exo lev deu psa pro mat mrk luk jhn act rom 1co 2co gal eph php col 1th 2th 1ti 2ti tit phm heb rev'.split()
GROUPS = {'num': 'num', 'jos': 'jos jdg rut', 'sam': '1sa 2sa', 'kgs': '1ki 2ki', 'chr': '1ch 2ch', 'ezr': 'ezr neh est', 'wis': 'job ecc sng',
          'isa': 'isa', 'jer': 'jer lam', 'ezk': 'ezk dan', 'min': 'hos jol amo oba jnh mic nam hab zep hag zec mal', 'nt': 'jas 1pe 2pe 1jn 2jn 3jn jud'}
key = lambda k: tuple(map(int, k.split(':')))
HEAD = {
    'han': '// 개역한글판(1961, 대한성서공회): 저작권 보호기간이 끝난 번역. 본문은 한국어 위키문헌에서 받았고, 대한성서공회 누리집 본문과 견주어 본 책은 다른 절을 고쳤다(han_fix.json).\n',
    'kjv': '// 킹제임스 성경(King James Version, 1769년 본문): 퍼블릭 도메인. eBible.org에서 받아 문단 표시(¶)만 지웠다. [ ]는 원문에 없어 번역자가 보탠 말.\n',
    'grc': '// 원문: SBL Greek New Testament(SBLGNT). Copyright 2010 Society of Biblical Literature and Logos Bible Software. '
           'CC BY 4.0(https://creativecommons.org/licenses/by/4.0/). 사본 차이 표시(⸀⸂⸃ 등)는 지웠다.\n'
           '// 공인본문(tr): Textus Receptus, 퍼블릭 도메인. eBible.org에서 받아 SBLGNT와 다른 절만 넣었다.\n',
    'hbo': '// 원문: Westminster Leningrad Codex(퍼블릭 도메인), Open Scriptures Hebrew Bible(morphhb)에서 낱말만 모았다. '
           '형태소 나눔(/)과 강세 부호는 지우고 모음 부호는 남겼다.\n',
}


def sblgnt(b):
    out = {}
    for line in open(f'{REF}/sbl-{SBL[b]}.txt', encoding='utf-8'):
        m = re.match(r'^\S+ (\d+):(\d+)\t(.*)$', line.rstrip('\n'))
        if m: out[f'{m[1]}:{m[2]}'] = re.sub(r'\s+', ' ', re.sub('[⸀-⸏]', '', m[3])).strip()
    return out


def wlc(b, kjv):
    """WLC(morphhb) 낱말만 모아 킹제임스(=개역한글) 절 번호로 묶는다. 케티브(쓰인 글자)는 읽는 말(케레)로 바꾼다.
    morphhb의 <note>KJV:…</note>는 그 자리부터 어느 KJV 절인지를 알려 준다. 절 한가운데 있으면 그 앞의 낱말은 앞 KJV 절에 속한다.
    시편의 표제(히브리어 1절 또는 1–2절)는 첫 절 앞에 붙인다. 번호가 다른 절은 히브리어 번호를 함께 적는다."""
    osis = OSIS[b]; x = open(f'{REF}/{osis}.xml', encoding='utf-8').read(); seg, titles = {}, {}
    last = {}
    for k in kjv: c, v = key(k); last[c] = max(last.get(c, 0), v)
    before = lambda c, v: (c, v - 1) if v > 1 else (c - 1, last[c - 1])
    shifted = set()  # 표제 때문에 번호가 밀린 시편
    rows = []
    for m in re.finditer(rf'<verse osisID="{osis}\.(\d+)\.(\d+)">(.*?)</verse>', x, re.S):
        c, v, body = int(m[1]), int(m[2]), m[3]
        body = re.sub(rf'<note>KJV:{osis}\.(\d+)\.(\d+)(?:![a-z])?</note>', r'<kjv \1 \2/>', body)
        body = re.sub(r'<w type="x-ketiv"[^>]*>.*?</w>\s*<note type="variant">.*?<rdg type="x-qere">(.*?)</rdg>\s*</note>', r'\1', body, flags=re.S)
        body = re.sub(r'<note\b.*?</note>', '', body, flags=re.S)
        parts, tgt, s = [], None, ''
        for t in re.finditer(r'<kjv (\d+) (\d+)/>|<w\b[^>]*>(.*?)</w>|<seg type="([^"]+)">(.*?)</seg>', body, re.S):
            if t[1]:
                if s: parts.append((tgt or (before(int(t[1]), int(t[2])) if b != 'psa' else (int(t[1]), int(t[2]))), s)); s = ''
                tgt = (int(t[1]), int(t[2]))
            elif t[3] is not None:
                word = re.sub('[\u0591-\u05AF\u05BD]', '', re.sub(r'<[^>]+>', '', t[3]).replace('/', ''))  # 낱말 안의 표시(작은 글자 seg 등)도 걷어 낸다
                s += ('' if not s or s.endswith('־') else ' ') + word
            elif t[4] in ('x-maqqef', 'x-sof-pasuq'): s += t[5]
        if s: parts.append((tgt, s))
        if b == 'psa' and tgt and tgt[1] < v: shifted.add(c)
        rows.append((c, v, parts))
    for c, v, parts in rows:
        if c in shifted and all(t is None for t, _ in parts): titles.setdefault(c, []).append((v, ' '.join(s for _, s in parts))); continue
        merged = []  # 한 히브리어 절이 같은 KJV 절로 이어지면 하나로(시편 11:1처럼 표제 뒤에 표시가 있는 곳)
        for t, s in parts:
            t = t or (c, v)
            if merged and merged[-1][0] == t: merged[-1][1] += ' ' + s
            else: merged.append([t, s])
        for i, (t, s) in enumerate(merged):
            part = '' if len(merged) == 1 else ' 앞부분' if i == 0 else ' 뒷부분' if i == len(merged) - 1 else ' 가운데'
            seg.setdefault(t, []).append((c, v, part, s.strip()))
    out = {}
    for t, L in seg.items():
        text = ' '.join(s for *_, s in L)
        same = len(L) == 1 and (L[0][0], L[0][1], L[0][2]) == (*t, '')
        ref = f'{L[0][0]}:{L[0][1]}{L[0][2]}' + (f', {L[-1][0]}:{L[-1][1]}{L[-1][2]}' if len(L) > 1 else '')
        out[f'{t[0]}:{t[1]}'] = text if same else f'{text} (히브리어 {ref})'
    for c, L in titles.items():
        out[f'{c}:1'] = f'[표제, 히브리어 {c}:{L[0][0]}{"–" + str(L[-1][0]) if len(L) > 1 else ""}] ' + ' '.join(s for _, s in L) + ' ‖ ' + out[f'{c}:1']
    return out


_vpl = {}
def vpl(name, b):
    if name not in _vpl:
        D = _vpl[name] = {}
        for line in zipfile.ZipFile(f'{REF}/{name}.zip').read(f'{name}_vpl.txt').decode('utf-8-sig').splitlines():
            bk, r, t = line.split(' ', 2)
            t = t.replace('¶', '').replace('Æ', 'Ae').replace('æ', 'ae')
            D.setdefault(bk, {})[r] = re.sub(r'\s+', ' ', t).strip()
    return dict(_vpl[name][EBIBLE.get(b, b.upper())])


ELID = dict(αλλ='αλλα', δι='δια', απ='απο', αφ='απο', επ='επι', εφ='επι', κατ='κατα', καθ='κατα', μετ='μετα', μεθ='μετα', παρ='παρα', υπ='υπο', υφ='υπο',
            αντ='αντι', ανθ='αντι', ουδ='ουδε', μηδ='μηδε', δ='δε', τ='τε', ουκ='ου', ουχ='ου', ουτωσ='ουτω', εξ='εκ', εαν='αν')
def gnorm(s):  # 부호·악센트·대소문자, 끝소리 ν, 모음 줄임, 이름 철자만 다른 것은 같은 글로 본다
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)).replace('ς', 'σ')
    for a, z in (('δαβιδ', 'δαυιδ'), ('μωσ', 'μωυσ'), ('λημψ', 'ληψ'), ('λημπτ', 'ληπτ'), ('ειπαν', 'ειπον'), ('ειδαν', 'ειδον'), ('πραυτη', 'πραοτη'), ('τεσσερα', 'τεσσαρα'),
                 ('καφαρναουμ', 'καπερναουμ'), ('μωυσει', 'μωυση'), ('αχρισ', 'αχρι'), ('μηπωσ', 'μη πωσ'), ('ειγε', 'ει γε'), ('εχθεσ', 'χθεσ')): s = s.replace(a, z)
    return [re.sub(r'(?<=..[ει])ν$', '', ELID.get(w, w)) for w in re.findall('[α-ω]+', s)]


def cut(d, k, at):  # 한 절을 그 낱말 앞에서 둘로
    i = d[k].index(at); return d[k][:i].strip(), d[k][i:].strip()


def renumber(b, orig, kjv, tr):
    """개역한글의 절 번호가 킹제임스·원문과 다른 곳: 고후 13:11–13, 요삼 1:14–15, 아 6:13–14, 행 19:41, 계 12:17"""
    if b == 'act': orig['19:40'], z = cut(orig, '19:40', 'καὶ ταῦτα εἰπὼν'); orig['19:41'] = f'{z} (헬라어 19:40 뒷부분)'
    if b == 'rev': orig['12:17'] += f' {orig.pop("12:18")} (헬라어 12:17–18)'
    if b == '2co':
        a, z = cut(orig, '13:12', 'ἀσπάζονται')
        orig['13:11'] += f' {a} (헬라어 13:11, 13:12 앞부분)'; orig['13:12'] = f'{z} (헬라어 13:12 뒷부분)'
        for d, n in ((kjv, '킹제임스'), (tr, '공인본문')):
            d['13:11'] = f'{d["13:11"]} {d["13:12"]} ({n} 13:11–12)'; d['13:12'] = f'{d["13:13"]} ({n} 13:13)'; d['13:13'] = f'{d.pop("13:14")} ({n} 13:14)'
    if b == '3jn':
        for d, w, n in ((kjv, 'Peace', '킹제임스'), (tr, 'Εἰρήνη' if 'Εἰρήνη' in tr['1:14'] else 'εἰρήνη', '공인본문')):
            a, z = cut(d, '1:14', w); d['1:14'] = a; d['1:15'] = f'{z} ({n} 1:14 뒷부분)'
    if b == 'sng':
        a, z = cut(kjv, '6:13', 'What will ye'); kjv['6:13'] = a; kjv['6:14'] = f'{z} (킹제임스 6:13 뒷부분)'
        t = orig['6:13'].replace(' (히브리어 7:1)', ''); i = t.index('מַה־'); orig['6:13'] = t[:i].strip() + ' (히브리어 7:1 앞부분)'; orig['6:14'] = t[i:].strip() + ' (히브리어 7:1 뒷부분)'


def js_data(p):
    t = open(p, encoding='utf-8').read(); return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]


_now = {}
def han(b):
    if not _now:
        for f in sorted(os.listdir(f'{REPO}/data/ref')):
            if f.startswith('notes-') or not f.endswith('.js'): continue
            d = js_data(f'{REPO}/data/ref/{f}')
            if f.startswith('bible-'): _now.update({k: x['han'] for k, x in d.items()})
            else: _now[f[:-3]] = d['han']
    if b in _now: h = dict(_now[b])
    else: h = {f'{c}:{v}': t for c, x in json.load(open(f'{REF}/han-{b}.json', encoding='utf-8')).items() for v, t in x['verses'].items()}
    h.update(FIX.get(b, {}))
    return dict(sorted(h.items(), key=lambda kv: key(kv[0])))


def book(b):
    h, kjv, ot = han(b), vpl('eng-kjv2006', b), b in OSIS
    tr = {} if ot else vpl('grctr', b)
    orig = wlc(b, kjv) if ot else sblgnt(b)
    renumber(b, orig, kjv, tr)
    tr = {k: t for k, t in tr.items() if gnorm(t) != gnorm(orig.get(k, ''))}
    pick = lambda d: {k: d[k] for k in h if k in d}
    data = {'lang': 'hbo' if ot else 'grc', 'han': h, 'orig': pick(orig), 'kjv': pick(kjv), **({} if ot else {'tr': pick(tr)})}
    left = {n: [k for k in d if k not in h] for n, d in (('원문', orig), ('킹제임스', kjv), ('공인본문', tr))}
    say = [f'{b} {len(h)}절, 원문 {len(data["orig"])}, 킹제임스 {len(data["kjv"])}' + ('' if ot else f', 공인본문이 다른 절 {len(tr)}')]
    miss = [k for k in h if k not in orig]
    if miss: say.append(f'원문에 없는 절 {miss}')
    if any(k not in kjv for k in h): say.append(f'킹제임스에 없는 절 {[k for k in h if k not in kjv]}')
    if any(left.values()): say.append(f'개역한글에 없는 절 {({n: v for n, v in left.items() if v})}')
    print(' | '.join(say))
    return data


def write(path, call, name, data, langs, title):
    js = (f'// {title} tools/gospels/build_ref.py가 만듭니다.\n' + HEAD['han'] + HEAD['kjv'] + ''.join(HEAD[x] for x in ('hbo', 'grc') if x in langs)
          + f'{call}({json.dumps(name)}, ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ');\n')
    open(f'{REPO}/data/ref/{path}', 'w', encoding='utf-8').write(js)
    print(f'   → {path} {len(js.encode()) // 1024}KB')


if __name__ == '__main__':
    REF = sys.argv[1]; ONLY = set(sys.argv[2:])  # 비어 있으면 모두
    FIX = json.load(open(f'{HERE}/han_fix.json', encoding='utf-8'))
    out = [(f'{b}.js', 'gospelRef', b, (lambda b=b: book(b)), f'{b}: AI 질문에 함께 보내는 성경 본문.') for b in OWN if not ONLY or b in ONLY]
    out += [(f'bible-{g}.js', 'gospelBible', g, (lambda ids=ids: {b: {'name': ALL[b], **book(b)} for b in ids.split()}), f'성경 {g}: AI가 다른 구절을 찾아볼 때만 불러오는 성경 본문.')
            for g, ids in GROUPS.items() if not ONLY or g in ONLY]
    made = [(p, call, n, make(), t) for p, call, n, make, t in out]  # 다 만든 뒤에 쓴다(han()이 지금 있는 data/ref를 읽으므로)
    for p, call, n, d, t in made:
        write(p, call, n, d, {x['lang'] for x in ([d] if 'lang' in d else d.values())}, t)
