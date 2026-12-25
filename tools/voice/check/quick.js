// 화면이 옮겨 가는 가운데 다른 요점을 누르거나 10초씩 옮길 때: 마지막에 누른 자리로 곧바로 가는지
const { chromium } = require('playwright'), { serve, BOOK } = require('./srv.js');
(async () => { const srv = serve(), b = await chromium.launch({ args: ['--autoplay-policy=user-gesture-required'] }), errs = [];
  const one = async (w, h, f) => { const pg = await (await b.newContext({ viewport: { width: w, height: h } })).newPage(), log = []; pg.on('pageerror', e => errs.push(String(e).slice(0, 200))); await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html#${BOOK}1`); await pg.waitForSelector('.pt-ls'); await pg.waitForTimeout(500);
    const see = async (n, k) => { for (let i = 0; i < n; i++){ log.push(await pg.evaluate(k => `${Math.round(scrollY)}/${Math.round(document.querySelector(`#p1-${k} .bt`).getBoundingClientRect().top)}`, k)); await pg.waitForTimeout(200); } }; const click = s => pg.evaluate(s => document.querySelector(s).click(), s);
    await f(pg, click, see, log); console.log(w, log.join(' ')); await pg.context().close(); };
  await Promise.all([[390, 844], [1280, 800]].flatMap(([w, h]) => [
    one(w, h, async (pg, click, see, log) => { await click('#p1-6 .pt-ls'); await see(3, 6); log.push('→ 요점 3'); await click('#p1-3 .pt-ls'); await see(9, 3); }),
    one(w, h, async (pg, click, see, log) => { await click('#p1-5 .pt-ls'); await see(6, 5); for (let i = 0; i < 4; i++){ await click('#lb-b10'); await pg.waitForTimeout(120); } log.push('→ 40초 뒤로(요점 3)'); await see(9, 3); }) ]));
  console.log('오류', errs); await b.close(); srv.close(); })().catch(e => { console.error('실패', String(e).slice(0, 700)); process.exit(1); });
