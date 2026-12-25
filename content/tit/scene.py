# 디도서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 하나님의 종이 쓰는 편지
2 gold | 거짓 없으신 분의 옛 약속
4 lamp | 참 아들 디도에게
5 day surf:.2 | 그레데섬에 남은 일
6 lamp | 장로로 세울 사람
7 stone | 하나님의 집을 맡은 청지기
8 lamp | 나그네를 반기는 문
9 lamp | 굳게 붙잡은 말씀
10 dusk people:.2 | 속이는 헛된 말
11 dusk | 통째로 무너지는 가정
12 dusk | 오래된 쓴소리
14 lamp | 꾸며 낸 이야기에서 돌아서기
15 day | 깨끗한 사람의 눈
16 dusk | 말과 다른 행동
@2
1 lamp | 바른 교훈에 맞는 말
2 lamp | 품위 있게 나이 든 사람들
4 lamp | 자녀를 사랑하는 젊은 어머니
6 day | 신중한 젊은이들
7 day | 말보다 먼저 보이는 본
9 dusk | 신실하게 일하는 종들
11 dawn | 모두에게 나타난 은혜
12 day | 세상 욕심을 버린 하루하루
13 gold | 기다리는 복된 소망
14 dusk | 우리를 위해 내주신 자신
15 lamp | 권위 있는 가르침
@3
1 day | 선한 일을 할 준비
2 lamp | 모든 사람에게 보이는 온유함
3 dusk | 미워하며 헤매던 지난날
4 dawn | 나타난 인자하심
5 water river:.25 | 다시 태어나게 하는 씻음
6 gold | 풍성히 부어 주신 성령
8 day | 마음을 써서 하는 선한 일
9 dusk people:.15 | 헛된 족보 싸움
10 stone | 한두 번의 훈계
12 dusk wind:.25 | 니고볼리에서 보낼 겨울
13 day breeze:.15 | 모자람 없이 떠나보내는 길
15 lamp | 서로 나누는 안부
! 6 | 풍성히 부어 | pour -13
'''
S, C = read(T)
