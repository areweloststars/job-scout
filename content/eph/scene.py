# 에베소서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 에베소로 보내는 편지
3 gold heaven:.2 | 하늘에 속한 모든 신령한 복
4 night night:.2 | 세상이 있기 전의 택하심
5 gold | 자녀로 삼으신 기쁜 뜻
7 gold | 피로 얻은 죄 용서
9 dawn | 알려 주신 비밀
10 gold | 하늘과 땅이 하나로 모이는 때
13 lamp | 성령으로 찍힌 도장
15 lamp | 전해 들은 믿음과 사랑
17 lamp | 쉬지 않고 드리는 기도
18 dawn | 밝아지는 마음의 눈
20 gold heaven:.25 | 하늘 오른편에 앉으신 분
22 gold | 모든 것을 채우시는 충만함
@2
1 dark | 허물과 죄로 죽어 있던 때
2 dusk | 세상의 풍조를 따라 가던 길
4 gold | 풍성하신 긍휼
5 dawn | 함께 살리신 생명
8 gold | 빈손으로 받은 선물
10 day | 하나님이 만드신 작품
11 dusk | 이방 사람이라 불리던 날들
12 dusk wind:.25 | 소망 없던 나그네
13 dawn | 멀리서 가까워진 사람들
14 stone | 허물어진 담
17 day breeze:.25 | 먼 곳에도 가까운 곳에도 온 평화
19 lamp people:.2 | 손님이 아닌 집안 식구
20 stone | 모퉁잇돌에 맞춘 건물
21 gold temple:.2 | 맞물려 자라 가는 성전
! 14 | 담을 자기 몸으로 | rubble -11
! 20 | 기초 위에 | stone -13
@3
1 lamp | 갇힌 사람의 말
3 lamp | 계시로 알게 된 비밀
6 day people:.15 | 함께 상속자가 된 이방 사람들
8 lamp | 가장 작은 사람에게 온 은혜
9 dawn | 오래 감추어졌다 드러난 계획
12 day | 담대하게 나아가는 걸음
13 dusk | 낙심하지 말라는 당부
14 lamp | 아버지 앞에 꿇은 무릎
16 lamp | 강해지는 속사람
17 day breeze:.2 | 사랑 안에 내린 뿌리
18 night night:.25 | 끝을 잴 수 없는 사랑
20 gold | 생각보다 훨씬 넘치는 능력
@4
1 lamp | 부르심에 걸맞은 삶
2 lamp | 오래 참아 주는 너그러움
3 day | 평화의 끈으로 묶인 매듭
4 gold | 하나, 하나, 하나
8 gold | 높은 곳으로 올라가신 분
9 dusk | 땅의 낮은 곳까지
11 day people:.2 | 저마다 다르게 세우신 사람들
13 day | 그리스도의 키만큼 자라기
14 storm wind:.4 surf:.25 | 온갖 가르침의 바람에 밀리는 배
15 day | 사랑 안의 진실함
16 day | 마디마디 이어진 몸
17 dusk | 어두워진 생각
19 dark | 감각을 잃은 양심
20 lamp | 그렇게 배우지 않은 사람들
22 dawn | 벗어 버린 낡은 옷
24 dawn | 새로 입은 사람
25 lamp | 참된 것을 말하는 입
26 dusk breeze:.2 | 해가 지기 전에 푸는 화
28 day | 정직하게 일하는 손의 땀
29 lamp | 세워 주는 좋은 말
31 dusk | 내버리는 고함과 분노
32 lamp | 용서하는 마음의 따뜻함
@5
1 lamp | 사랑받는 자녀의 걸음
2 gold fire:.15 | 향기로운 예물
3 dusk | 이름조차 부르지 말 것
4 lamp | 농담 대신 감사의 말
6 dusk | 헛된 말에 속지 않는 귀
8 dawn birds:.2 | 어둠이던 사람이 빛으로
11 dusk | 어둠 속에서 몰래 하는 일
13 day | 환히 드러난 모든 것
14 dawn birds:.25 | ‘잠자는 사람아, 깨어나라’
15 day breeze:.15 | 살피며 걷는 길
18 lamp | 술 대신 성령으로 채운 가슴
19 lamp people:.15 | 마음으로 부르는 노래
21 lamp | 서로 낮추는 자리
22 lamp | 아내와 남편
25 gold | 자신을 내어 주신 사랑
26 water river:.2 | 물로 씻어 깨끗하게
28 lamp | 자기 몸처럼 돌보는 사랑
31 day | 둘이 한 몸이 되는 날
32 gold | 큰 비밀
! 19 | 노래하며 | hymn -13
@6
1 lamp | 부모와 자녀가 사는 집
4 lamp | 자녀를 화나게 하지 않는 아버지
5 day | 진실한 마음으로 하는 일
9 stone | 차별하지 않으시는 주인
10 day | 주님 안에서 강해지는 몸
11 stone | 무거운 갑옷의 무게
12 dark wind:.25 | 어두운 세상과의 싸움
13 stone | 악한 날에 굳게 선 발
14 day | 허리를 조인 띠와 가슴막이
15 day breeze:.2 | 평화의 신발을 신은 발
16 fire fire:.35 | 불화살을 끄는 방패
17 day | 구원의 투구와 성령의 칼
18 night night:.15 | 깨어 드리는 기도
20 dusk | 쇠사슬에 매인 사신
21 day breeze:.2 | 소식을 들고 떠나는 두기고
23 gold | 평화와 믿음과 사랑
! 11 | 전신갑주를 | chains -15
! 16 | 불화살을 | arrow -10
! 17 | 성령의 칼 | blade -12
! 20 | 쇠사슬에 매인 | chains -11
'''
S, C = read(T)
