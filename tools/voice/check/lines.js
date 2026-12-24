// 본문 안에서 듣는 책(BOOK=mrk|jhn|rom, 처음 값 mrk)의 모든 마디: 가운데 어절의 때로 옮겨(멈춘 채) 표시된 글이 그 문장의 처음부터 있어야 할 자리까지인지. 밑줄은 이어서 흐르므로 끝자리를 글자 수로 견준다. 문장마다 다 읽는 때에는 문장 전체에 그어져 있어야 한다
const { chromium } = require('playwright'), { serve, probe, BOOK } = require('./srv.js');
(async () => {
  const srv = serve(), b = await chromium.launch({ args: ['--disable-gpu'] }), errs = [], bad = [], off = []; let all = 0, sen = 0; const W = +(process.env.W || 390);
  const one = async n => {
    const pg = await (await b.newContext({ viewport: { width: W, height: 844 }, deviceScaleFactor: +(process.env.D || 1) })).newPage(); pg.on('pageerror', e => errs.push(n + ' ' + String(e).slice(0, 300)));
    await pg.addInitScript(() => { const A = window.Audio; window.Audio = function(...a){ const x = new A(...a); window.__au = x; return x; }; });
    await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html#${BOOK}${n}`); await pg.waitForSelector('#listen'); await pg.waitForTimeout(400); await pg.evaluate(probe); await pg.click('#listen'); await pg.waitForFunction(() => document.querySelector('#lb-play').dataset.s === 'play', null, { timeout: 25000 }); await pg.click('#lb-play'); await pg.waitForTimeout(200);
    const r = await pg.evaluate(async n => {
      const t = await fetch('data/' + /^#(\d?[a-z]+)/.exec(location.hash)[1] + '/voice.js').then(r => r.text()); let d; (new Function('gospelVoice', t))((b, x) => { d = x; }); d = d[n]; const at = new Set(d.P.map(x => x[0])), K = [], G = []; let g = null;
      d.L.forEach(([, s], i) => { if (!g || i < 3 || at.has(i)) G.push(g = []); g.push(i); K.push(G.length - 1); if (/[.?!][”’"')]*$/.test(s)) g = null; });
      const out = [], off = [], thin = { pencil: [], crayon: [], nib: [] }, way = k => document.querySelector(`#lb-ways [data-k=${k}]`).click(), lead = k => document.querySelector(`#lb-leads [data-k="${k}"]`).click(), seek = T => new Promise(res => { __au.addEventListener('seeked', () => setTimeout(res, 0), { once: true }); __au.currentTime = T / 1000; });
      const text = S => __let(S.flatMap(x => d.L[x][1].split(' ').filter((w, j) => !(x === 0 && j === 0))).join('')), t0 = S => d.L[S[0]][2][S[0] ? 0 : 1], t1 = S => d.L[S.at(-1)][2].at(-1);
      const len = (S, p) => { let c = 0; for (const x of S) d.L[x][1].split(' ').forEach((w, j) => { if (x === 0 && j === 0) return; const a = d.L[x][2][j], z = d.L[x][2][j + 1]; c += __let(w).length * Math.max(0, Math.min(1, (p - a) / (z - a))); }); return c; };  // p까지 읽을 글자 수
      const see = (i, T, L, m, whole) => { const S = G[K[i]], full = text(S).replace(/^(\d+)장/, '$1화'), I = __ink().filter(x => x.on), B = K[i] && I.length > 1 ? I.find(x => full.startsWith(x.on.slice(0, 6)) || x.on.startsWith(full.slice(0, 6))) || I[0] : I[0], got = B ? B.on : '', want = whole ? full.length : len(S, T + L);
        const okText = full.startsWith(got) || (whole && got === full); if (!okText || (whole && got !== full)) out.push([i, d.L[i][0], m, L, whole ? '끝' : '가운데', '화면', got.slice(-46), '있어야', full.slice(Math.max(0, got.length - 46), whole ? undefined : got.length + 6)]); else if (!whole && m !== 'ink') off.push(+(got.length - want).toFixed(1)); };
      const P = ['pencil', 'crayon', 'nib'], LS = [600, 650, 700, 750, 570, 550];
      for (let i = 0; i < d.L.length; i++){
        const w = d.L[i][2], j = (w.length - 1) >> 1, T = Math.min(d.d - 400, w[j] + 1); if (i === 0) continue;
        await seek(T); for (const [m, L] of [[P[i % 3], LS[(i / 3 | 0) % 6]]]){ lead(L); way(m); see(i, T, L, m); }
        if (i % 4 === 0){ way('ink'); await new Promise(r => setTimeout(r, 0)); const S = G[K[i]], full = text(S), I = __ink(), got = I.length ? I[0].on : ''; if (!full.replace(/^(\d+)장/, '$1화').includes(got.slice(-8)) || !got) out.push([i, d.L[i][0], 'ink', '화면', got.slice(-40)]); }
      }
      for (const S of G){ if (!S[0] || t1(S) > d.d - 450) continue; await seek(t1(S) - 30); lead(600); const m = P[S[0] % 3]; way(m); see(S[0], t1(S) - 30, 600, m, 1); for (const g of document.querySelectorAll('.ls-ink > .pen')) if (g.style.opacity > .9) thin[m].push(+__thin(g).toFixed(2)); }
      return { n: d.L.length, s: G.length, out, off, thin: Object.fromEntries(Object.entries(thin).map(([k, a]) => [k, a.length ? Math.min(...a) : 1])) };
    }, n);
    all += r.n; sen += r.s; bad.push(...r.out.map(x => [n, ...x])); off.push(...r.off); console.log(n, '마디', r.n, '문장', r.s, '다른 것', r.out.length, '| 가장 옅은 곳(보통의 몇 배)', JSON.stringify(r.thin)); await pg.context().close();
  };
  const q = process.argv.slice(2).map(Number); await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) await one(q.shift()); }));
  const o = off.map(Math.abs).sort((a, b) => a - b), Q = p => o[Math.min(o.length - 1, o.length * p | 0)]; console.log('모두 마디', all, '문장', sen, '글이 다른 것', bad.length, '| 끝자리가 어긋난 글자 수: 가운데', Q(.5), '90%', Q(.9), '99%', Q(.99), '가장 큰 것', Q(1)); for (const x of bad.slice(0, 20)) console.log(JSON.stringify(x)); console.log('오류', errs); await b.close(); srv.close();
})().catch(e => { console.error('실패', String(e).slice(0, 900)); process.exit(1); });
