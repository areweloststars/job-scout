const http = require('http'), fs = require('fs'), path = require('path');
const R = path.resolve(process.env.ROOT || path.join(__dirname, '../../..')), T = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.mp3': 'audio/mpeg', '.mp4': 'audio/mp4' };  // 저장소의 index.html을 그대로 띄운다(소리는 voice/에 있어야 한다). ROOT: 견줄 다른 판의 폴더
// BOOK: 어느 책으로 잴지. 책의 이름과 장의 수는 data/meta.js에서 읽는다
const BOOK = exports.BOOK = process.env.BOOK || 'mrk', META = (t => JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1)))(fs.readFileSync(path.join(R, 'data/meta.js'), 'utf8')); { const m = META.books.find(x => x.id === BOOK); exports.META = META; exports.NAME = m.name; exports.LAST = m.chapters; exports.UNIT = m.unit || '장'; exports.SOLO = !m.sound; }
// 앱의 저장소에 올린 ‘영화처럼’ 소리(/_blob/…)는 cast_assets.json으로 어느 책 몇 장인지 찾아 VOICE의 같은 파일을 준다: 올릴 자료 그대로 시험할 수 있다
const BLOB = {}; { const f = path.join(R, 'tools/gospels/cast_assets.json'); if (fs.existsSync(f)) for (const [b, m] of Object.entries(JSON.parse(fs.readFileSync(f, 'utf8')))) for (const [n, u] of Object.entries(m)) BLOB[u] = `${b}c-${String(n).padStart(2, '0')}.mp4`; }
// 시험에서는 셈한 시각표(reckon)와 글자 자리(map)를 밖에서 볼 수 있게 한다
const open = t => t.replace('const STAGE = (() => {', 'const STAGE = window.__STAGE = (() => {').replace('  function reckon(b, n){', '  window.__reckon = (b, n) => reckon(b, n); window.__map = (b, n, d) => { map(b, n, d); const r = V; V = null; return r; };\n$&');
exports.serve = () => http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), v = process.env.VOICE && (/^\/voice\/[\w-]+\.mp[34]$/.test(u) ? path.join(process.env.VOICE, path.basename(u)) : BLOB[u] && path.join(process.env.VOICE, BLOB[u])), f = v && fs.existsSync(v) ? v : path.join(R, u);  // VOICE: 저장소에 없는 목소리 파일이 있는 폴더
  if (!(f === v || f.startsWith(R)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()){ r.writeHead(404); return r.end(); }
  if (/index\.html$/.test(f)){ r.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); return r.end(open(fs.readFileSync(f, 'utf8'))); }
  const n = fs.statSync(f).size; r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream', 'Content-Length': n }); fs.createReadStream(f).pipe(r); }).listen(0);
// 화면에서 표시를 읽는 함수들(페이지 안에서 돈다). 밑줄은 그려진 점을 그대로 읽는다
exports.probe = () => {
  const L = /[가-힣A-Za-z0-9]/; window.__let = s => s.replace(/[^가-힣A-Za-z0-9]/g, '');
  // 칸 안의 글자들: [글자, 가운데 x, 가운데 y, 왼쪽, 오른쪽]
  window.__chars = host => { if (host.__c && host.__w === host.clientWidth) return host.__c; const o = host.getBoundingClientRect(), w = document.createTreeWalker(host, 4), a = []; for (let x; x = w.nextNode();){ if (x.parentElement.closest('sup, .ch, .tn, .bt-foot, button, .ls-ink')) continue; for (let i = 0; i < x.length; i++){ if (!L.test(x.data[i])) continue; const r = document.createRange(); r.setStart(x, i); r.setEnd(x, i + 1); const q = r.getBoundingClientRect(); a.push([x.data[i], q.left - o.left + q.width / 2, q.top - o.top + q.height / 2, q.left - o.left, q.right - o.left]); } } host.__w = host.clientWidth; return host.__c = a; };
  // 밑줄마다 글줄에 그어진 곳: x부터 a–z(px)까지 반 넘게 짙다. 선(canvas)은 처음부터 끝까지 그려져 있고, 그것을 가린 칸(box)이 옮겨 온 만큼만 보인다. 칸은 흐린 끝(F)만큼 더 길고, 끝의 자리는 흐린 끝의 가운데로 잰다
  const seen = new WeakMap(), span = c => { if (seen.has(c)) return seen.get(c); const w = c.width, h = c.height, D = c.getContext('2d').getImageData(0, 0, w, h).data, d = w / parseFloat(c.style.width); let a = -1, z = 0; for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) if (D[(y * w + x) * 4 + 3] >= 105){ if (a < 0) a = x; z = x + 1; break; } const r = { w: w / d, h: h / d, a: Math.max(0, a) / d, z: z / d }; seen.set(c, r); return r; };
  window.__rows = g => [...g.children].map(b => { const { w, h, a, z } = span(b.firstChild), q = getComputedStyle(b), t = new DOMMatrix(q.transform).e, F = parseFloat(b.style.width) - w; return { b, x: parseFloat(b.style.left), y: parseFloat(b.style.top) + h / 2, w, a, z: q.visibility === 'hidden' ? 0 : Math.max(0, Math.min(z, w + F / 2 + t)) }; });
  // 밑줄에 구멍이나 끊긴 곳이 있는지: 끝까지 그어진 글줄마다, 양 끝을 뺀 곳에서 가장 옅은 세로줄이 보통의 몇 배로 짙은지(1에 가까울수록 고르다)
  window.__thin = g => Math.min(1, ...[...g.children].map(b => { const c = b.firstChild, w = c.width, h = c.height, D = c.getContext('2d').getImageData(0, 0, w, h).data, d = w / parseFloat(c.style.width), m = []; for (let x = Math.ceil(9 * d); x < w - 9 * d; x++){ let v = 0; for (let y = 0; y < h; y++) v = Math.max(v, D[(y * w + x) * 4 + 3]); m.push(v); } if (m.length < 4 || m.at(-1) < 60) return 1; const q = [...m].sort((a, b) => a - b); return q[0] / q[q.length >> 1]; }));
  // 지금 보이는 문장들의 표시된 글(on)과 짙기(o)
  window.__ink = () => { const A = [...document.querySelectorAll('.ls-ink > .pen')].map(g => { const host = g.parentElement.parentElement, C = __chars(host), Z = __rows(g); let on = '', k = -1; Z.forEach((r, i) => { if (r.z > r.a){ on += C.filter(q => q[2] > r.y - 26 && q[2] < r.y - 3 && q[1] > r.x + r.a - 2 && q[1] < r.x + r.z).map(q => q[0]).join(''); k = i; } });
      const e = Z[Math.max(0, k)] || { x: 0, y: 0, z: 0 }; return { on, o: +(+getComputedStyle(g).opacity).toFixed(3), row: k, x: e.x + e.z, y: e.y, n: Z.length, id: (host.closest('.pt') || {}).id || 'h2', top: host.getBoundingClientRect().top + e.y, px: Z.reduce((a, r) => a + r.z - r.a, 0) }; });
    if (A.length || !CSS.highlights.get('ls-3')) return A;
    const R = [2, 3].flatMap(i => [...CSS.highlights.get('ls-' + i)]).sort((a, b) => a.compareBoundaryPoints(0, b)); if (!R.length) return [];
    const q = R[R.length - 1], c = q.getBoundingClientRect(); return [{ on: __let(R.map(String).join('')), o: 1, row: 0, x: c.right, y: 0, n: R.length, id: (q.startContainer.parentElement.closest('.pt') || {}).id || 'h2', top: c.top }]; };
};
