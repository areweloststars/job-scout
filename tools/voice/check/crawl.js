// 앱의 모든 책·모든 장을 하나씩 열어 본다(12/29 “성경 앱 전체적으로 다시 한번 더 점검해줘”):
//   오류(pageerror·console.error), 못 받은 파일, 깨진 그림, 옆으로 넘치는 화면, 빈 글, 남은 표시(⟦ undefined NaN …), 같은 그림을 두 번 쓴 곳, 눌러도 이름이 없는 단추
//   node crawl.js [w=390] [책…]     화면 너비를 바꾸려면 w=1280. 책을 나누어 네 개를 함께 돌리면 1분쯤 걸린다
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { serve, META } = require('./srv.js');
const R = path.resolve(__dirname, '../../..'), IMG = Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(path.join(R, 'tools/gospels/assets.json')))).map(([p, u]) => [String(u.url || u).split('?')[0], p]));
const arg = process.argv.slice(2), W = +(arg.find(a => /^w=/.test(a)) || 'w=390').slice(2), want = arg.filter(a => !/=/.test(a));
(async () => { const srv = serve(), b = await chromium.launch({ args: ['--disable-gpu'] }), out = [], pics = {}; let chapters = 0;
  const pg = await (await b.newContext({ viewport: { width: W, height: W < 700 ? 844 : 900 } })).newPage(); let at = '';
  pg.on('pageerror', e => out.push([at, '오류', String(e).slice(0, 160)])); pg.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) out.push([at, '콘솔', m.text().slice(0, 160)]); });
  pg.on('response', r => { if (r.status() >= 400) out.push([at, '못 받음', r.url().replace(/^http:\/\/[^/]+/, '')]); });
  await pg.route(/\/_blob\//, r => { const p = IMG[new URL(r.request().url()).pathname]; const f = p && path.join(R, p); f && fs.existsSync(f) ? r.fulfill({ path: f, contentType: 'image/jpeg' }) : r.fulfill({ status: 404 }); });
  const books = META.books.filter(x => !want.length || want.includes(x.id)); await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
  for (const m of books) for (const n of [0, ...Object.keys(m.titles).map(Number)]){ at = m.id + (n || ' 표지'); if (n) chapters++;
    await pg.evaluate(h => { location.hash = h; }, n ? m.id + n : m.id); await pg.waitForFunction(([n, t]) => { if (!n) return !!document.querySelector('#ep') && location.hash.length > 1; const h = document.querySelector('.ep-head h2'); return h && h.textContent.includes(t); }, [n, n ? m.titles[n] : ''], { timeout: 8000 }).catch(() => out.push([at, '안 열림', '']));
    if (!n) await pg.waitForTimeout(150);
    const r = await pg.evaluate(async n => { const bad = [], E = document.getElementById('ep'), I = [...document.querySelectorAll('main img, #ep img')]; I.forEach(i => { i.loading = 'eager'; });
      await Promise.all(I.map(i => i.complete ? 0 : new Promise(k => { i.onload = i.onerror = k; setTimeout(k, 6000); }))); await new Promise(k => requestAnimationFrame(() => requestAnimationFrame(k)));
      I.forEach(i => { if (!i.naturalWidth) bad.push(['깨진 그림', i.getAttribute('src')]); if (!i.alt && !i.closest('[aria-hidden=true]')) bad.push(['그림 설명 없음', i.getAttribute('src')]); });
      const w = document.documentElement.clientWidth; if (document.documentElement.scrollWidth > w + 1){ const o = [...document.querySelectorAll('main *')].filter(e => e.getBoundingClientRect().right > w + 1 && !e.closest('[class*=scroll],.tabs,.shelf')).slice(0, 2).map(e => e.className || e.tagName); bad.push(['옆으로 넘침', document.documentElement.scrollWidth - w, o.join()]); }
      const t = [...E.querySelectorAll('h1,h2,h3,h4,p,li,blockquote,figcaption,summary,.bt')].map(e => e.textContent.trim().replace(/\s*\n\s*/g, '\n')).join('\n'); for (const x of t.matchAll(/.{0,14}(⟦|⟧|undefined|NaN|\[object|null|\*\*|&[a-z]+;|<\/?[a-z]+>).{0,14}/g)) bad.push(['남은 표시', x[0]]);
      for (const x of t.matchAll(/.{0,12}(  +|[가-힣] [,.!?]|,,|\.\.(?!\.)|“ |‘ ).{0,10}/g)) if (!/\n/.test(x[0])) bad.push(['띄어쓰기·부호', x[0]]);
      const P = [...document.querySelectorAll('.pt')]; if (n && !P.length) bad.push(['요점 없음']); P.forEach((p, i) => { for (const [k, s] of [['인용', '.pt-q, blockquote, .q'], ['본문', '.bt']]) if (!p.querySelector(s)) bad.push(['빈 칸', i + 1, k]); });
      [...document.querySelectorAll('button, a[href], input, summary')].forEach(e => { if (e.offsetParent && !(e.textContent || '').trim() && !e.getAttribute('aria-label') && !e.title && !(e.labels && e.labels.length) && !e.querySelector('img[alt]')) bad.push(['이름 없는 단추', e.id || e.className]); });
      return { bad, src: P.flatMap(p => [...p.querySelectorAll('img')].map(i => i.getAttribute('src'))) }; }, n).catch(e => ({ bad: [['살피지 못함', String(e).slice(0, 120)]], src: [] }));
    out.push(...r.bad.map(x => [at, ...x])); if (n) r.src.forEach(s => (pics[s] = pics[s] || []).push(at)); }
  const twice = Object.entries(pics).filter(([s, a]) => a.length > 1); console.log(`너비 ${W} | 책 ${books.length} 장 ${chapters} 그림 ${Object.keys(pics).length} | 문제 ${out.length} | 두 번 쓴 그림 ${twice.length}`); 
  const seen = {}; for (const x of out){ const k = x[1]; seen[k] = (seen[k] || 0) + 1; if (seen[k] <= 12) console.log('  ', x.join(' · ')); } console.log(JSON.stringify(seen)); twice.slice(0, 10).forEach(t => console.log('   두 번:', t[0], t[1].join(' ')));
  await b.close(); srv.close(); })();
