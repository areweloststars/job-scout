const http = require('http'), fs = require('fs'), path = require('path');
const R = '/home/user/job-scout', T = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg' };
exports.serve = () => http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/index.html' && !process.env.LIVE ? __dirname + '/index.html' : path.join(R, u);
  if ((!f.startsWith(R) && !f.startsWith(__dirname)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()){ r.writeHead(404); return r.end(); }
  const n = fs.statSync(f).size; r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream', 'Content-Length': n }); fs.createReadStream(f).pipe(r); }).listen(0);
// 화면에서 칠을 읽는 함수들(페이지 안에서 돈다)
exports.probe = () => {
  const L = /[가-힣A-Za-z0-9]/; window.__let = s => s.replace(/[^가-힣A-Za-z0-9]/g, '');
  window.__chars = host => { if (host.__c && host.__w === host.clientWidth) return host.__c; const o = host.getBoundingClientRect(), w = document.createTreeWalker(host, 4), a = []; for (let x; x = w.nextNode();){ if (x.parentElement.closest('sup, .ch, .tn, .bt-foot, button, .ls-ink')) continue; for (let i = 0; i < x.length; i++){ if (!L.test(x.data[i])) continue; const r = document.createRange(); r.setStart(x, i); r.setEnd(x, i + 1); const q = r.getBoundingClientRect(); a.push([x.data[i], q.left - o.left + q.width / 2, q.top - o.top + q.height / 2, q.left - o.left, q.right - o.left]); } } host.__w = host.clientWidth; return host.__c = a; };
  // 지금 보이는 문장들: 칸 아래의 글, 칠해진 글(번지는 폭의 가운데까지), 진하기
  window.__ink = () => [...document.querySelectorAll('.ls-ink > div')].map(g => { const host = g.parentElement.parentElement, C = __chars(host); let all = '', on = '', x = 0, y = 0, k = -1;
    [...g.children].forEach((c, i) => { const l = c.offsetLeft, t = c.offsetTop, w = c.offsetWidth, h = c.offsetHeight, b = c.firstChild, F = parseFloat(b.style.getPropertyValue('--f')), v = new DOMMatrix(getComputedStyle(b).transform).m41, e = l + v + b.offsetWidth - F / 2;
      const row = C.filter(q => q[2] > t && q[2] < t + h && q[1] > l && q[1] < l + w); all += row.map(q => q[0]).join(''); on += row.filter(q => q[1] < e).map(q => q[0]).join(''); if (e > l + 1){ k = i; x = e; y = t; } });
    return { all, on, o: +g.style.opacity, row: k, x, y, n: g.children.length, id: (host.closest('.pt') || {}).id || 'h2', top: host.getBoundingClientRect().top + y }; });
};
