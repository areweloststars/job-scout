// 마가복음의 모든 마디: 가운데 어절의 때로 옮겨(멈춘 채) 밑줄이나 칠이 놓인 글이 있어야 할 글과 똑같은지. 밑줄 0.65초, 칠하기와 글자색 0.6·0.7초
const { chromium } = require('playwright'), { serve, probe } = require('./srv.js');
(async () => {
  const srv = serve(), b = await chromium.launch({ args: ['--disable-gpu'] }), errs = [], bad = []; let all = 0, odd = 0; const W = +(process.env.W || 390);
  const one = async n => {
    const pg = await (await b.newContext({ viewport: { width: W, height: 844 } })).newPage(); pg.on('pageerror', e => errs.push(n + ' ' + String(e).slice(0, 300)));
    await pg.addInitScript(() => { const A = window.Audio; window.Audio = function(...a){ const x = new A(...a); window.__au = x; return x; }; });
    await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html#mrk${n}`); await pg.waitForSelector('#listen'); await pg.waitForTimeout(400); await pg.evaluate(probe); await pg.click('#listen'); await pg.waitForFunction(() => document.querySelector('#lb-play').dataset.s === 'play', null, { timeout: 25000 }); await pg.click('#lb-play'); await pg.waitForTimeout(200);
    const r = await pg.evaluate(async n => {
      const t = await fetch('data/mrk/voice.js').then(r => r.text()); let d; (new Function('gospelVoice', t))((b, x) => { d = x; }); d = d[n]; const at = new Set(d.P.map(x => x[0])), K = [], G = []; let g = null;
      d.L.forEach(([, s], i) => { if (!g || i < 3 || at.has(i)) G.push(g = []); g.push(i); K.push(G.length - 1); if (/[.?!][”’"')]*$/.test(s)) g = null; });
      const out = [], way = k => document.querySelector(`#lb-ways [data-k=${k}]`).click(), lead = k => document.querySelector(`#lb-leads [data-k="${k}"]`).click(); let odd = 0;
      const want = (p, f) => G.map((S, i) => [i, __let(S.flatMap(x => d.L[x][1].split(' ').filter((w, j) => d.L[x][2][j] <= p + 75 && !(x === 0 && j === 0))).join(''))]).filter(([i, s]) => s && f(i));  // 이 때까지 칠해져 있어야 할 글
      const gone = (t1, n0, L) => Math.max(t1, n0 - L - 100);  // 다 읽은 곳이 사라지기 시작하는 때
      for (let i = 0; i < d.L.length; i++){
        const [v, s, w] = d.L[i], j = (w.length - 1) >> 1, T = Math.min(d.d - 400, w[j] + 1), z = G[K[i]].at(-1), end = d.L[z][2].at(-1);
        way('fill'); await new Promise(res => { __au.addEventListener('seeked', () => setTimeout(res, 0), { once: true }); __au.currentTime = T / 1000; });
        const live = k => k >= K[i];  // 지금 문장부터
        for (const [m, L] of [['line', 650], ['fill', i % 2 ? 700 : 600], ['ink', i % 2 ? 600 : 700]]){
          lead(L); way(m);
          const I = __ink(), exp = want(T + L, live).map(([a, x]) => [a, a ? x : x.replace('장', '화')]), got = m === 'ink' ? I.map(x => x.on).join('') : I.filter(x => x.on).map(x => x.on).join(''), e = exp.map(x => x[1]).join('');
          // 앞 문장이 아직 사라지는 중이면 그 글이 앞에 더 붙을 수 있다
          if (!got.endsWith(e) || (got.length > e.length && !(K[i] && T < gone(d.L[G[K[i] - 1].at(-1)][2].at(-1), d.L[G[K[i]][0]][2][0], L) + 910))){ out.push([i, v, m, L, '화면', got.slice(-70), '있어야', e.slice(-70)]); }
        }
      }
      return { n: d.L.length, out };
    }, n);
    all += r.n; bad.push(...r.out.map(x => [n, ...x])); console.log(n, '마디', r.n, '다른 것', r.out.length); await pg.context().close();
  };
  const q = process.argv.slice(2).map(Number); await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) await one(q.shift()); }));
  console.log('모두', all, '다른 것', bad.length); for (const x of bad.slice(0, 16)) console.log(JSON.stringify(x)); console.log('오류', errs); await b.close(); srv.close();
})().catch(e => { console.error('실패', String(e).slice(0, 900)); process.exit(1); });
