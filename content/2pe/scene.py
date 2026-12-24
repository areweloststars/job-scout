# 베드로후서의 장면 연출. 원칙은 content/mrk/scene.py의 머리, 적는 법은 tools/gospels/scene_fmt.py에 있다
# 편지는 글이므로 조용히 두고, 글이 그려 보이는 것(경기장, 바다, 불, 나팔)과 인용한 옛 장면만 옅게 들려준다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
from scene_fmt import read
T = '''
@1
1 lamp | 똑같이 귀한 믿음
3 gold | 생명에 필요한 모든 것
4 gold | 아주 큰 약속
5 day | 하나씩 더해 가는 일곱 가지
8 sun breeze:.2 | 넘쳐서 맺는 열매
9 dusk | 가까운 것밖에 못 보는 눈
10 stone | 넘어지지 않는 발
11 gold | 넉넉히 열린 나라의 길
12 lamp | 다시 일깨우는 말
14 dusk | 곧 벗게 될 장막
16 day | 두 눈으로 본 위엄
17 gold heaven:.35 | ‘이는 내 사랑하는 아들이다’
18 gold wind:.15 | 거룩한 산에서 들은 음성
19 predawn birds:.2 | 샛별이 뜰 때까지의 등불
20 lamp | 성령에 이끌려 한 말
@2
1 dusk whisper:.15 | 몰래 들어오는 거짓 선생
3 dusk | 꾸며 낸 말로 챙기는 이익
4 dark | 어둠의 사슬
5 storm rain:.45 surf:.3 | 옛 세상을 덮은 홍수
6 fire fire:.35 | 재가 된 두 성
7 dusk people:.15 | 날마다 괴로워하던 롯
9 gold | 시련에서 구해 내시는 분
10 dusk | 떨지도 않는 뻔뻔함
12 dark | 본능대로 사는 짐승처럼
13 sun feast:.2 | 대낮의 흥청거림
15 dusk wind:.15 | 발람이 헤맨 길
17 storm wind:.35 | 물 없는 샘, 밀려가는 안개
18 dusk | 썩어짐의 종이 하는 약속
20 dusk | 처음보다 나쁜 나중
22 dusk hogs:.2 | 진창으로 돌아간 돼지
! 4 | 어둠의 사슬로 | chains -11
! 22 | ‘개는 | dog -13
@3
1 lamp | 두 번째로 쓰는 편지
3 dusk people:.15 | 비웃는 사람들
5 water surf:.3 | 물에서 나온 땅
6 storm surf:.4 rain:.25 | 물에 잠긴 세상
7 fire fire:.2 | 불에 맡겨진 하늘과 땅
8 night night:.3 | 천 년 같은 하루
9 lamp | 모두를 기다리시는 오래 참음
10 night fire:.35 | 도둑처럼 오는 날
11 dusk | 어떤 사람이 되어야 하는가
12 fire fire:.35 | 뜨거운 불에 녹는 하늘
13 dawn breeze:.2 birds:.2 | 새 하늘과 새 땅
14 day | 티도 흠도 없는 평화
15 lamp | 바울이 쓴 편지들
17 stone | 떨어지지 않게 지키는 자리
18 gold | 은혜와 앎에서 자라는 사람
! 10 | 큰 소리를 내며 | thunder -9
'''
S, C = read(T)
