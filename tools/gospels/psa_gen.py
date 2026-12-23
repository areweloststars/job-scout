# 시편 원고(짧은 글 형식)를 content/psa/chNN.py로 만든다: psa_gen.py 원고.txt [그림.txt] [편 …]  (WLC Ps.xml은 GOSPEL_REF나 GOSPEL_BIB 폴더에서 찾는다)
# 원고: === 편 | 머리말 주석   title/verse/fun/plot/m/mission 줄   --- 범위 | 제목 | q 절   d/me 줄   TX 뒤에 '절 글' 줄
#   verse·q는 절 번호만 적으면 개역한글 절 전체를 넣는다(‘절 = 앞말…끝말’이면 그 사이만).
#   히브리어는 점 없이 ⟦נבהלו|Ps 6:3⟧로 적으면 WLC에서 점 있는 글자를 찾아 넣는다(악센트 부호는 뺀다).
# 그림: 편-번호 | 소장품 번호[@l,t,r,b] | 설명.   출처 줄은 저절로.
import json,re,sys,unicodedata,os,glob
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
t=open(R+'data/ref/psa.js',encoding='utf-8').read(); D,_=json.JSONDecoder().raw_decode(t[t.index('{'):]); H=D['han']
XML={}
def xml(b):
    if b not in XML:
        XML[b]=next(open(p,encoding='utf-8').read() for p in (os.environ.get(e,'')+f'/{b}.xml' for e in ('GOSPEL_REF','GOSPEL_BIB')) if os.path.exists(p))
    return XML[b]
cons=lambda s:''.join(ch for ch in s if 'א'<=ch<='ת')
def point(m):
    w,b,c,v=m[1],m[2],m[3],m[4]
    x=re.search(rf'<verse osisID="{b}\.{c}\.{v}"[^>]*>(.*?)</verse>',xml(b),re.S)
    if not x: sys.exit(f'원문 절 없음 {m[0]}')
    ws=[re.sub(r'<[^>]+>','',a).replace('/','') for a in re.findall(r'<w[^>]*>(.*?)</w>',x[1],re.S)]
    clean=lambda s:unicodedata.normalize('NFC',''.join(ch for ch in unicodedata.normalize('NFD',s) if not('\u0591'<=ch<='\u05af' or ch in '\u05bd\u05c0\u05c3')))
    want=[cons(a) for a in w.split()]; have=[cons(a) for a in ws]
    for i in range(len(have)-len(want)+1):
        if have[i:i+len(want)]==want: return '⟦'+' '.join(clean(a) for a in ws[i:i+len(want)])+f'|{b} {c}:{v}⟧'
    if any('\u05b0'<=ch<='\u05c7' for ch in w): return m[0]
    sys.exit(f'원문에 없는 낱말 {m[0]} — {" ".join(have)}')
def ver(c,a):
    a=a.strip(); m=re.match(r'^(\d+)(?:\s*=\s*(.*?)…(.*))?$',a); k=f'{c}:{m[1]}'; x=H[k]
    if m[2] is not None:
        i=x.index(m[2].strip()); e=m[3].strip(); j=x.index(e,i)+len(e) if e else len(x); x=x[i:j]
    return k,x
q=lambda s:json.dumps(s,ensure_ascii=False)
src=sys.argv[1]; imgs={}; only=[a for a in sys.argv[2:] if a.isdigit()]
for f in [a for a in sys.argv[2:] if not a.isdigit()]:
    for l in open(f,encoding='utf-8'):
        if l.strip() and not l.startswith('#'):
            k,no,cap=[x.strip() for x in l.split('|',2)]; imgs[k]=(no.split('@')[0],cap)
