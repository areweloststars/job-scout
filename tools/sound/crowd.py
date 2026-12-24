# 무리의 소리에 쓸 외침과 울음을 목소리 설계로 만든다(실제 사람의 목소리를 흉내 내지 않는다): python crowd.py 씨앗 → crowd/이름.npy → wav
import sys,os,numpy as np,torch,soundfile as sf; sys.path[:0]=['.']
from design import *
seed=int(sys.argv[1]); torch.set_num_threads(4)
W='{}. 초상집에서 가슴을 치며 목 놓아 통곡한다. 울음이 터져 말이 되지 않고, 길게 늘어지며 떨리고 흐느낀다. 매우 슬프고 격한 울음소리.'
A='{}. 많은 사람들 사이에서 두 팔을 들고 기뻐 외친다. 목청껏 크고 길게, 환호하는 목소리.'
B='{}. 성난 군중 속에서 주먹을 들고 고함친다. 분노에 차서 목이 쉬도록 거칠게 외치는 목소리.'
H='{}. 혼자 산속에서 짐승처럼 길게 울부짖는다. 고통에 찬 거칠고 쉰 목소리로, 말없이 길게 끄는 비명.'
P=['40대 여성, 굵은 목소리','60대 여성, 쉰 목소리','20대 여성, 가는 목소리','50대 남성, 낮은 목소리','30대 남성, 보통 높이의 목소리','70대 남성, 거친 목소리']
J=[]
for i,p in enumerate(P):
    J+= [(f'wail{i}',['아이고오, 아이고오, 어흐흑, 아이고오…','아이고, 어떡해, 어떡해, 아이고오, 흐흑…','어흐흑, 아아, 아이고오, 흐으윽…'][i%3],W.format(p)),(f'hos{i}','호산나! 호산나! 호산나아!',A.format(p)),(f'nail{i}','십자가에 못 박으시오! 못 박으시오! 십자가에 못 박으시오!',B.format(p))]
for i,p in enumerate(P[3:5]): J.append((f'howl{i}','으아아아아아악! 아아아아아! 으아아아아!',H.format(p)))
J=[(f'{n}.{seed}',t,d) for n,t,d in J]
m=Design('models/Qwen3-TTS-12Hz-1.7B-VoiceDesign',B=len(J),T=300,seed=seed); C={}
m.many(J,on=lambda n,c,ok:(C.update({n:c.numpy()}),print(n,round(len(c)*.08,1),'초','' if ok else '안 끝남',flush=True)),maxr=8); del m
from dec import load; from fdec import Dec
f=Dec(load().decoder)
with torch.inference_mode():
    for n,c in C.items(): sf.write(f'crowd/{n}.wav',f(torch.from_numpy(c.astype('int64')).T[None])[0].numpy(),24000)
print('끝')
