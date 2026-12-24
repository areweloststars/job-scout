# 히브리서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 옛날에 여러 번 들려온 말씀
2 gold | 아들을 통해 하신 말씀
3 gold heaven:.2 | 영광에서 나오는 빛
5 gold | “너는 내 아들이다”
6 gold heaven:.3 | 천사들의 경배
7 gold wind:.25 fire:.2 | 바람과 불꽃이 된 천사들
8 gold | 영원한 보좌
9 gold | 부어 주신 기쁨의 기름
10 night night:.25 | 손으로 지으신 땅과 하늘
11 dusk | 옷처럼 낡아 가는 것들
12 gold | 언제나 같으신 분
13 gold | “내 오른쪽에 앉아 있어라”
14 lamp | 도우려고 보내신 영들
@2
1 water river:.35 | 떠내려가지 않게 붙드는 귀
2 stone | 확고한 말씀
3 lamp | 소홀히 할 수 없는 큰 구원
4 gold | 함께 증언하신 놀라운 일들
6 night night:.3 | ‘사람이 무엇이기에’
8 gold | 발아래 두신 만물
9 dusk | 모두를 위해 맛보신 죽음
10 gold | 구원을 앞장서 여신 분
11 lamp | 형제라 부르시는 목소리
14 dusk | 우리와 같은 피와 살
15 dawn | 두려움에서 풀려난 사람들
17 lamp | 자비롭고 신실한 대제사장
18 lamp | 시험받는 사람을 도우시는 손
@3
1 lamp | 깊이 생각할 분
2 stone | 하나님의 집에서 신실한 모세
3 day | 집보다 존귀한 집 지은 이
6 gold | 아들이 맡으신 집
7 day | ‘오늘’ 들려오는 음성
8 sun wind:.35 | 광야의 완고하던 날
10 stone | 빗나간 마음에 노하심
12 lamp | 살아 계신 분을 떠나지 말라는 말
13 day people:.15 | 날마다 건네는 격려
14 stone | 끝까지 붙잡는 첫 확신
16 dusk people:.2 | 이집트에서 나온 사람들
17 sun wind:.25 | 광야에 쓰러진 세대
19 dusk | 들어갈 수 없었던 땅
@4
1 lamp | 아직 남아 있는 약속
3 dusk | 들어가지 못한 안식
4 gold birds:.2 | 일곱째 날의 쉼
6 dusk | 순종하지 않은 사람들
7 dawn | 다시 정하신 ‘오늘’
9 dawn breeze:.2 | 하나님의 백성에게 남은 쉼
11 day | 안식에 들어가려는 힘씀
12 stone | 양날 칼보다 날카로운 말씀
13 stone | 숨을 수 없는 눈앞
14 gold | 하늘을 지나가신 대제사장
15 lamp | 약함을 함께 아파하시는 분
16 gold | 은혜의 보좌로 가는 담대함
! 12 | 양날 칼보다도 | blade -11
@5
1 stone fire:.15 | 제물을 드리는 대제사장
2 lamp | 약함을 아는 너그러움
4 stone | 부르심을 받은 아론
5 gold | 스스로 차지하지 않으신 영광
7 night night:.2 | 큰 부르짖음과 눈물
8 dusk | 고난으로 배우신 순종
9 gold | 영원한 구원의 근원
11 dusk | 둔해진 귀
12 lamp | 아직 젖이 필요한 사람
14 lamp | 다 자란 사람의 단단한 음식
@6
1 day | 기초를 넘어 나아가는 걸음
4 dawn | 한 번 맛본 하늘의 선물
6 dark | 다시 십자가에 못 박는 일
7 day rain:.45 | 비를 빨아들이는 땅의 흙냄새
8 fire fire:.35 | 불에 타는 가시덤불
9 lamp | 더 좋은 것이 있다는 확신
10 lamp | 잊지 않으시는 사랑
12 day | 오래 참고 물려받는 약속
13 night night:.25 | 자신을 걸고 하신 맹세
15 dawn | 오랜 기다림 끝
16 stone | 다툼을 끝내는 맹세
18 stone | 변하지 않는 두 가지
19 water surf:.35 boat:.2 | 깊은 데까지 내린 영혼의 닻
20 gold temple:.15 | 휘장 안에 먼저 들어가신 분
! 19 | 영혼의 닻 | chains -12
@7
1 day breeze:.2 | 돌아오는 아브라함을 맞은 왕
2 gold | 의의 왕, 평화의 왕
3 dusk | 시작도 끝도 적히지 않은 사람
4 stone | 십분의 일을 바친 조상
7 lamp | 높은 이가 비는 복
9 lamp | 조상의 몸속에 있던 레위
11 stone | 율법과 제사장 직분
13 stone fire:.15 | 제단에서 섬긴 적 없는 지파
16 gold | 끝없는 생명의 능력
18 dusk | 물러난 옛 계명
19 dawn | 가까이 나아가는 더 좋은 소망
20 gold | 맹세로 세우신 제사장
23 dusk | 죽음에 막혀 바뀌던 제사장들
25 gold | 언제나 살아 하시는 간구
26 gold heaven:.15 | 하늘보다 높이 되신 분
27 stone | 단 한 번에 이루신 일
@8
1 gold heaven:.2 | 보좌 오른쪽에 앉으신 대제사장
2 gold | 주님이 세우신 참 장막
4 stone temple:.2 | 땅에서 예물을 드리는 제사장들
5 stone | 하늘 것의 모형과 그림자
6 gold | 더 좋은 언약의 중재자
7 dusk | 흠이 있던 첫 언약
8 gold | “새 언약을 맺겠다”
9 day people:.15 | 손을 잡고 이끌어 내던 날
10 gold | 마음에 새기는 법
11 dawn | 모두가 주님을 아는 때
12 gold | 다시 기억하지 않으시는 죄
13 dusk | 낡아 사라지는 것
@9
1 stone | 이 세상에 세운 성소
2 lamp | 등잔대와 상, 차려 놓은 빵
3 dark | 둘째 휘장 뒤의 어둠
4 gold | 향단의 향내와 금 언약궤
5 gold | 속죄소를 덮은 그룹들
6 stone temple:.2 | 날마다 드나드는 제사장들
7 dark | 일 년에 한 번, 혼자 들어가는 곳
9 stone | 양심까지는 닿지 못하는 제물
11 gold | 손으로 짓지 않은 장막
12 gold | 단 한 번 들어가신 길
14 gold | 양심을 깨끗하게 하는 피
15 lamp | 약속된 영원한 유산
16 dusk | 유언이 이루어지는 때
18 stone | 백성에게 뿌리던 언약의 피
22 dusk | 피 흘림과 용서
23 gold heaven:.2 | 모형이 아닌 하늘 그 자체
25 stone | 해마다 되풀이하던 일
26 gold | 세상 끝에 단 한 번
27 dusk | 한 번은 겪는 죽음
28 dawn | 기다리는 사람들에게 다시
! 3 | 휘장 뒤에는 | veil -13
@10
1 dusk | 앞으로 올 것의 그림자
3 stone | 해마다 되살아나는 죄의 기억
5 gold | “나를 위하여 한 몸을”
7 lamp | 두루마리에 적힌 대로
10 gold | 단번에 거룩하게 된 우리
11 stone fire:.2 | 날마다 서서 드리는 제사
12 gold | 일을 마치고 앉으신 분
15 lamp | 마음과 생각에 새긴 약속
18 dawn | 더는 필요 없는 제사
19 gold temple:.2 | 휘장을 지나는 새 길
22 water river:.2 | 맑은 물로 씻은 몸
23 lamp | 흔들림 없이 붙잡는 소망
24 lamp people:.2 | 서로 격려하는 모임
26 dusk | 알고도 짓는 죄
27 fire fire:.35 | 기다리는 맹렬한 불
28 stone | 더 무거운 벌
31 dark | 살아 계신 분의 손
32 dusk | 견디어 낸 지난날
34 stone | 갇힌 사람들과 나눈 마음
35 day | 버리지 말 담대함
37 dawn | 지체하지 않고 오실 분
39 day | 물러서지 않는 사람들
! 7 | 두루마리 책에 | scroll -12
@11
1 lamp | 보이지 않는 것의 증거
3 night night:.3 | 말씀으로 지어진 세상
4 stone fire:.2 | 아벨이 드린 제사
5 dawn | 사라진 에녹의 자리
6 lamp | 찾는 사람에게 상 주시는 분
7 day | 마른땅에서 짓는 방주
8 predawn breeze:.25 | 어디인지 모르고 떠난 새벽
9 dusk wind:.2 | 나그네의 장막
10 gold | 기다리던 튼튼한 도시
11 lamp | 늦은 나이의 약속
12 night surf:.25 night:.2 | 별처럼, 모래처럼 많은 자손
13 dusk | 멀리서 바라보고 반긴 것
16 gold | 하늘에 있는 고향
17 dusk | 하나뿐인 아들을 바치던 날
19 dawn | 다시 돌려받은 이삭
20 lamp | 자손에게 빌어 준 복
21 lamp | 지팡이에 기댄 경배
23 night | 석 달 동안 숨긴 아기
24 day | 왕궁을 뒤로한 모세
27 sun wind:.25 | 보이지 않는 분을 보며 걷는 길
28 night | 문에 뿌린 유월절의 피
29 water surf:.4 wind:.2 | 바닷속 마른 길
30 sun | 이레 동안 돌던 성벽
31 lamp | 라합의 집에 든 정탐꾼
32 lamp | 다 말할 시간이 모자란 이름들
33 day | 막힌 사자의 입
34 fire fire:.3 | 꺼진 불, 피한 칼날
35 dusk | 다시 돌려받은 가족
36 dark | 조롱과 채찍, 사슬과 감옥
37 dark | 세상이 감당하지 못한 사람들
38 dusk wind:.3 | 광야와 산과 동굴
39 dawn | 우리와 함께 이루어질 약속
! 7 | 방주를 만들어 | saw -12
! 23 | 숨겼습니다 | baby -14
! 30 | 성벽을 돌자 | march -11
! 30 | 성벽이 무너졌습니다 | rubble -8
! 33 | 사자의 입을 | lion -13
! 36 | 사슬에 묶여 | chains -12
@12
1 sun crowd:.35 | 구름 같은 증인 앞의 경주
2 gold | 십자가를 참으신 분
3 lamp | 지치지 않게 하는 생각
4 dusk | 죄와 싸우는 싸움
5 lamp | 자녀에게 하시는 꾸지람
7 lamp | 아버지와 자녀 사이
9 day | 잠시의 징계, 오래갈 유익
11 dawn | 괴로움 뒤의 평화로운 열매
12 day | 다시 세우는 손과 무릎
13 day breeze:.2 | 발 앞의 곧은 길
14 lamp | 모두와 이루는 평화
15 dusk | 쓴 뿌리
16 dusk | 한 그릇에 팔아 버린 권리
17 dusk | 에서의 늦은 눈물
18 storm wind:.4 fire:.3 | 먹구름과 불이 휩싼 산
19 storm wind:.35 | 견딜 수 없던 음성
21 dark wind:.2 | 모세의 떨림
22 gold heaven:.35 | 하늘의 예루살렘
23 gold people:.2 heaven:.2 | 맏아들들의 축제 모임
24 gold | 더 나은 것을 말하는 피
25 stone | 하늘에서 하시는 경고
26 storm | 땅과 하늘이 흔들릴 때
28 stone | 흔들리지 않는 나라
29 fire fire:.3 | 태워 없애는 불
! 1 | 달려갑시다 | flee -13
! 16 | 음식 한 그릇에 | bowl -13
! 18 | 폭풍이 | storm1 -8
! 19 | 나팔 소리와 | horn -8
! 26 | 땅을 흔들었지만 | quake -9
@13
1 lamp | 이어지는 형제 사랑
2 lamp | 모르고 맞아들인 천사
3 stone | 함께 갇힌 것 같은 마음
4 lamp | 귀하게 여기는 혼인
5 lamp | 지금 가진 것으로 족한 마음
6 day | ‘두려워하지 않겠다’
7 dusk | 삶을 마친 지도자들
8 gold | 어제나 오늘이나 같으신 분
9 dusk wind:.2 | 이리저리 부는 낯선 가르침
10 stone fire:.15 | 진영 밖에서 태우는 제물
12 dusk | 성문 밖의 고난
13 dusk wind:.2 | 진영 밖으로 나가는 걸음
14 dawn | 앞으로 올 도시
15 gold | 입술의 열매
16 lamp | 가진 것을 나누는 제사
17 night night:.15 | 영혼을 위해 깨어 있는 사람들
18 lamp | 빨리 돌아가게 해 달라는 기도
20 day flock:.25 | 양들의 큰 목자
22 lamp | 짧게 쓴 권면
23 dawn | 풀려난 디모데
24 lamp | 이탈리아에서 온 안부
! 2 | 나그네를 대접하는 | knock -14
'''
S, C = read(T)
