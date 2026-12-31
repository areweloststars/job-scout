// 장면 연출(12/24 사용자 요청: “본문에 나온 배경을 너가 분석해서 필요한 상황을 사운드로 너가 연출해줘 … 청각과 시각 효과를 통해서 오감으로 생생하게 성경 구절을 경험하고”)
// 듣는 동안 읽는 절에 맞춰 배경 소리, 낱말에서 한 번 나는 소리, 화면의 빛, 감각 한 줄을 바꾼다. 무엇을 언제 낼지는 content/{책}/scene.py가 정하고, 소리는 sound/에 있다(tools/sound/make.py가 만든다)
//   get(책) 연출표 받기 · set(책, 장, 시각표, 배) 장을 놓기(배: 목소리마다 소리의 크기를 맞춘다) · step(때) 지금 읽는 자리(ms) · run(참/거짓) 소리 내기와 멈추기 · end() 걷기 · wake() 누른 순간에 소리 길 열기 · pick(이름, 값) 고른 것 바꾸기 · taste(이름) 그 크기로 들려주기
// 영화관처럼(12/26 사용자 요청: “배경음효과 음향 조절가능하게 … 상황에 맞게 다양하고 정교하게 … 마치 영화관에서 음향 나오는 것처럼 몰두할 수 있게”)
//   크기는 배경·효과음(·음악)을 막대로 따로. 배경은 같은 소리를 다른 자리에서 둘 틀어 양옆으로 넓히고, 말이 쉬는 틈에 살아났다가 말이 시작되기 직전에 물러난다
//   효과음은 왼쪽·오른쪽과 멀고 가까움, 그 자리(집·회당·굴·마당·산)의 울림을 갖는다. 장면마다 정해 둔 작은 소리(x)는 때와 자리를 바꿔 가며 드문드문 난다
const STAGE = (() => {
  const data = {}, AC = window.AudioContext || window.webkitAudioContext, sky = $("sky"), cap = $("lb-sc"), tag = $("lb-sp"), BED = .35, HIT = .7;  // BED·HIT: 연출표의 1과 0dB이 이 크기다. 처음에는 소희 목소리에 맞춰 보통을 1로 두었는데, 클로드 목소리가 묻힌다고 하셔서(12/24) 배경 10dB·한 번 나는 소리 13dB 줄이고, 말소리가 놓이는 높이(1–4kHz)를 더 비웠다
  const LV = x => x > 80 ? .692 * (x / 80) ** 4.75 : x > 0 ? .32 * (x / 50) ** 1.64 : 0, OLD = { off: 0, low: 30, mid: 50, high: 80 }, KEYS = ["bed", "hit", "mus"];  // 막대의 자리(0–100) → 크기. 50이 전의 ‘보통’, 30과 80이 ‘작게’와 ‘크게’. 80을 넘으면 더 빨리 커져 100은 80의 세 배(영화관만큼)
  const own = store.get("gospels.listen.stage", null) || {}, was = own.vol in OLD ? OLD[own.vol] : 50, pc = v => typeof v === "number" && v >= 0 && v <= 100 ? Math.round(v) : was, set0 = { bed: pc(own.bed), hit: pc(own.hit), mus: pc(own.mus), light: own.light !== false, sense: own.sense !== false, names: own.names !== false };
  let cx = null, amp, gap, vol, bus, duck, hduck, swell, mdip, top = 1, on = false, T = null, cur = -1, at = -1e9, nap = 0, side = 0, look = "", said = "", capT = 0, name = "", tagT = 0, hi = 0, rest = true, bits = [], room = ""; const got = new Map(), live = new Map(), shots = new Set(), rooms = {};
  window.gospelScene = (b, d) => { data[b] = d; };
  const has = b => !!(byId[b] && byId[b].stage), off = () => !AC || !KEYS.some(k => set0[k]);
  function get(b){  // 연출표. 받지 못해도 듣기는 그대로 된다
    if (!has(b) || data[b]) return Promise.resolve(); const s = document.createElement("script"); s.src = typeof dat === "function" ? dat(b + "/scene.js") : `data/${b}/scene.js`;
    return new Promise(r => { s.onload = s.onerror = () => { s.remove(); r(); }; setTimeout(r, 4000); document.head.append(s); });
  }
  // ── 때 ──
  const bare = s => s.replace(/[^가-힣0-9A-Za-z]/g, ""), num = k => { const [c, v] = k.split(":"); return c * 1000 + +v; }, dB = g => 10 ** ((g * .85 - 1.5) / 20);
  function plot(b, n, d){  // 연출표를 이 목소리의 시각표에 맞춘다. S: 장면 [{ t, l 빛, b 소리들, c 한 줄 }…], C: 한 번 나는 소리 [{ t, s, g }…]
    const X = data[b] && data[b][n]; if (!X) return null; const L = d.L, S = [], C = [], at = new Map(); let k = null, last = -1;
    const K = L.map(([v], i) => { if (v !== "") k = String(v).includes(":") ? String(v) : `${n}:${v}`; if (k){ if (!at.has(k)) at.set(k, []); at.get(k).push(i); } return k; }), V0 = X.s.map(x => num(x[0]));
    L.forEach((x, i) => { const v = num(K[i] || K.find(Boolean)); let j = 0; V0.forEach((a, q) => { if (a <= v) j = q; }); if (j !== last){ const [, l, b, c] = X.s[j]; S.push({ t: i ? Math.max(L[i - 1][2].at(-1) + 150, x[2][0] - 2400) : -1, v: x[2][0], l, b: b.map(([s, g, p]) => [s, g ** .75, p]), c, ...X.s[j][4] }); last = j; } });
    const find = (v, w) => {  // 그 절에서 그 낱말의 자리: [마디, 때]. 끝에 >가 붙은 낱말은 끝나는 때
      const I = at.get(v); if (!I) return null; let all = ""; const M = []; for (const i of I) L[i][1].split(" ").forEach((x, j) => { for (const c of bare(x)){ all += c; M.push([i, j]); } });
      const q = bare(w), f = all.indexOf(q), e = w.endsWith(">"); if (f < 0) return null; const [i, j] = M[e ? f + q.length - 1 : f]; return [i, L[i][2][j + (e ? 1 : 0)]];
    };
    for (const [v, w, s, g, o] of X.c){
      const y = find(v, w); if (!y) continue; const t = y[1];
      if (s[0] !== "=" || s === "=swell"){ C.push({ t: t + (o && o.w || 0), s, g: dB(g), o }); continue; }
      const a = S.findLast(x => x.t <= t); S.splice(S.indexOf(a) + 1, 0, { ...a, t, b: [], x: null, cut: s === "=hush" ? 1.6 : .7 }); const z = S[S.indexOf(a) + 2]; if (z && z.t - t < 1500) z.t = Math.max(z.t, z.v - 250);  // 고요 바로 뒤의 장면은 말이 다시 시작될 때 들어온다
       // 바람이 그치거나(=calm) 고요해지는(=hush) 때
    }
    // Q: 말하는 사람 [{ t, z, w: ‘이름|마음’ }…]. 화면 차례의 따옴표마다 하나씩(content/책/cast.py). 같은 사람의 말이 곧 이어지면 그대로 둔다
    const Q = [], W = X.w || [], H = X.h || {}; let q = 0, o = null;
    L.forEach((x, i) => { if (i < 2) return; const h = H[K[i]]; x[1].split(" ").forEach((w, j) => { if (w.includes("“") || (h && !o && w.includes("‘"))) o = { t: x[2][j], w: h && !w.includes("“") ? h : W[q++] }; if (o && /”/.test(w) || (o && h && /’[^’]*$/.test(w))){ o.z = x[2][j + 1]; const p = Q[Q.length - 1]; if (p && o.w && p.w === o.w && o.t - p.z < 2600) p.z = o.z; else if (o.w) Q.push(o); o = null; } }); });
    const V = []; for (const [, , w] of L){ const a = w[0], z = w[w.length - 1], p = V[V.length - 1]; if (p && a - p[1] < 420) p[1] = Math.max(p[1], z); else V.push([a, z]); }  // V: 말소리가 이어지는 동안. 이 사이의 틈에서 배경이 살아난다
    const R = (X.b || []).map(([v, w, sec]) => [(find(v, w) || [-1])[0], sec]).filter(x => x[0] >= 0);  // R: 문장이 끝난 뒤 말을 더 쉬는 곳 [마디, 초]
    return { S, C: C.sort((a, b) => a.t - b.t), Q, V, R, loop: data[b].loop };
  }
  // ── 소리 ──
  const now = () => cx.currentTime, ramp = (p, v, sec, t = now()) => { p.cancelScheduledValues(t); p.setTargetAtTime(v, t, sec / 3); };
  const node = (v, to) => { const g = cx.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
  function wake(){  // 누른 순간에 불러야 휴대폰이 소리를 내준다
    if (off()) return; if (!cx){ try { cx = new AC({ latencyHint: "playback" }); } catch (_) { return; }
      const lim = cx.createDynamicsCompressor(); lim.threshold.value = -12; lim.knee.value = 6; lim.ratio.value = 12; lim.attack.value = .003; lim.release.value = .2; lim.connect(node(.535, cx.destination));  // .535: 브라우저의 누르개가 스스로 5.4dB 키우는 것을 되돌린다
      amp = node(0, lim); gap = cx.createBiquadFilter(); gap.type = "peaking"; gap.frequency.value = 2000; gap.Q.value = .6; gap.gain.value = -8; gap.connect(amp);  // 말소리가 놓이는 높이를 비운다
      vol = {}; for (const k of KEYS) vol[k] = node(LV(set0[k]), k === "mus" ? amp : gap); duck = node(1, vol.bed); hduck = node(1, vol.hit); swell = node(1, duck); mdip = node(1, vol.mus); bus = { bed: node(BED, swell), hit: node(HIT, hduck), mus: node(BED, mdip) }; }
    if (cx.state !== "running") cx.resume().catch(() => {});
  }
  // 그 자리의 울림: 길이(초), 섞는 크기, 높은 소리의 끝(Hz), 먼저 되돌아오는 소리(ms). 울림은 여기서 그때 만든다
  const ROOM = { house: [.45, .16, 4200, [6, 11, 19]], hall: [1.9, .3, 3600, [17, 31, 48]], cave: [2.6, .42, 1900, [9, 24, 41]], court: [.9, .2, 4600, [14, 33]], hills: [1.8, .16, 2400, [210, 370, 590]] };
  function echo(r){  // 울림을 거치는 길. 자리마다 하나씩 만들어 둔다
    if (!ROOM[r]) return null; if (rooms[r]) return rooms[r]; const [sec, wet, top, E] = ROOM[r], R = cx.sampleRate, n = Math.floor(sec * R), b = cx.createBuffer(2, n, R), c = cx.createConvolver();
    for (let q = 0; q < 2; q++){ const d = b.getChannelData(q); let y = 0; for (let i = 0; i < n; i++){ const u = i / n, k = 1 - Math.exp(-6.28 * top * (1 - .65 * u) / R); y += k * ((Math.random() * 2 - 1) * Math.exp(-6.9 * u) - y); d[i] = y; } for (const [j, ms] of E.entries()){ const i = Math.floor(ms * R / 1000 * (1 + .09 * q)); for (let m = 0; m < 24 && i + m < n; m++) d[i + m] += .55 * .7 ** j * (1 - m / 24) * (m % 2 ? -.4 : 1); } }
    c.buffer = b; c.connect(node(wet, bus.hit)); return rooms[r] = c;
  }
  const pan = (p, to) => { if (!cx.createStereoPanner){ return to; } const n = cx.createStereoPanner(); n.pan.value = p; n.connect(to); return n; };
  function load(s){  // 풀어 둔 소리. 배경은 여덟, 한 번 나는 소리는 스물넷까지만 갖고 있는다
    let p = got.get(s); if (p){ got.delete(s); got.set(s, p); return p; }
    p = fetch(`sound/${s}.mp3`).then(r => { if (!r.ok) throw new Error("http " + r.status); return r.arrayBuffer(); }).then(x => cx.decodeAudioData(x)); got.set(s, p); p.catch(() => got.delete(s));
    for (const [loops, most] of [[true, 8], [false, 24]]){ const k = [...got.keys()].filter(x => !!(T && T.loop[x]) === loops); for (const x of k.slice(0, Math.max(0, k.length - most))) if (!live.has(x)) got.delete(x); } return p;
  }
  function lay(s, g, sec, p){  // 배경 하나를 이 크기로. 새 장면의 처음에는 조금 크게 들려주고 곧 말 아래로 물러난다
    let x = live.get(s); if (x && Math.abs(x.v - g) < .01) return; const first = !x;
    if (first){ live.set(s, x = { g: cx.createGain() }); x.g.gain.value = 0; x.g.connect(bus.bed);
      load(s).then(b => { if (live.get(s) !== x) return; const L = T ? T.loop[s] || b.duration - .5 : b.duration - .5, w0 = Math.random() * L; x.n = (p == null ? [[-.8, 0], [.8, .43]] : [[p, 0]]).map(([a, k]) => { const n = cx.createBufferSource(); n.buffer = b; n.loop = true; n.loopStart = .25; n.loopEnd = .25 + L; n.connect(pan(a, p == null ? node(.72, x.g) : x.g)); n.start(0, .25 + (w0 + k * L) % L); return n; }); rise(); }, () => { if (live.get(s) === x) live.delete(s); }); }
    const rise = () => { ramp(x.g.gain, x.v * (first ? 1.15 : 1), sec); if (first) x.g.gain.setTargetAtTime(x.v, now() + sec + .6, 1); }; x.v = g; if (!first) rise();
  }
  function drop(s, sec){ const x = live.get(s); if (!x) return; live.delete(s); ramp(x.g.gain, 0, sec); setTimeout(() => { try { for (const n of x.n || []) n.stop(); } catch (_) {} x.g.disconnect(); }, sec * 1700 + 200); }
  function mix(sec = 2.6){  // 지금 장면의 배경들로 바꾼다
    if (!cx || off()) return; const q = T && T.S[cur], B = q ? q.b : [], out = q && q.cut || sec; for (const s of [...live.keys()]) if (!B.some(b => b[0] === s)) drop(s, out); if (on || taste.on) for (const [s, g, p] of B) lay(s, g, sec, p);
    if (q && q.cut > 1) for (const n of shots) ramp(n.gain, 0, 1.2); room = q && q.r || ""; strew();
  }
  function strew(){  // 장면에 드문드문 나는 작은 소리들: [소리, 몇 초마다, 크기 dB]. 때와 자리, 멀기를 그때그때 바꾼다
    bits.forEach(clearTimeout); bits = []; const q = T && T.S[cur]; if (!on || !q || !q.x || !set0.hit) return;
    q.x.forEach(([s, sec, g], i) => { const go = u => { bits[i] = setTimeout(() => { shot({ s, g: dB(g + Math.random() * 4 - 3), o: { p: Math.random() * 1.7 - .85, d: .25 + Math.random() * .45, r: .93 + Math.random() * .14 } }); go(.5 + Math.random()); }, sec * 1000 * u); }; go(.12 + Math.random() * .5); });
  }
  function breathe(t){  // 말이 쉬는 틈에 배경과 효과음을 살리고(말소리 자리도 열어 준다), 말이 시작되기 직전에 물린다
    const H = T.V; while (hi < H.length && H[hi][1] + 90 <= t) hi++; while (hi && H[hi - 1][1] + 90 > t) hi--; const w = H[hi] ? H[hi][0] - t : 1e9, q = w > 190, far = w > 900; if (q === rest || !cx) return; rest = q;  // far: 길게 쉬는 곳(장면이 바뀌거나 숨을 고르는 곳)에서는 크게 살아나고, 문장 사이의 짧은 틈에서는 조금만(들썩이지 않게)
    ramp(duck.gain, !q ? 1 : far ? 2.6 : 1.6, q ? .6 : .18); ramp(hduck.gain, !q ? 1 : far ? 2.2 : 1.4, q ? .3 : .18); ramp(gap.gain, !q ? -8 : far ? -1 : -4, q ? .5 : .18); ramp(mdip.gain, q ? 1.5 : 1, q ? .9 : .3);
  }
  function ready(){  // 이 장면과 다음 장면의 소리를 미리 풀어 둔다
    if (!cx || !T || off()) return; const a = T.S[cur], z = T.S[cur + 2]; for (const q of [a, T.S[cur + 1]]) if (q) for (const [s] of [...q.b, ...(q.x || [])]) load(s).catch(() => {}); for (const c of T.C) if (c.s[0] !== "=" && c.t >= a.t && (!z || c.t < z.t)) load(c.s).catch(() => {});
  }
  function shot(c, free){  // 낱말에서 한 번. o: p 자리(-1 왼쪽 … 1 오른쪽), q 움직여 갈 자리, d 멀기(0–1), r 빠르기, n·e 몇 번을 몇 ms마다
    if (!cx) return; const o = c.o || {}, k = c.s.startsWith("mu-") ? "mus" : "hit"; if (c.s === "=swell"){ const t = now(); swell.gain.cancelScheduledValues(t); swell.gain.setTargetAtTime(c.g, t, .5); swell.gain.setTargetAtTime(1, t + 2.2, .9); return; } if (!set0[k]) return;
    const t0 = performance.now(); load(c.s).then(b => {
      if (!(on || free) || performance.now() - t0 > 700) return; const g = node(c.g * (1 - .25 * (o.d || 0))), p = k === "mus" ? bus.mus : pan(o.p || 0, bus.hit), e = k === "hit" && echo(room); g.connect(p); if (e) g.connect(e); let x = g; if (o.d){ x = cx.createBiquadFilter(); x.type = "lowpass"; x.frequency.value = 9500 * .13 ** o.d; x.connect(g); }
      const N = o.n || 1; for (let i = 0; i < N; i++){ const n = cx.createBufferSource(); n.buffer = b; n.playbackRate.value = (o.r || 1) * (i ? .95 + Math.random() * .1 : 1); n.connect(x); n.start(i ? now() + i * (o.e || 500) / 1000 * (.88 + Math.random() * .24) : 0); if (i === N - 1) n.onended = () => { shots.delete(g); setTimeout(() => { g.disconnect(); if (p.pan) p.disconnect(); }, 300); }; }
      if (o.q != null && p.pan){ p.pan.setValueAtTime(o.p || 0, now()); p.pan.linearRampToValueAtTime(o.q, now() + b.duration * .85); } shots.add(g);
    }, () => {});
  }
  function taste(k){  // 막대를 움직이면 그 크기로 들려준다. 멈춰 있을 때는 잠깐 소리 길을 열었다가 닫는다
    if (!T || off()) return; wake(); if (!cx) return; if (!on){ clearTimeout(nap); taste.on = true; ramp(amp.gain, top, .3); nap = setTimeout(() => { taste.on = false; if (on) return; ramp(amp.gain, 0, .5); nap = setTimeout(() => { if (!on && cx.state === "running") cx.suspend().catch(() => {}); }, 900); }, 2600); }
    if (k === "bed"){ if (!on){ ramp(duck.gain, 1, .1); mix(.5); } } else if (set0[k]){ const L = T.C.filter(c => c.s[0] !== "=" && c.s.startsWith("mu-") === (k === "mus")), c = L.reduce((a, b) => !a || Math.abs(b.t - at) < Math.abs(a.t - at) ? b : a, null); if (c) load(c.s).then(() => shot({ ...c, o: { ...c.o, n: 1 } }, true), () => {}); }
  }
  // ── 빛과 한 줄 ──
  const DIM = ["lamp", "fire", "dusk", "predawn", "night", "storm", "dark", "blackout"];
  function shine(l){ l = set0.light && l && l !== "day" ? l : ""; if (l === look) return; look = l; document.documentElement.toggleAttribute("data-dim", DIM.includes(l)); const E = [sky, $("veil")].map(x => x.children); for (const x of E) x[side].style.opacity = 0; if (!l) return; side = 1 - side; for (const x of E){ x[side].dataset.l = l; x[side].style.opacity = 1; } }  // 요점을 넘길 때 덮는 종이(#veil)에도 같은 빛을 입힌다
  function tell(c){ c = set0.sense && c || ""; if (c === said) return; const was = said; said = c; clearTimeout(capT); cap.style.opacity = 0; capT = setTimeout(() => { cap.textContent = c; cap.hidden = !c; if (c) requestAnimationFrame(() => { cap.style.opacity = 1; }); }, was ? 420 : 0); }
  function call(w){  // 말하는 사람: 말이 끝나고 잠깐 뒤에 거둔다
    w = set0.names && w || ""; if (w === name) return; const was = name; name = w; clearTimeout(tagT); const put = () => { tag.replaceChildren(); if (!w){ tag.hidden = true; return; } const [n, m] = w.split("|"), b = document.createElement("b"); b.textContent = n; tag.append(b, m || ""); tag.hidden = false; requestAnimationFrame(() => { tag.style.opacity = 1; }); };
    if (was){ tag.style.opacity = 0; tagT = setTimeout(put, w ? 180 : 320); } else put();
  }
  const paint = () => { const q = T && T.S[cur]; shine(q && q.l); tell(q && q.c); };
  // ── 듣기에서 부르는 것 ──
  function set(b, n, d, k = 1){ if (k !== top){ top = k; if (cx && on) ramp(amp.gain, top, .6); } T = plot(b, n, d); cur = -1; at = -1e9; hi = 0; call(""); if (!T){ mix(1); paint(); } }
  function step(t){
    if (!T) return; let i = T.S.length - 1; while (i > 0 && T.S[i].t > t) i--;
    if (i !== cur){ cur = i; paint(); mix(); ready(); }
    const w = T.Q.find(x => x.t - 120 <= t && t < x.z + 250); call(w && w.w);
    if (on && t > at && t - at < 1600) for (const c of T.C) if (c.t > at && c.t <= t) shot(c);  // 옮겨 갔으면 그 사이의 소리는 내지 않는다
    if (t > at || at - t > 1200) at = t; if (on) breathe(t);
  }
  const doze = () => { clearTimeout(nap); nap = setTimeout(() => { if (!on && !taste.on && cx.state === "running") cx.suspend().catch(() => {}); }, 1400); };
  function run(v){
    const w = !!v && !!T; if (w === on){ if (!v && cx && !taste.on && cx.state === "running") doze(); return; } v = on = w; clearTimeout(nap); if (!cx) return;  // 불러오는 중에 닫거나 멈춰도 소리 길을 닫는다
    if (v){ wake(); ramp(amp.gain, top, .6); rest = null; mix(1.6); ready(); } else { strew(); ramp(amp.gain, 0, .45); doze(); }
  }
  function end(){ run(false); T = null; cur = -1; at = -1e9; for (const s of [...live.keys()]) drop(s, .5); for (const g of shots) ramp(g.gain, 0, .3); paint(); call(""); }  // 길게 이어지는 한 번 소리도 거둔다(다음에 들을 때 이어서 나지 않게)
  function pick(k, v){
    set0[k] = v; store.set("gospels.listen.stage", set0); if (!KEYS.includes(k)){ paint(); if (!v && k === "names") call(""); return; }
    if (off()){ for (const s of [...live.keys()]) drop(s, .5); return; } const w = cx; wake(); if (!cx) return; if (!w && on) ramp(amp.gain, top, .6); ramp(vol[k].gain, LV(v), .25); if (on && !live.size) mix(.8); if (k === "hit" && on && v && !bits.length) strew(); ready(); if (!on && !taste.on){ clearTimeout(nap); nap = setTimeout(() => { if (!on) cx.suspend().catch(() => {}); }, 1400); }
  }
  const music = b => !!(data[b] && Object.values(data[b]).some(x => x.c && x.c.some(c => c[2].startsWith("mu-"))));
  const casts = b => !data[b] ? !!(byId[b] && byId[b].cast) : Object.values(data[b]).some(x => x.w && x.w.length);  // 말하는 사람이 적힌 책인지
  return { has, get, set, step, run, end, wake, pick, taste, music, casts, rests: () => T ? T.R : [], now: set0, peek: () => ({ T, cur, on, at, live: [...live.keys()], cx, vol, duck, hduck, room, rest, top, shots: [...shots].map(g => g.gain.value) }) };
})();
