# Ap1Sb를 깃허브의 최신에 맞추는 도구

지메일 계정의 아티팩트(Ap1Sb)는 네이버 계정의 앱(6AVg)과 내용이 같고, 그림 저장소의 주소와 소희 소리의 파일, 클로드 목소리의 이름만 다릅니다. 저장소의 `data/`는 6AVg용이라 고치지 않고, 올릴 묶음을 따로 만듭니다.

작업 폴더를 `WORK`로 정하고, 저장소의 뿌리에서 돌립니다.

1. 최신을 합친다. `tools/gospels/template.html`의 `VOICE`는 사용자가 Ap1Sb에서 고른 것(지금 `airy`)을 지킨다.
2. 앱이 쓰는 그림(`data/`에 나오는 것) 가운데 Ap1Sb 저장소에 없는 것을 `upload_asset`으로 올린다(한 번에 25개. 많으면 워크플로로 나누고, 끝나면 sha256으로 빠진 것을 찾는다). `list_assets`(limit 5000)의 결과를 `WORK/assets.json`에 두고 `python3 tools/ap1sb/map.py`.
3. 소희 시각표를 `WORK/tl/책.json`에 둔다(바뀐 것이 없으면 올라가 있는 `data/책/voice.js`를 `read_file`로 받아 괄호 안의 JSON만 적는다). 소리는 바뀐 장만 `WORK/voice/책-장.mp3`에 두면 되고, 없는 장은 올라가 있는 것을 그대로 둔다. 제목만 바뀐 장은 `tools/voice/retitle.py gen` 뒤에 `splice.py`(소리 작업 폴더에서 돌린다).
4. 지금 올라가 있는 판의 `list_files`를 `live.py`로 `WORK/live.json`에 적고, `WORK=… python3 tools/ap1sb/stage.py` → `WORK/pub3`과 올릴 차례(`steps.json`). `WORK=… python3 tools/ap1sb/check.py`가 ‘모두 맞음’이어야 한다.
   - `stage.py`는 페이지의 `const HOME`에 이 앱의 주소를 넣는다(클로드 앱에서 클로드 목소리가 없을 때 ‘크롬에서 듣기’가 복사해 주는 주소). 저장소의 `template.html`에는 비어 있어야 한다.
   - ‘영화처럼’은 `tools/gospels/cast_assets-Ap1Sb.json`(cast_assets.json과 같은 모양, Ap1Sb 저장소의 주소)이 있을 때만 켜진다. 없으면 단추가 보이지 않게 뺀다.
5. `publish_files`로 차례대로 올린다(한 번에 올림과 지움을 합쳐 256개·64 MiB, 한 판에 511개·256 MiB까지). 권한이 늘었으면 먼저 `declare_capabilities`.
6. 다시 `list_files`를 받아 `live.py`로 견준다. 다른 것이 없어야 한다.
