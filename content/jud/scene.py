# 유다서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 지키심을 받은 이들에게
3 lamp | 마음을 바꾸어 쓴 편지
4 dusk whisper:.15 | 몰래 들어온 사람들
5 dusk | 이집트에서 나온 뒤의 일
6 dark | 자리를 떠난 천사들
7 fire fire:.35 | 소돔과 고모라의 불
8 dusk | 권위를 업신여기는 꿈
9 stone | 미가엘의 짧은 한마디
11 dusk | 가인과 발람과 고라의 길
12 storm wind:.3 | 비 없는 구름, 뿌리째 뽑힌 나무
13 storm surf:.45 wind:.2 | 거품을 뿜는 거친 바다
14 gold heaven:.3 | 에녹이 내다본 날
16 dusk people:.15 | 원망과 아첨의 말
17 lamp | 사도들이 미리 한 말
19 dusk | 편을 가르는 사람들
20 lamp | 믿음 위에 세워 가는 자신
22 lamp | 의심하는 이를 가엾게 여김
23 fire fire:.3 | 불에서 끌어내는 손
24 gold | 넘어지지 않게 지키시는 분
25 gold heaven:.2 | 영원 전부터 영원까지의 영광
! 6 | 영원한 사슬로 묶어 | chains -11
! 12 | 뿌리째 뽑힌 | crack -12
'''
S, C = read(T)
