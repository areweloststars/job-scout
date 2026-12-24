# 시편의 장면 연출(12/24 사용자 요청: “본문에 나온 배경을 너가 분석해서 필요한 상황을 사운드로 너가 연출해줘 … 오감으로 생생하게 성경 구절을 경험하고”)
# 원칙은 content/mrk/scene.py의 머리와 같다. 시편은 기도와 노래이므로 시가 그려 보이는 것(시냇가, 폭풍, 양 떼, 성문)만 옅게 들려주고, 탄식과 저주는 소리를 비운다. 감각 한 줄은 그 절이 말하는 그림이나 몸의 느낌만 적는다
# 적는 법(편이 많아 줄글로): '@편', '절 빛 이어지는소리:크기 … | 감각 한 줄', '! 절 | 쉬운 번역의 낱말(끝에 >를 붙이면 끝날 때) | 한 번 나는 소리 dB'. 첫 줄은 표제까지 맡는다
T = '''
@1
1 day | 멈춰 서지 않는 발걸음
2 night night:.25 | 밤낮으로 입술에 맴도는 가르침
3 sun river:.4 birds:.2 | 시냇가 나무의 젖은 뿌리와 열매
4 dusk wind:.4 | 바람에 날려 흩어지는 겨
5 stone | 의인들의 모임, 빈자리
6 gold breeze:.2 | 주님이 아시는 길
! 4 | 바람에 날려 | wheat -13
@2
1 dusk crowd:.35 | 술렁이는 민족들
3 dusk crowd:.3 | 끊어 던지려는 줄과 사슬
4 gold heaven:.25 | 하늘에 앉으신 분의 웃음
6 gold heaven:.35 | 거룩한 산 시온에 세우신 왕
7 gold heaven:.35 | “너는 내 아들이다”
9 stone | 산산조각 난 질그릇
10 day | 왕들에게 건네는 경고
12 gold | 피할 곳을 찾은 사람의 복
! 3 | 사슬을 벗어 | chains -13
! 9 | 산산조각 | shatter -11
@3
1 dusk people:.2 | 아들을 피해 달아나는 밤
3 gold | 숙인 머리를 들어 주시는 손
5 dawn birds:.25 | 누워 자고 다시 깨어난 아침
6 dusk people:.25 | 에워싼 수만 명 앞의 잠잠함
7 dusk | 일어나 달라는 외침
8 gold | 백성 위에 내리는 복
@4
1 dusk | 막다른 곳에서 넓은 곳으로
2 dusk people:.15 | 헛된 것을 좇는 사람들
4 night night:.3 | 잠자리에서 마음과 나누는 말
6 gold | 우리를 비추는 환한 얼굴빛
7 gold | 햇곡식과 새 포도주보다 더 큰 기쁨
8 night night:.35 | 평안히 눕는 이부자리의 포근함
@5
1 dawn | 말이 되지 못한 신음
3 dawn birds:.3 | 아침에 차려 놓고 기다리는 기도
4 stone | 악이 머물 수 없는 곳
7 lamp temple:.25 | 성전을 향해 엎드린 이마
8 dusk | 노리는 눈들 사이로 곧게 편 길
9 dark | 열린 무덤 같은 목구멍
11 gold people:.2 | 덮어 지켜 주시는 그늘의 노래
12 gold | 큰 방패처럼 두른 은혜
@6
1 night | 떨리는 뼈, 꺼져 가는 기운
3 night | “언제까지입니까?”
6 night night:.2 | 눈물에 흠뻑 젖은 침대
8 dawn | 울음소리를 들으신 주님
10 dawn breeze:.2 | 물러가는 원수들의 뒷모습
! 6 | 탄식하다 | sigh -14
@7
1 dusk | 쫓기는 사람의 가쁜 숨
2 dark | 사자의 발톱 앞에 선 목숨
3 stone | 제 손을 펴 보이는 사람
6 gold heaven:.2 | 심판하러 일어나시는 주님
9 gold | 마음과 속을 살피시는 눈
12 dusk | 날을 세운 칼, 당겨진 활
14 dark | 재앙을 품은 뱃속의 진통
15 dusk | 제 손으로 판 구덩이
17 day | 의로우심을 노래하는 감사
! 2 | 사자처럼 | lion -17
! 12 | 활을 당겨 | arrow -14
! 15 | 구덩이를 파서 | dig -13
@8
1 night breeze:.25 | 온 땅에 장엄한 이름
2 night | 젖먹이의 입에서 나온 힘
3 night night:.35 | 손가락으로 지으신 달과 별들
4 night night:.3 | 별 아래 작은 사람
6 dawn breeze:.25 | 발아래 두신 지으신 것들
7 day flock:.3 herd:.2 | 양과 소와 들짐승의 숨
8 day surf:.35 birds:.2 | 바닷길을 다니는 물고기와 새
9 gold breeze:.25 | 다시 돌아온 장엄한 이름
! 2 | 젖먹이의 | baby -15
@9
1 day | 마음을 다한 감사
3 dusk | 비틀거리며 물러가는 원수들
4 gold | 보좌에 앉으신 의로운 재판장
6 dusk wind:.35 | 기억마저 사라진 폐허
7 gold heaven:.2 | 굳게 세우신 보좌
9 stone | 억눌린 사람의 피난처
11 day people:.25 | 시온에서 부르는 찬양
13 dusk | 죽음의 문에서 끌어 올리는 손
14 day people:.25 | 딸 시온의 성문에서 하는 이야기
15 dusk | 숨겨 둔 그물에 걸린 제 발
17 dark | 하나님을 잊은 길의 끝
18 dawn | 끝까지 잊히지 않는 가난한 사람
19 gold | 사람일 뿐임을 알게 되는 두려움
@10
1 dusk | 멀리 계신 것 같은 하나님
3 dusk people:.15 | 콧대 높은 사람의 비웃음
7 dark | 혀 밑에 감춘 재앙
8 dark night:.15 | 마을 으슥한 곳에 숨은 눈
9 dark | 수풀 속에 웅크린 사자의 숨
10 dark | 짓눌려 주저앉는 힘없는 사람
12 dawn | 손을 들어 달라는 외침
14 gold | 고아를 도우시는 손
16 gold heaven:.2 | 영원무궁한 왕
17 gold | 고통받는 사람에게 기울인 귀
@11
1 day wind:.25 | 산으로 달아나는 새 한 마리
2 dark | 어둠 속에서 메긴 화살
3 dusk | 발밑에서 무너지는 기초
4 gold temple:.3 | 하늘 보좌에서 살피시는 눈길
6 fire fire:.35 | 불과 유황과 타는 바람
7 gold | 그분의 얼굴을 뵐 사람들
! 1 | 새처럼 | wings -13
! 2 | 활을 당기고 | arrow -14
@12
1 dusk | 신실한 사람이 사라진 거리
2 dusk people:.25 | 매끄러운 입술의 거짓말
4 dusk people:.25 | 큰소리치는 혀
5 gold heaven:.3 | “이제 내가 일어나겠다”
6 fire fire:.4 | 도가니에서 일곱 번 걸러 낸 은빛
7 day | 영원히 지켜 주시는 손
8 dusk people:.2 | 활보하는 악한 사람들
@13
1 night | 네 번 되풀이한 “언제까지”
3 night | 빛을 잃어 가는 눈
5 dawn | 한결같은 사랑에 기댄 마음
6 dawn birds:.25 | 끝내 나오는 노래
@14
1 dusk | 마음속으로 하는 말 “하나님은 없다”
2 gold heaven:.2 | 하늘에서 굽어보시는 눈
3 dusk | 한 사람도 없다는 탄식
4 dark | 빵을 먹듯 백성을 먹는 입
6 gold | 가난한 사람의 피난처
7 dawn people:.2 | 시온에서 돌아올 기쁨
@15
1 gold breeze:.25 | 주님의 장막에 머물 사람
2 day | 마음에서 나온 진실한 말
3 day | 남을 헐뜯지 않는 혀
4 day | 손해가 되어도 지키는 맹세
5 stone | 흔들리지 않는 사람의 두 발
@16
1 day | “주님은 저의 주님이십니다”
4 stone | 입에 올리지 않는 이름들
5 lamp | 제 몫으로 받은 잔
6 sun breeze:.3 birds:.2 | 줄로 재어 받은 아름다운 땅
7 night night:.3 | 밤에 속마음이 건네는 말
8 day | 오른쪽에 계신 주님의 든든함
9 gold | 평안히 쉬는 몸
11 gold breeze:.2 | 생명의 길 끝의 가득한 기쁨
@17
1 dusk | 거짓 없는 입술의 기도
3 night night:.2 | 밤에 찾아와 살피시는 주님
5 day | 미끄러지지 않은 발
6 dusk | 귀 기울여 주시기를 바라는 말
8 lamp | “주님의 날개 그늘에”
10 dark | 거만한 입, 닫힌 마음
12 dark | 웅크린 젊은 사자의 눈
13 dusk | 일어나 맞서 달라는 기도
15 dawn birds:.2 | 깨어날 때에 뵙는 얼굴
! 12 | 사자 같고 | lion -17
@18
1 stone | 피할 반석, 등에 닿는 바위
4 dark flood:.4 | 덮쳐 오는 멸망의 물살
6 dusk temple:.2 | 성전까지 닿은 부르짖음
7 storm wind:.3 | 흔들리는 땅, 떨리는 산
8 fire fire:.45 | 삼키는 불과 타오르는 숯불
9 storm wind:.5 | 발아래 깔린 짙은 구름
11 dark rain:.35 wind:.2 | 캄캄한 물과 구름의 장막
12 storm hail:.5 | 우박과 숯불이 쏟아지는 하늘
13 storm hail:.35 rain:.3 | 하늘을 가르는 천둥소리
14 storm rain:.35 wind:.25 | 화살처럼 날아드는 번개
15 storm surf:.4 | 드러난 물 밑바닥
16 water lake:.35 | 깊은 물에서 건져 내는 손
19 sun breeze:.35 | 넓은 곳의 트인 공기
20 day | 깨끗한 손으로 돌아본 길
25 gold | 깨끗한 사람에게 보이시는 깨끗하심
27 day | 낮아지는 교만한 눈
28 lamp | 어둠을 밝히는 등불 하나
29 day | 성벽을 뛰어넘는 두 발
31 stone | 우리 하나님이라는 반석
33 sun wind:.3 | 높은 곳에 선 암사슴의 발
34 day | 놋쇠 활을 당기는 팔
35 gold | 오른손으로 붙드신 온기
37 dusk | 뒤쫓는 사람의 거친 숨
41 dark | 대답 없는 외침
42 dusk wind:.35 | 바람에 날리는 먼지, 길바닥 진흙
43 day people:.25 | 알지 못하던 백성의 섬김
46 gold | “주님은 살아 계십니다”
49 day people:.2 | 민족들 가운데서 부르는 노래
50 gold | 자손에게 이어지는 한결같은 사랑
! 7 | 흔들리고 | quake -9
! 13 | 천둥을 | thunder -5
! 14 | 번개를 | thunder -8
! 16 | 깊은 물에서 | splash -10
! 34 | 활을 당깁니다 | arrow -13
@19
1 day breeze:.3 | 말없이 이야기하는 창공
2 night night:.3 | 낮이 낮에게, 밤이 밤에게
4 sun wind:.25 | 온 땅으로 퍼지는 소리 없는 소리
5 dawn birds:.3 | 신방에서 나오는 신랑 같은 해
6 sun | 숨을 곳 없는 한낮의 열기
7 gold | 기운을 되살리는 가르침
8 gold | 눈을 밝히는 맑은 명령
10 sun | 벌집에서 흐르는 꿀의 단맛
12 dusk | 저도 모르고 지은 허물
14 gold | 입의 말과 마음의 묵상
! 10 | 벌집에서 | bees -14
@20
1 dusk people:.2 | 왕을 위해 비는 백성
3 fire fire:.25 | 기억해 주실 번제의 연기
5 day crowd:.3 wind:.2 | 바람에 펄럭이는 깃발
6 gold heaven:.25 | 거룩한 하늘에서 오는 응답
7 day | 병거도 말도 아닌 이름 하나
8 day | 쓰러진 자리에서 일어나 선 다리
9 day people:.2 | 다시 한목소리로 구하는 도움
! 7 | 말을 의지하지만 | neigh -14
@21
1 day people:.25 | 구원을 기뻐하는 왕
3 gold | 머리에 얹힌 순금 왕관의 무게
4 gold | 구한 생명보다 더 긴 날
7 gold | 흔들리지 않는 보좌
8 dusk | 원수를 찾아내는 오른손
9 fire fire:.35 | 불타는 화덕의 뜨거움
11 dusk | 이루어지지 못할 꾀
13 day people:.25 | 능력을 노래하는 백성
! 12 | 활시위를 당겨 | arrow -14
@22
1 dark | 버림받은 사람의 울부짖음
2 night night:.2 | 불러도 대답 없는 밤
3 lamp | 조상들이 의지했던 이름
6 dusk people:.25 | 삐죽거리는 입, 흔드는 머리
9 lamp | 어머니 품에서 맡겨진 첫날
11 dusk | 도와줄 사람 없는 자리
12 dark herd:.25 | 둘러싼 바산의 힘센 소들
14 dark | 물처럼 쏟아지고 밀랍처럼 녹는 마음
15 dark | 입천장에 달라붙은 마른 혀
16 dark | 손과 발에 달려드는 무리
18 dark | 나누어 갖는 겉옷, 제비 뽑는 속옷
19 dusk | 멀리 계시지 말라는 외침
22 dawn people:.25 | 형제들 가운데서 부르는 이름
24 gold | 숨기지 않으신 얼굴
26 gold people:.2 | 배부르게 먹는 낮은 사람들
27 day breeze:.25 people:.2 | 땅끝에서 돌아오는 사람들
30 gold | 다음 세대에게 전하는 이야기
! 7 | 비웃고 | scoff -14
! 16 | 개들이 | dog -17
@23
1 day flock:.35 breeze:.2 | 목자 곁의 넉넉함
2 water river:.35 birds:.2 | 푸른 풀밭의 감촉, 쉴 만한 물가
3 day breeze:.25 birds:.2 | 깊이 들이쉬는 숨
4 dark wind:.35 | 골짜기의 서늘함, 곁에 닿는 지팡이
5 lamp | 머리에 흐르는 기름, 넘치는 잔
6 gold breeze:.2 | 뒤따라오는 선하심과 사랑
! 5 | 제 잔이 | pour -12
@24
1 day breeze:.3 birds:.2 | 땅과 거기 가득한 모든 것
2 water surf:.4 | 바다와 강 위에 굳게 선 땅
3 day wind:.25 | 주님의 산을 오르는 길
4 gold | 깨끗한 손과 맑은 마음
7 gold crowd:.3 | 머리를 드는 영원한 문들
8 gold heaven:.3 | 힘세고 강하신 주님
9 gold crowd:.35 | 영광의 왕께서 들어가신다
10 gold heaven:.4 | 만군의 주님, 영광의 왕
! 7 | 문들아 | gate -11
! 9 | 높이 들어라 | gate -11
@25
1 dawn | 주님께로 들어 올린 영혼
2 day | 부끄러움을 당하지 않게 하는 믿음
4 dawn breeze:.25 | 가르쳐 주시기를 기다리는 길
6 gold | 먼 옛날부터 이어진 긍휼
7 dusk | 젊은 날의 허물
8 day breeze:.2 | 낮은 사람을 이끄시는 길
11 dusk | “제 죄가 큽니다”
12 day | 갈림길에서 가리켜 주시는 손
14 lamp | 두려워하는 이와 나누시는 속마음
15 dusk | 그물에서 빠져나오는 발
16 night | 외롭고 괴로운 마음
19 dusk people:.15 | 사납게 미워하는 눈들
20 lamp | 피한 자리에서 기다림
22 dawn | 온 이스라엘을 위한 기도
@26
1 day | 흔들리지 않고 걸어온 길
2 fire fire:.2 | 마음을 달구어 보시는 불
4 dusk | 함께 앉지 않은 자리
6 water temple:.2 | 씻은 손으로 도는 제단
7 day people:.2 | 소리 높인 감사의 노래
8 gold temple:.3 | 영광이 머무는 집
9 dusk | 뇌물이 가득한 손들
11 day | 흠 없이 살겠다는 다짐
12 day people:.2 | 평평한 땅에 선 발
! 6 | 손을 씻고 | splash -14
@27
1 gold | 두려움을 밀어내는 빛
2 dusk | 달려들다 걸려 넘어진 원수들
3 dusk crowd:.3 | 에워싼 군대 앞의 조용한 마음
4 lamp temple:.3 | 평생 바라보고 싶은 아름다우심
5 stone | 초막 깊은 곳, 높은 바위 위
6 day people:.25 | 장막에 울리는 기쁨의 함성
7 dusk | 들어 달라고 부르짖는 목소리
8 lamp | “내 얼굴을 찾으라”
10 night | 부모가 버려도 받아 주시는 품
11 day breeze:.2 | 평탄한 길을 구하는 걸음
12 dusk | 폭력을 내뿜는 거짓 증인들
13 dawn birds:.2 | 산 사람들의 땅에서 볼 선하심
14 dawn | “강하여라”
@28
1 dusk | 침묵이 두려운 부르짖음
2 lamp temple:.2 | 지성소를 향해 든 두 손
3 dusk | 평화를 말하며 악을 품은 마음
5 dusk | 깨닫지 못해 허물어진 집
6 dawn | 들어 주셨다는 안도
7 gold birds:.2 | 도움을 받은 마음의 노래
9 day flock:.3 | 백성을 안으시는 목자
@29
1 gold heaven:.3 | 돌려 드리는 영광과 힘
3 storm rain:.4 surf:.25 | 큰물 위에 울리는 목소리
5 storm wind:.5 rain:.3 | 부러지는 백향목의 송진 냄새
6 storm rain:.3 wind:.3 | 송아지처럼 뛰는 산들
7 storm rain:.35 | 튀는 불꽃, 번쩍이는 하늘
8 storm wind:.6 | 흔들리는 가데스 광야의 모래
9 storm wind:.4 rain:.25 | 벌거벗은 숲, 성전의 “영광!”
10 gold flood:.3 heaven:.25 | 홍수 위에 앉으신 왕
11 gold breeze:.25 | 폭풍 뒤에 내리는 평화
! 3 | 천둥을 치십니다 | thunder -5
! 5 | 부러뜨리십니다 | crack -7
! 7 | 불꽃을 | thunder -8
! 8 | 광야를 흔드십니다 | quake -11
@30
1 dawn | 끌어 올려진 몸의 가벼움
2 dawn | 부르짖음 끝에 찾아온 나음
4 gold people:.25 | 거룩한 이름에 드리는 감사
5 dawn birds:.35 | 울던 저녁, 노래하는 아침
6 day | 든든하던 산이 흔들린 날
8 dusk | 은혜를 구하는 목소리
9 dark | 먼지가 감사하겠느냐는 물음
11 day feast:.35 | 베옷을 벗고 추는 춤
12 gold | 잠잠할 수 없는 영혼
! 11 | 춤으로 바꾸어 | tamb -11
@31
1 stone | 몸을 숨기는 든든한 바위
4 dusk | 몰래 쳐 놓은 그물
5 lamp | “제 영을 주님의 손에 맡깁니다”
7 day breeze:.25 | 넓은 곳에 세워 주신 발
9 night | 슬픔으로 흐려진 눈
10 night | 한숨 속에 지나가는 세월
11 dusk people:.15 | 길에서 피해 달아나는 이웃들
12 dark | 버려진 깨진 그릇
13 dark whisper:.3 | 사방에서 수군거리는 소리
14 dawn | “주님은 저의 하나님이십니다”
15 lamp | 주님의 손에 있는 때
17 dusk | 말을 잃는 거짓된 입술
19 gold | 쌓아 두신 선하심
20 lamp | 말다툼을 피해 숨은 은밀한 곳
21 dusk | 포위된 성에서 만난 사랑
23 gold | 신실한 사람들에게 건네는 말
24 dawn | 다시 굳세게 하는 마음
! 10 | 한숨 속에 | sigh -14
! 12 | 깨진 그릇처럼 | pots -13
@32
1 gold | 가려진 죄, 가벼워진 어깨
3 night | 입을 다문 동안 닳아 가는 뼈
4 sun wind:.2 | 여름 가뭄에 마른 땅 같은 몸
5 dawn | 덮어 두지 않고 꺼낸 고백
6 dusk flood:.3 | 밀려와도 닿지 못하는 큰물
7 gold people:.2 | 둘러싸는 구원의 노래
8 day heaven:.2 | 눈여겨보며 타이르시는 말씀
9 day | 재갈과 굴레의 찬 쇠
10 gold | 의지하는 사람을 두른 사랑
11 day people:.25 | 마음이 올바른 사람들의 노래
! 9 | 말이나 | neigh -13
@33
1 day people:.25 | 올바른 사람들에게 어울리는 찬양
2 day | 손끝에서 떨리는 열 줄 비파
4 gold | 땅에 가득한 한결같은 사랑
6 night breeze:.3 | 입김으로 지으신 하늘
7 water surf:.45 | 둑처럼 모인 바닷물
8 gold | 말씀하시자 굳게 선 세상
10 dusk | 무너지는 민족들의 계획
12 day | 자기 것으로 고르신 백성
13 gold heaven:.25 | 하늘에서 내려다보시는 눈
16 dusk | 많은 군대도 못 하는 구원
18 gold | 기다리는 사람들에게 머무는 눈길
20 day breeze:.25 | 조용히 기다리는 영혼
! 3 | 기쁜 함성과 | cheer -13
! 17 | 말은 힘이 | neigh -14
@34
1 day | 언제나 입에 있는 노래
3 day people:.25 | “우리 함께 그분의 이름을 드높이자”
4 dawn | 모든 두려움에서 풀려난 숨
5 gold | 바라보는 얼굴에 번지는 빛
7 night fire:.2 | 둘러 진을 친 천사
8 lamp | 혀끝으로 맛보는 선하심
10 sun wind:.2 | 굶주린 젊은 사자들
11 day | 다가앉는 아이들
14 day breeze:.2 | 따라가는 평화의 길
15 gold | 부르짖음을 향한 귀
18 lamp | 부서진 마음 가까이 앉으신 주님
19 dusk | 많은 고난 가운데 지켜진 뼈
22 gold | 피하는 사람을 되찾으시는 손
! 11 | 아이들아 | kids -15
@35
1 dusk | 대신 싸워 달라는 외침
3 day | “내가 너의 구원이다”
5 dusk wind:.4 | 바람에 쫓기는 겨
6 dark | 어둡고 미끄러운 길바닥
7 dusk | 까닭 없이 파 놓은 함정
9 dawn | 뼈마다 하는 말
11 stone people:.2 | 모진 증인들의 캐물음
13 night | 남의 병에 입었던 굵은 베옷
15 dusk people:.25 | 비틀거리자 몰려드는 사람들
17 dusk | “언제까지 보고만 계시렵니까?”
18 day people:.25 | 큰 모임에서 드릴 감사
19 dusk | 까닭 없는 미움의 눈짓
21 dusk people:.2 | 크게 벌린 입의 “하하”
22 dusk | 가만히 계시지 말라는 기도
27 day people:.25 | 함께 기뻐해 줄 사람들
28 gold | 온종일 찬양하는 혀
! 16 | 이를 갑니다 | scoff -14
@36
1 dark | 두려움이 없는 눈
4 night night:.25 | 잠자리에서 꾸미는 악한 일
5 day breeze:.35 | 구름에까지 닿는 신실하심
6 water surf:.4 | 산 같은 의, 깊은 바다 같은 판단
7 lamp | 날개 그늘 아래의 포근함
8 water river:.4 | 기쁨의 강물을 마시는 목
9 gold river:.25 | 생명의 샘에 비친 빛
10 day | 계속 이어지기를 비는 사랑
11 dusk | 넘어져 일어나지 못하는 교만
@37
1 day | 속을 태우지 말라는 타이름
2 sun breeze:.3 | 금세 베이고 시드는 풀
3 day birds:.25 | 이 땅에서 먹고 사는 신실함
5 day | 길을 맡기고 비운 두 손
6 sun | 한낮처럼 드러나는 올바름
7 dusk breeze:.2 | 잠잠히 기다리는 시간
9 day breeze:.25 | 온유한 사람들이 물려받는 땅
12 dusk | 이를 가는 악한 사람
14 dusk | 뽑아 든 칼, 부러질 활
16 lamp | 적은 것으로 넉넉한 밥상
18 day | 주님이 아시는 하루하루
20 dusk fire:.2 | 연기 속으로 사라지는 것들
21 day | 나누어 주는 손
23 day | 넘어져도 붙들어 주시는 손
25 lamp | 젊었고 이제 늙은 사람의 말
27 day | 악을 떠나 선으로 돌린 발
30 lamp | 지혜를 말하는 입
32 dusk | 의로운 사람을 엿보는 눈
34 day breeze:.2 | 기다리며 지키는 길
35 sun breeze:.3 | 뿌리박은 푸른 나무 같던 사람
36 dusk wind:.25 | 다시 지나가 본 빈자리
37 day | 평화로운 사람의 앞날
39 stone | 어려울 때 숨는 요새
! 2 | 풀처럼 | sickle -13
! 14 | 칼을 뽑고 | blade -14
! 15 | 부러질 것이다 | crack -13
@38
1 dusk | 꾸지람 앞에 움츠린 몸
2 dark | 박힌 화살, 내리누르는 손
4 dark | 머리 위까지 차오른 무거운 짐
6 dusk | 굽은 허리로 걷는 하루
8 night | 괴로워서 새어 나오는 신음
9 night | 숨겨지지 않는 한숨
10 dark | 마구 뛰는 심장, 흐려지는 눈
11 dusk | 멀리 비켜선 친구들
12 dusk whisper:.2 | 온종일 속일 일을 꾸미는 사람들
13 dusk | 듣지 못하는 사람처럼 다문 입
15 dawn | 대답을 기다리는 침묵
17 dusk | 곧 넘어질 것 같은 다리
21 night | 어서 와 달라는 마지막 기도
! 9 | 제 한숨은 | sigh -14
! 10 | 심장이 | heart -11
@39
1 dusk | 입에 물린 재갈
2 dusk | 말없이 더 깊어지는 아픔
3 fire fire:.25 | 속에서 뜨겁게 타오르는 마음
4 night | 얼마 남지 않은 날을 세는 밤
5 day breeze:.25 | 한 뼘만큼의 날, 한낱 입김
6 dusk | 그림자처럼 오가는 사람
7 dawn | “저의 소망은 주님께 있습니다”
9 dusk | 다시 다문 입
11 lamp | 좀먹듯 사라지는 아끼던 것
12 dusk wind:.25 | 주님 곁에 머무는 나그네
13 dawn | 다시 웃고 싶은 마음
@40
1 dusk | 기다리고 또 기다린 시간
2 stone | 진흙 수렁에서 바위 위로
3 day people:.25 | 입에 담긴 새 노래
5 gold | 셀 수 없이 많은 놀라운 일
6 lamp | 열린 귀
7 lamp | “보십시오, 제가 왔습니다”
9 day people:.25 | 큰 모임에서 전한 기쁜 소식
11 lamp | 거두지 말아 달라는 자비
12 dark | 머리카락보다 많은 잘못
13 dusk | 어서 도와 달라는 숨찬 말
15 dusk people:.15 | “하하!” 하는 비웃음
16 day people:.25 | “주님은 위대하시다”
17 dusk | 가난한 사람을 생각하시는 주님
! 2 | 진흙 수렁에서 | ooze -11
! 7 | 두루마리 책에 | scroll -13
@41
1 day | 약한 사람을 살피는 눈
3 lamp | 앓는 자리를 고쳐 펴 주시는 손
4 night | 병상에서 드리는 고백
5 dusk people:.15 | 빈말을 하고 나가는 문병객
7 dusk whisper:.3 | 수군거리며 짐작하는 병
9 dark | 빵을 나누던 친구의 발꿈치
10 dawn | 다시 일으켜 달라는 기도
12 day | 영원히 세워 주신 자리
13 gold people:.3 | “아멘, 아멘”
@42
1 sun breeze:.2 | 시냇물을 찾는 사슴의 마른 목
2 dusk | 얼굴을 뵙고 싶은 목마름
3 night | 입술에 닿은 눈물의 짠맛
4 day people:.35 | 무리와 함께 걷던 축제의 길
5 lamp | 제 영혼에게 건네는 물음
6 dusk wind:.3 | 먼 헤르몬 산에서 떠올리는 주님
7 water flood:.5 | 덮쳐 지나가는 폭포와 물결
8 night night:.3 | 밤에 곁에 있는 노래
9 dusk | 잊혔다고 느끼는 마음
10 dusk people:.15 | 뼈를 부수는 것 같은 조롱
11 dawn birds:.2 | 다시 찬양하게 될 날
@43
1 dusk | 속이는 사람 앞에 선 외로움
3 dawn wind:.2 | 빛을 따라 오르는 거룩한 산
4 gold temple:.3 | 제단 앞에서 타는 수금
5 dawn | 다시 한 번 타이르는 영혼
@44
1 lamp | 조상들에게서 귀로 들은 이야기
2 day breeze:.2 | 나무처럼 심으신 백성
4 gold | 활도 칼도 아닌 이름
8 day people:.25 | 온종일 하는 하나님 자랑
9 dusk | 함께 나가지 않으시는 군대
11 dusk flock:.25 | 여러 민족 가운데 흩어진 양들
13 dusk people:.2 | 이웃들의 조롱과 흔드는 머리
17 day | 그래도 잊지 않은 언약
19 dark wind:.35 | 자칼이 사는 황무지
20 lamp | 마음의 비밀을 아시는 분
22 dark | 온종일 이어지는 죽음의 위협
23 dusk | “주님, 깨어나십시오”
25 dusk | 먼지 속에 붙은 몸
26 dawn | 한결같은 사랑에 거는 마지막 말
! 19 | 자칼이 | howl -14
@45
1 gold | 왕에게 드리는 아름다운 말
3 day | 허리에 찬 칼과 위엄
4 day | 정의를 위해 말을 탄 왕
6 gold heaven:.25 | 영원무궁한 보좌
7 gold | 부어 주신 기쁨의 기름
8 lamp | 몰약과 침향과 계피의 향기
9 gold | 오빌의 금으로 꾸민 왕후
10 lamp | 딸의 귀에 건네는 말
12 day people:.25 | 두로에서 가져온 선물
13 gold | 금실로 짠 옷의 반짝임
14 day feast:.35 | 왕궁으로 이끌려 가는 신부
16 day | 조상들의 뒤를 이을 아들들
17 gold people:.2 | 대대로 기억될 이름
! 4 | 말을 타고 | hooves -13
@46
1 stone | 언제나 만날 수 있는 피난처
2 storm surf:.35 wind:.25 | 바다 한가운데로 빠지는 산
3 storm surf:.55 | 소리치며 거품을 내는 바닷물
4 water river:.4 birds:.2 | 하나님의 도시를 적시는 강
5 dawn river:.25 birds:.25 | 날이 밝을 때 오는 도움
6 dusk crowd:.35 | 떠들고 흔들리는 나라들
7 gold | “우리와 함께 계십니다”
8 day breeze:.2 | 와서 보라는 부름
9 day fire:.25 | 꺾인 창과 불타는 수레
10 gold | “내가 하나님인 줄 알아라”
11 stone | 야곱의 하나님, 높은 요새
! 2 | 산들이 흔들려 | quake -10
! 9 | 창을 꺾으며 | crack -12
! 10 | 멈추어라 | =hush 0
@47
1 day crowd:.35 | 손바닥이 뜨거워지는 손뼉
2 gold heaven:.25 | 온 땅을 다스리시는 큰 왕
4 day breeze:.25 | 골라 주신 야곱의 땅
5 gold crowd:.3 | 뿔나팔 소리 가운데 오르심
6 day people:.3 | 거듭 외치는 “찬양하여라”
8 gold heaven:.25 | 거룩한 보좌
9 gold people:.25 | 한자리에 모인 여러 백성
! 1 | 외쳐라 | cheer -12
! 5 | 뿔나팔 소리 | horn -9
@48
1 day breeze:.25 | 온 땅이 기뻐하는 거룩한 산
3 stone | 요새 안에 계신 하나님
4 dusk people:.25 | 함께 나아온 왕들
5 dusk | 보자마자 얼어붙은 걸음
7 storm wind:.5 surf:.3 | 동풍에 부서지는 다시스의 배
8 day | 들은 그대로 본 도시
9 lamp temple:.3 | 성전 안에서 하는 묵상
11 day people:.25 | 유다 딸들의 즐거움
12 day breeze:.25 | 망대를 세며 걷는 둘레길
14 gold | 죽을 때까지 이끄실 하나님
! 5 | 달아났다 | flee -13
! 7 | 부수십니다 | crack -10
@49
1 day people:.2 | 모든 사람을 부르는 목소리
3 lamp | 수금에 실은 수수께끼
5 dusk | 두려워할 까닭이 없는 날
6 gold | 쌓아 둔 재산의 번쩍임
7 stone | 다 치를 수 없는 몸값
10 dusk | 남에게 남겨 두고 떠나는 것들
11 dusk | 땅에 붙여 둔 이름
14 dark | 죽음이 목자가 된 양들
15 dawn | 풀어 데려가시는 손
16 lamp | 커져 가는 남의 집을 보며
17 dark | 빈손으로 내려가는 길
20 dusk | 깨닫지 못한 존귀함
! 6 | 많은 부를 | coins -14
@50
1 dawn heaven:.3 | 해 뜨는 데서 지는 데까지의 부르심
2 gold | 시온에서 비치는 빛
3 storm wind:.45 fire:.35 | 삼키는 불과 거센 폭풍
4 gold heaven:.25 | 하늘과 땅을 증인으로 부르심
7 gold | “내 백성아, 들어라”
9 day herd:.25 | 가져가지 않으시는 수소
10 day herd:.2 breeze:.2 | 천 개의 산에 있는 가축
11 day birds:.35 | 다 아시는 산의 새들
12 day | 배고프지 않으신 하나님
14 gold | 감사라는 제물
15 dusk | 어려운 날에 부르는 이름
16 stone | 입에만 올린 언약
18 dusk | 도둑과 어울리는 손
20 dusk | 앉아서 형제를 헐뜯는 입
21 stone | 눈앞에 하나하나 늘어놓으심
23 gold | 바르게 놓은 길
@51
1 night | 고개를 들지 못하는 기도
2 night | 씻고 또 씻고 싶은 얼룩
3 night | 늘 눈앞에 있는 죄
4 night | 오직 주님께만 하는 고백
6 lamp | 마음 깊은 곳의 진실
7 water | 우슬초의 쌉싸름한 향, 눈보다 흰 빛
8 dawn | 꺾인 뼈가 다시 기뻐할 소리
10 dawn breeze:.2 | 새로 지으신 깨끗한 마음
11 night | 쫓아내지 말아 달라는 간절함
12 dawn birds:.2 | 되돌려 받고 싶은 기쁨
14 day | 풀린 혀의 노래
15 lamp | “제 입술을 열어 주십시오”
16 stone | 받지 않으시는 제물
17 gold | 깨어지고 부서진 마음
18 day | 다시 쌓는 예루살렘 성벽
19 fire fire:.3 | 기뻐 받으실 제단의 연기
! 7 | 저를 씻어 | splash -13
! 18 | 성벽을 쌓아 | chisel -14
@52
1 dusk | 악을 자랑하는 입
2 dark | 날카로운 면도칼 같은 혀
5 dusk | 장막에서 끌려 나가는 사람
6 day | 의로운 사람들의 조용한 웃음
7 dusk | 재산을 요새로 삼은 사람
8 sun breeze:.35 birds:.2 | 하나님의 집 올리브나무의 푸른 잎
9 gold | 선하신 이름을 기다림
! 2 | 면도칼처럼 | blade -15
! 5 | 뿌리를 뽑으실 | branch -13
@53
1 dusk | 하나님이 없다고 여기는 마음속
2 gold heaven:.2 | 찾는 사람을 찾으시는 눈
3 dusk | 모두 돌아선 등
4 dark | 빵을 먹듯 삼키는 악
5 dark | 까닭 없이 밀려온 두려움
6 dawn people:.2 | 야곱이 즐거워할 그날
@54
1 dusk | 숨은 곳에서 부르는 이름
3 dusk | 목숨을 노리며 일어난 낯선 자들
4 dawn | 붙드는 이들과 함께 계신 주님
6 day | 기쁘게 바치는 제물
7 day breeze:.2 | 고난에서 빠져나온 눈
@55
1 dusk | 숨지 말아 달라는 간청
2 night | 근심에 싸여 헤매는 걸음
4 dark | 속에서 몸부림치는 마음
5 dark | 온몸을 뒤덮는 떨림
6 day breeze:.3 | 비둘기의 날개를 바라는 마음
7 sun wind:.35 | 아무도 없는 광야의 고요
8 storm wind:.5 | 거센 바람을 피해 숨을 곳
9 dusk crowd:.35 | 성안의 폭력과 다툼
10 night night:.2 | 밤낮으로 성벽 위를 도는 악
12 dusk | 원수였다면 견뎠을 모욕
13 dusk | “그런데 그 사람은 바로 너였다”
14 lamp people:.2 | 함께 거닐던 하나님의 집
15 dark | 가까운 곳에 있던 악
16 dawn | 저녁에도 아침에도 한낮에도
18 day | 싸움에서 건져진 목숨
20 dusk | 깨뜨린 언약
21 dark | 버터보다 매끄러운 입, 뽑아 든 칼
22 gold | 어깨에서 내려놓는 짐
23 dusk | 끝내 주님을 의지하는 한마디
! 4 | 몸부림치고 | heart -12
! 6 | 날개가 있다면 | wings -12
@56
1 dusk people:.2 | 온종일 싸움을 거는 사람들
3 dusk | 두려운 날에 기대는 이름
4 gold | “두렵지 않습니다”
5 dusk | 비틀려 돌아온 제 말
6 dark | 발자국을 지켜보는 숨은 눈
8 lamp | 가죽 부대에 담긴 눈물
10 day | 되풀이하는 찬양
12 day | 갚으려고 들고 온 감사의 제물
13 dawn birds:.25 | 생명의 빛 속을 걷는 발
! 8 | 제 눈물을 | drip -13
@57
1 dark | 굴속, 재앙이 지나기를 기다리는 몸
2 dark | 굴에 울리는 부르짖음
3 gold | 하늘에서 보내시는 도움
4 dark | 사자들 가운데 누운 잠자리
5 gold heaven:.25 | 하늘 위로 높아지는 영광
6 dusk | 발 앞에 쳐 놓은 그물
7 lamp | 굳게 선 마음의 첫 음
8 predawn birds:.2 | 비파와 수금으로 깨우는 새벽
9 dawn birds:.3 people:.2 | 여러 나라 가운데 퍼지는 노래
10 day breeze:.3 | 구름에 닿는 진실하심
11 gold heaven:.3 | 온 땅을 덮는 영광
! 1 | 날개 그늘에 | echo -16
! 4 | 사자들 가운데 | lion -17
@58
1 stone | 입을 다문 재판관들
2 dusk | 저울에 달아 주는 폭력
4 dark | 귀를 틀어막은 독사
6 dark | 부러진 젊은 사자의 송곳니
7 dusk | 스며들어 사라지는 물
9 storm wind:.4 fire:.2 | 타기도 전에 쓸려 가는 가시나무 불
11 gold | 땅에서 재판하시는 하나님
! 7 | 흘러가 버리는 | pour -13
@59
1 night | 집을 둘러싼 발소리
3 night | 잘못 없이 쫓기는 사람
5 gold | “만군의 하나님”
6 night night:.25 | 저녁 성안을 도는 으르렁거림
8 gold | 비웃으시는 하늘의 웃음
9 stone | 바라보는 높은 요새
11 dusk | 떠돌게 된 원수들
14 night night:.3 | 다시 돌아온 저녁의 개 떼
15 night night:.25 | 먹을 것을 찾아 새우는 밤
16 dawn birds:.3 | 아침에 기뻐 외치는 사랑
! 6 | 개처럼 | dog -13
! 14 | 개처럼 | dog -14
@60
1 dusk | 버림받아 무너진 마음
2 dusk | 갈라진 땅의 틈
3 dusk | 비틀거리게 하는 포도주의 쓴맛
4 day wind:.4 | 진리를 위하여 휘날리는 깃발
6 gold heaven:.3 | 기뻐 나누시는 세겜과 숙곳
8 gold | 에돔 위에 던지시는 신발
9 dusk | 닫힌 튼튼한 성 앞
11 dusk | 헛된 사람의 도움
12 day | 하나님을 힘입은 용기
! 2 | 땅을 흔드시고 | quake -9
@61
1 dusk | 귀 기울여 달라는 부르짖음
2 dusk wind:.3 | 땅 끝에서 올려다보는 높은 바위
3 stone | 튼튼한 망대의 두꺼운 벽
4 lamp | 날개 밑에 숨은 온기
6 gold | 왕의 날에 더해지는 날
8 day | 날마다 지키는 서원
@62
1 lamp | 오직 하나님을 향한 잠잠함
3 dusk | 기울어진 벽, 무너지는 울타리
4 dusk | 입으로만 하는 축복
5 lamp | “오직 하나님을 향하여 잠잠하여라”
6 stone | 흔들리지 않는 반석의 단단함
8 day | 하나님 앞에 쏟아 놓는 마음
9 stone | 저울 위에서 입김보다 가벼운 사람
10 dusk | 늘어나는 재산의 유혹
11 gold | 한 번 말씀, 두 번 들음
! 3 | 무너지는 울타리 | rubble -14
@63
1 sun wind:.35 | 물 없는 땅, 갈라진 입술
2 gold temple:.25 | 성소에서 바라본 영광
3 day | 생명보다 귀한 사랑
4 day | 이름을 부르며 든 두 손
5 lamp | 기름진 음식을 먹은 듯한 흡족함
6 night night:.35 | 잠자리에서 떠올리는 주님
7 lamp | 날개 그늘에서 나오는 노래
8 day | 꼭 붙어 따르는 영혼
9 dusk | 땅 깊은 곳으로 사라지는 자들
11 gold | 막히는 거짓의 입
@64
1 dusk | 탄식하는 소리를 들어 달라는 말
2 dusk crowd:.2 | 숨고 싶은 소란
3 dark | 칼처럼 갈린 혀
4 dark | 숨은 곳에서 겨눈 화살
5 dark whisper:.25 | “누가 보겠느냐?”
7 dusk | 느닷없이 날아온 하나님의 화살
9 day | 하나님이 하신 일을 전하는 사람들
10 day birds:.2 | 바른 마음의 기쁨
! 3 | 칼을 갈듯 | blade -14
! 7 | 화살을 쏘시니 | arrow -10
@65
1 gold | 시온에서 잠잠히 기다리는 찬양
2 day people:.25 | 주님께 나아오는 모든 사람
4 lamp temple:.25 | 주님의 뜰에서 누리는 만족
5 day surf:.25 | 먼 바다 끝에서도 의지하는 분
6 day wind:.3 | 든든히 선 산들
7 water surf:.45 | 잠잠해지는 바다의 울부짖음
8 dawn birds:.3 | 아침이 나오는 곳의 노래
9 day river:.35 | 물로 가득한 하나님의 강
10 day rain:.35 | 단비에 풀리는 밭고랑의 흙냄새
11 sun breeze:.3 | 관을 쓴 한 해의 넉넉함
12 day breeze:.3 birds:.2 | 기쁨을 띠처럼 두른 언덕
13 day flock:.35 breeze:.2 | 양 떼로 옷 입은 풀밭
! 7 | 잠재우십니다 | =hush 0
@66
1 day crowd:.3 | 온 땅이 외치는 기쁨
3 gold | “얼마나 놀라운지요!”
5 day | 와서 보라는 손짓
6 water surf:.3 people:.2 | 마른 땅이 된 바다를 걷는 발
8 day people:.25 | 들리게 하라는 찬양 소리
10 fire fire:.35 | 은처럼 녹여 단련하신 시간
11 dusk | 허리에 지운 무거운 짐
12 day fire:.2 river:.25 | 불과 물을 지나 넉넉한 곳으로
13 day | 서원을 들고 들어선 집
15 fire fire:.35 | 제단에 오르는 향기
16 lamp | “모두 와서 들어라”
19 gold | 귀를 기울이신 하나님
20 gold | 물리치지 않으신 기도
! 1 | 외쳐라 | cheer -13
@67
1 gold | 환하게 비추어 주시는 얼굴
2 day breeze:.25 | 온 땅이 알게 될 길
3 day people:.3 | 모든 민족의 찬양
4 day people:.35 | 소리 높인 나라들의 노래
6 sun breeze:.35 birds:.2 | 땅이 내어놓은 열매의 향
7 gold | 땅끝까지 번지는 두려움과 복
@68
1 storm wind:.4 | 일어나시자 흩어지는 원수들
2 fire fire:.25 wind:.2 | 날리는 연기, 녹는 밀랍
3 day people:.25 | 기쁨에 넘쳐 뛰는 사람들
4 day wind:.3 | 광야를 달리시는 분의 길
5 lamp | 고아의 아버지
6 lamp | 외로운 사람에게 주신 집
7 sun wind:.35 | 백성 앞에 서서 걸으신 광야
8 storm rain:.45 | 시내산의 흔들림과 쏟아지는 비
9 day rain:.35 | 지친 땅을 적시는 넉넉한 비
11 day people:.3 | 소식을 전하는 여자들의 큰 무리
12 dusk | 달아나고 또 달아난 왕들
13 lamp flock:.2 | 은과 금으로 반짝이는 비둘기 깃
14 day wind:.3 | 살몬에 내리는 눈의 서늘함
15 day wind:.3 | 봉우리 높은 바산의 산
17 gold heaven:.3 | 천천이요 만만의 병거
18 gold | 높은 곳으로 오르시는 행렬
19 day | 날마다 져 주시는 짐
20 stone | 죽음에서 벗어나는 길
21 dusk | 원수의 머리를 치시는 하나님
24 gold people:.3 | 성소로 가는 행렬
25 day feast:.35 | 소고를 치는 소녀들
27 day people:.25 | 앞장선 막내 베냐민
29 gold | 왕들이 들고 온 예물
30 dusk breeze:.2 | 갈대밭의 들짐승
31 day | 이집트와 구스가 내민 손
33 gold heaven:.4 | 높은 하늘을 타신 분의 목소리
34 day breeze:.25 | 구름 위에 있는 힘
35 gold | 백성에게 주시는 힘과 능력
! 1 | 달아날 것입니다 | flee -13
! 8 | 땅이 흔들리고 | quake -10
! 13 | 비둘기 날개가 | wings -13
! 25 | 소고를 칩니다 | tamb -10
! 33 | 목소리를 내신다 | thunder -10
@69
1 dark flood:.35 | 목까지 차오른 찬물
2 dark flood:.4 | 발 디딜 곳 없는 깊은 수렁
3 dusk | 부르짖다 타들어 가는 목
4 dusk | 머리카락보다 많은 미움
6 dusk | 저 때문에 부끄러울까 하는 염려
8 night | 형제들에게 낯선 사람
9 fire fire:.2 | 저를 삼킨 열정
11 dusk people:.2 | 굵은 베옷과 수군거리는 성문
13 lamp | 주님께서 반기시는 때의 기도
14 dark flood:.3 | 진흙에서 건져 달라는 손
16 dawn | 넘치는 자비를 기다리는 얼굴
18 dusk | 곁에 와 달라는 말
20 night | 위로해 줄 사람이 없는 밤
21 dark | 목마를 때 받은 식초의 신맛
22 dark | 올무가 된 밥상
25 dusk wind:.3 | 사는 사람 없는 장막
28 stone | 생명의 책에 적힌 이름들
29 dusk | 가난하고 아픈 사람의 한마디
30 day people:.2 | 황소보다 기쁘게 받으실 노래
32 dawn | 다시 살아나는 마음
34 day surf:.3 breeze:.2 | 하늘과 땅과 바다의 찬양
35 gold breeze:.2 | 다시 세우실 유다의 성읍들
! 2 | 깊은 수렁에 | ooze -13
@70
1 dusk | “어서 저를 도와주십시오”
3 dusk people:.15 | “하하, 하하!” 하는 소리
4 day people:.25 | “하나님은 위대하시다”
5 dusk | 늦지 말아 달라는 기도
@71
1 stone | 언제나 찾아가 살 수 있는 바위
4 dusk | 난폭한 자의 손아귀
5 dawn | 어릴 때부터 의지한 분
6 lamp | 태어난 날부터 기대어 산 품
8 day | 온종일 입에 가득한 찬양
9 dusk | 늙고 힘이 다한 몸
11 dusk whisper:.2 | “건져 줄 사람이 없으니”
12 dusk | 멀리 계시지 말라는 노인의 기도
14 dawn | 더욱더 품는 희망
17 day | 젊어서 배운 놀라운 일
18 lamp | 희어진 머리로 전하는 이야기
19 gold breeze:.25 | 높은 하늘까지 닿는 의
20 dawn | 땅속 깊은 곳에서 끌어 올리심
22 day | 비파와 수금의 떨림
23 day people:.2 | 기뻐 외치는 입술
@72
1 gold | 왕에게 비는 바른 판단
3 day breeze:.35 | 산과 언덕이 가져오는 평화
4 day | 풀리는 가난한 사람의 억울함
5 day night:.15 | 해와 달이 있는 동안
6 day rain:.4 | 베어 낸 풀 위에 내리는 비
7 day birds:.25 breeze:.2 | 꽃처럼 피어나는 의로운 사람
8 water surf:.35 | 바다에서 바다까지
10 day people:.25 | 섬들의 왕들이 보낸 예물
12 lamp | 도와줄 이 없는 사람의 부르짖음
14 gold | 소중하게 여기시는 목숨
15 gold | 스바의 금빛
16 sun breeze:.4 | 산꼭대기에 물결치는 곡식
17 gold people:.25 | 복을 받는 모든 민족
18 gold | 온 땅에 가득한 영광
20 lamp | 다윗의 기도가 끝난 고요
! 6 | 소나기처럼 | rain1 -13
! 15 | 스바의 금을 | coins -15
@73
1 day | 마음이 깨끗한 사람들에게
2 dusk | 미끄러질 뻔한 발
4 day | 살지고 튼튼한 악한 사람들
6 gold | 목에 건 교만
8 dusk people:.2 | 높은 데서 하는 비웃음
10 water | 가득한 물을 들이켜는 사람들
12 dusk | 늘어 가는 재산을 보는 눈
13 dusk | 헛일 같은 깨끗한 손
14 dusk | 아침마다 받는 벌
16 night | 아무리 생각해도 모를 일
17 gold temple:.35 | 성소에 들어가서야 보인 것
18 dusk | 미끄러운 자리
20 dawn | 깨고 나면 하찮은 꿈
21 dusk | 쓰라린 속
23 lamp | 오른손을 붙잡으신 온기
25 gold | 하늘에도 땅에도 주님뿐
26 dusk | 스러지는 몸, 남는 반석
28 gold | 가까이 있는 것의 좋음
! 17 | 성소에 들어가서야 | steps -14
@74
1 dusk | 연기처럼 피어오르는 진노
2 dusk flock:.15 | 옛날에 얻으신 백성
3 dusk wind:.3 | 영영 무너져 버린 곳
4 dusk crowd:.3 | 성소 한가운데 세운 원수의 깃발
5 dark | 우거진 숲의 도끼질 같은 소리
7 fire fire:.45 | 불타는 성소의 연기
9 dusk | 예언자도 없는 침묵
10 dusk | 언제까지냐는 물음
12 gold | 옛날부터 저의 왕
13 water surf:.45 | 갈라진 바다
15 water river:.35 | 터져 나온 샘과 시내
16 day | 주님의 낮과 주님의 밤
17 day breeze:.25 | 여름의 볕과 겨울의 찬 공기
19 dusk | 들짐승 앞의 멧비둘기
20 dark | 폭력이 가득한 어두운 곳
22 dusk | 일어나 달라는 기도
23 dusk crowd:.25 | 끊임없이 올라오는 소란
! 6 | 부수었습니다 | rubble -13
! 15 | 샘과 시내를 | splash -13
! 19 | 멧비둘기의 | wings -14
@75
1 day people:.2 | 가까이 있는 이름
2 gold heaven:.3 | “내가 정한 때가 되면”
3 stone | 든든히 세우신 땅의 기둥
4 dusk | 뻣뻣이 세운 목
6 sun wind:.25 | 해 뜨는 데도 광야도 아닌 곳
7 gold | 낮추시고 높이시는 손
8 dark | 거품이 이는 독한 포도주
9 day | 영원히 전할 노래
10 gold | 꺾인 뿔과 높이 들린 뿔
! 3 | 녹아내려도 | quake -13
! 8 | 이것을 따르시니 | pour -11
@76
1 gold | 유다에 널리 알려진 이름
2 lamp | 살렘에 있는 장막
3 dusk | 부수어진 방패와 칼
4 gold wind:.2 | 산들보다 위엄 있는 빛
5 dusk | 깊은 잠에 빠진 용사들
7 stone | 아무도 설 수 없는 앞자리
8 gold | 두려워 잠잠해진 땅
9 gold | 겸손한 사람을 구하러 일어나심
11 day | 지켜야 할 서원
12 gold | 꺾이는 통치자들의 기세
! 3 | 부수셨습니다 | crack -12
! 8 | 잠잠해졌습니다 | =hush 0
@77
1 night | 소리 내어 부르짖는 밤
2 night night:.2 | 밤새 뻗고 있는 손
4 night | 감기지 않는 눈
5 night night:.25 | 아득한 옛날을 더듬는 마음
7 dusk | “영원히 버리시려는가?”
10 dusk | “이것이 나의 아픔이다”
11 dawn | 다시 떠올리는 놀라운 일
13 gold | 거룩한 주님의 길
15 day | 건져 내신 야곱과 요셉의 자손
16 water surf:.45 | 주님을 보고 떠는 물
17 storm rain:.45 wind:.25 | 물을 쏟는 구름
18 storm wind:.55 rain:.2 | 회오리바람 속의 천둥과 번개
19 water surf:.4 | 물에 덮인 발자국
20 day flock:.35 | 모세와 아론이 이끄는 양 떼
! 17 | 소리를 내며 | thunder -8
! 18 | 천둥소리가 | thunder -5
@78
1 lamp | 다가앉아 듣는 옛이야기
4 lamp | 다음 세대에게 숨기지 않는 일
6 day | 아직 태어나지 않은 아이들까지
8 dusk | 고집스러운 조상들
9 dusk | 싸우는 날 돌아선 활잡이들
12 day breeze:.2 | 소안 들판에서 하신 일
13 water surf:.45 | 둑처럼 선 바닷물 사이
14 night fire:.3 night:.2 | 밤새 앞서가는 불빛
15 sun river:.35 | 쪼개진 바위에서 솟는 찬물
17 sun wind:.25 | 메마른 땅의 반항
19 dusk people:.25 | “상을 차릴 수 있을까?”
21 fire fire:.35 | 야곱에게 붙은 불
23 dawn | 비처럼 내린 만나의 단맛
26 storm wind:.45 | 하늘에서 몰아온 바람
27 dusk | 비 오듯 떨어지는 새들
29 lamp people:.2 | 배부르게 먹은 저녁
31 dark | 먹을 것이 입안에 있을 때
34 dusk | 그제야 찾는 하나님
36 dusk | 입으로만 한 말
38 gold | 여러 번 돌이키신 노여움
39 dusk wind:.3 | 지나가면 돌아오지 않는 바람
40 sun wind:.25 | 사막에서 거듭된 반항
43 day | 기억하지 않은 이집트의 날
44 dusk river:.2 | 마실 수 없게 된 시냇물
45 dusk flies:.35 frogs:.25 | 파리 떼와 개구리
46 day | 메뚜기에게 내준 밭
47 storm hail:.45 | 우박 맞은 포도나무
49 dark | 재앙이 지나가는 길
51 dark | 소리 없는 맏아들의 밤
52 day flock:.35 | 양 떼처럼 이끌린 백성
53 water surf:.3 | 원수를 덮어 버린 바다
54 day breeze:.25 | 오른손으로 얻으신 산
56 dusk | 빗나간 활 같은 마음
58 dusk | 산당과 새긴 우상들
60 dusk wind:.3 | 비어 버린 실로의 성막
62 dark | 울지도 못한 과부들
65 dawn | 깨어난 용사처럼 일어나심
67 day | 고르신 유다 지파와 시온산
69 gold | 높은 하늘처럼 지으신 성소
70 day flock:.35 | 양 우리에서 데려온 다윗
72 gold flock:.2 | 흠 없는 마음과 슬기로운 손
! 13 | 바다를 가르셔서 | surge -10
! 15 | 바위를 쪼개시고 | crack -10
! 27 | 날개 달린 새를 | wings -11
! 46 | 메뚜기에게 | locust -12
! 48 | 번개에 | thunder -11
@79
1 dusk wind:.3 | 돌무더기가 된 예루살렘
2 dark | 묻어 줄 사람 없는 거리
4 dusk people:.2 | 둘레에서 놀리는 이웃들
5 fire fire:.25 | 불처럼 타오르는 질투
7 dusk | 황폐해진 야곱의 집
8 dusk | 어서 맞아 달라는 비참한 얼굴
9 dawn | 이름을 위해 구하는 도움
11 dark | 갇힌 사람의 한숨
13 day flock:.35 | 주님께서 기르시는 양 떼의 감사
! 11 | 한숨이 | sigh -13
@80
1 day flock:.3 | 요셉을 양 떼처럼 이끄시는 목자
3 gold | 돌이켜 비추어 주실 얼굴빛
4 dusk | 연거푸 드리는 백성의 기도
5 night | 눈물로 빚은 빵의 짠맛
7 gold | 두 번째 부르는 “돌이켜 주십시오”
8 day | 이집트에서 옮겨 심은 포도나무
9 sun breeze:.3 | 깊이 내린 뿌리, 땅을 덮은 잎
11 day breeze:.25 surf:.2 | 바다까지 뻗은 가지
12 dusk | 허물어진 울타리, 따 가는 손들
13 dusk hogs:.25 | 멧돼지가 파헤친 흙
14 day breeze:.2 | 다시 살펴 달라는 포도나무
16 fire fire:.3 | 불에 타고 잘려 나간 줄기
17 gold | 사람의 아들에게 얹은 손
19 gold | 끝까지 부르는 “돌이켜 주십시오”
! 8 | 심으셨습니다 | dig -13
! 12 | 울타리를 허시어 | rubble -14
@81
1 day crowd:.3 | 기쁨으로 외치는 절기의 아침
2 day feast:.35 | 소고와 수금과 비파
3 day people:.25 | 초하루에도 보름에도 부는 뿔나팔
5 lamp | 이집트에서 듣던 낯선 말
6 gold heaven:.3 | 어깨에서 벗겨진 짐
7 storm rain:.2 | 천둥이 숨은 곳에서 온 대답
8 gold heaven:.2 | “내 백성아, 들어라. 내가 네게”
10 gold | 크게 벌린 입을 채우시는 손
11 dusk | 듣지 않는 귀, 제멋대로 걷는 발
13 gold | 얼마나 좋겠느냐는 안타까움
16 day | 가장 좋은 밀, 바위에서 나는 꿀
! 2 | 소고를 쳐라 | tamb -11
! 3 | 뿔나팔을 불어라 | horn -8
! 7 | 천둥이 | thunder -9
@82
1 gold heaven:.25 | 모임 한가운데 서신 재판장
2 stone | 악한 자들의 편을 드는 판결
3 lamp | 힘없는 사람과 고아의 자리
5 dark | 어둠 속을 헤매는 재판관들
6 gold | “너희는 신들이고”
7 dusk | 사람처럼 쓰러질 통치자들
8 gold | 온 세상을 재판해 달라는 기도
! 5 | 기초가 흔들린다 | quake -12
@83
1 dusk | 침묵을 깨 달라는 말
2 dusk crowd:.35 | 떠들며 머리를 쳐든 원수들
4 dusk people:.25 | 이름마저 지우려는 의논
6 dusk | 한편이 된 여러 민족의 이름
9 dusk river:.25 | 기손 시내의 옛일
12 dusk | 하나님의 목장을 노리는 말
13 dusk wind:.45 | 굴러다니는 검불과 지푸라기
14 fire fire:.45 wind:.2 | 숲과 산을 사르는 불
15 storm wind:.55 | 뒤쫓는 폭풍과 회오리바람
16 dusk | 부끄러움 끝에 찾게 될 이름
18 gold heaven:.25 | 온 땅 위에 가장 높으신 분
@84
1 gold breeze:.25 | 그리운 주님의 집
2 lamp | 지쳐 쓰러질 듯한 그리움
3 day birds:.4 | 제단 곁에 둥지를 튼 참새와 제비
4 day people:.2 | 늘 찬양하는 사람들
5 day breeze:.2 | 마음에 품은 시온 길
6 day rain:.35 river:.2 | 눈물 골짜기에 솟는 샘과 이른 비
7 gold | 힘을 얻고 또 얻어 다다른 문
8 lamp | 만군의 하나님께 드리는 기도
10 lamp temple:.25 | 하루만 서 있고 싶은 문지방
11 sun birds:.2 | 해처럼 비추고 방패처럼 막아 주심
12 gold | 의지하는 사람의 복
@85
1 dawn breeze:.25 | 돌아온 야곱의 땅
2 gold | 덮어 주신 잘못
4 dusk | 풀리지 않은 노여움 앞의 기도
6 dawn | 다시 살려 주시기를 바라는 백성
8 lamp heaven:.2 | 평화를 말씀하실 목소리
9 gold | 가까이 있는 구원
10 gold breeze:.25 | 서로 입을 맞추는 의와 평화
11 day breeze:.3 birds:.2 | 땅에서 돋아나는 진실
12 sun birds:.25 | 열매를 내는 우리 땅
13 day | 앞서 걸으며 길을 내는 의
! 13 | 걸어가며 | steps -14
@86
1 dusk | 가난하고 궁핍한 사람의 말
3 dusk | 온종일 부르짖는 목소리
5 gold | 좋으신 분, 용서하시는 분
6 lamp | 귀담아들어 달라는 소리
7 dawn | 대답을 아는 부르짖음
9 day people:.25 | 와서 엎드리는 모든 민족
11 day | 하나로 모은 마음
13 dawn | 깊은 스올에서 올라온 숨
14 dusk people:.15 | 목숨을 노리는 난폭한 무리
15 gold | 노하기를 더디 하시는 마음
16 lamp | 여종의 아들이 구하는 힘
17 dawn | 좋은 표징 하나를 바라는 눈
@87
1 day breeze:.25 | 거룩한 산에 놓인 터
2 gold | 사랑하시는 시온의 문들
4 gold heaven:.25 | “이 사람이 거기서 태어났다”
5 day people:.25 | 시온에서 태어난 이 사람 저 사람
6 lamp | 민족들을 적으시는 책
7 day feast:.35 river:.2 | 노래와 춤, 솟는 모든 샘
@88
1 night | 낮에도 밤에도 부르짖는 소리
3 dark | 재난으로 가득 찬 영혼
4 dark | 구덩이로 내려가는 힘 빠진 몸
6 dark | 가장 깊고 어두운 곳
7 dark surf:.3 | 짓누르는 모든 파도
8 dark | 갇혀서 나갈 수 없는 방
9 dusk | 흐려진 눈으로 펼친 두 손
10 dark | 대답 없는 물음들
13 predawn | 아침이면 이르는 기도
14 dusk | 숨기신 얼굴
15 dark | 어려서부터 겪은 괴로움
17 dark flood:.25 | 온종일 에워싸는 물
18 dark | 저를 아는 것은 어둠뿐
@89
1 gold | 대대로 알릴 성실하심
2 gold heaven:.2 | 하늘에 굳게 세워진 사랑
3 gold heaven:.3 | 다윗에게 하신 맹세
5 night heaven:.25 | 하늘의 모임이 부르는 찬양
8 gold | 둘러싸고 있는 성실하심
9 water surf:.45 | 날뛰다 잠드는 바다
11 day breeze:.25 | 하늘도 땅도 주님의 것
12 day wind:.25 birds:.2 | 노래하는 다볼산과 헤르몬산
14 gold | 왕좌를 받치는 의와 공정
15 day crowd:.3 | 얼굴빛 안에서 걷는 백성
17 gold | 높이 들린 뿔과 방패
19 gold heaven:.3 | 환상 가운데 하신 말씀
20 gold | 다윗의 머리에 부은 기름
22 day | 원수가 누르지 못하는 어깨
25 water surf:.3 | 바다 위에 얹은 손
26 lamp | “주님은 저의 아버지”
27 gold | 땅의 왕들 가운데 맏아들
30 dusk | 버려진 율법과 막대기
33 gold | 거두지 않는 사랑
35 gold | 거룩함을 두고 하신 맹세
36 sun | 해처럼 이어지는 왕좌
37 night night:.25 | 구름 위의 성실한 달
38 dusk | 땅에 던져진 왕관
40 dusk wind:.3 | 허물어진 울타리와 요새
42 dusk people:.2 | 기뻐하는 원수들
44 dusk | 땅에 내던져진 왕좌
46 night | 다시 묻는 “언제까지”
47 dusk | 짧고 허무한 삶
49 dusk | 그 옛날의 사랑을 찾는 물음
50 dusk people:.15 | 품에 안은 많은 비웃음
52 gold | 그래도 드리는 “아멘, 아멘”
! 9 | 잠재우십니다 | =hush 0
! 15 | 기쁨의 함성을 | cheer -14
! 20 | 기름을 그에게 | pour -14
! 39 | 왕관을 | coin1 -13
'''
def read(T):  # 줄글 → S[편] = [(절, 빛, 이어지는 소리, 감각 한 줄)…], C[편] = [(절, 낱말, 소리, 크기 dB)…]
    S, C, n = {}, {}, 0
    for x in T.strip().split('\n'):
        if x[0] == '@': n = int(x[1:]); S[n], C[n] = [], []; continue
        a = [q.strip() for q in x.lstrip('! ').split('|')]
        if x[0] == '!': k, g = a[2].split(); C[n].append((f'{n}:{a[0]}', a[1], k, int(g)))
        else: v, l, *b = a[0].split(); S[n].append((f'{n}:{v}', l, ' '.join(b), a[1]))
    return S, C
S, C = read(T)
