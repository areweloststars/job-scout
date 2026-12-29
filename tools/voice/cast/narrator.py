# 해설(새 다1)의 마음: 고른 본보기(pick/ref/d2.flac)에 이어 마음이 드러나는 글을 여러 번 읽히고, 높이·빠르기·크기가 그 마음에 맞고 목소리가 닮은 것을 본보기로 고른다.
#   python narrator.py 씨앗 몇개 [마음…] → cast/nar/마음.씨앗-번호.npy, cast/nar-moods.json · python narrator.py pick → cast/nar-ref.json {마음: 이름}
import sys; sys.path[:0]=['.','/home/user/job-scout/tools/voice/cast']
from voices import *; from say import NAR,refs
REF={ # 마음마다 읽을 글
 'tense':'그때 갑자기 큰 광풍이 일어나 물결이 배 안으로 들이쳤습니다! 배는 곧 물에 잠길 지경이 되었습니다. 제자들은 겁에 질려 소리쳤습니다!',
 'grave':'온 땅이 어둠에 덮였습니다. 예수님께서 큰 소리를 지르시고, 숨을 거두셨습니다. 여자들은 멀리서 그 모든 일을 지켜보고 있었습니다.',
 'warm':'예수님께서 아이의 손을 가만히 잡고 일으키셨습니다. 아이가 눈을 떴습니다. 어머니는 아이를 품에 꼭 안고 기쁨의 눈물을 흘렸습니다.',
 'bright':'마침내 아침 해가 떠올랐습니다! 그들은 크게 기뻐하며 달려가, 이 놀라운 소식을 모든 사람에게 전하였습니다. 온 마을이 기쁨으로 가득하였습니다!',
 'hush':'밤이 깊었습니다. 유다는 아무도 모르게 자리를 빠져나갔습니다. 어둠 속에서 횃불이 하나둘, 소리 없이 다가오고 있었습니다.'}
#        높이(반음)  빠르기  크기  억양 폭: 본보기의 보통 읽기와 견줘 바라는 쪽(+/-)과 무게
WANT={'tense':(+1,+1.2,+.8,+.5),'grave':(-1,-1.1,-.5,-.3),'warm':(-.2,-.5,-.7,+.2),'bright':(+1,+.3,+.6,+.9),'hush':(-.8,-.5,-1.2,-.4)}
if __name__=='__main__':
    os.makedirs('cast/nar',exist_ok=True); f='cast/nar-moods.json'; O=json.load(open(f)) if os.path.exists(f) else {}
    if sys.argv[1]!='pick':
        sd,k=int(sys.argv[1]),int(sys.argv[2]); E=sys.argv[3:] or list(REF); r=refs('nar')['']
        A=[(f'{e}.{sd}-{i}',REF[e],r) for e in E for i in range(k)]; J=sorted((j for j in A if not os.path.exists(f'cast/nar/{j[0]}.npy')),key=lambda j:-len(j[1]))
        if J: m=Clone(MD+'Base',B=min(28,len(J)),T=900,seed=sd); t,d=m.many(J,on=lambda n,c,ok:np.save(f'cast/nar/{n}.npy',c.numpy().astype('int16')),maxr=6,temp=1.0); print(f'{d:.0f}초 분량 / {t:.0f}초'); del m
        names=[j[0] for j in A if j[0] not in O]
        if names: O|=feats(wavs('cast/nar',names),{j[0]:j[1] for j in A if j[0] in names},librosa.load(NAR[0],sr=24000)[0]); json.dump(O,open(f,'w'),ensure_ascii=False)
    med={q:float(np.median([o[q] for o in O.values()])) for q in ('hz','sps','db','st')}; S={}
    for e,(a,b,c,d) in WANT.items():
        L=[(n,o) for n,o in O.items() if n.split('.')[0]==e]
        if not L: continue
        def sc(o): return a*12*np.log2(o['hz']/med['hz'])/1.5+b*(o['sps']-med['sps'])/.5+c*(o['db']-med['db'])/2+d*(o['st']-med['st'])/2+6*(min(o['sim'],.85)-.8)-8*max(0,o['err']-.02)+.5*(o['mos']-3)
        L=[x for x in L if x[1]['sim']>=.7 and x[1]['err']<=.08] or L; L.sort(key=lambda x:-sc(x[1])); S[e]=L[0][0]
        for n,o in L[:4]: print(n,f'{sc(o):.2f}',' '.join(f'{q} {o[q]:.2f}' for q in ('sim','mos','err','hz','st','sps','db')),flush=True)
    json.dump(S,open('cast/nar-ref.json','w'),indent=0); print(med,S)
