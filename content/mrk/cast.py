# 마가복음의 배역표: 말하는 대목마다 누가 어떤 마음으로 말하는지. 화면의 차례대로 “ ”(큰따옴표) 하나에 하나씩 적는다(장마다 수가 맞아야 한다).
# 마음은 본문에 적힌 모습(‘큰 소리로’, ‘깊이 탄식하시며’, ‘화를 내시며’, ‘근심하며’)과 앞뒤 사정에서 짐작한 것이다. tools/voice/cast/가 읽어 목소리를 만들고, 앱은 이름과 마음을 보여 준다.
#   '사람 마음'  '사람 마음/보일 말'  '-' 해설이 그대로 읽는다(‘…’고 말했습니다’처럼 조사가 붙어 넘겨 옮기는 말)
# 사람(WHO)과 마음(MIND)은 content/roles.py에 있다. NAR은 해설자의 마음이다: ‘절 마음 절 마음…’으로 적은 절부터 다음에 적은 절 앞까지
#   - 이야기하듯  tense 다급하게  grave 무겁게  warm 다정하게  bright 밝게  hush 숨죽여
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from roles import WHO, MIND
THINK = {'2:7': 'scr thought', '5:28': 'bld long'}  # 작은따옴표로 적힌 속생각
CAST = {
    1: ['isa solemn', 'bap preach', 'god love', 'jes call', 'jes call/부르시며', 'dem scream', 'jes cmd', 'wo1 wow', 'pet eager', 'jes calm', 'lep plead', 'jes firm', 'jes firm'],
    2: ['jes warm', 'jes firm', 'jes firm', 'ma1 wow', 'jes call/부르시며', 'scr cold', 'jes calm', 'ma2 ask', 'jes teach', 'pha cold', 'jes firm', 'jes teach'],
    3: ['jes firm', 'jes rebuke', 'jes warm', 'dem scream', '-', 'jes teach', '-', '-', 'ma1 tell', 'jes teach', 'jes warm'],
    4: ['jes teach', 'jes call', 'jes teach', 'jes grave', 'jes teach', 'jes grave', 'jes warm/따뜻하게', 'jes warm/따뜻하게', 'jes calm', 'dis panic', 'jes cmd/꾸짖으시며', 'jes sad', 'dis awe'],
    5: ['leg scream', 'jes cmd', 'jes firm', 'leg beg/여럿의 목소리로', 'leg beg', 'jes warm', 'jai plead', 'jes calm', 'dis huh', 'jes warm', 'ma2 grim', 'jes warm', 'jes calm', 'jes soft', 'jes soft'],
    6: ['ma2 scorn', 'jes sad', 'jes teach', 'jes teach', 'wo1 fear/수군거리며', 'ma1 tell', 'ma2 tell', 'her fear', 'bap preach/굽히지 않고', 'her merry', 'her merry', 'gir coy', 'hdy cold', 'gir demand', 'jes warm', 'dis worry', 'jes calm', 'dis huh', 'jes calm', 'dis tell', 'jes warm/안심시키시며'],
    7: ['pha cold', 'jes rebuke', 'jes rebuke', 'jes call', 'jes sad', 'jes grave', 'jes calm', 'wom wit', 'jes warm', 'jes sad/깊이 탄식하시며', 'jes warm', 'wo1 wow'],
    8: ['jes warm', 'dis huh', 'jes calm', 'dis tell', 'jes sad/깊이 탄식하시며', 'jes grave', 'jes sad', 'dis tell', 'jes calm', 'dis shame', 'jes sad', 'jes soft', 'old wow', 'jes calm', 'jes calm', 'dis tell', 'jes grave', 'pet believe', 'jes rebuke', 'jes grave', 'jes grave'],
    9: ['pet awe', 'god love', 'dis ask', 'jes grave', 'jes calm', 'dad plead', 'jes sad', 'jes calm', 'dad plead', 'jes firm', 'dad shout/울부짖으며', 'jes cmd', '-', 'dis ask', 'jes calm', 'jes grave', 'jes calm', 'jes teach', 'jes warm', 'jhn eager', 'jes teach', 'jes grave'],
    10: ['pha sly', 'jes calm', 'pha tell', 'jes teach', 'jes grave', 'jes rebuke', 'ric eager', 'jes calm', 'ric proud', 'jes warm', 'jes sad', 'jes sad', 'dis huh', 'jes warm', 'pet eager', 'jes call', 'jes grave', 'jam eager', 'jes calm', 'jam eager', 'jes sad', 'jam proud', 'jes grave', 'jes teach', 'bar shout', 'bar shout', 'jes calm', 'ma1 cheer', 'jes warm', 'bar hope', 'jes warm'],
    11: ['jes calm', 'ma2 doubt', 'mob joy', 'jes grave', 'jes rebuke', 'pet wow', 'jes teach', 'eld order', 'jes firm', 'eld plot', 'eld shame', 'jes firm'],
    12: ['jes grave', 'jes firm', 'pha sly', 'jes firm', 'jes calm', 'pha tell', 'jes firm', 'sad smug', 'jes firm', 'sch ask', 'jes solemn', 'sch glad', 'jes warm', 'jes teach', 'jes rebuke', 'jes warm'],
    13: ['dis wow', 'jes grave', 'dis worry', 'jes grave', 'jes grave', 'jes grave', 'jes solemn', 'jes teach', 'jes firm'],
    14: ['eld plot', 'ma2 angry', 'jes firm', 'dis ask', 'jes calm', 'jes sad', 'dis worry', 'jes sad', 'jes solemn', 'jes solemn', 'jes sad', 'pet vow', 'jes sad', 'pet vow', 'jes sad', 'jes ang', 'jes ang', 'jes sad', 'jes grave', 'jud low', 'jud sly/반가운 척하며', 'jes firm', 'ma2 cold', 'hig order', 'hig order', 'jes solemn', 'hig rage', 'ma2 mock', 'mai doubt', 'pet deny', 'mai doubt', 'ma1 doubt', 'pet curse', 'jes sad/떠오르는 말씀'],
    15: ['pil cool', 'jes calm', 'pil cool', 'pil sneer', 'pil sneer', 'mob rage', 'pil protest', 'mob rage', 'sol mock', 'ma2 mock', 'eld mock', 'jes cry', 'jes ang', 'ma1 doubt', 'ma2 mock', 'cen awe'],
    16: ['may worry', 'ang glad', 'jes call'],
}
NAR = {
    1: '1 bright 2 - 9 bright 12 grave 14 - 23 tense 27 bright 29 - 31 warm 32 - 35 hush 36 - 40 warm 42 bright 45 -',
    2: '1 - 5 warm 6 hush 8 - 12 bright 13 - 15 warm 16 -',
    3: '1 - 2 hush 5 grave 6 hush 7 - 11 tense 12 -',
    4: '1 - 35 hush 37 tense 39 hush 40 - 41 hush',
    5: '1 - 2 tense 5 grave 6 tense 14 - 15 hush 18 - 20 bright 21 - 22 grave 24 - 25 grave 27 hush 29 warm 30 - 33 hush 34 - 35 grave 36 - 38 grave 40 hush 41 warm 42 bright 43 -',
    6: '1 - 5 grave 7 - 17 grave 21 bright 26 grave 30 - 34 warm 35 - 39 warm 42 bright 45 - 46 hush 47 tense 51 hush 53 bright 56 warm',
    7: '1 - 25 grave 27 - 30 warm 31 - 33 warm 35 bright',
    8: '1 - 6 warm 8 bright 10 - 11 tense 13 - 23 warm 25 bright 27 - 31 grave 32 tense 34 -',
    9: '1 - 2 hush 3 bright 5 - 7 hush 9 - 20 tense 23 - 24 grave 26 tense 27 warm 28 hush 30 grave 33 - 36 warm 38 -',
    10: '1 - 16 warm 17 - 21 warm 22 grave 23 - 32 grave 35 - 50 bright 51 - 52 bright',
    11: '1 - 7 bright 11 hush 12 - 15 tense 18 hush 20 - 31 hush 33 -',
    12: '1 - 12 hush 13 - 37 bright 38 - 42 warm 43 -',
    13: '1 - 3 hush 5 -',
    14: '1 hush 3 warm 4 tense 10 hush 12 - 17 hush 22 grave 26 hush 33 grave 40 hush 43 tense 50 grave 51 tense 53 hush 55 tense 60 - 61 grave 63 tense 65 grave 66 hush 72 grave',
    15: '1 grave 6 - 11 tense 15 grave 33 hush 34 grave 38 tense 39 hush 40 grave 42 hush',
    16: '1 hush 5 tense 8 tense 9 bright 11 - 12 hush 14 - 19 bright',
}
FIX = {'01-034': 'grave', '03-009': 'bright', '03-023@3:28': 'grave', '04-025': 'tense', '06-031': 'tense'}  # 토막 하나의 마음만 바꾸기(parts.py). ‘@절’은 그 절부터 나누어 바꾼다
