# 요한삼서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 사랑하는 가이오에게
2 lamp | 건강을 비는 기도
3 dawn | 찾아온 이들이 전한 말
5 lamp people:.15 | 낯선 나그네를 맞는 집
6 day breeze:.2 | 길을 챙겨 보내는 손
7 day breeze:.15 | 빈손으로 떠난 사람들
9 dusk | 첫째가 되고 싶은 사람
10 dusk people:.15 | 내쫓기는 형제들
11 lamp | 본받아야 할 선한 것
12 day | 모두가 증언하는 데메드리오
13 lamp | 먹과 갈대 펜을 놓고
15 lamp | 한 사람씩 부르는 이름
! 8 | 맞아들여야 합니다 | knock -14
! 13 | 갈대 펜으로 | scroll -13
'''
S, C = read(T)
