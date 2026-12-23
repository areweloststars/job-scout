// 손으로 긋는 밑줄(12/23 사용자 요청: “보기에 너무 인공적이야. 자연스럽고 부드럽고 아날로그적으로 … 툭툭 끊어지지 않고 목소리 스피드를 따라 빠르면 빠르게 느리면 느리게”).
// 앱(template.html)과 ‘목소리 고르기’(tools/voice/pick/src.html)가 함께 쓴다. 둘을 빌드할 때 PEN 자리에 이 글이 그대로 들어간다.
//   pen(칸, 어절들, 결, 차례) → { el, to(ms), go([ms…], T0, dt), fade(짙기 또는 [짙기…], T0, dt) }.  어절 = { t: 읽기 시작하는 때, e: 끝나는 때, x, x1, y, h: 칸 안의 자리 }.  결 = crayon(색연필)·pencil(연필)·nib(펜)
// 선은 어절마다 끊지 않고 한 줄로 이어진다. 끝은 어절의 때를 지나는 꺾은선을 앞뒤 0.26초로 고르게 한 길을 따라가서, 목소리가 빠르면 빨라지고 느리면 느려진다.
// 글줄 하나의 선은 처음에 한 번만 끝까지 그려 두고, 오른쪽을 가린 칸을 옮기며 드러낸다(12/24 사용자: “끝점을 흐릿하지 않고 나머지 선들과 같은 굵기와 선명함으로”). 그래서 가는 끝도 다 그은 곳과 똑같이 또렷하다.
// go는 앞으로 갈 길(dt ms마다의 때)을 한꺼번에 화면 쪽(컴포지터)에 맡긴다. 화면마다 다시 그리지 않아서 휴대폰이 목소리를 들려주는 데 힘을 쓸 수 있다.
const pen = (() => {
  const KIND = {  // w 굵기, v 굵기가 바뀌는 폭, rough 가장자리의 거칢, soft 가장자리가 풀리는 폭, tooth 결이 옅어지는 만큼(0이면 없음. 1이면 구멍이 난다), press 눌러 쓴 힘의 가장 약한 곳과 센 곳, a 짙기, wob 손 떨림, low 글자에서 떨어진 만큼
    crayon: { w: 3, v: .26, rough: .5, soft: 1.1, tooth: .4, press: [.5, .78], a: .94, wob: 1, low: 2 },
    pencil: { w: 1.5, v: .18, rough: .16, soft: 1, tooth: .1, press: [.5, .8], a: .92, wob: .8, low: 2.2 },  // 옅고 고르게, 구멍 없이(12/23 사용자 요청: “색이랑 질감 있는 게 튀지 않게 … 구멍 안 뚫리게”)
    nib: { w: 2, v: .62, rough: 0, soft: .5, tooth: 0, press: [1, 1], a: .92, wob: .95, low: 1.6 }
  };
  const R = new Float32Array(4096); for (let i = 0, s = 20261223; i < 4096; i++){ s = (Math.imul(s, 1664525) + 1013904223) >>> 0; R[i] = s / 4294967296; }
  const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ease = x => { x = lim(x); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
  const n1 = (x, k) => { const i = Math.floor(x); return mix(R[(i + k) & 4095], R[(i + 1 + k) & 4095], ease(x - i)); };
  const at2 = (i, j, k) => R[(Math.imul(i, 2654435) ^ Math.imul(j, 1597334) ^ k) & 4095];
  const n2 = (x, y, k) => { const i = Math.floor(x), j = Math.floor(y), u = ease(x - i), v = ease(y - j); return mix(mix(at2(i, j, k), at2(i + 1, j, k), u), mix(at2(i, j + 1, k), at2(i + 1, j + 1, k), u), v); };
  const LEN = 720, TALL = 8, BOX = 14, H = 260, Q = 24, W = [];
  for (let i = 0, z = 0; i <= Q; i++){ W[i] = 1 + Math.cos(Math.PI * (i / Q * 2 - 1)); z += W[i]; if (i === Q) for (let j = 0; j <= Q; j++) W[j] /= z; }
  const strips = new Map();
  function strip(kind, rgb, d){  // 긴 선 한 줄의 결을 한 번만 그려 두고, 줄마다 다른 곳에서 잘라 쓴다
    const key = kind + rgb + d; if (strips.has(key)) return strips.get(key);
    const K = KIND[kind], [r, g, b] = rgb.match(/[\d.]+/g).map(Number), st = Math.max(1, Math.round(d)), w = Math.round(LEN * d / st) * st, h = Math.round(TALL * d), c = document.createElement("canvas"), run = (x, f) => mix(f(x), f(x - LEN), ease((x - LEN + 60) / 60)); c.width = w; c.height = h;  // run: 끝을 처음과 이어, 돌려 써도 이음매가 없다
    const x2 = c.getContext("2d"), im = x2.createImageData(w, h), o = im.data, soft = Math.max(K.soft, 1 / d), far = (soft + K.rough) / 2;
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
  const ride = (el, k, v, T0, dt) => { const a = el.animate({ [k]: v }, { duration: dt * (v.length - 1), easing: "linear", fill: "both" }); a.startTime = T0; return a; };  // 때 T0부터 dt마다 v를 지나가게 맡긴다
  function row(q, K, S, d, k, snap){  // 글줄 하나에 긋는 선: 다 그려 둔 선(c)과 그것을 드러내는 칸(box). 칸과 선을 서로 반대로 옮겨서 선은 제자리에 있고 드러난 곳만 넓어진다
    const x = snap(q.x - .2 - R[k & 4095] * .9, 0), y = snap(q.y + q.h + K.low - BOX / 2 - .5, 1), len = q.x1 + .2 + R[(k + 1) & 4095] * 1.2 - x, L = Math.max(6, Math.round(len * d)), T = Math.round(BOX * d), c = document.createElement("canvas"), box = document.createElement("div"), st = Math.max(1, Math.round(d)), w = L / d, size = `width:${w}px;height:${T / d}px`;
    c.width = L; c.height = T; c.style.cssText = `position:absolute;left:0;top:0;will-change:transform;${size}`; box.style.cssText = `position:absolute;overflow:hidden;contain:strict;will-change:transform;left:${x}px;top:${y}px;${size};visibility:hidden`; box.append(c);
    const g = c.getContext("2d"), from = Math.floor(R[(k + 2) & 4095] * LEN) * st, tilt = (R[(k + 3) & 4095] - .5) * 1.5 * Math.min(1, len / 220), wob = x => ((n1(x / 105, k + 40) - .5) * 1.7 + (n1(x / 36, k + 900) - .5) * .55 + tilt * (x / len - .5)) * K.wob * d;
    for (let X = 0; X < L; X += st){ const e = Math.min(X + st / 2, L - X - st / 2) / (K.w * d / 2), t = e < 1 ? Math.sqrt(1 - (1 - Math.max(0, e)) ** 2) : 1, sx = (from + X) % S.width, m = Math.min(st, L - X, S.width - sx); g.drawImage(S, sx, 0, m, S.height, X, T / 2 + wob(X / d) - S.height * t / 2, m, S.height * t); }  // 두 끝은 연필심처럼 살짝만 둥글다. 짙기와 굵기는 끝까지 같다
    let was = 0, A = []; const mv = v => `translateX(${v}px)`, put = v => { for (const a of A) a.cancel(); A = []; if (v === was) return; was = v; box.style.visibility = v > 0 ? "" : "hidden"; box.style.transform = v < w ? mv(v - w) : ""; c.style.transform = v < w ? mv(w - v) : ""; };
    return { box, s: q.s, w, to(p){ put(lim(p, 0, w)); }, go(P, T0, dt){  // P: 앞으로 갈 자리들(px)
      const v = P.map(p => lim(p, 0, w)); if (v.every(x => x === v[0])) return put(v[0]);
      const N = [ride(box, "transform", v.map(x => mv(x - w)), T0, dt), ride(c, "transform", v.map(x => mv(w - x)), T0, dt)]; put(v.at(-1)); A = N;
    } };
  }
  const make = (host, B, kind, k = 0) => {
    const el = document.createElement("div"), d = window.devicePixelRatio || 1, o = host.getBoundingClientRect(), rows = [], T = [], P = [], K = KIND[kind]; let s = 0, dim = null;
    el.className = "pen " + kind; el.style.cssText = "position:absolute;inset:0"; host.append(el);
    const snap = (v, y) => { const a = y ? o.top : o.left; return Math.round((a + v) * d) / d - a; };
    B.forEach((b, i) => {  // 어절의 때와 선의 길이를 잇는다
      let r = rows.at(-1); const n = B[i + 1], p = B[i - 1]; if (!r || b.y - r.y > r.h * .5) rows.push(r = { s, x: b.x, x1: b.x, y: b.y, h: b.h }); else s += Math.max(0, b.x - r.x1);
      let t = b.t; if (p && t > p.e + 1){ const q = Math.min(180, (t - p.e) * .42); T[T.length - 1] += q; t -= q; }  // 마디 사이의 짧은 쉼은 앞뒤로 나눠, 선이 멈추지 않고 천천히 지나가게 한다
      T.push(t); P.push(s); s += Math.max(0, b.x1 - Math.max(b.x, r.x1)); r.x1 = Math.max(r.x1, b.x1); if (!n || n.t > b.e + 1){ T.push(b.e); P.push(s); }
    });
    T.unshift(T[0] - 90); P.unshift(-1); T.push(T.at(-1) + 110); P.push(s + 2.5); for (let i = 1; i < T.length; i++) if (T[i] <= T[i - 1]) T[i] = T[i - 1] + 1;
    const S = strip(kind, getComputedStyle(el).color, d), Z = rows.map((q, i) => row(q, K, S, d, Math.floor(R[(k * 7 + i * 13) & 4095] * 4000), snap)), end = T.length - 1; el.append(...Z.map(r => r.box));
    const at = t => { let v = 0; for (let i = 0, j = 0; i <= Q; i++){ const u = t + (i / Q * 2 - 1) * H; while (j < end - 1 && T[j + 1] < u) j++; v += W[i] * mix(P[j], P[j + 1], lim((u - T[j]) / (T[j + 1] - T[j]))); } return v; };
    return { el, at, to(t){ const p = at(t); for (const r of Z) r.to(p - r.s); }, go(t, T0, dt){ const p = t.map(at); for (const r of Z) r.go(p.map(v => v - r.s), T0, dt); },
      fade(o, T0, dt){ const a = dim, v = o.length ? o : [o]; dim = v.some(x => x !== v[0]) ? ride(el, "opacity", v, T0, dt) : null; if (a) a.cancel(); const z = String(+v.at(-1).toFixed(3)); if (el.style.opacity !== z) el.style.opacity = z; } };
  };
  make.warm = kind => { const e = document.createElement("div"); e.className = "pen " + kind; e.hidden = true; document.body.append(e); strip(kind, getComputedStyle(e).color, window.devicePixelRatio || 1); e.remove(); };  // 듣기를 누르기 전에, 화면이 한가할 때 결을 미리 그려 둔다
  return make;
})();
