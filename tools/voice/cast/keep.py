# 목소리는 그대로 두고 마음만 바꾼다: 화자 벡터(본보기 소리에서 잰 것)를 CustomVoice 모델의 화자 자리에 넣고, 마음은 글로 적은 지시로 준다(Qwen3-TTS CustomVoice, Apache 2.0)
#   keep([(이름, 글, (지시, 화자 벡터))], 씨앗, 폴더) → 폴더/이름.npy(부호)
from voices import *
class Keep(TTS):
    def prompt(s,text,spk,lang,z):
        t=s.t; ins,xv=z; ids=s.tok(f'<|im_start|>assistant\n{text}<|im_end|>\n<|im_start|>assistant\n',return_tensors='pt').input_ids[0]; P=[]
        if ins: P.append(s.text(s.tok(f'<|im_start|>user\n{ins}<|im_end|>\n',return_tensors='pt').input_ids[0]))
        a=torch.cat((s.E0[torch.tensor([t['codec_think_id'],t['codec_think_bos_id'],t['codec_language_id'][lang],t['codec_think_eos_id']])],xv.bfloat16()[None],s.E0[torch.tensor([t['codec_pad_id']])]))
        P+=[s.text(ids[:3]),torch.cat((s.pad.expand(len(a)-1,-1),s.bos[None]))+a,torch.cat((s.text(ids[3:-5]),s.eos[None]))+s.E0[t['codec_pad_id']],(s.pad+s.E0[t['codec_bos_id']])[None]]; return torch.cat(P)
HZJ={'call':125,'rebuke':150,'cmd':165,'cry':150,'firm':114,'teach':102,'calm':100,'warm':95,'grave':96,'sad':93,'ang':96,'soft':90,'solemn':96}  # 예수님의 마음마다의 높이(Hz). 힘 있는 말도 새되지 않게
def save(m,J,out):
    os.makedirs(out,exist_ok=True); J=sorted((j for j in J if not os.path.exists(f'{out}/{j[0]}.npy')),key=lambda j:-len(j[1])); n=[0,0]
    if not J: return
    def on(k,c,ok): np.save(f'{out}/{k}.npy',c.numpy().astype('int16')); n[0]+=1; n[1]+=not ok
    t,d=m.many(J,on=on,maxr=6); print(f'{out} 만듦 {n[0]}개 {d:.0f}초 분량 / {t:.0f}초, 안 끝난 것 {n[1]}',flush=True)
def jobs(b,V,sd,k):  # 한 책에서 본목소리가 있는 사람들의 대사
    import parts as P; from anchor import key; C=P.cast(b)
    return [(f"{p['id']}.k{sd}-{i}",p['txt'],(desc(C.WHO[p['who']],C.MIND[p['mind']]),V[key(p['who'])])) for n in range(1,P.NCH[b]+1) for p in P.parts(b,n) if key(p['who']) in V for i in range(k)]
