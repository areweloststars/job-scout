# 베드로전서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 day breeze:.2 | 흩어진 나그네들에게 가는 편지
3 dawn | 살아 있는 소망
4 gold | 시들지 않는 유산
6 dusk | 잠시의 슬픔
7 fire fire:.35 | 불로 단련한 금보다 귀한 믿음
8 gold | 보지 못해도 사랑하는 분
10 lamp | 자세히 살피던 예언자들
12 gold heaven:.2 | 천사들도 들여다보고 싶은 일
13 day | 단단히 동인 마음의 허리
15 gold | ‘내가 거룩하니’
17 dusk | 나그네로 사는 동안
18 stone | 은과 금으로 살 수 없는 것
19 dusk | 어린양 같은 귀한 피
20 night night:.2 | 창조 전부터 아신 분
22 lamp | 진심 어린 뜨거운 사랑
23 dawn | 썩지 않을 씨로 다시 태어남
24 sun wind:.25 | 마르는 풀, 떨어지는 꽃
25 gold | 영원히 있는 말씀
@2
1 dusk | 버릴 속임수와 시기
2 lamp | 갓난아기가 찾는 젖
4 stone | 살아 있는 귀한 돌
5 stone temple:.2 | 돌처럼 쌓여 가는 집
7 stone | 버린 돌이 머릿돌로
8 stone | 발에 걸리는 바위
9 dawn | 어둠에서 불러내신 놀라운 빛
11 day breeze:.2 | 잠시 머무는 사람
12 day people:.15 | 비방하는 이웃도 보는 선한 일
13 stone | 사람이 세운 제도
16 day | 구실로 삼지 않는 자유
18 dusk | 까다로운 주인 앞의 종
19 dusk | 억울함을 견디는 마음
21 dusk | 따라가라고 남기신 발자취
23 dusk | 모욕으로 갚지 않으신 입
24 dark | 나무에 달려 짊어지신 죄
25 dawn flock:.25 | 돌아온 길 잃은 양
! 5 | 신령한 집으로 | stone -13
@3
1 lamp | 말없이 마음을 얻는 행실
3 lamp | 땋은 머리와 금붙이보다
4 lamp | 온유하고 조용한 마음
5 dusk | 사라가 걸은 길
7 lamp | 함께 귀하게 여기는 부부
8 lamp | 서로의 아픔을 느끼는 마음
9 day | 모욕 대신 하는 축복
10 day birds:.15 | 좋은 날을 보고 싶은 사람
11 day | 평화를 찾아 따라가는 걸음
12 gold | 간구를 들으시는 귀
13 dusk | 의로운 일로 겪는 고난
15 lamp | 언제나 준비된 대답
17 dusk | 선을 행하다 받는 아픔
18 dusk | 단 한 번 받으신 고난
19 dark | 갇힌 영들에게 하신 선포
20 storm rain:.45 surf:.25 | 여덟 명이 지나온 물
21 water river:.25 | 구원을 미리 보여 준 물
22 gold heaven:.3 | 하늘로 올라가신 분
@4
1 stone | 같은 마음으로 하는 무장
3 night feast:.25 | 흥청대는 술자리
4 dusk people:.15 | 이상하게 여기는 눈길
5 stone | 산 사람과 죽은 사람을 심판하실 분
7 predawn | 정신을 차리고 드리는 기도
8 lamp | 많은 죄를 덮는 사랑
9 lamp people:.15 | 불평 없이 차린 밥상
10 day | 은사로 섬기는 관리인
11 gold | 하나님께서 주시는 힘
12 fire fire:.35 | 불같은 시련
13 dawn | 고난 뒤에 올 기쁨
14 gold breeze:.15 | 머물러 계시는 영광의 영
16 dusk | 부끄러워하지 않는 이름
17 stone | 하나님의 집에서 시작되는 심판
19 lamp | 신실하신 창조주께 맡긴 영혼
@5
1 lamp | 함께 장로가 된 사람의 말
2 day flock:.35 breeze:.15 | 맡겨진 양 떼
4 gold | 시들지 않는 면류관
5 lamp | 옷처럼 두른 겸손
6 day | 힘 있는 손 아래
7 lamp | 맡겨 버린 걱정
8 night night:.2 | 삼킬 사람을 찾는 사자
9 stone | 굳게 선 믿음
10 gold | 온전하고 굳세게 하실 분
12 lamp | 실루아노를 통해 쓴 짧은 편지
13 lamp people:.15 | 바빌론의 교회가 전하는 안부
14 lamp | 사랑의 인사와 평화
! 8 | 으르렁거리는 사자처럼 | lion -8
! 12 | 짧은 편지를 | scroll -13
'''
S, C = read(T)
