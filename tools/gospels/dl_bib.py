# AI 질문에 쓰는 성경 원문과 킹제임스 성경을 받는다(12/22). 모두 저작권이 끝났거나 자유롭게 쓰도록 허락된 본문이다.
#   python3 tools/gospels/dl_bib.py <참조 폴더>
#   eng-kjv2006.zip  킹제임스 성경(1769년 표준 본문, 퍼블릭 도메인) — eBible.org
#   grctr.zip        헬라어 공인본문(Textus Receptus, 퍼블릭 도메인) — eBible.org
#   {Gen,…,Mal}.xml  히브리어 WLC(레닌그라드 사본, 퍼블릭 도메인) — Open Scriptures morphhb
#   sbl-{Matt,…,Rev}.txt  헬라어 SBLGNT(CC BY 4.0) — LogosBible/SBLGNT
# 받은 파일은 저장소에 넣지 않는다. 다음은 build_ref.py가 data/ref로 묶는다.
import os, sys, time, urllib.request
UA = 'bible-study-page/1.0 (personal Bible study; low-volume)'  # 누구의 프로젝트인지 드러내지 않는 이름
OT = ('Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan '
      'Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal').split()
NT = ('Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev').split()
FILES = {f'{x}.zip': f'https://ebible.org/Scriptures/{x}_vpl.zip' for x in ('eng-kjv2006', 'grctr')}
FILES.update({f'{b}.xml': f'https://raw.githubusercontent.com/openscriptures/morphhb/master/wlc/{b}.xml' for b in OT})
FILES.update({f'sbl-{b}.txt': f'https://raw.githubusercontent.com/LogosBible/SBLGNT/master/data/sblgnt/text/{b}.txt' for b in NT})

if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); n = 0
    for name, url in FILES.items():
        p = f'{d}/{name}'
        if os.path.exists(p) and os.path.getsize(p): continue
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120).read()
        open(p, 'wb').write(raw); n += 1; time.sleep(.3)
    print(f'새로 받은 파일 {n}, 모두 {len(FILES)}')
