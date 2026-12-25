# 예수님의 목소리: 고른 본보기(ref/jes-calm)와 닮은 목소리로 마음마다의 본보기를 여럿 만들어 견준다.  python jesus.py 씨앗 몇개 → cast/jes2/마음.번호.wav, cast/jes2.json
import sys; sys.path[:0]=['.','/home/user/job-scout/tools/voice/cast','/home/user/job-scout/content/mrk']
from voices import *; import cast as C
REF={ # 본보기로 읽을 글(마음이 드러나게)
 'calm':'너희는 따로 한적한 곳으로 가서 잠깐 쉬어라. 길에서 무엇을 두고 이야기했느냐? 나에게도 말해 보아라.',
 'teach':'하나님 나라는 이와 같다. 어떤 사람이 땅에 씨를 뿌려 놓으면, 밤낮 자고 일어나는 사이에 씨는 싹이 터서 자라난다.',
 'warm':'딸아, 이제 두려워하지 마라. 네 믿음이 너를 구원하였다. 평안히 가거라. 내가 너와 함께 있다.',
 'call':'때가 찼다. 하나님 나라가 가까이 왔다. 나를 따라오너라. 내가 너희와 함께하겠다.',
 'firm':'무엇이 옳은지 너희가 스스로 말해 보아라. 나는 의인을 부르러 온 것이 아니라 죄인을 부르러 왔다.',
 'rebuke':'너희 위선자들아! 입술로는 하나님을 공경하지만 마음은 멀리 떠나 있구나! 너희는 하나님의 계명을 저버렸다!',
 'grave':'너희는 조심하여라. 그날에는 큰 환난이 있을 것이다. 깨어 있어라. 그때가 언제인지 아무도 모른다.',
 'sad':'시몬아, 자고 있느냐? 한 시간도 나와 함께 깨어 있을 수 없느냐? 아직도 깨닫지 못하느냐?',
 'ang':'내 마음이 너무 괴로워서 죽을 것만 같다. 아버지, 이 잔을 저에게서 거두어 주십시오.',
 'soft':'얘야, 이제 일어나거라. 아무것도 무서워하지 마라. 내가 여기 있다. 자, 내 손을 잡아라.',
 'solemn':'받아라. 이것은 너희를 위해 주는 내 몸이다. 너희는 이것을 먹으며 나를 기억하여라.',
 'cmd':'더러운 귀신아, 그 사람에게서 나오너라! 다시는 들어가지 마라! 입을 다물고 나오너라!',
 'cry':'엘로이, 엘로이, 레마 사박다니! 나의 하나님, 나의 하나님, 어찌하여 나를 버리셨습니까!'}
# 힘 있는 말도 낮고 위엄 있게. 크기를 ‘외침’으로 적으면 새된 소리(300 Hz 넘게)가 났다
MIND=C.MIND|{'call':('','Joyful conviction, hopeful, strong','A deep, warm, confident voice inviting listeners, dignified','Moderate, clear','Moderately loud, full'),
 'rebuke':('','Stern, grieved, controlled anger','Low, weighty rebuke with force held back, never shrill','Moderate, emphatic on key words','Strong, firm, not shouting'),
 'cmd':('','Absolute authority, fierce but controlled','A deep, low, thunderous command, short and final, chest voice','Slow, each word struck hard','Loud, low-pitched, resonant'),
 'cry':('','Agony, grief, utter abandonment','A deep, hoarse, broken cry with the last strength, in a low male chest voice','Slow, drawn out, broken','Loud, hoarse, low-pitched')}
if __name__=='__main__':
    sd,k=int(sys.argv[1]),int(sys.argv[2]); E=sys.argv[3:] or list(REF)
    J=[(f'{e}.{sd}-{i}',REF[e],desc(C.WHO['jes'],MIND[e])) for i in range(k) for e in E]; design(J,sd,'cast/jes2'); names=[j[0] for j in J]; T={j[0]:j[1] for j in J}
    ref=librosa.load('cast/jes1/b0.wav',sr=24000)[0]; O=feats(wavs('cast/jes2',names),T,ref); A=json.load(open('cast/jes2.json')) if os.path.exists('cast/jes2.json') else {}; A|=O; json.dump(A,open('cast/jes2.json','w'),ensure_ascii=False)
    for e in E:
        for n,o in sorted(((n,o) for n,o in A.items() if n.split('.')[0]==e),key=lambda x:-x[1]['sim'])[:5]: print(n,' '.join(f'{q} {o[q]:.2f}' for q in ('sim','mos','err','hz','st','sec','db')),flush=True)
