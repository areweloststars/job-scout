# 야고보서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 day breeze:.2 | 흩어져 사는 이들에게 가는 편지
2 dusk | 기쁨으로 여기는 시련
5 lamp | 나무라지 않으시는 분께 구하는 지혜
6 storm surf:.4 wind:.3 | 출렁이는 바다 물결
8 dusk | 두 마음을 품은 걸음
9 day | 높아진 낮은 사람
11 sun wind:.35 | 뜨거운 바람에 마르는 풀꽃
12 gold | 생명의 면류관
14 dusk | 욕심에 끌려가는 마음
17 gold | 그림자 없는 빛들의 아버지
18 dawn | 지으신 것 가운데 첫 열매
19 lamp | 듣기는 빨리, 말하기는 더디
21 lamp | 마음에 심긴 말씀
22 day | 듣고 행하는 사람
23 lamp | 거울에 비춘 얼굴
25 day | 자유를 주는 율법
26 stone | 재갈 물리지 않은 혀
27 lamp | 고아와 과부를 돌보는 손
@2
1 day people:.2 | 겉모습을 보는 눈
2 day people:.25 | 금가락지와 더러운 옷
4 stone | 재판관이 되어 버린 마음
5 lamp | 가난한 사람들의 부유한 믿음
6 stone people:.2 | 법정으로 끌고 가는 손
8 gold | 이웃 사랑이라는 으뜸가는 법
10 stone | 하나를 어기면 모두 어긴 사람
13 dawn | 심판을 이기는 자비
14 dusk | 말뿐인 믿음
15 dusk wind:.25 | 헐벗고 굶주린 형제의 추위
17 dark | 행함 없이 죽은 믿음
18 lamp | 믿음을 보여 달라는 말
19 dark | 믿고 떠는 귀신들
21 dusk | 이삭을 바친 제단
23 night night:.25 | 하나님의 벗
25 lamp | 라합이 내보낸 다른 길
26 dusk | 영혼 없는 몸
! 25 | 맞아들였다가 | door -13
@3
1 stone | 가르치는 사람의 무게
2 lamp | 말에 실수 없는 사람
3 day | 말의 입에 물린 재갈
4 sun surf:.3 wind:.3 | 작은 키로 움직이는 큰 배
5 fire fire:.4 | 숲을 태우는 작은 불
7 sun birds:.25 | 길든 짐승과 새
8 dusk | 길들지 않는 혀의 독
9 lamp | 찬양하고 저주하는 한 입
11 water river:.3 | 단물과 쓴물의 맛
12 sun breeze:.2 | 무화과나무와 포도나무
13 lamp | 온유함으로 보이는 지혜
14 dusk | 마음속의 지독한 시기
17 dawn | 위에서 온 깨끗한 지혜
18 sun breeze:.2 birds:.15 | 평화 가운데 뿌린 씨
! 3 | 재갈을 물려 | neigh -13
! 4 | 배가 아무리 크고 | boat1 -10
@4
1 dusk people:.25 | 싸움과 다툼이 나는 곳
2 dusk | 채워지지 않는 욕심
4 stone | 세상의 벗, 하나님의 원수
6 gold | 겸손한 사람에게 주시는 은혜
7 day | 맞서면 달아나는 마귀
8 lamp | 가까이 오시는 하나님
9 dusk | 웃음을 거둔 슬픔
10 dawn | 낮춘 사람을 높이시는 손
11 stone | 이웃을 재판하는 말
12 gold | 한 분뿐인 심판하시는 분
13 day people:.3 | 장사할 도시로 떠날 계획
14 predawn breeze:.2 | 잠깐 피었다 사라지는 안개
15 lamp | ‘주님의 뜻이면’
16 dusk | 우쭐대는 자랑
17 dusk | 알면서 하지 않은 선한 일
@5
1 dusk | 부자들에게 닥칠 통곡
2 dusk | 썩은 재물, 좀먹은 옷
3 fire fire:.2 | 금과 은에 슨 녹
4 sun breeze:.2 | 밭에서 소리치는 품삯
5 dusk | 살찌운 마음
7 day rain:.4 | 이른 비와 늦은 비의 촉촉함
8 dawn | 가까워진 그날
9 stone | 문 앞에 서 계신 분
10 dusk | 오래 참은 예언자들과 욥
12 stone | ‘예’는 ‘예’, ‘아니요’는 ‘아니요’
13 lamp | 기도하고 찬송하는 사람들
14 lamp | 병든 이마에 바르는 기름
16 lamp | 서로를 위해 드리는 기도
17 sun wind:.25 | 삼 년 육 개월의 메마름
18 day rain:.5 | 다시 쏟아진 비와 열매
19 dawn | 헤매는 이를 돌아서게 하는 손
! 13 | 찬송하십시오 | hymn -13
'''
S, C = read(T)
