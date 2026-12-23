const http = require('http'), fs = require('fs'), path = require('path');
const R = path.resolve(__dirname, '../../..'), T = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.mp3': 'audio/mpeg' };  // 저장소의 index.html을 그대로 띄운다(소리는 voice/에 있어야 한다)
exports.serve = () => http.createServer((q, r) => { const f = path.join(R, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(R) || !fs.existsSync(f) || fs.statSync(f).isDirectory()){ r.writeHead(404); return r.end(); }
  const n = fs.statSync(f).size; r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream', 'Content-Length': n }); fs.createReadStream(f).pipe(r); }).listen(0);
// 화면에서 칠을 읽는 함수들(페이지 안에서 돈다)
exports.probe = () => {
  const L = /[가-힣A-Za-z0-9]/; window.__let = s => s.replace(/[^가-힣A-Za-z0-9]/g, '');
  window.__chars = host => { if (host.__c && host.__w === host.clientWidth) return host.__c; const o = host.getBoundingClientRect(), w = document.createTreeWalker(host, 4), a = []; for (let x; x = w.nextNode();){ if (x.parentElement.closest('sup, .ch, .tn, .bt-foot, button, .ls-ink')) continue; for (let i = 0; i < x.length; i++){ if (!L.test(x.data[i])) continue; const r = document.createRange(); r.setStart(x, i); r.setEnd(x, i + 1); const q = r.getBoundingClientRect(); a.push([x.data[i], q.left - o.left + q.width / 2, q.top - o.top + q.height / 2, q.left - o.left, q.right - o.left]); } } host.__w = host.clientWidth; return host.__c = a; };
  // 지금 보이는 문장들: 밑줄과 칠하기는 칸이 놓인 글(all)과 반 넘게 짙어진 칸의 글(on), 글자색은 색이 두 단계 넘게 든 글
  window.__ink = () => { const A = [...document.querySelectorAll('.ls-ink > div')].map(g => { const host = g.parentElement.parentElement, C = __chars(host); let all = '', on = '', k = -1, y = 0, x = 0;
      [...g.children].forEach((c, i) => { const l = parseFloat(c.style.left), t = parseFloat(c.style.top), w = parseFloat(c.style.width), h = parseFloat(c.style.height), up = h < 8 ? 26 : 0, z = C.filter(q => q[2] > t - up && q[2] < t + h && q[1] > l && q[1] < l + w).map(q => q[0]).join(''); all += z; if (+c.style.opacity >= .5){ on += z; k = i; x = l + w; y = t; } });
      return { all, on, o: +g.style.opacity, row: k, x, y, n: g.children.length, id: (host.closest('.pt') || {}).id || 'h2', top: host.getBoundingClientRect().top + y }; });
    if (A.length || !CSS.highlights.get('ls-3')) return A;
    const R = [2, 3].flatMap(i => [...CSS.highlights.get('ls-' + i)]).sort((a, b) => a.compareBoundaryPoints(0, b)); if (!R.length) return [];
    const q = R[R.length - 1], c = q.getBoundingClientRect(); return [{ all: '', on: __let(R.map(String).join('')), o: 1, row: 0, x: c.right, y: 0, n: R.length, id: (q.startContainer.parentElement.closest('.pt') || {}).id || 'h2', top: c.top }]; };
};
