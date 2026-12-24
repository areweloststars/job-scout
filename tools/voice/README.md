# 복음서 읽어 주는 목소리 만들기

사복음서와 로마서의 쉬운 번역(content/책/chNN.py의 TX)을 Qwen3-TTS의 ‘소희’ 목소리로 읽은 MP3와, 노랫말처럼 볼 줄·어절 시각을 만듭니다. GPU 없이 CPU 네 개로 돌립니다(소리 1시간에 25분쯤).

- 목소리: [Qwen3-TTS-12Hz-1.7B-CustomVoice](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice)(Apache 2.0), 화자 sohee, 말씨 지시는 gen.py의 INS
- 확인: Qwen3-ASR-0.6B로 받아쓰고 발음으로 견주어, 빠뜨리거나 어긋난 묶음만 두 번까지 다시 만듭니다
- 시각: Qwen3-ForcedAligner-0.6B로 어절마다 시작과 끝

| 파일 | 하는 일 |
| --- | --- |
| units.py | 읽을 글 다듬기(괄호가 있는 절은 FIX에 하나씩), 두세 절씩 묶기, 요점이 바뀌는 곳에서 끊기 |
| fast.py, gen.py | 여러 묶음을 한꺼번에 만들기 → codes/이름.시도.npy |
| fdec.py, dec.py, post.py | 소리로 풀기, 받아쓰기, 견주기 → wav, res, bad/책.json(다시 만들 것), bad/책-best.json |
| align.py | 어절 시각 → al/이름.json |
| fit.py | 어절 시각을 실제로 소리가 난 곳에 맞추고(동적 계획법), 긴 쉼 한가운데의 숨소리·잡음을 지우기. mix.py가 부른다 |
| mix.py | 묶음을 장으로 잇기 → voice/책-장.mp3(24 kHz 48 kbps, `RATE`에 적은 로마서는 32 kbps), tl/책.json. `PAGE`에 든 책(본문 안에서 듣는 책: 마가·요한복음, 로마서)은 절 차례가 아니라 화면에 놓인 요점 차례로 잇는다 |
| pack.py | 고른 소리 부호를 codes/책.npz로 묶기, 풀기 |
| one.sh, all.sh | 한 책(만들기→확인→다시), 여러 책 차례로 |

준비: 이 폴더를 저장소 밖의 작업 폴더로 복사하고, 그 안에 venv를 만들어 torch 2.x(cpu), transformers 4.57.3, qwen-tts 0.1.1, qwen-asr 0.0.6, librosa, soynlp를 넣고, 모델 셋을 models/ 아래에 받습니다. ffmpeg가 있어야 합니다.

    ./all.sh mrk mat luk jhn rom  # 만들기부터 MP3까지
    python pack.py mrk            # 소리 부호를 저장소에
    cp tl/mrk.json 저장소/content/mrk/voice.json   # 빌드하면 data/mrk/voice.js와 듣기 단추가 생긴다

번역을 고친 절이 있으면 그 묶음만 다시 만들면 됩니다: `pack.py 책 풀기`로 부호를 풀고, 그 묶음의 codes 파일을 지운 뒤 one.sh부터 돌립니다.
MP3는 크기가 커서(네 권 235 MB쯤) 저장소에 두지 않고 아티팩트의 voice/책-장.mp3로만 올립니다. 부호(네 권 11 MB쯤)가 있으면 언제든 다시 풀 수 있습니다.

## 목소리 고르기 (pick/, 12/23)

