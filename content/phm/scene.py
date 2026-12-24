# 빌레몬서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 stone | 갇힌 곳에서 쓰는 편지
2 lamp people:.15 | 빌레몬의 집에 모이는 교회
4 lamp | 이름을 떠올리며 드리는 감사
7 lamp | 쉼을 얻은 마음들
8 stone | 명령 대신 부탁
9 dusk | 나이 든 바울의 간청
10 stone | 갇혀서 얻은 아들
12 day breeze:.2 | 마음을 떼어 돌려보내는 길
13 lamp | 곁에 두고 싶던 사람
15 dusk | 잠시 떠났던 까닭
16 dawn | 종이 아니라 사랑받는 형제
17 lamp | 나를 맞이하듯
18 lamp | 대신 떠안는 빚
19 lamp | ‘내가 갚겠습니다’
20 lamp | 마음에 바라는 쉼
22 lamp | 마련해 둘 방 하나
23 stone | 함께 갇힌 에바브라의 안부
24 lamp | 네 사람이 보탠 인사
! 9 | 갇혀 있는 | chains -13
! 17 | 맞아 주십시오 | door -13
! 19 | 내 손으로 | scroll -12
'''
S, C = read(T)
