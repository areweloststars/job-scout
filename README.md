# 성경 66권, 그림과 함께 하루 한 장

성경 66권 1,189장을 요점과 쉬운 번역, 옛 그림으로 읽는 무료 웹앱이에요. 로그인도 결제도 없어요.

**여기서 열어요: https://areweloststars.github.io/job-scout/**

- 장마다 요점을 그림과 함께 따라가고, ‘본문 펼치기’로 쉬운 번역을 직접 읽어요.
- 휴대폰이나 컴퓨터에 들어 있는 한국어 목소리로 들어요. 읽는 줄에 밑줄이 그어져요.
- 읽던 자리를 기억했다가 다시 열면 그 자리부터 보여 줘요(이 기기에만 남아요).
- 휴대폰의 홈 화면에 앱처럼 둘 수 있고, 한 번 연 책은 인터넷이 없어도 읽어요.
- 궁금한 구절을 누르면 질문과 성경 본문을 함께 복사해 줘요. 쓰시는 AI에 붙여 넣으면 돼요. Claude 아티팩트로 열었을 때는 그 자리에서 답해요.
- 주소 끝에 `#mat5`, `#psa23`, `#rom8`처럼 책과 장을 붙이면 그 장이 바로 열려요.

## 출처와 이용 조건

- 성경 인용: 개역한글판(대한성서공회, 1961, 보호기간 만료)
- 쉬운 번역: 이 저장소가 히브리어·아람어·헬라어 원문에서 옮긴 것이고, 공식 번역이 아니에요.
- 신약 원문: SBLGNT. Copyright 2010 Society of Biblical Literature and Logos Bible Software, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), https://sblgnt.com
- 구약 원문: Westminster Leningrad Codex(퍼블릭 도메인, [Open Scriptures](https://github.com/openscriptures/morphhb))
- 킹제임스 성경(1769), 헬라어 공인본문(eBible.org): 퍼블릭 도메인
- `data/ref/notes-*.js`: Tyndale Open Study Notes. Copyright 2022 Tyndale House Publishers, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), https://tyndaleopenresources.com
- 그림: 퍼블릭 도메인이나 CC0. 한 점씩의 출처는 앱 맨 아래 ‘그 밖의 그림 출처’에 있어요.
- 배경 소리: 직접 만들었거나, 미국 국립공원청과 freesound의 CC0 녹음을 다듬은 것

## 만드는 법

빌드 도구 없이 `index.html`, `data/`, `images/`, `sound/`, `icons/`, `sw.js`, `manifest.webmanifest`만으로 움직여요. GitHub Pages(Settings → Pages, 기본 가지의 `/ (root)`)로 그대로 올라가요.

- `content/{책}/`: 장마다의 글(파이썬). `python3 tools/gospels/build.py`가 `data/`를 만들어요.
- `tools/gospels/template.html`: 화면 전체. `python3 tools/gospels/assemble.py`가 저장소의 `index.html`(무료 사이트)과 `sw.js`를 만들고, 경로를 주면 Claude 아티팩트용 파일도 만들어요. 둘의 차이는 `SITE` 하나와 머리의 꼬리표뿐이에요.
- `tools/voice/check/`: 화면 시험. 무료 사이트는 `site.js`, `ask0.js`, `phone.js`(`SITE=1`)로 살펴요.

작업 계획과 기록은 `docs/PLAN-gospels.md`에 있어요.
