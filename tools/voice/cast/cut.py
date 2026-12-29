# 길이 한계에서 잘려 끝까지 못 읽은 소리 찾기(keep.py로 만든 것). 모델의 자리(T)에서 글과 지시가 쓰고 남은 만큼만 말할 수 있어서, 긴 대사는 끝이 잘린다(누가 1장 마리아의 노래: 여섯 번 모두 35.0초에서 잘렸다)
#   capped(책) → {소리 이름}   python cut.py 책… : 잘린 것과, 고른 것 가운데 잘린 것
import sys,os,json,re,numpy as np
if __name__=='__main__': A=sys.argv[1:]; sys.argv=['x',A[0],'0']
sys.path[:0]=['/home/user/job-scout/tools/voice/cast','/home/user/job-scout/content']
def capped(b,T=700,TL=1300):
    from voices import MD,desc; import parts as P; from anchor import key; from transformers import AutoTokenizer
    tk=AutoTokenizer.from_pretrained(MD+'CustomVoice'); f=lambda s: len(tk(s).input_ids); V=json.load(open('cast/voices3.json')); C=P.cast(b); R=set(); L={}
    for x in os.listdir('cast/ln'):
        m=re.match(r'(.+)\.(k\d+)-\d+\.npy$',x)
        if m: L.setdefault(m[1],[]).append(x[:-4])
    for n in range(1,P.NCH[b]+1):
        for p in P.parts(b,n):
            if key(p['who']) not in V or p['id'] not in L: continue
            m=f(f"<|im_start|>user\n{desc(C.WHO[p['who']],C.MIND[p['mind']])}<|im_end|>\n")+f(f"<|im_start|>assistant\n{p['txt']}<|im_end|>\n<|im_start|>assistant\n")+3
            for x in L[p['id']]:
                if np.load(f'cast/ln/{x}.npy',mmap_mode='r').shape[0]>=min((TL if '.kL' in x or '.k92-' in x else T)-m-2,6*len(p['txt'])+40): R.add(x)
    return R
if __name__=='__main__':
    for b in A: c=capped(b); S=set(json.load(open(f'cast/lines-{b}.json')).values()); print(b,'잘린 것',len(c),sorted(c)[:30],'고른 것 가운데 잘린 것',sorted(c&S))