bad=[]
for blk in re.split(r'^=== ',open(src,encoding='utf-8').read(),flags=re.M)[1:]:
    head,body=blk.split('\n',1); c,_,note=[x.strip() for x in head.partition('|')]
    if only and c not in only: continue
    main,tx=re.split(r'^TX$',body,flags=re.M); secs=re.split(r'^--- ',main,flags=re.M); E={}
    for l in secs[0].strip().split('\n'):
        if l.strip(): k,v=l.split(' ',1); E[k]=v.strip()
    for k in E: E[k]=re.sub(r'⟦([^|⟧]+)\|(\w+) (\d+):(\d+)⟧',point,E[k])
    vk,vt=ver(c,E['verse'])
    o=[f'# 시편 {c}편 (12/16 사용자 요청: “시편이랑 히브리서도 이렇개 줄없이 전체 내용 만들어줘”, 12/23 “시편 다 만들어줘”)']
    for n in [x.strip() for x in note.split('//') if x.strip()]: o.append('# '+n)
    o+=['EP = dict(',f'  title={q(E["title"])},',f'  verse=({q(vt)}, {q("시 "+vk)}),',f'  fun={q(E["fun"])},',f'  plot={q(E["plot"])},',f'  m={q(E["m"])},',f'  mission={q(E["mission"])},',')','PTS = [']
    T=[l for l in tx.strip().split('\n') if l.strip()]; T=[(l.split(' ',1)[0],l.split(' ',1)[1].strip()) for l in T]
    for i,s in enumerate(secs[1:],1):
        h,b=s.split('\n',1); r,t_,qv=[x.strip() for x in h.split('|')]; F={}
        for l in b.strip().split('\n'):
            if l.strip(): k,v=l.split(' ',1); F[k]=v.strip()
        for k in F: F[k]=re.sub(r'⟦([^|⟧]+)\|(\w+) (\d+):(\d+)⟧',point,F[k])
        qk,qt=ver(c,qv); r=f'{c}:{r}'
        if t_ not in qt: bad.append(f'{r} 제목이 q에 없음: {t_} / {qt}')
        if qk==vk: bad.append(f'{r} q가 핵심 구절과 같음 {qk}')
        mq=re.match(r'‘(.*?)’',F['me']); 
        if not mq or mq[1] not in qt: bad.append(f'{r} 나에게의 인용이 q에 없음: {F["me"][:40]} / {qt}')
        if len(F['d'])>178: bad.append(f'{r} 설명 {len(F["d"])}자')
        a=[f'  dict(r={q(r)}, t={q(t_)},',f'       q=({q(qk)}, {q(qt)}),',f'       d={q(F["d"])},',f'       me={q(F["me"])}']
        im=imgs.get(f'{c}-{i}')
        if im:
            for cv,ct in re.findall(r'(\d+:\d+)[은는] ‘([^’]+)’',im[1]):
                if ct not in H.get(cv,''): bad.append(f'{c}-{i} 그림 설명의 인용이 {cv}와 다름: {ct} / {H.get(cv)}')
                if cv==qk: bad.append(f'{c}-{i} 그림 설명이 q와 같은 절 {cv}')
            a[-1]+=','; a+=[f'       img="images/psa/{int(c):02d}-{i}.jpg",',f'       cap={q(im[1])},',f'       credit=("https://www.rijksmuseum.nl/en/collection/{im[0]}", "퍼블릭 도메인(레이크스미술관, CC0)")),']
        else: a[-1]+='),'
        o+=a
    o+=[']',f'# 쉬운 번역: 히브리어 WLC에서 옮겼다.'+(' '+E['tone'] if 'tone' in E else ''),'TX = {']+[f'  {q(c+":"+v)}: {q(x)},' for v,x in T]+['}','']
    want={k.split(':')[1] for k in H if k.split(':')[0]==c}; have={v for v,_ in T}-{'0'}
    if want!=have: bad.append(f'{c}편 번역 절 다름: 빠짐 {sorted(want-have,key=int)} 더 있음 {sorted(have-want)}')
    open(R+f'content/psa/ch{int(c):02d}.py','w',encoding='utf-8').write('\n'.join(o)); print(c,'요점',len(secs)-1,'그림',sum(f'{c}-{i}' in imgs for i in range(1,len(secs))),'재미',len(E['fun']),'줄거리',len(E['plot']))
print('살필 것',len(bad)); [print('  ',b) for b in bad]
