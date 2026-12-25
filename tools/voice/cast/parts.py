# 배역표(content/책/cast.py)대로 한 장을 말하는 사람마다의 토막으로 나눈다. 차례는 화면에 놓인 요점 차례다.
#   python parts.py mrk → 장마다 토막 수와 글. 토막 = { id, who, mind, label, st: 요점의 차례(새 요점의 첫 토막이면), T: [(절, 화면의 어절 조각, 앞 조각과 한 어절인지)…], txt: 읽을 글 }
import re,sys,os,importlib.util
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..'); from units import R as ROOT,mod,clean,syl,BN,num,NCH
def cast(b):
    s=importlib.util.spec_from_file_location('c',f'{ROOT}/content/{b}/cast.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def moods(C):  # NAR: {장: '절 마음 절 마음…'} → (장, 절)의 해설자 마음
    N=getattr(C,'NAR',{}); T={c:[(int(a),'' if m=='-' else m) for a,m in zip(x.split()[::2],x.split()[1::2])] for c,x in N.items()}
    for c,x in T.items(): assert [a for a,_ in x]==sorted({a for a,_ in x}) and all(m in ('','tense','grave','warm','bright','hush') for _,m in x),(c,x)
    return lambda v: ([''] + [m for a,m in T.get(int(v.split(':')[0]),[]) if a<=int(v.split(':')[1])])[-1]
G=re.compile(r'\s*(?:(\d+):)?(\d+)(?:–(?:(\d+):)?(\d+))?\s*')
def verses(b,n):  # 화면 차례의 (절, 글, 요점의 차례 또는 0)
    M={n:mod(b,n)}; o=[]
    for k,p in enumerate(M[n].PTS,1):
        c=n; first=True
        for x in p['r'].split(','):
            g=G.fullmatch(x); c=int(g[1] or c); a=(c,int(g[2])); c=int(g[3] or c); z=(c,int(g[4] or g[2])); K=[]
            for q in range(a[0],z[0]+1):
                if q not in M: M[q]=mod(b,q)
                K+=[v for v in M[q].TX if a<=tuple(map(int,v.split(':')))<=z]
            for v in K: o.append((v,clean(b,v,M[int(v.split(':')[0])].TX[v]),k if first else 0)); first=False
    return o,M[n]
def read(s,T):  # 읽을 글
    x=''.join(('' if j else ' ')+w for _,w,j in T).strip(); x=re.sub('[“”]','',x)
    if s['who']!='nar': x=re.sub(r'^‘|’$','',x) if s['mind'] in ('thought','long') else x
    return x if re.search(r'[.?!…,][’]*$',x) else x+(',' if s['who']=='nar' else '.')
def parts(b,n,hi=150):
    C=cast(b); mood=moods(C); V,m=verses(b,n); it=iter(C.CAST[n]); S=[]; cur=None; who=('nar','','')
    def role(s):
        if s=='-': return ('nar',mood(v),'')
        a,_,l=s.partition('/'); w,e=a.split(); return (w,e,l or C.MIND[e][0])
    T=m.EP['title'].rstrip('.'); S.append({'who':'nar','mind':'','label':'','st':0,'T':[('0',w,False) for w in T.split()],'txt':f'{BN[b]} {num(n)} 장. {T}.','q':0}); q=0
    for v,t,st in V:
        if v in C.THINK: t=t.replace('‘','“',1); t=t[::-1].replace('’','”',1)[::-1]
        if st: cur=None
        if who[0]=='nar': who=('nar',mood(v),'')
        for w in t.split():
            for i,x in enumerate(x for x in re.split(r'(?=“)|(?<=”)(?=[가-힣])',w) if x):
                if x.startswith('“'): q+=1; who=role(C.THINK[v] if v in C.THINK else next(it)); cur=None
                y=x
                if v in C.THINK: y=x.replace('“','‘').replace('”','’')
                if cur is None or cur['who_']!=who: cur={'who_':who,'who':who[0],'mind':who[1],'label':who[2],'st':st,'T':[],'q':q}; S.append(cur); st=0
                cur['T'].append((v,y,i>0))
                if '”' in x: who=('nar',mood(v),''); cur=None
    assert next(it,None) is None,('배역이 남음',n)
    out=[]
    for s in S:  # 긴 토막은 문장 끝에서 나눈다
        if 'txt' in s: out.append(s); continue
        sen=[]; a=0; end=[i for i,(_,w,_) in enumerate(s['T']) if re.search(r'[.?!…][”’]*$',w)]+[len(s['T'])-1]; run=0
        for i,(v,w,_) in enumerate(s['T']):
            run+=syl(w)
            if i in end or w.endswith(',') and run>=70 and sum(syl(x[1]) for x in s['T'][a:next(e for e in end if e>=i)+1])>200: sen.append((a,i+1)); a=i+1; run=0  # 아주 긴 문장(예수님의 족보)은 쉼표에서
        n_=lambda a,z: sum(syl(w) for _,w,_ in s['T'][a:z]); g=[]; tot=n_(0,len(s['T'])); k=max(1,-(-tot//hi)); want=tot/k
        for a,z in sen:
            if g and n_(g[-1][0],a)+n_(a,z)/2<=want*1.02: g[-1][1]=z
            else: g.append([a,z])
        for j,(a,z) in enumerate(g):
            T=s['T'][a:z]; out.append({**{y:s[y] for y in ('who','mind','label','q')},'st':s['st'] if j==0 else 0,'T':T,'txt':read(s,T)})
    for i,s in enumerate(out): s['id']=f'{b}-{n:02d}-{i:03d}'
    for k,m in getattr(C,'FIX',{}).items():  # 토막 하나의 마음만 바꾼다. '장-토막': 마음, '장-토막@장:절': 그 절부터를 새 토막(번호 뒤에 b)으로 나누어 바꾼다. 다른 토막의 번호는 그대로다
        k,_,at=k.partition('@')
        if int(k[:2])!=n: continue
        i=next(i for i,s in enumerate(out) if s['id']==f'{b}-{k}'); s=out[i]; assert m in C.MIND or s['who']=='nar',(k,m)
        if at:
            j=next(j for j,(v,_,_) in enumerate(s['T']) if v==at); assert j and not s['T'][j][2] and re.search(r'[.?!…,][”’]*$',s['T'][j-1][1]),(k,at)
            T=s['T']; s['T']=T[:j]; s['txt']=read(s,T[:j]); s={**s,'id':s['id']+'b','mind':m,'st':0,'T':T[j:]}; s['txt']=read(s,T[j:]); out.insert(i+1,s)
        else: s['mind']='' if m=='-' else m
    return out
if __name__=='__main__':
    import collections; b=sys.argv[1]; Z=collections.Counter(); N=collections.Counter()
    for n in range(1,NCH[b]+1):
        P=parts(b,n)
        for p in P: Z[p['who'],p['mind']]+=syl(p['txt']); N[p['who'],p['mind']]+=1
        if len(sys.argv)>2 and n==int(sys.argv[2]):
            for p in P: print(p['id'],p['st'] or '',p['who'],p['mind'],p['label'],'|',p['txt'][:90],syl(p['txt']))
        assert max(syl(p['txt']) for p in P)<230,(n,max(syl(p['txt']) for p in P))
    for k,v in sorted(Z.items(),key=lambda x:-x[1]): print(k,N[k],v)
    print(sum(N.values()),'토막',sum(Z.values()),'음절')