if __name__=='__main__':  # python keep.py make 씨앗 몇개 jes|책…   python keep.py jespick
    A=sys.argv[1:]; sys.argv=['x','mrk','0']; import jesus as Q
    if A[0]=='make':
        sd,k=int(A[1]),int(A[2]); S=json.load(open('cast/voices3.json')); jv=torch.from_numpy(np.asarray(xvec_many([librosa.load('cast/jes1/b0.wav',sr=24000)[0]],unit=False)[0])).float()
        m=Keep(MD+'CustomVoice',B=32,T=700,seed=sd); from pool import vectors; V=vectors(sorted(set(S.values())),m.E0,json.load(open(MD+'CustomVoice/config.json'))['talker_config']['spk_id']); V={w:V[c] for w,c in S.items()}
        for b in A[3:]: save(m,[(f'{e}.{sd}-{i}',Q.REF[e],(desc(Q.C.WHO['jes'],Q.MIND[e]),jv)) for e in Q.REF for i in range(2*k)],'cast/jes3') if b=='jes' else save(m,jobs(b,V,sd,k),'cast/ln')
    elif A[0]=='long':  # python keep.py long 92 몇개 토막… : 긴 대사는 자리(T)를 늘려 끝까지 읽게 한다
        S=json.load(open('cast/voices3.json')); m=Keep(MD+'CustomVoice',B=8,T=1300,seed=int(A[1])); from pool import vectors; V=vectors(sorted(set(S.values())),m.E0,json.load(open(MD+'CustomVoice/config.json'))['talker_config']['spk_id']); V={w:V[c] for w,c in S.items()}
        for b in sorted({a[:3] for a in A[3:]}): save(m,[j for j in jobs(b,V,int(A[1]),int(A[2])) if j[0].split('.')[0] in A[3:]],'cast/ln')
    elif A[0]=='try':  # python keep.py try 씨앗 책 사람=이름,이름… : 높이가 어긋난 사람의 본목소리를 후보들로 짧게 만들어 보고 바꾼 뒤, 그 책의 대사를 다시 만든다
        import parts as P; from anchor import key,want; from sv import vecs; sd,b=int(A[1]),A[2]; S=json.load(open('cast/voices3.json')); m=Keep(MD+'CustomVoice',B=32,T=700,seed=sd); J=[]; U={}; u=lambda v:v/np.linalg.norm(v); HOT={'wow','order','scream','shout','vow','sneer','rage','angry','mock','protest','joy','panic'}
        for a in A[3:]:
            w,c=a.split('='); L={}; C=P.cast(b)
            for n in range(1,P.NCH[b]+1):
                for p in P.parts(b,n):
                    if key(p['who'])==w and 6<=P.syl(p['txt'])<=40: L.setdefault(p['mind'],p)
            U[w]=(want(C.WHO[p_['who']]) if (p_:=next(iter(L.values()))) else 0,c.split(',')); wv=wavs('cast/an',U[w][1]); X=xvec_many(list(wv.values()),unit=False)
            for n,x in zip(wv,X): J+=[(f"{n}.{p['id']}-{i}",p['txt'],(desc(C.WHO[p['who']],C.MIND[p['mind']]),torch.from_numpy(np.asarray(x)).float())) for p in list(L.values())[:4] for i in range(2)]
        save(m,J,'cast/try'); O=vecs('cast/try',[j[0] for j in J]); Z=wavs('cast/try',[j[0] for j in J]); F=feats(Z,{j[0]:j[1] for j in J},asr=False,quick=True); mind={p['id']:p['mind'] for n in range(1,P.NCH[b]+1) for p in P.parts(b,n)}; z=np.load('cast/sv.npz'); who={p['id']:key(p['who']) for n in range(1,P.NCH[b]+1) for p in P.parts(b,n)}; cen={'jes':u(np.mean([z[k] for k in z.files if k.startswith('jes3/')],0))}
        for k in z.files:
            if '.k81-' in k and who.get(k.split('.')[0]) not in (None,*U): cen.setdefault('_'+who[k.split('.')[0]],[]).append(z[k])
        cen={k.strip('_'):v if k=='jes' else u(np.mean(v,0)) for k,v in cen.items()}
        for w,(hz,c) in U.items():
            best=None
            for n in c:
                g=[j[0] for j in J if j[0].startswith(n+'.')]; q=[k for k in g if mind[k[len(n)+1:].split('-')[0] if k[len(n)+1:] in mind else k[len(n)+1:].rsplit('-',1)[0]] not in HOT] or g; h=float(np.median([F[k]['hz'] for k in q])); Y=np.array([O[k] for k in g]); G=Y@Y.T; own=float((G.sum()-len(g))/(len(g)*(len(g)-1))); v=u(Y.mean(0)); far=sorted(((float(v@x),o) for o,x in cen.items() if o in ('jes','pet','isa','mai','ang','adr','bli')),reverse=True)[:2]; s=.6*own-.07*max(0,abs(12*np.log2(h/hz))-2)-1.1*max(0,far[0][0]-.35)
                print(f'{w} {n} 높이 {h:.0f}({hz}) 저희끼리 {own:.2f} 닮은 이',' '.join(f'{o} {x:.2f}' for x,o in far),f'점수 {s:.2f}'); best=max(best or (-9,''),(s,n))
            S[w]=best[1]; print(w,'→',best[1],flush=True)
        json.dump(S,open('cast/voices3.json','w'),indent=0); os.makedirs('cast/old_ln',exist_ok=True)
        for f in os.listdir('cast/ln'):
            if '.k' in f and who.get(f.split('.')[0]) in U: os.rename('cast/ln/'+f,'cast/old_ln/'+f)
        w=wavs('cast/an',[S[k] for k in U]); X=xvec_many([w[S[k]] for k in U],unit=False); save(m,jobs(b,{k:torch.from_numpy(np.asarray(x)).float() for k,x in zip(U,X)},sd,6),'cast/ln')
    else:  # 예수님의 마음마다의 본보기: 본목소리와, 그리고 서로 닮은 것으로
        from sv import vecs,emb; N={e:sorted(f[:-4] for f in os.listdir('cast/jes3') if f.endswith('.npy') and f.startswith(e+'.')) for e in Q.REF}; al=[n for v in N.values() for n in v]; Z=wavs('cast/jes3',al); F=feats(Z,{n:Q.REF[n.split('.')[0]] for n in al}); X=vecs('cast/jes3',al); a=emb(librosa.load('cast/jes1/b0.wav',sr=24000)[0]); syl=lambda s: len(re.findall('[가-힣]',s))
        q=lambda e,n: .2*F[n]['mos']-4*F[n]['err']-.4*max(0,F[n]['run']-2)-odd(Z[n],syl(Q.REF[e]))-.07*max(0,abs(12*np.log2(F[n]['hz']/HZJ[e]))-1.5)+1.2*float(X[n]@a)-.5*(F[n]['sec']<4)
        S={e:max(v,key=lambda n: q(e,n)) for e,v in N.items()}
        for _ in range(12):
            for e in S: c=np.mean([X[S[u]] for u in S if u!=e],0); S[e]=max(N[e],key=lambda n: q(e,n)+1.6*float(X[n]@c))
        json.dump(S,open('cast/jes-ref3.json','w'),indent=0); Y=np.array([X[n] for n in S.values()]); G=Y@Y.T
        for i,(e,n) in enumerate(S.items()): o=F[n]; print(f"{e:7} {n:11} 본목소리와 {float(X[n]@a):.2f} 다른 마음과 {(G[i].sum()-1)/(len(S)-1):.2f} (가장 먼 {min(G[i]):.2f}) 높이 {o['hz']:.0f} 폭 {o['st']:.1f} 크기 {o['db']:.0f} 자연 {o['mos']:.1f} 어긋남 {o['err']:.2f} {o['sec']:.1f}초")
        print('모두끼리',round(float(G[np.triu_indices(len(S),1)].mean()),2))