소희가 너무 젊게 들린다는 말씀에 따라 다른 목소리 여섯을 만들어 견주는 화면(https://claude.ai/artifact/CfNUh7JcfPd4CMdYfow4eU)입니다. 고르신 ‘다’와 비슷한 다섯(다1–다5), 다시 고르신 ‘다1’과 비슷한 넷(다6–다9)과 같은 목소리를 빠른 모델로 읽힌 새 다1, 클로드가 그 자리에서 읽는 목소리를 차례로 더했습니다. 읽는 곳은 앱과 같이 손으로 긋는 듯한 밑줄(`tools/gospels/pen.js`: 색연필·연필·펜)로 보여 주고, 앞서는 때는 0.55초에서 0.75초까지 여섯 가지로 바꿔 볼 수 있습니다. 처음 값은 사용자가 고른 클로드 ‘또렷함’·연필·0.6초입니다. 앱에서는 마가복음을 클로드와 소희 가운데 골라 들을 수 있습니다(소리 파일은 소희 그대로).

| 파일 | 하는 일 |
| --- | --- |
| pick/voices.json, pick/ref/ | 목소리마다 모델·설명·씨앗·읽는 방식, 그리고 VoxCPM2로 새로 만든 목소리들의 본보기(이 소리가 있어야 같은 목소리로 다시 읽힌다) |
| pick/vox.py | VoxCPM2로 목소리를 새로 만들거나, 정한 목소리로 글을 읽기(같은 씨앗이면 똑같은 소리가 나온다). 소리 1초에 5초쯤 걸린다 |
| pick/clone.py | Qwen3-TTS Base로 본보기 목소리를 따라 읽히기(새 다1). 소리 1초에 0.85초쯤 걸리고 더 매끄럽지만, 본보기보다 젊게 들려서 한 단계 낮은 본보기(d2)를 쓴다 |
| pick/build.py, pick/src.html, pick/four.json, pick/try.js | 조각 소리를 잇고(쉼의 숨소리 9 dB 줄이기, 빠르기 맞추기, 앱과 같은 다듬기, 크기 −17.5 LUFS) 어절 시각을 재서 화면을 만들기 |

- 빠르기는 `atempo`로 늦춘다. `rubberband`는 자연스러움 점수가 3.3에서 1.8로 떨어졌다.
- Supertonic 3(마·바)는 PyPI의 supertonic 1.3.1로 문장마다 `synthesize(글, voice_style=…, lang='ko', speed=.9, total_steps=16)`.
- 다1·다2는 다의 본보기를, 다4–다9는 새로 만든 소리를 조금 낮춘 것이 본보기다(`asetrate`로 낮추고 `atempo`로 늦춤, 값은 voices.json의 how). 본보기를 낮추면 이어 읽는 목소리도 낮아지고 나이 들게 들린다. 다3은 라의 본보기에 이어 읽되 목소리는 다의 본보기를 쓴다(voices.json의 prompt, timbre).
- 끝 낱말이 잘리는 목소리는 뒤에 문장을 하나 붙여 읽히고 `pick/tail.py`로 잘라 낸다.
- 앞섬(lead)은 듣는 도중에 부드럽게 바뀌고 뒤로 가지 않는다.
- 클로드 목소리는 소리 파일이 아니라 아티팩트의 `tts` 기능(`claude.use("tts")`)이다. 화면은 소리를 받지 못하고 ‘몇째 문장을 몇 ms째 읽는 중’만 안다. 그래서 어절의 때는 다1의 때를 늘이거나 줄여 어림하고, 문장을 하나 마칠 때마다 빠르기를 고친다. 여성으로 알려진 Rounded·Glassy·Airy만 이름을 대서 쓴다(대지 않으면 남성으로 알려진 Buttery로 읽을 수 있다).
- 시험: `node tools/voice/pick/try.js 폴더 [그림 둘 폴더]`(폴더에 index.html과 mp3). 실제로 틀어 목소리를 바꿔 가며 보고, 클로드 목소리는 흉내 낸 것으로 앞섬·멈춤·이어 듣기·거절을 본다.

## 본문 안에서 듣기 시험(`check/`)

`node tools/voice/check/lines.js 1 2 3`(마디마다 그려진 밑줄이 읽는 글과 같은지, 줄에 구멍이나 끊긴 곳이 없는지), `run.js phone 1 4 24 crayon|pencil|nib [night] [1.4] [600]`(실제로 틀어 빠르기·끊김·앞섬·화면 옮김 재기. 뒤의 셋은 밤 화면, 듣는 빠르기, 앞섬 ms), `panel.js`(표시 고르기), `quick.js`(옮기는 가운데 다른 곳을 누르기), `live.js flow|odd|looks`(클로드 목소리로 듣기. 흉내 낸 `tts`로 밑줄의 앞섬, 멈춤·옮기기·목소리 바꾸기·거절, 판의 모습). Playwright가 있어야 하고, 저장소의 index.html과 `voice/책-장.mp3`를 쓴다. 책은 환경 변수로 고른다: `BOOK=jhn node tools/voice/check/lines.js 1 2 3`(mrk 처음 값, jhn, rom). 목소리를 새로 만들거나 책을 더하면 `lines.js`를 모든 장에 돌린다.

모든 책을 본문 안에서 듣는다. 소희의 소리가 없는 책은 template.html의 `reckon`이 화면의 본문에서 시각을 셈하므로 따로 할 일이 없다(`plan.js [책…]`로 모든 장의 글·자리·때를 살핀다). 다른 책에 소희의 소리를 더하려면 `units.py`의 `NCH`·`BN`과 `mix.py`의 `PAGE`에 책을 넣고, 소리와 시각표를 만들어 `content/책/voice.json`에 둔 뒤 빌드한다. 앱 한 버전의 파일은 모두 256 MiB까지라서 소리를 더하기 전에 남은 자리를 본다(`mix.py`의 `RATE`로 줄일 수 있다). 시험은 `BOOK=rom`처럼 책을 정해 돌린다.
