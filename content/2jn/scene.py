# 요한이서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 택하심을 받은 부인에게
3 gold | 진리와 사랑 안의 평화
4 dawn | 자녀들의 소식에 기쁜 마음
5 lamp | 처음부터 지닌 계명
7 dusk whisper:.15 | 세상에 나온 속이는 사람들
8 stone | 잃지 말아야 할 상
9 dusk | 앞질러 나가는 사람
10 lamp | 닫아 두어야 할 문
12 lamp | 내려놓은 종이와 먹
13 lamp | 자매의 자녀들이 전하는 안부
! 10 | 집에 맞아들이지도 말고 | door -13
! 12 | 종이와 먹으로 | scroll -13
'''
S, C = read(T)
