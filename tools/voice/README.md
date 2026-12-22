# 복음서 읽어 주는 목소리 만들기

사복음서의 쉬운 번역(content/책/chNN.py의 TX)을 Qwen3-TTS의 ‘소희’ 목소리로 읽은 MP3와, 노랫말처럼 볼 줄·어절 시각을 만듭니다. GPU 없이 CPU 네 개로 돌립니다(소리 1시간에 25분쯤).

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
| mix.py | 묶음을 장으로 잇기 → voice/책-장.mp3(24 kHz 48 kbps), tl/책.json. `PAGE`에 든 책(본문 안에서 듣는 책: 마가복음)은 절 차례가 아니라 화면에 놓인 요점 차례로 잇는다 |
| pack.py | 고른 소리 부호를 codes/책.npz로 묶기, 풀기 |
| one.sh, all.sh | 한 책(만들기→확인→다시), 여러 책 차례로 |

준비: 이 폴더를 저장소 밖의 작업 폴더로 복사하고, 그 안에 venv를 만들어 torch 2.x(cpu), transformers 4.57.3, qwen-tts 0.1.1, qwen-asr 0.0.6, librosa, soynlp를 넣고, 모델 셋을 models/ 아래에 받습니다. ffmpeg가 있어야 합니다.

    ./all.sh mrk mat luk jhn      # 만들기부터 MP3까지
    python pack.py mrk            # 소리 부호를 저장소에
    cp tl/mrk.json 저장소/content/mrk/voice.json   # 빌드하면 data/mrk/voice.js와 듣기 단추가 생긴다

번역을 고친 절이 있으면 그 묶음만 다시 만들면 됩니다: `pack.py 책 풀기`로 부호를 풀고, 그 묶음의 codes 파일을 지운 뒤 one.sh부터 돌립니다.
MP3는 크기가 커서(네 권 235 MB쯤) 저장소에 두지 않고 아티팩트의 voice/책-장.mp3로만 올립니다. 부호(네 권 11 MB쯤)가 있으면 언제든 다시 풀 수 있습니다.
