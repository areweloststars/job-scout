# 디모데후서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 사랑하는 아들에게 쓰는 편지
3 night night:.15 | 밤낮으로 하는 기도
4 dusk | 헤어지던 날의 눈물
5 lamp | 외할머니와 어머니의 믿음
6 fire fire:.3 | 다시 불붙이는 은사
7 day | 비겁하지 않은 마음
8 stone | 갇힌 사람을 부끄러워하지 않기
9 gold | 영원 전에 주신 은혜
10 dawn | 죽음을 없애고 밝히신 생명
12 stone | 그날까지 지켜 주실 분
14 lamp | 맡겨진 선한 것
15 dusk | 모두 떠나간 자리
16 lamp | 사슬을 부끄러워하지 않은 친구
17 day people:.2 | 로마에서 찾아다닌 발걸음
! 6 | 다시 불붙이십시오 | flame -12
! 16 | 사슬에 매인 것을 | chains -12
@2
1 lamp | 은혜로 강해지는 사람
2 lamp | 들은 것을 이어 주는 사람들
3 day | 군사가 받는 고난
5 sun crowd:.3 | 규칙대로 하는 경기
6 sun breeze:.2 birds:.15 | 농부의 땀과 첫 열매
8 dawn | 다윗의 자손, 살아나신 분
9 stone | 매인 몸, 매이지 않는 말씀
11 lamp | 믿을 만한 말
14 dusk people:.15 | 유익 없는 말다툼
15 day | 부끄러울 것 없는 일꾼
17 dusk | 병처럼 퍼지는 말
19 stone | 굳게 선 기초에 새긴 글
20 lamp | 큰 집의 금그릇과 질그릇
22 day | 욕망을 피해 따르는 평화
24 lamp | 싸우지 않는 온유한 말투
26 dawn | 올무에서 벗어남
! 9 | 매이기까지 | chains -12
! 19 | 인으로 새겨져 | chisel -13
! 20 | 금그릇과 은그릇만 | bowl -14
@3
1 dusk | 다가올 어려운 때
2 dusk | 자기와 돈을 사랑하는 사람들
4 dark | 하나님보다 쾌락을 사랑함
5 dusk | 모양만 남은 경건
6 dusk | 슬그머니 들어오는 발소리
8 stone | 모세를 대적한 두 사람
10 lamp | 곁에서 다 지켜본 제자
11 dusk | 안디옥과 루스드라의 박해
13 dusk | 속이고 속는 사람들
14 lamp | 배우고 확신한 것
15 lamp | 어려서부터 들은 성경
16 gold breeze:.2 | 하나님이 불어넣으신 숨
17 day | 잘 갖추어진 사람
! 6 | 슬그머니 | tiptoe -13
@4
1 stone | 엄숙한 명령
2 day | 때가 좋든지 나쁘든지
3 dusk whisper:.15 | 듣기 좋은 말만 찾는 귀
5 dawn | 깨어 다하는 직무
6 dusk | 떠날 때가 가까운 저녁
7 dusk wind:.15 | 다 달린 길의 끝
8 gold | 마련된 의의 면류관
9 lamp | 어서 와 달라는 말
10 dusk | 하나둘 떠난 사람들
11 lamp | 곁에 남은 누가
13 lamp | 두고 온 겉옷과 양피지
14 dusk | 구리 세공인이 끼친 해
16 dark | 아무도 없던 첫 변론
17 gold | 곁에 서 주신 분
18 gold heaven:.2 | 하늘에 있는 그분의 나라
19 lamp | 멀리 전하는 안부
21 dusk wind:.3 | 겨울이 오기 전에
22 lamp | 마지막 은혜의 인사
! 6 | 제물로 부어지고 | pour -14
! 13 | 양피지에 쓴 | scroll -12
! 14 | 구리 세공인 | anvil -14
! 17 | 사자의 입에서 | lion -13
'''
S, C = read(T)
