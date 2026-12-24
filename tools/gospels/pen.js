// 손으로 긋는 밑줄(12/23 사용자 요청: “보기에 너무 인공적이야. 자연스럽고 부드럽고 아날로그적으로 … 툭툭 끊어지지 않고 목소리 스피드를 따라 빠르면 빠르게 느리면 느리게”).
// 앱(template.html)과 ‘목소리 고르기’(tools/voice/pick/src.html)가 함께 쓴다. 둘을 빌드할 때 PEN 자리에 이 글이 그대로 들어간다.
//   pen(칸, 어절들, 결, 차례, { o, calm }) → { el, to(ms), go([ms…], T0, dt), fade(짙기 또는 [짙기…], T0, dt) }.  어절 = { t: 읽기 시작하는 때, e: 끝나는 때, x, x1, y, h: 칸 안의 자리 }.  결 = crayon(색연필)·pencil(연필)·nib(펜)
// 선은 어절마다 끊지 않고 한 줄로 이어진다. 끝은 어절의 때를 지나는 꺾은선을 앞뒤 0.26초로 고르게 한 길을 따라가서, 목소리가 빠르면 빨라지고 느리면 느려진다. 어절의 때를 어림으로만 아는 목소리에는 훨씬 넓게 고른다(calm).
// 가는 끝은 살짝 흐려지고, 선의 처음은 가볍게 대고 마지막은 힘을 빼며 뗀다(12/24 새벽에 끝을 또렷하게 바꿨다가, 낮에 다시 전처럼: “끝부분 약간 흐린 게 전이 나은 것 같아”).
// 글줄 하나의 선은 처음에 한 번만 끝까지 그려 두고, 오른쪽 끝이 흐려지는 칸(mask)을 옮기며 드러낸다.
// go는 앞으로 갈 길(dt ms마다의 때)을 한꺼번에 화면 쪽(컴포지터)에 맡긴다. 화면마다 다시 그리지 않아서 휴대폰이 목소리를 들려주는 데 힘을 쓸 수 있다.
const pen = (() => {
  const KIND = {  // w 굵기, v 굵기가 바뀌는 폭, rough 가장자리의 거칢, soft 가장자리가 풀리는 폭, tooth 결이 옅어지는 만큼(0이면 없음. 1이면 구멍이 난다), press 눌러 쓴 힘의 가장 약한 곳과 센 곳, a 짙기, wob 손 떨림, low 글자에서 떨어진 만큼, tip 끝이 옅게 시작해 다 짙어지는 길이(px)
    crayon: { w: 3, v: .26, rough: .5, soft: 1.1, tooth: .4, press: [.5, .78], a: .94, wob: 1, low: 2, tip: 10 },
    pencil: { w: 1.5, v: .18, rough: .16, soft: 1, tooth: .1, press: [.5, .8], a: .92, wob: .8, low: 2.2, tip: 20 },  // 옅고 고르게, 구멍 없이(12/23 사용자 요청: “색이랑 질감 있는 게 튀지 않게 … 구멍 안 뚫리게”)
    nib: { w: 2, v: .62, rough: 0, soft: .5, tooth: 0, press: [1, 1], a: .92, wob: .95, low: 1.6, tip: 9 }
  };
  const R = new Float32Array(4096); for (let i = 0, s = 20261223; i < 4096; i++){ s = (Math.imul(s, 1664525) + 1013904223) >>> 0; R[i] = s / 4294967296; }
  const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ease = x => { x = lim(x); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
  const n1 = (x, k) => { const i = Math.floor(x); return mix(R[(i + k) & 4095], R[(i + 1 + k) & 4095], ease(x - i)); };
  const at2 = (i, j, k) => R[(Math.imul(i, 2654435) ^ Math.imul(j, 1597334) ^ k) & 4095];
  const n2 = (x, y, k) => { const i = Math.floor(x), j = Math.floor(y), u = ease(x - i), v = ease(y - j); return mix(mix(at2(i, j, k), at2(i + 1, j, k), u), mix(at2(i, j + 1, k), at2(i + 1, j + 1, k), u), v); };
  const LEN = 720, TALL = 8, BOX = 14, Q = 24, W = [];
  for (let i = 0, z = 0; i <= Q; i++){ W[i] = 1 + Math.cos(Math.PI * (i / Q * 2 - 1)); z += W[i]; if (i === Q) for (let j = 0; j <= Q; j++) W[j] /= z; }
  const strips = new Map();
  function strip(kind, rgb, d){  // 긴 선 한 줄의 결을 한 번만 그려 두고, 줄마다 다른 곳에서 잘라 쓴다
    const key = kind + rgb + d; if (strips.has(key)) return strips.get(key);
    const K = KIND[kind], [r, g, b] = rgb.match(/[\d.]+/g).map(Number), st = Math.max(1, Math.round(d)), w = Math.round(LEN * d / st) * st, h = Math.round(TALL * d), c = document.createElement("canvas"), run = (x, f) => mix(f(x), f(x - LEN), ease((x - LEN + 60) / 60)); c.width = w; c.height = h;  // run: 끝을 처음과 이어, 돌려 써도 이음매가 없다
    const x2 = c.getContext("2d", { willReadFrequently: true }), im = x2.createImageData(w, h), o = im.data, soft = Math.max(K.soft, 1 / d), far = (soft + K.rough) / 2;
    for (let X = 0; X < w; X++){
      const x = X / d, half = K.w / 2 * (1 + K.v * run(x, x => (n1(x / 41, 211) - .5) * 1.5 + (n1(x / 13, 701) - .5) * .5)), low = 1 - mix(K.press[0], K.press[1], run(x, x => n1(x / 58, 901) * .7 + n1(x / 17, 1301) * .3));
      for (let Y = 0; Y < h; Y++){
        const y = (Y + .5) / d - TALL / 2, off = Math.abs(y) - half; if (off > far) continue;  // 선에서 먼 곳은 비어 있다
        let a = lim(.5 - (off - K.rough * (n2(x / .9, y / .9, 77) - .5)) / soft);
        if (a > 0 && K.tooth){ const t = n2(x / .95, y / .6, 9) * .62 + n2(x / 2.3, y / 1.4, 31) * .38; a *= mix(1, ease((t - low) / .3 + .5), K.tooth); }
        const i = (Y * w + X) * 4; o[i] = r; o[i + 1] = g; o[i + 2] = b; o[i + 3] = Math.round(a * K.a * 255);
      }
    }
    x2.putImageData(im, 0, 0); if (strips.size > 5) strips.delete(strips.keys().next().value); strips.set(key, c); return c;
  }
  const dyes = {}, tint = kind => dyes[kind + (document.documentElement.dataset.read || "")] ||= (() => { const e = document.createElement("div"); e.className = "pen " + kind; e.hidden = true; document.body.append(e); const c = getComputedStyle(e).color; e.remove(); return c; })();  // 결의 빛깔(밝은 화면과 어두운 화면). 한 번만 알아본다
  const ride = (el, k, v, T0, dt) => { const a = el.animate({ [k]: v }, { duration: dt * (v.length - 1), easing: "linear", fill: "both" }); a.startTime = T0; return a; };  // 때 T0부터 dt마다 v를 지나가게 맡긴다
  // 흐린 끝: 가는 끝은 옅을 뿐 아니라 가늘기도 해서(다 그은 곳의 6할 굵기), 그만큼을 짙기에 얹었다. 끝에서 tip만큼 안쪽부터 다 짙다
  const veil = F => `linear-gradient(90deg,${[1, .875, .75, .625, .5, .375, .25, .125, 0].map(u => { const v = ease(u); return `rgba(0,0,0,${(v * (.6 + .4 * v)).toFixed(3)}) calc(100% - ${u * F}px)`; }).join()})`;
  function row(q, K, S, d, k, snap){  // 글줄 하나에 긋는 선: 다 그려 둔 선(c)과 그것을 드러내는 칸(box). 칸과 선을 서로 반대로 옮겨서 선은 제자리에 있고 드러난 곳만 넓어진다. 칸은 흐린 끝(F)만큼 더 길다
    const x = snap(q.x - .2 - R[k & 4095] * .9, 0), y = snap(q.y + q.h + K.low - BOX / 2 - .5, 1), len = q.x1 + .2 + R[(k + 1) & 4095] * 1.2 - x, L = Math.max(6, Math.round(len * d)), T = Math.round(BOX * d), c = document.createElement("canvas"), box = document.createElement("div"), st = Math.max(1, Math.round(d)), w = L / d, F = K.tip, M = veil(F);
    c.width = L; c.height = T; c.style.cssText = `position:absolute;left:0;top:0;will-change:transform;width:${w}px;height:${T / d}px`; box.style.cssText = `position:absolute;overflow:hidden;contain:strict;will-change:transform;left:${x}px;top:${y}px;width:${w + F}px;height:${T / d}px;visibility:hidden;-webkit-mask-image:${M};mask-image:${M}`; box.append(c);
    const g = c.getContext("2d", { willReadFrequently: true }), from = Math.floor(R[(k + 2) & 4095] * LEN) * st, tilt = (R[(k + 3) & 4095] - .5) * 1.5 * Math.min(1, len / 220), wob = x => ((n1(x / 105, k + 40) - .5) * 1.7 + (n1(x / 36, k + 900) - .5) * .55 + tilt * (x / len - .5)) * K.wob * d, A = 4.4 * d, Z = L - 8 * d;
    for (let X = 0, m; X < L; X += m){  // 가운데는 8px씩 기울여 붙이고(1/8의 품으로 같은 모습), 두 끝은 잘게 나눠 가늘고 옅게
      const sx = (from + X) % S.width, end = X < A || X >= Z, a = end ? ease((X / d + 1.6) / 6) : 1, z = end ? ease((L - X) / d / 8) : 1, t = (.3 + .7 * a) * (.48 + .52 * z); m = Math.min(end ? st : Math.max(st, Math.min(Math.round(8 * d), Math.ceil(Z - X))), L - X, S.width - sx);
      const y0 = T / 2 + wob(X / d); g.globalAlpha = (.8 + .2 * a) * (.72 + .28 * z); g.setTransform(1, (T / 2 + wob((X + m) / d) - y0) / m, 0, 1, X, y0); g.drawImage(S, sx, 0, m, S.height, 0, -S.height * t / 2, m, S.height * t);
    }
    let was = null, A2 = [], open = false; const mv = v => `translateX(${v}px)`, put = v => {  // v: 흐린 끝의 가운데가 있는 자리(px). -F/2면 아무것도 안 보이고 w+F/2면 다 보인다
      for (const a of A2) a.cancel(); A2 = []; if (v === was) return; was = v; const e = v - w - F / 2, all = e >= 0; box.style.visibility = v > -F / 2 ? "" : "hidden"; box.style.transform = all ? "" : mv(e); c.style.transform = all ? "" : mv(-e); if (all !== open){ open = all; box.style.maskImage = box.style.webkitMaskImage = all ? "none" : M; }  // 다 그은 줄은 가리개 없이 둔다(휴대폰의 품을 아낀다)
    }; put(-F / 2);
    return { box, s: q.s, w, to(p){ put(lim(p, -F / 2, w + F / 2)); }, go(P, T0, dt){  // P: 앞으로 갈 자리들(px)
      const v = P.map(p => lim(p, -F / 2, w + F / 2)); if (v.every(x => x === v[0])) return put(v[0]);
      const e = v.map(x => x - w - F / 2), N = [ride(box, "transform", e.map(mv), T0, dt), ride(c, "transform", e.map(x => mv(-x)), T0, dt)], z = v.at(-1); if (z === w + F / 2){ put(z - .01); } else put(z); A2 = N;
    } };
  }
  // 어절의 때를 어림으로만 아는 목소리에서: 그 어림대로 빨라졌다 느려졌다 하면 끊기는 것처럼 보인다. 앞뒤 calm(ms)만큼 빠르기를 넓게 고르되, 처음과 끝의 때와 선의 길이는 그대로 둔다
  function level(T, P, calm){
    const a = T[0], z = T.at(-1), n = Math.ceil((z - a) / 40), dt = (z - a) / n, r = Math.min(n - 1, Math.round(calm / dt)), V = [], all = P.at(-1) - P[0]; if (n < 4 || all <= 0) return [T, P];
    for (let i = 0, j = 0, p = P[0]; i < n; i++){ const u = a + (i + 1) * dt; while (j < T.length - 2 && T[j + 1] < u) j++; const q = mix(P[j], P[j + 1], lim((u - T[j]) / (T[j + 1] - T[j]))); V.push(q - p); p = q; }
    const U = V.map((_, i) => { let s = 0; for (let d = -r; d <= r; d++){ const m = i + d; s += (1 + Math.cos(Math.PI * d / (r + 1))) * V[m < 0 ? -1 - m : m < n ? m : 2 * n - 1 - m]; } return s; }), k = all / U.reduce((a, b) => a + b, 0); let p = P[0];
    return [[a, ...U.map((_, i) => a + (i + 1) * dt)], [p, ...U.map(v => p += v * k)]];
  }
  const make = (host, B, kind, k = 0, { o = host.getBoundingClientRect(), calm = 0 } = {}) => {  // o: 칸의 자리(이미 재어 두었으면 넘겨준다. 다시 재느라 화면을 붙잡지 않게). calm: 빠르기를 고르는 폭(level)
    const el = document.createElement("div"), d = window.devicePixelRatio || 1, rows = [], K = KIND[kind], H = calm ? 130 : 260; let T = [], P = [], s = 0, dim = null;
    el.className = "pen " + kind; el.style.cssText = "position:absolute;inset:0";
    const snap = (v, y) => { const a = y ? o.top : o.left; return Math.round((a + v) * d) / d - a; };
    B.forEach((b, i) => {  // 어절의 때와 선의 길이를 잇는다
      let r = rows.at(-1); const n = B[i + 1], p = B[i - 1]; if (!r || b.y - r.y > r.h * .5) rows.push(r = { s, x: b.x, x1: b.x, y: b.y, h: b.h }); else s += Math.max(0, b.x - r.x1);
      let t = b.t; if (p && t > p.e + 1){ const q = Math.min(180, (t - p.e) * .42); T[T.length - 1] += q; t -= q; }  // 마디 사이의 짧은 쉼은 앞뒤로 나눠, 선이 멈추지 않고 천천히 지나가게 한다
      T.push(t); P.push(s); s += Math.max(0, b.x1 - Math.max(b.x, r.x1)); r.x1 = Math.max(r.x1, b.x1); if (!n || n.t > b.e + 1){ T.push(b.e); P.push(s); }
    });
    for (let i = 1; i < T.length; i++) if (T[i] <= T[i - 1]) T[i] = T[i - 1] + 1; if (calm) [T, P] = level(T, P, calm);
    T.unshift(T[0] - 90); P.unshift(-K.tip / 2 - 1); T.push(T.at(-1) + 110); P.push(s + K.tip / 2 + 2);  // 종이에 대기까지 0.09초, 떼기까지 0.11초. 여기에 앞뒤로 H만큼 더 고르게 한다
    const S = strip(kind, tint(kind), d), Z = rows.map((q, i) => row(q, K, S, d, Math.floor(R[(k * 7 + i * 13) & 4095] * 4000), snap)), end = T.length - 1; el.append(...Z.map(r => r.box)); host.append(el);
    const at = t => { let v = 0; for (let i = 0, j = 0; i <= Q; i++){ const u = t + (i / Q * 2 - 1) * H; while (j < end - 1 && T[j + 1] < u) j++; v += W[i] * mix(P[j], P[j + 1], lim((u - T[j]) / (T[j + 1] - T[j]))); } return v; };
    return { el, at, to(t){ const p = at(t); for (const r of Z) r.to(p - r.s); }, go(t, T0, dt){ const p = t.map(at); for (const r of Z) r.go(p.map(v => v - r.s), T0, dt); },
      fade(o, T0, dt){ const a = dim, v = o.length ? o : [o]; dim = v.some(x => x !== v[0]) ? ride(el, "opacity", v, T0, dt) : null; if (a) a.cancel(); const z = String(+v.at(-1).toFixed(3)); if (el.style.opacity !== z) el.style.opacity = z; } };
  };
  make.warm = kind => { strip(kind, tint(kind), window.devicePixelRatio || 1); };  // 듣기를 누르기 전에, 화면이 한가할 때 결을 미리 그려 둔다
  return make;
})();
