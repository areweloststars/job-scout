# 데살로니가후서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 다시 데살로니가로 쓰는 편지
3 lamp | 크게 자란 믿음
4 dusk | 박해 속에서 견디는 사람들
6 stone | 공의로 갚으시는 하나님
7 gold fire:.35 | 불꽃 가운데 나타나실 주님
8 dusk | 끊어짐이라는 벌
10 gold | 성도들 가운데 빛날 영광
11 lamp | 언제나 드리는 기도
@2
1 lamp | 오실 날에 대한 부탁
2 dusk whisper:.15 | 마음을 흔드는 소문
3 dusk | 속이려는 말
4 stone temple:.15 | 성전에 앉아 자기를 높이는 자
6 dusk | 막고 있는 것
8 gold wind:.25 | 입김에 사라지는 불법
9 dusk | 거짓 표징과 기적
11 dark | 거짓을 믿게 된 마음
13 dawn | 첫 열매로 택하신 사람들
15 stone | 굳게 붙드는 가르침
16 lamp | 영원한 위로와 좋은 소망
@3
1 day breeze:.2 | 빨리 퍼져 나가는 말씀
2 dusk | 악한 사람들에게서 건져 달라는 기도
3 stone | 지켜 주시는 신실한 분
5 lamp | 사랑과 인내로 이끄시는 마음
6 stone | 무질서한 삶을 멀리하라는 명령
8 night night:.2 | 밤에도 쉬지 않은 일손
10 day | 일하지 않는 사람의 밥상
12 lamp | 조용히 일해서 먹는 빵의 맛
13 dawn | 낙심하지 않는 선한 일
14 dusk | 부끄러움을 깨닫게 하는 거리
15 lamp | 원수가 아니라 형제
16 gold | 언제나 어떤 형편에서든 평화
17 lamp | 손수 쓴 바울의 표시
! 17 | 내 손으로 직접 | scroll -12
'''
S, C = read(T)
