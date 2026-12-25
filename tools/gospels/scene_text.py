# python3 tools/gospels/scene_text.py <책> <장…>   쉬운 번역을 절마다 한 줄로(연출표를 쓸 때)
import runpy,sys,re
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+"/../..")
b=sys.argv[1]
for c in sys.argv[2:]:
    m=runpy.run_path(f'content/{b}/ch{int(c):02d}.py'); print(f'## {c} {m["EP"].get("title")}  요점:',' '.join(str(p.get('r')) for p in m['PTS']))
    T=m['TX']; T=T if isinstance(T,dict) else dict(T)
    for v,t in T.items(): print(v, t if isinstance(t,str) else str(t))
