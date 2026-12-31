/* 무료 사이트(깃허브 페이지)의 일꾼: 한 번 연 글과 그림, 소리, 글꼴을 이 기기에 두어 인터넷이 없어도 다시 열리게 한다.
   tools/gospels/assemble.py가 @V@(글 자료의 판)를 채워 저장소 뿌리의 sw.js로 만든다. 아티팩트에서는 쓰지 않는다. */
const V = "5de8e648c0", SHELL = "shell", DATA = "data", PICS = "pics", FONT = "font", ROOT = new URL("./", self.location).href;
self.addEventListener("install", e => e.waitUntil(caches.open(SHELL).then(c => Promise.all(["./", "manifest.webmanifest", "icons/icon-192.png"].map(u => c.add(new Request(u, { cache: "reload" }))))).then(() => caches.open(DATA)).then(c => c.add(new Request("data/meta.js?v=" + V, { cache: "reload" }))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil((async () => {  // 판이 바뀌면, 이 기기에 둔 책들을 새 판으로 바꾸어 둔다(새것을 받지 못하면 옛것을 두었다가 다음에). 옛 글은 주소(?v=)가 달라 새 화면에 섞이지 않는다
  await self.clients.claim(); const c = await caches.open(DATA);
  for (const r of await c.keys()){ if (!new URL(r.url).search || r.url.endsWith("?v=" + V)) continue; const u = r.url.replace(/\?.*/, "?v=" + V); if (await c.match(u) || await fetch(u).then(x => x.ok && c.put(u, x).then(() => true)).catch(() => false)) await c.delete(r); }
})()));
async function kept(name, req, max){  // 있으면 그것을, 없으면 받아서 적어 둔다
  const c = await caches.open(name), hit = await c.match(req); if (hit) return hit;
  const r = await fetch(req); if (r.ok || r.type === "opaque") c.put(req, r.clone()).then(async () => { if (max){ const k = await c.keys(); for (const x of k.slice(0, Math.max(0, k.length - max))) await c.delete(x); } }).catch(() => {}); return r;
}
async function page(req){  // 화면은 새것이 먼저다. 4초 안에 오지 않거나 인터넷이 없으면 적어 둔 것
  const c = await caches.open(SHELL), old = () => c.match("./"), net = fetch(req).then(r => { if (r.ok) c.put("./", r.clone()).catch(() => {}); return r; });
  try { const r = await Promise.race([net, new Promise(ok => setTimeout(ok, 4000))]); return r && r.ok ? r : await old() || r || net; } catch (_) { return await old() || Response.error(); }
}
self.addEventListener("fetch", e => {
  const q = e.request; if (q.method !== "GET" || q.headers.has("range")) return; const u = new URL(q.url);
  if (u.href.startsWith(ROOT)){
    const p = u.href.slice(ROOT.length).split(/[?#]/)[0]; if (q.mode === "navigate") return p === "" || p === "index.html" ? e.respondWith(page(q)) : undefined;
    if (/^(data|sound|icons)\//.test(p) || p === "manifest.webmanifest") e.respondWith(kept(DATA, q)); else if (p.startsWith("images/")) e.respondWith(kept(PICS, q, 700)); return;
  }
  if (u.host === "fonts.gstatic.com" || u.host === "fonts.googleapis.com") e.respondWith(kept(FONT, q));
});
