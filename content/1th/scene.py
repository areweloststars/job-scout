# 데살로니가전서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 데살로니가로 보내는 편지
2 lamp | 기도할 때마다 떠오르는 얼굴
3 day | 믿음의 일, 사랑의 수고
5 gold | 말만이 아닌 능력과 확신
6 dawn | 환난 속에서 받은 기쁨
8 day people:.2 breeze:.15 | 곳곳에 울려 퍼진 말씀
9 stone | 우상을 버리고 돌아선 사람들
10 gold heaven:.2 | 하늘에서 오실 분을 기다림
@2
1 day | 헛되지 않은 발걸음
2 dusk | 빌립보에서 당한 모욕
4 lamp | 마음을 살피시는 하나님
5 lamp | 아첨 없는 말
7 lamp | 아이를 품은 유모처럼
9 night night:.2 | 밤낮으로 일하던 손
11 lamp | 자녀를 타이르는 아버지처럼
13 gold | 하나님의 말씀으로 받은 말
14 dusk | 같은 고난을 겪은 교회들
17 dusk | 떨어져 있어도 떠나지 않은 마음
18 dusk wind:.2 | 가로막힌 길
19 gold | 우리의 기쁨과 면류관
@3
1 dusk | 아덴에 홀로 남은 마음
2 day breeze:.2 | 디모데를 떠나보낸 길
3 dusk | 흔들리지 말라는 격려
5 night | 더는 참을 수 없는 걱정
6 dawn | 돌아온 디모데의 기쁜 소식
8 dawn | 이제 살 것 같은 숨
10 night night:.15 | 얼굴을 보게 해 달라는 기도
11 day breeze:.15 | 곧게 열리는 길
12 lamp | 자라고 넘치는 사랑
13 gold | 성도들과 함께 오실 날
! 6 | 디모데가 여러분에게서 | door -13
@4
1 day | 이미 걷고 있는 길을 더욱
3 lamp | 거룩하게 지키는 몸
6 stone | 형제를 속이지 말라는 경고
7 gold | 거룩함으로 부르신 분
9 lamp | 하나님께 배운 형제 사랑
11 day | 조용히 손으로 하는 일
13 dusk | 잠든 사람들을 두고 우는 마음
14 dawn | 함께 데리고 오실 사람들
15 lamp | 앞서지 않는 기다림
16 gold heaven:.35 | 하늘에서 울리는 나팔 소리
17 gold wind:.2 | 구름 속으로 들려 올라감
18 lamp | 서로 건네는 위로
! 16 | 나팔 소리와 함께 | horn -7
@5
1 lamp | 쓰지 않아도 아는 때
2 night night:.25 | 밤에 도둑같이 오는 날
3 dusk | ‘평안하다’ 하는 순간의 진통
4 predawn | 어둠에 있지 않은 사람들
5 dawn birds:.2 | 낮의 자녀
7 night night:.15 | 잠과 술에 잠긴 밤
8 day | 가슴막이와 투구
9 gold | 진노가 아닌 구원
11 lamp | 서로 세워 주는 말
12 lamp | 수고하는 사람을 알아주는 마음
14 day | 힘없는 사람을 붙드는 손
16 dawn birds:.25 | 항상 기뻐하는 마음
17 lamp | 쉬지 않는 기도
18 day | 모든 일에 하는 감사
19 fire fire:.3 | 꺼뜨리지 않는 성령의 불
21 lamp | 살펴보고 붙드는 좋은 것
23 gold | 온전하게 지키시는 분
25 lamp | 우리를 위한 기도 부탁
27 lamp people:.2 | 모두에게 읽어 주는 편지
! 2 | 밤에 도둑같이 | tiptoe -13
! 27 | 이 편지를 | scroll -12
'''
S, C = read(T)
