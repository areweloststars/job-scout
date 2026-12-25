# 쉬운 번역(TX)을 읽을 글로 다듬고, 문장이 끝나는 곳에서 두세 절씩 묶는다. 요점이 바뀌는 곳에서는 끊는다.
import importlib.util,glob,re,sys
R='/home/user/job-scout'; NCH={'mrk':16,'mat':28,'luk':24,'jhn':21,'rom':16}
FIX={ # 괄호가 있는 절은 소리 내어 읽기 좋게 하나씩 정한다(화면 글은 그대로)
 ('mrk','3:16'):'예수님께서 세우신 열두 사람은 이렇습니다. 시몬, 예수님께서 그에게 ‘베드로’라는 이름을 붙여 주셨습니다.',
 ('mrk','3:17'):'세베대의 아들 야고보와 야고보의 형제 요한, 예수님께서 이 두 사람에게 ‘우레의 아들들’이라는 뜻으로 ‘보아너게’라는 이름을 붙여 주셨습니다.',
 ('mrk','4:21'):'예수님께서 또 말씀하셨습니다. “등불을 가져와서 됫박 아래나 침대 밑에 두겠느냐? 등잔대 위에 두지 않겠느냐?',
 ('mrk','7:26'):'그 여자는 그리스 사람으로, 수로보니게 태생이었습니다. 그 여자는 딸에게서 귀신을 쫓아내 달라고 예수님께 간청했습니다.',
 ('mrk','12:14'):'그들이 와서 말했습니다. “선생님, 저희는 선생님이 진실하시고 누구의 눈치도 보지 않으시는 분인 줄 압니다. 사람을 겉모습으로 판단하지 않으시고 하나님의 길을 참되게 가르치시니까요. 그런데 황제에게 세금을 바치는 것이 옳습니까, 옳지 않습니까? 바쳐야 합니까, 바치지 말아야 합니까?”',
 ('mrk','13:14'):'“‘멸망의 가증한 것’이 서서는 안 될 곳에 서 있는 것을 보거든, 읽는 사람은 깨달아라, 그때 유대에 있는 사람들은 산으로 도망하여라.',
 ('mat','5:22'):'그러나 나는 너희에게 말한다. 자기 형제에게 화를 내는 사람은 누구나 재판을 받아야 한다. 형제에게 ‘라가’ 하고 말하는 사람은 공회에 넘겨질 것이다. 또 ‘이 바보야’ 하고 말하는 사람은 불타는 지옥에 들어갈 것이다.',
 ('mat','14:25'):'새벽녘에 예수님께서 호수 위를 걸어서 제자들에게 가셨습니다.',
 ('mat','24:15'):'“그러므로 너희는 예언자 다니엘이 말한 ‘멸망을 가져오는 가증한 것’이 거룩한 곳에 서 있는 것을 보거든, 읽는 사람은 깨달아라,',
 ('jhn','19:13'):'빌라도는 이 말을 듣고 예수님을 밖으로 데리고 나와서, 박석, 히브리 말로 가바다라는 곳에서 재판석에 앉았습니다.',
 ('jhn','19:17'):'그들이 예수님을 넘겨받자, 예수님께서는 자기의 십자가를 지시고 해골, 히브리 말로 골고다라는 곳으로 나가셨습니다.'}
def mod(b,n):
    s=importlib.util.spec_from_file_location('m',f'{R}/content/{b}/ch{n:02d}.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def clean(b,k,v):
    if (b,k) in FIX: return FIX[(b,k)]
    v=re.sub(r'〔.*?〕','',v); v=re.sub(r'\s+',' ',v).strip(); assert not re.search(r'[()0-9~–:〔〕]',v),(b,k,v); return v.replace('….','…')
syl=lambda s: len(re.findall(r'[가-힣]',s))
def starts(b,m):  # 요점이 시작하는 절
    o=set()
    for p in m.PTS: o.add(int(re.match(r'\d+:(\d+)',p['r']).group(1)))
    return o
def units(b,n,lo=75,hi=190):
    m=mod(b,n); L=[(k,clean(b,k,v)) for k,v in m.TX.items()]; st=starts(b,m); U=[]; cur=[]
    for i,(k,t) in enumerate(L):
        cur.append((k,t)); s=sum(syl(x) for _,x in cur); e=re.sub(r'[”’"\']+$','',t)[-1:] in '.?!…'; nx=L[i+1] if i+1<len(L) else None
        c=t[-1:]==','; brk=nx is None or (c and s+syl(nx[1])>hi) or (e and (s>=lo or int(nx[0].split(':')[1]) in st or s+syl(nx[1])>hi))
        if brk: U.append(cur); cur=[]
    return U
if __name__=='__main__':
    import collections
    m=mod('mrk',1); print([a for a in dir(m) if not a.startswith('_')]); 
    for b in NCH:
        A=[u for n in range(1,NCH[b]+1) for u in units(b,n)]; l=[sum(syl(t) for _,t in u) for u in A]; print(b,'묶음',len(A),'평균',round(sum(l)/len(l)),'가장 긺',max(l),'짧은 것(<30)',sum(x<30 for x in l),'음절 합',sum(l))
    for u in units('mrk',1)[:6]: print([k for k,_ in u],' '.join(t for _,t in u))
BN={'mrk':'마가복음','mat':'마태복음','luk':'누가복음','jhn':'요한복음','rom':'로마서'}
def num(n): d='일이삼사오육칠팔구'; t,o=divmod(n,10); return (('' if t<2 else d[t-1])+'십' if t else '')+(d[o-1] if o else '')
def book(b):  # [(이름, 읽을 글, [(절, 글)…])]. 000은 책 이름과 장, 장 제목
    A=[]
    for n in range(1,NCH[b]+1):
        T=mod(b,n).EP['title'].rstrip('.'); assert not re.search(r'[0-9()–~]',T),T
        A.append((f'{b}-{n:02d}-000',f'{BN[b]} {num(n)} 장. {T}.',[('0',T)]))
        for i,u in enumerate(units(b,n),1): A.append((f'{b}-{n:02d}-{i:03d}',' '.join(t for _,t in u),u))
    return A
