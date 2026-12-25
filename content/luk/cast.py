# 누가복음의 배역표: 말하는 대목마다 누가 어떤 마음으로 말하는지. 화면의 차례대로 “ ”(큰따옴표) 하나에 하나씩 적는다(장마다 수가 맞아야 한다).
# 마음은 본문에 적힌 모습과 앞뒤 사정에서 짐작한 것이다. tools/voice/cast/가 읽어 목소리를 만들고, 앱은 이름과 마음을 보여 준다.
#   '사람 마음'  '사람 마음/보일 말'  '-' 해설이 그대로 읽는다(‘…’고 말했습니다’처럼 조사가 붙어 넘겨 옮기는 말)
# 사람(WHO)과 마음(MIND)은 content/roles.py에 있다. NAR은 해설자의 마음이다: ‘절 마음 절 마음…’으로 적은 절부터 다음에 적은 절 앞까지
#   - 이야기하듯  tense 다급하게  grave 무겁게  warm 다정하게  bright 밝게  hush 숨죽여
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from roles import WHO, MIND
THINK = {}
CAST = {
    1: ['gab glad', 'zec wonder', 'gab firm', 'eli hope', 'gab glad', 'gab warm', 'mar ask', 'gab solemn', 'mar believe', 'eli joy/큰 소리로', 'mar praise', 'eli firm', 'ma1 huh', '-', 'ma2 awe', 'zec praise'],
    2: ['agl glad', 'hos joy', 'shp eager', '-', '-', 'sim hope', 'sim grave', 'mar worry', 'kid calm'],
    3: ['isa solemn', 'bap rebuke', 'ma1 ask', 'bap firm', 'tax ask', 'bap firm', 'sol ask', 'bap firm', 'bap preach', 'god love'],
    4: ['dev lure', 'jes firm', 'dev lure', 'jes firm', 'dev lure', 'jes firm', 'jes solemn', 'jes solemn', 'ma1 wow', 'jes sad', 'jes grave', 'dem scream', 'jes cmd', 'wo1 awe', 'dem scream', 'jes call'],
    5: ['jes calm', 'pet tell', 'pet shame', 'jes warm', 'lep plead', 'jes warm', 'jes calm', 'jes warm', 'scr cold', 'jes firm', 'jes firm', 'ma1 awe', 'jes call', 'pha cold', 'jes calm', 'pha cold', 'jes teach', 'jes teach'],
    6: ['pha cold', 'jes firm', 'jes solemn', 'jes calm', 'jes firm', 'jes warm', 'jes warm', 'jes teach', 'jes teach', 'jes teach', 'jes grave'],
    7: ['ejw plead', 'frd believe', 'jes warm/놀라워하시며', 'jes soft', 'jes call', 'ma1 awe', 'wo1 wow', 'bap ask', 'jds ask', 'jes calm', 'jes teach', 'jes sad', 'smn thought', 'jes calm', 'smn tell', 'jes teach', 'smn tell', 'jes calm', 'jes warm', 'jes warm', 'ma2 thought', 'jes warm'],
    8: ['jes teach', 'jes call/큰 소리로', 'jes teach', 'jes teach', 'ma1 tell', 'jes warm', 'jes calm', 'dis panic', 'jes sad', 'dis awe', 'leg scream', 'jes firm', 'leg beg/여럿의 목소리로', 'jes warm', 'jes calm', 'pet tell', 'jes calm', 'jes warm', 'ma2 grim', 'jes warm', 'jes calm', 'jes soft'],
    9: ['jes teach', 'her fear', 'dis worry', 'jes calm', 'dis huh', 'jes calm', 'jes calm', 'dis tell', 'jes calm', 'pet believe', 'jes grave', 'jes grave', 'pet eager', 'god love', 'dad plead', 'jes sad', 'jes grave', 'jes warm', 'jhn eager', 'jes calm', 'jam angry', 'fo1 eager', 'jes calm', 'jes call', 'fo2 worry', 'jes firm', 'fo3 worry', 'jes grave'],
    10: ['jes teach', 'jes grave', 'dis wow', 'jes calm', 'jes warm/기뻐하시며', 'jes warm', 'lay sly', 'jes calm', 'lay proud', 'jes calm', 'lay wonder', 'jes teach', 'lay shame', 'jes calm', 'mth protest', 'jes warm'],
    11: ['dis ask', 'jes solemn', 'jes teach', 'ma2 scorn', 'jes firm', 'wo1 wow', 'jes calm', 'jes grave', 'jes teach', 'jes rebuke', 'lay angry', 'jes rebuke'],
    12: ['jes grave', 'ma1 protest', 'jes firm', 'jes grave', 'jes teach', 'jes warm', 'jes grave', 'pet ask', 'jes teach', 'jes grave', 'jes firm'],
    13: ['jes grave', 'jes teach', 'jes warm', 'syn angry', 'jes rebuke', 'jes teach', 'jes teach', 'ma1 ask', 'jes grave', 'pha low', 'jes firm'],
    14: ['jes firm', 'jes firm', 'jes teach', 'jes teach', 'ma1 glad', 'jes teach', 'jes grave'],
    15: ['pha scorn', 'jes warm', 'jes teach', 'jes teach', 'jes teach'],
    16: ['jes teach', 'jes firm', 'jes grave'],
    17: ['jes grave', 'dis plead', 'jes teach', 'ten shout/소리 높여', 'jes calm', 'jes sad', 'jes warm', 'jes calm', 'jes grave', 'dis ask', 'jes grave'],
    18: ['jes teach', 'jes firm', 'jes teach', 'jes warm', 'ric ask', 'jes calm', 'ric proud', 'jes warm', 'jes sad', 'ma1 worry', 'jes warm', 'pet proud', 'jes warm', 'jes grave', 'ma2 tell', 'bl2 shout', 'bl2 shout', 'jes calm', 'bl2 hope', 'jes warm'],
    19: ['jes warm', 'ma2 scorn', 'zac vow', 'jes warm', 'jes teach', 'jes calm', 'own doubt', 'dis tell', 'mob joy', 'pha cold', 'jes firm', 'jes ang/우시며', 'jes rebuke'],
    20: ['eld order', 'jes firm', 'eld plot', 'jes firm', 'jes teach', 'ma1 worry', 'jes grave', 'spy sly', 'jes firm', 'spy tell', 'jes firm', 'sad smug', 'jes teach', 'scr glad', 'jes teach', 'jes rebuke'],
    21: ['jes warm', 'jes grave', 'dis worry', 'jes grave', 'jes grave', 'jes sad', 'jes solemn', 'jes teach', 'jes firm'],
    22: ['jes calm', 'dis ask', 'jes calm', 'jes solemn', 'jes solemn', 'jes solemn', 'jes solemn', 'jes sad', 'jes teach', 'pet vow', 'jes sad', 'jes calm', 'dis tell', 'jes grave', 'dis eager', 'jes sad', 'jes grave', 'jes ang', 'jes sad', 'jes sad', 'dis panic', 'jes firm', 'jes firm', 'mai doubt', 'pet deny', 'ma1 doubt', 'pet deny', 'ma2 cold', 'pet deny', 'jes sad/떠오르는 말씀', 'grd mock', 'eld order', 'jes solemn', 'eld rage', 'jes solemn', 'eld rage'],
    23: ['eld angry', 'pil cool', 'jes calm', 'pil cool', 'eld angry', 'pil protest', 'mob rage', 'mob rage', 'pil protest', 'jes sad', 'jes ang/용서를 비시며', 'eld mock', 'sol mock', 'ro2 mock', 'rob angry/꾸짖으며', 'rob hope', 'jes warm/힘겹게', 'jes cry/큰 소리로', 'cen awe'],
    24: ['an2 glad', 'jes calm', 'clo grim', 'jes calm', 'emm grim', 'jes sad', 'emm plead', 'emm wow', 'dis wow', 'jes warm', 'jes calm', 'jes teach', 'jes solemn'],
}
NAR = {
    1: '1 - 8 hush 11 tense 13 - 21 hush 24 warm 26 bright 29 hush 30 - 39 bright 56 - 57 bright 59 - 63 bright 65 hush 67 bright 80 -',
    2: '1 - 6 warm 8 hush 9 tense 10 - 13 bright 15 - 16 warm 20 bright 21 - 22 - 25 - 27 warm 33 - 38 bright 39 - 44 tense 46 - 48 tense 50 hush 51 warm',
    3: '1 - 19 grave 21 bright 23 -',
    4: '1 grave 5 - 9 tense 13 hush 14 bright 16 - 20 hush 22 - 28 tense 30 hush 31 - 33 tense 36 bright 38 - 39 warm 41 tense 42 -',
    5: '1 - 6 bright 8 - 9 bright 12 warm 15 - 16 hush 17 - 21 hush 25 bright 27 - 29 bright 30 -',
    6: '1 - 7 hush 10 tense 12 hush 13 - 18 warm 20 -',
    7: '1 - 2 grave 4 - 10 warm 12 grave 13 warm 15 bright 17 - 21 warm 24 - 36 - 37 hush 39 hush 40 - 44 warm 49 hush 50 -',
    8: '1 - 22 - 23 tense 24 hush 26 - 27 tense 29 grave 32 - 33 tense 34 - 35 hush 37 - 39 bright 40 - 41 grave 43 grave 44 hush 45 - 47 hush 49 grave 54 warm 55 bright',
    9: '1 - 7 hush 10 - 11 warm 16 warm 17 bright 18 hush 21 - 28 hush 29 bright 32 hush 36 hush 37 - 39 tense 42 tense 43 bright 44 - 47 warm 51 grave 52 -',
    10: '1 - 17 bright 21 bright 23 - 38 warm 40 - 41 -',
    11: '1 hush 14 - 53 tense',
    12: '1 -',
    13: '1 grave 6 - 11 grave 12 warm 13 bright 14 - 17 bright 18 -',
    14: '1 - 4 warm 7 -',
    15: '1 -',
    16: '1 -',
    17: '1 - 12 grave 14 - 15 bright 16 warm 20 -',
    18: '1 - 15 warm 18 - 23 grave 24 - 34 hush 35 - 40 warm 43 bright',
    19: '1 - 4 bright 7 - 35 bright 41 grave 45 tense 47 hush',
    20: '1 - 19 hush 21 - 26 hush 27 -',
    21: '1 - 2 warm 5 -',
    22: '1 hush 7 - 14 warm 17 - 19 grave 23 hush 24 - 39 hush 41 grave 45 hush 47 tense 51 warm 52 - 54 hush 60 tense 61 grave 63 tense 66 -',
    23: '1 tense 6 - 11 grave 13 - 18 tense 24 grave 44 hush 46 grave 47 hush 48 grave 49 hush',
    24: '1 hush 4 tense 5 hush 8 bright 11 - 12 hush 13 - 15 warm 17 grave 18 - 28 hush 30 warm 31 bright 36 tense 38 - 41 bright 42 warm 45 bright 50 warm 52 bright',
}
FIX = {'06-021@6:24': 'grave', '08-019': 'tense', '13-030@13:34': 'sad', '13-031': 'sad', '15-010@15:20': 'warm', '15-011': 'warm', '22-023': 'warm'}  # 토막 하나의 마음만 바꾸기(parts.py). ‘@절’은 그 절부터 나누어 바꾼다
