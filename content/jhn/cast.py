# 요한복음의 배역표: 말하는 대목마다 누가 어떤 마음으로 말하는지. 화면의 차례대로 “ ”(큰따옴표) 하나에 하나씩 적는다(장마다 수가 맞아야 한다).
# 마음은 본문에 적힌 모습과 앞뒤 사정에서 짐작한 것이다. tools/voice/cast/가 읽어 목소리를 만들고, 앱은 이름과 마음을 보여 준다.
#   '사람 마음'  '사람 마음/보일 말'  '-' 해설이 그대로 읽는다(‘…’고 말했습니다’처럼 조사가 붙어 넘겨 옮기는 말)
# 사람(WHO)과 마음(MIND)은 content/roles.py에 있다. NAR은 해설자의 마음이다: ‘절 마음 절 마음…’으로 적은 절부터 다음에 적은 절 앞까지
#   - 이야기하듯  tense 다급하게  grave 무겁게  warm 다정하게  bright 밝게  hush 숨죽여
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from roles import WHO, MIND
THINK = {}
CAST = {
    1: ['bap preach', 'lev order', 'bap firm', 'lev wonder', 'bap firm', 'lev wonder', 'bap firm', 'lev order', 'bap preach', 'lev cold', 'bap firm', 'bap believe/감격하여', 'bap believe', 'bap believe', 'jes calm', 'dis ask', 'jes warm', 'adr wow', 'jes warm', 'jes call', 'phl eager', 'nat scorn', 'phl cheer', 'jes warm', 'nat huh', 'jes calm', 'nat believe', 'jes warm', 'jes solemn'],
    2: ['mam worry', 'jes calm', 'mam calm', 'jes calm', 'jes calm', 'stw merry', 'jes rebuke', 'jew order', 'jes firm', 'jew scorn'],
    3: ['nic tell/조심스럽게', 'jes teach', 'nic huh', 'jes teach', 'nic ask', 'jes firm', 'jes warm', 'jds worry', 'bap glad'],
    4: ['jes calm', 'sam wonder', 'jes warm', 'sam ask', 'jes warm', 'sam eager', 'jes calm', 'sam shame', 'jes calm', 'sam awe', 'jes teach', 'sam hope', 'jes solemn', '-', '-', 'sam wow', 'dis calm', 'jes calm', 'dis wonder', 'jes teach', 'sam believe', 'sms believe', 'jes sad', 'jes sad', 'nob plead', 'jes warm', 'srv glad', 'jes warm/떠오르는 말씀'],
    5: ['jes warm', 'crp sad', 'jes call', 'jew cold', 'crp tell', 'jew order', 'jes grave', 'jes firm', 'jes teach', 'jes solemn', 'jes firm', 'jes sad'],
    6: ['jes calm', 'phl worry', 'adr wonder', 'jes calm', 'jes calm', 'ma1 wow', 'jes warm/안심시키시며', 'ma2 ask', 'jes firm', 'ma1 ask', 'jes calm', 'ma2 wonder', 'jes teach', 'ma1 eager', 'jes solemn', '-', 'jew scorn', 'jes teach', 'jew angry', 'jes solemn', 'dis low', 'jes sad', 'jes sad', 'jes sad', 'pet believe', 'jes grave'],
    7: ['bro scorn', 'jes calm', 'jew wonder', 'ma1 low', 'ma2 low', 'jew huh', 'jes teach', 'jes firm', 'ma2 angry', 'jes firm', 'ma1 wonder', 'jes call/큰 소리로', 'wo1 believe', 'jes calm', 'jew huh', 'jes call/큰 소리로', 'ma1 wow', 'wo1 wow', 'ma2 wonder', 'eld order', 'grd awe', 'pha scorn', 'nic firm', 'pha scorn'],
    8: ['scr sly', 'jes firm', 'jes calm', 'adu shame', 'jes warm', 'jes solemn', 'pha cold', 'jes firm', 'pha scorn', 'jes firm', 'jes grave', 'jew scorn', 'jes grave', 'jew wonder', 'jes firm', 'jes solemn', 'jes teach', 'jew protest', 'jes teach', 'jew proud', 'jes firm', 'jew angry', 'jes rebuke', 'jew mock', 'jes firm', 'jew angry', 'jes solemn', 'jew scorn', 'jes solemn'],
    9: ['dis ask', 'jes calm', 'jes warm', 'wo1 huh', 'ma1 tell', 'ma2 wonder', 'bli eager', 'ma1 ask', 'bli glad', 'ma2 ask', 'bli tell', 'bli tell', 'pha cold', 'scr wonder', 'pha order', 'bli firm', 'pha order', 'prn fear', 'prn worry', 'pha order', 'bli firm', 'pha order', 'bli wit', 'pha angry', 'bli proud', 'pha rage', 'jes warm', 'bli hope', 'jes warm', 'bli believe', 'jes grave', 'pha scorn', 'jes grave'],
    10: ['jes teach', 'jes teach', 'jes warm', 'jew scorn', 'ma1 firm', 'jew order', 'jes firm', 'jes sad', 'jew angry', 'jes firm', 'ma1 believe'],
    11: ['mth worry/누이들의 전갈', 'jes calm', 'jes firm', 'dis worry', 'jes teach', 'jes warm', 'dis tell', 'jes sad', 'tho grim', 'mth sad', 'jes warm', 'mth tell', 'jes solemn', 'mth believe', 'mth soft', 'mry ang/울며', 'jes sad', 'ma1 grim', 'wo1 sad', 'ma2 scorn', 'jes firm', 'mth worry', 'jes warm', 'jes solemn/우러러보시며', 'jes call/큰 소리로', 'jes calm', 'eld worry', 'cai order', 'ma2 low'],
    12: ['jud cold', 'jes firm', 'mob joy', 'wrd solemn', 'pha cold', 'gre ask', 'jes solemn', 'jes ang', 'god love', 'wo1 awe', 'jes solemn', 'ma1 ask', 'jes grave', 'isa sad', 'isa solemn', 'jes call/외치시며'],
    13: ['pet huh', 'jes calm', 'pet vow', 'jes calm', 'pet eager', 'jes calm', 'jes sad', 'jes teach', 'jes ang', 'jhn low', 'jes sad', 'jes grave', 'jes solemn', 'pet ask', 'jes calm', 'pet vow', 'jes sad'],
    14: ['jes warm', 'tho worry', 'jes solemn', 'phl plead', 'jes teach', 'jes warm', 'jd2 ask', 'jes calm', 'jes warm'],
    15: ['jes teach', 'jes warm', 'jes grave'],
    16: ['jes grave', 'jes teach', 'jes calm', 'dis low', 'dis ask', 'jes warm', 'jes calm', 'dis glad', 'jes solemn'],
    17: ['jes solemn/우러러보시며', 'jes warm', 'jes solemn', 'jes warm'],
    18: ['jes firm', 'sol order', 'jes firm', 'jes firm', 'jes firm', 'sol low', 'jes firm', 'jes calm/전에 하신 말씀', 'jes firm', 'mai doubt', 'pet deny', 'jes firm', 'grd angry', 'jes calm', 'ma1 doubt', 'pet deny', 'ma2 cold', 'pil order', 'eld protest', 'pil cool', 'eld cold', 'pil cool', 'jes calm', 'pil sneer', 'jes solemn', 'pil wonder', 'jes solemn', 'pil sneer', 'pil cool', 'mob rage'],
    19: ['sol mock', 'pil order', 'pil order', 'mob rage', 'pil protest', 'eld angry', 'pil fear', 'pil angry', 'jes solemn', 'mob rage', 'pil sneer', 'mob rage', 'pil sneer', 'eld cold', 'eld protest', 'pil firm', 'sol tell', 'wrd solemn', 'jes warm/힘겹게', 'jes warm/힘겹게', 'jes ang', 'jes solemn/마지막 숨으로', 'wrd solemn', 'wrd solemn'],
    20: ['mgd panic', 'an3 warm', 'mgd ang/울며', 'jes warm', 'mgd plead', 'jes soft/부르시며', 'mgd hope', 'jes warm', 'mgd glad', 'jes warm', 'jes call', 'jes solemn', 'dis wow', 'tho protest', 'jes warm', 'jes calm', 'tho believe', 'jes warm'],
    21: ['pet tell', 'dis tell', 'jes call', 'dis shame', 'jes call', 'jhn wow', 'jes calm', 'jes warm', '-', 'jes calm', 'pet believe', 'jes warm', 'jes warm', 'pet shame', 'jes warm', 'jes sad', '-', 'pet plead', 'jes grave', 'jes call', 'jhn low', 'pet ask', 'jes firm', '-'],
}
NAR = {
    1: '1 grave 4 bright 6 - 9 bright 10 grave 12 bright 15 -',
    2: '1 - 11 bright 12 - 14 tense 17 -',
    3: '1 hush 3 - 22 -',
    4: '1 - 6 warm 7 - 28 bright 31 - 39 bright 43 - 46 - 47 grave 50 warm 51 bright',
    5: '1 - 3 grave 5 - 9 bright 10 - 15 - 16 tense',
    6: '1 - 11 warm 14 bright 15 hush 18 tense 21 bright 22 - 41 tense 52 tense 59 - 60 hush 66 grave 71 hush',
    7: '1 - 10 hush 14 - 30 tense 31 - 32 hush 37 bright 40 - 43 tense 45 -',
    8: '1 hush 3 tense 6 hush 9 hush 12 - 20 - 59 tense',
    9: '1 - 6 warm 7 bright 8 - 22 hush 24 - 28 tense 34 tense 35 warm 38 warm 40 -',
    10: '1 - 22 - 31 tense 40 - 42 bright',
    11: '1 - 5 warm 6 - 28 hush 32 grave 38 grave 41 hush 43 tense 44 bright 46 hush 47 - 53 hush 54 -',
    12: '1 - 3 warm 4 - 6 hush 7 - 10 hush 12 bright 20 - 28 hush 29 tense 36 hush 37 grave 42 -',
    13: '1 warm 2 hush 5 - 21 grave 22 hush 27 grave 30 hush 31 -',
    14: '1 -',
    15: '1 -',
    16: '1 -',
    17: '1 hush',
    18: '1 hush 3 tense 8 - 10 tense 13 - 15 hush 19 - 22 tense 24 hush 27 grave 28 - 40 tense',
    19: '1 grave 4 - 6 tense 13 - 16 grave 23 - 25 grave 31 hush 32 grave 33 hush 34 grave 36 - 38 hush',
    20: '1 hush 2 tense 5 hush 10 - 11 grave 12 hush 14 hush 16 warm 18 bright 19 hush 20 bright 22 hush 24 - 26 hush 28 - 30 bright',
    21: '1 - 3 hush 6 bright 8 - 9 warm 12 hush 14 - 17 grave 18 - 19 grave 20 - 24 bright',
}
FIX = {'14-021': 'firm'}  # 토막 하나의 마음만 바꾸기(parts.py). ‘@절’은 그 절부터 나누어 바꾼다
