// 마가복음의 모든 마디: 그 때로 옮겨 칠한 글자 수가 읽은 데와 맞는지, 칸이 문장 글을 다 덮는지, 요점이 맞는지
const { chromium } = require('playwright'), { serve, probe } = require('./srv.js');
(async () => {
  const srv = serve(), b = await chromium.launch({ args: ['--disable-gpu'] }), errs = [], bad = [], D = []; let all = 0; const W = +(process.env.W || 390);
  const one = async n => {
    const pg = await (await b.newContext({ viewport: { width: W, height: 844 } })).newPage(); pg.on('pageerror', e => errs.push(n + ' ' + String(e).slice(0, 300)));
    await pg.addInitScript(() => { const A = window.Audio; window.Audio = function(...a){ const x = new A(...a); window.__au = x; return x; }; });
    await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html#mrk${n}`); await pg.waitForSelector('#listen'); await pg.waitForTimeout(400); await pg.evaluate(probe); await pg.click('#listen'); await pg.waitForFunction(() => document.querySelector('#lb-play').dataset.s === 'play', null, { timeout: 25000 }); await pg.click('#lb-play'); await pg.waitForTimeout(200);
    const r = await pg.evaluate(async n => {
      const t = await fetch('data/mrk/voice.js').then(r => r.text()); let d; (new Function('gospelVoice', t))((b, x) => { d = x; }); d = d[n]; const at = new Set(d.P.map(x => x[0])), K = [], G = []; let g = null;
      d.L.forEach(([, s], i) => { if (!g || i < 3 || at.has(i)) G.push(g = []); g.push(i); K.push(G.length - 1); if (/[.?!][”’"')]*$/.test(s)) g = null; });
      const out = [], df = [];
      for (let i = 0; i < d.L.length; i++){
        const [v, s, w] = d.L[i], ws = s.split(' '), j = ws.length >> 1, T = Math.min(d.d - 400, w[j] + 1);
        await new Promise(res => { __au.addEventListener('seeked', () => setTimeout(res, 0), { once: true }); __au.currentTime = T / 1000; });
        const S = G[K[i]], full = __let(S.map(x => d.L[x][1]).join('')), I = __ink().filter(x => x.o > .5), m = I.find(x => __let(x.all) === full) || I[I.length - 1];
        let c = 0; for (const x of S){ if (x < i) c += __let(d.L[x][1]).length; } c += __let(ws.slice(0, j).join('')).length;  // 이 어절 앞까지의 글자 수
        const lead = m ? m.on.length - c : -99, k = (d.P.filter(p => p[0] <= i).pop() || [0, 0, 0])[2]; df.push(lead);
        if (!m || m.all !== full || lead < -1 || lead > 5 || (k && m.id !== `p${n}-${k}`)) out.push([i, v, s, '→', m && m.all.slice(0, 60), full.slice(0, 60), lead, m && m.id, k, m && m.o]);
      }
      return { n: d.L.length, out, df };
    }, n);
    all += r.n; D.push(...r.df); bad.push(...r.out.map(x => [n, ...x])); console.log(n, '마디', r.n, '다른 것', r.out.length); await pg.context().close();
  };
  const q = process.argv.slice(2).map(Number); await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) await one(q.shift()); }));
  D.sort((a, b) => a - b); console.log('모두', all, '어절 시작 때 칠이 앞선 글자 수: 1%', D[D.length * .01 | 0], '가운데', D[D.length >> 1], '99%', D[D.length * .99 | 0], '최대', D[D.length - 1]); console.log('다른 것', bad.length); for (const x of bad.slice(0, 25)) console.log(JSON.stringify(x)); console.log('오류', errs); await b.close(); srv.close();
})().catch(e => { console.error('실패', String(e).slice(0, 900)); process.exit(1); });
