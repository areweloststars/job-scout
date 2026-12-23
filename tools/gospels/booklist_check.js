// 책 목록 확인: node booklist.js <index.html> <그림 폴더>  — 순서·개수·누르면 그 책이 열리는지, 좁은/넓은 화면과 어두운 화면
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [,, file, out] = process.argv; const br = await chromium.launch(); const errs = [];
  for (const [nm, w, h, dark] of [['phone', 412, 900, 0], ['phone-dark', 412, 900, 1], ['desk', 1440, 900, 0]]) {
    const pg = await br.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    pg.on('pageerror', e => errs.push(nm + ' ' + e.message)); 
    await pg.goto('file://' + path.resolve(file) + '#mrk1'); await pg.waitForSelector('#books .book');
    if (dark) { await pg.click('#read-mode'); await pg.waitForTimeout(300); }
    const r = await pg.evaluate(() => { let g = '', o = {}; for (const x of document.querySelector('#books').children) { if (x.className === 'part') { g = x.textContent; o[g] = []; } else o[g].push(x.dataset.id); } return { o, on: [...document.querySelectorAll('#books [aria-pressed="true"]')].map(x => x.dataset.id), over: document.documentElement.scrollWidth - innerWidth }; });
    if (nm === 'phone') { for (const k in r.o) console.log(k, r.o[k].length, r.o[k].join(' ')); }
    console.log(nm, '고른 책', r.on.join(), '가로 넘침', r.over);
    const el = await pg.$('#books'); await el.screenshot({ path: out + '/books-' + nm + '.png' });
    if (nm === 'phone') {
      const ids = await pg.$$eval('#books .book', a => a.map(x => x.dataset.id)); let ok = 0;
      for (const id of ids) { await pg.click('#books .book[data-id="' + id + '"]'); await pg.waitForFunction(i => document.documentElement.dataset.book === i && document.querySelectorAll('#ep .pt').length > 0, id, { timeout: 8000 }).then(() => ok++, () => errs.push('안 열림 ' + id)); }
      console.log('누르면 열리는 책', ok, '/', ids.length);
    }
    await pg.close();
  }
  console.log('오류', errs.length, errs.slice(0, 5)); await br.close();
})();
