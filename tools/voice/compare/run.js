// 실제로 틀어 놓고 잰다: 칠 앞 끝이 한 화면(프레임)마다 얼마나 움직이는지, 뒤로 가지는 않는지, 화면은 몇 번 어떻게 움직이는지
const { chromium } = require('playwright'), { serve, probe } = require('./srv.js');
(async () => {
  const [V = 'phone', ch = '1', k = '4', sec = '40', night = ''] = process.argv.slice(2), wide = V === 'wide';
  const srv = serve(), b = await chromium.launch({ args: ['--autoplay-policy=user-gesture-required'] }), errs = [];
  const cx = await b.newContext(wide ? { viewport: { width: 1280, height: 860 }, deviceScaleFactor: 2 } : { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }), pg = await cx.newPage(); pg.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  await pg.addInitScript(n => { const A = window.Audio; window.Audio = function(...a){ const x = new A(...a); window.__au = x; return x; }; if (n) try { localStorage.setItem('gospels.read', JSON.stringify('night')); } catch (_) {} }, night);
  await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html#mrk${ch}`); await pg.waitForSelector('.pt-ls'); await pg.waitForTimeout(500); await pg.evaluate(probe); if (night) await pg.evaluate(() => { document.documentElement.dataset.read = 'night'; });
  const el = pg.locator(`#p${ch}-${k} .pt-ls`).first(); await el.scrollIntoViewIfNeeded(); await (wide ? el.click() : el.tap()); await pg.waitForFunction(() => document.querySelector('#lb-play').dataset.s === 'play', null, { timeout: 20000 });
  const r = await pg.evaluate(async ms => {
    const o = [], t0 = performance.now(); let last = t0;
    await new Promise(res => { const f = p => { const g = [...document.querySelectorAll('.ls-ink > div')].map(g => [...g.children].map(c => { const v = c.firstChild.style.transform; return v ? +v.slice(11, -3) : 0; })); const I = [...document.querySelectorAll('.ls-ink > div')];
      o.push([p, scrollY, __au.currentTime * 1000, I.map((x, i) => [x, +x.style.opacity, g[i].reduce((a, b) => a + b, 0), x.children[0].getBoundingClientRect().top])]); if (p - t0 < ms) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
    const dt = [], step = [], ids = new Map(), back = []; let y = [], op = [];
    for (let i = 1; i < o.length; i++){ dt.push(o[i][0] - o[i - 1][0]); let mv = 0; for (const [e, a, s] of o[i][3]){ const q = o[i - 1][3].find(x => x[0] === e); if (!q) continue; const d = s - q[2]; if (d < -.05) back.push(+d.toFixed(2)); mv = Math.max(mv, d); op.push(Math.abs(a - q[1])); } step.push(mv); }
    const Q = (a, p) => { a = [...a].sort((x, y) => x - y); return a.length ? +a[Math.min(a.length - 1, a.length * p | 0)].toFixed(2) : 0; };
    // 화면 움직임: 이어진 움직임을 한 번으로 센다
    const mv = []; let cur = null; for (let i = 1; i < o.length; i++){ const d = o[i][1] - o[i - 1][1]; if (Math.abs(d) > .3){ if (!cur) mv.push(cur = { at: Math.round(o[i][0] - t0), d: 0, ms: 0, max: 0, t: Math.round(o[i][2]) }); cur.d += d; cur.ms = Math.round(o[i][0] - t0 - cur.at); cur.max = Math.max(cur.max, Math.abs(d)); cur.q = 0; } else if (cur && ++cur.q > 12) cur = null; }
    return { 화면: o.length, 사이: [Q(dt, .5), Q(dt, .95), Q(dt, 1)], 칠걸음: [Q(step, .5), Q(step, .9), Q(step, .99), Q(step, 1)], 뒤로: back.length, 진하기걸음: Q(op, 1), 보이는문장: Math.max(...o.map(x => x[3].filter(y => y[1] > .02).length)), 옮김: mv.map(x => `${(x.at / 1000).toFixed(1)}초에 ${Math.round(x.d)}px를 ${x.ms}ms(한 번에 ${x.max.toFixed(1)}px)`) };
  }, +sec * 1000);
  console.log(V, ch + '장', k + '째 요점', JSON.stringify(r, null, 0)); await pg.screenshot({ path: `${__dirname}/r-${V}${ch}-${k}${night}.png` }); console.log('오류', errs); await b.close(); srv.close();
})().catch(e => { console.error('실패', String(e).slice(0, 900)); process.exit(1); });
