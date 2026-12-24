// 그림 시험: 장마다 요점의 그림이 다 떴는지, 화면 밖으로 넘치지 않는지, 오류가 없는지 본다. 저장소 그림(/_blob/…)은 tools/gospels/assets.json을 거꾸로 찾아 이 컴퓨터의 images/에서 보낸다
//   BOOK=gen node pics.js [phone|wide] [첫 장] [끝 장] [찍을 장-요점]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { serve, BOOK, LAST } = require('./srv.js'), { fake } = require('./mock.js');
const R = path.join(__dirname, '../../..'), S = process.env.OUT || require('os').tmpdir(), back = Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(path.join(R, 'tools/gospels/assets.json')))).map(([k, v]) => [v, k]));
(async () => { const [V = 'phone', a = '1', z = LAST, shot] = process.argv.slice(2), srv = serve(), b = await chromium.launch(), errs = [], U = `http://127.0.0.1:${srv.address().port}/index.html`;
  let all = 0, bad = 0, none = 0; const todo = []; for (let c = +a; c <= +z; c++) todo.push(c);
  const run = async () => { const cx = await b.newContext({ viewport: V === 'wide' ? { width: 1280, height: 860 } : { width: 390, height: 844 }, deviceScaleFactor: 1 }), pg = await cx.newPage(); let ch = 0;
    pg.on('pageerror', e => errs.push(ch + ': ' + e.message)); await pg.addInitScript(fake, {});
    await pg.route('**/_blob/**', r => { const f = back[new URL(r.request().url()).pathname]; f ? r.fulfill({ path: path.join(R, f) }) : (errs.push(ch + ': 모르는 그림 ' + r.request().url()), r.abort()); });
    while (todo.length){ ch = todo.shift(); await pg.goto('about:blank'); await pg.goto(`${U}#${BOOK}${ch}`); await pg.waitForSelector(`[id^="p${ch}-"]`);
      const r = await pg.evaluate(async () => { const P = [...document.querySelectorAll('.pt')], I = P.flatMap(p => [...p.querySelectorAll('img')]); for (const i of I) i.loading = 'eager';
        await Promise.all(I.map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 8000); }))); const W = document.documentElement;
        return { n: I.length, 안뜸: I.filter(i => !i.naturalWidth).map(i => i.getAttribute('src')), 설명없음: I.filter(i => !i.alt).length, 없음: P.filter(p => !p.querySelector('img')).map(p => p.id.slice(1)), 넘침: W.scrollWidth - W.clientWidth }; });
      all += r.n; none += r.없음.length; if (r.안뜸.length || r.넘침 > 0 || r.설명없음){ bad++; console.log(ch + '장', JSON.stringify(r)); }
      if (shot && +shot.split('-')[0] === ch){ await pg.locator('#p' + shot).scrollIntoViewIfNeeded(); await pg.locator('#p' + shot).screenshot({ path: `${S}/pic-${BOOK}-${shot}-${V}.png` }); } } };
  await Promise.all([run(), run(), run()]); console.log(BOOK, V, `그림 ${all}, 문제 있는 장 ${bad}, 그림 없는 요점 ${none}, 오류`, JSON.stringify(errs.slice(0, 5))); await b.close(); srv.close(); })();
