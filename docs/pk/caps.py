# 설명 검사와 넣기: python3 caps.py <묶음> [write]
#   caps: 장-요점|작가, 〈제목〉(연도, 기법)|보이는 것(~습니다, 마침표 없이)|장:절|개역한글 인용(그대로)|alt
import json,re,sys,os,glob,importlib.util as iu
R='/home/user/job-scout/'; S='/tmp/claude-0/-home-user-job-scout/994516b7-6db5-5528-99fd-98d7f06f74c4/scratchpad/'; g=sys.argv[1]; b=re.match('[a-z]+',g)[0]; sys.dont_write_bytecode=True
han=json.load(open(f'{S}ref/dl/han-{b}.json',encoding='utf-8')); norm=lambda s:re.sub(r'\s+',' ',s); V=lambda c,v:norm((han[c].get('verses',han[c])).get(v,''))
log={}
for f in glob.glob(f'{S}pk/{g}*/take_log.json'): log|=json.load(open(f,encoding='utf-8'))
L={}; 
for l in open(f'{S}pk/{g}.list',encoding='utf-8'): k,f,r,t,d=l.rstrip('\n').split('|',4); L[k]=(f,r,t)
C=dict(l.split() for l in open(S+'pk/claims.txt')) if os.path.exists(S+'pk/claims.txt') else {}
def mod(n): s=iu.spec_from_file_location('c',f'{R}content/{b}/ch{n:02d}.py'); m=iu.module_from_spec(s); s.loader.exec_module(m); return m
def josa(q): c=ord(re.sub(r'[^가-힣]','',q)[-1])-0xAC00; return '라고' if c%28==0 else '이라고'
bad=0; out={}; nos={}
def B(*a):
    global bad; bad+=1; print(*a)
for l in open(f'{S}pk/{g}.caps',encoding='utf-8'):
    if not l.strip(): continue
    x=l.rstrip('\n').split('|')
    if len(x)!=6: B('칸 수',l[:60]); continue
    k,w,see,v,q,alt=x
    if k not in L: B('없는 요점',k); continue
    f,r,t=L[k]; c,i=map(int,k.split('-')); p=mod(c).PTS[i-1]; a,z=v.split(':')
    if q not in V(a,z): B('인용 다름',k,v,q)
    nums=[int(n) for n in re.findall(r'\d+',r.split(':',1)[1])] if r.count(':')==1 else None
    if nums and not (int(a)==c and nums[0]<=int(z)<=nums[-1]): B('요점 밖의 절',k,r,v)
    if q.strip() in norm(str(p['q'])) : B('요점 인용과 같음',k,q)
    if not re.fullmatch(r'[^〈〉]+, 〈.+〉\(.+\)',w): B('작품 표기',k,w)
    if not see.endswith(('니다','습니다')): B('설명 끝',k,see[-12:])
    if len(see)>95 or len(alt)>60: B('긴 설명',k,len(see),len(alt))
    if f not in log or not os.path.exists(R+f): B('그림 파일 없음',k,f); continue
    no=log[f]['no']
    if no in nos: B('같은 작품',k,nos[no],no)
    nos[no]=k
    if C.get(no)!=g: B('맡지 않은 작품',k,no)
    m=int(z); cap=f"{w}. {see}. {v}{'는' if m%10 in (2,4,5,9) else '은'} ‘{q}’{josa(q)} 합니다."
    if '"' in cap+alt: B('큰따옴표',k)
    out[k]=(f,cap,alt,no)
miss=[k for k in L if k not in out]; print(g,'설명',len(out),'/',len(L),'잘못',bad,'남은 요점',len(miss),' '.join(miss[:40]))
if 'write' in sys.argv and not bad:
    for k,(f,cap,alt,no) in out.items():
        c,i=map(int,k.split('-')); p=f'{R}content/{b}/ch{c:02d}.py'; m=mod(c); x=m.PTS[i-1]
        if x.get('img'): print('이미 있음',k); continue
        t=open(p,encoding='utf-8').read(); me=f'me="{x["me"]}"'; assert t.count(me)==1,(k,t.count(me))
        t=t.replace(me,me+f''',\n       img="{f}",\n       cap="{cap}",\n       alt="{alt}",\n       credit=("https://www.rijksmuseum.nl/en/collection/{no}", "퍼블릭 도메인(레이크스미술관, CC0)")'''); open(p,'w',encoding='utf-8').write(t); assert mod(c).PTS[i-1]['img']==f
    print('넣음')
