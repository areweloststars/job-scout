// 움직이는 그림(마가복음, 12/22 사용자 요청: “그림을 정적으로 움직이게 애니메이션 … 음량은 안나와도 되, 유튜브 썸네일처럼 …
// 영상 자막으로는 본문 나오기 전 요점해설한 것이 자막으로”). 그림이 화면에 들어오면 소리 없이 천천히 움직이고, 요점 해설이 자막으로 흐른다.
// 원본 그림 + 깊이 지도(R) + 영역 지도(물·하늘·나뭇잎)를 WebGL2로 그린다. WebGL2가 없으면 그림을 옮기고 키우기만 한다.
// 원본은 tools/gospels/motion/motion.js이고, build.py가 data/motion.js로 옮긴다. 마가복음을 열 때만 불러온다.
"use strict";
(() => {
  const LEAD = 1.1, TAIL = 2.6;
  const still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const wait = c => Math.min(6.2, Math.max(2.2, 1 + .118 * c.length));  // 자막 한 토막이 떠 있는 시간(caps.py의 dur와 같음)
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
  const VS = `#version 300 es
  in vec2 a; out vec2 f; void main(){ f = vec2(a.x * .5 + .5, .5 - a.y * .5); gl_Position = vec4(a, 0., 1.); }`;
  const FS = `#version 300 es
  precision highp float;
  uniform sampler2D uImg, uAux, uMsk;
  uniform vec4 uIn, uView, uPar, uSky, uWat, uLum, uLumA, uDst, uMist, uRay;
  uniform vec4 uGl[8]; uniform vec4 uGc[8];
  uniform float uT, uFx, uAsp, uTree, uRoll, uSharp;
  uniform vec2 uPx;
  in vec2 f; out vec4 o;
  float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float noise(vec2 p){ vec2 i = floor(p), u = fract(p); u = u * u * (3. - 2. * u);
    return mix(mix(hash(i), hash(i + vec2(1., 0.)), u.x), mix(hash(i + vec2(0., 1.)), hash(i + vec2(1., 1.)), u.x), u.y); }
  float flick(vec2 p, float t){ float i = floor(t), u = fract(t); u = u * u * (3. - 2. * u); return mix(noise(p + i * 17.13), noise(p + i * 17.13 + 17.13), u); }  // 자리마다 저마다 때를 달리해 밝아졌다 어두워지는 값(네모 얼룩 없이)
  float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a * noise(p); p = p * 2.03 + 17.; a *= .5; } return s; }
  vec3 img(vec2 p){ return texture(uImg, uIn.xy + clamp(p, .002, .998) * uIn.zw, -.6).rgb; }
  vec3 imgS(vec2 p){ vec3 c = img(p); vec2 h = uPx * 1.1;
    vec3 b = (img(p + vec2(h.x, 0.)) + img(p - vec2(h.x, 0.)) + img(p + vec2(0., h.y)) + img(p - vec2(0., h.y))) * .25;
    return clamp(c + (c - b) * uSharp, 0., 1.); }
  vec3 amb(vec2 q){  // 그림이 닿지 않는 양옆·위아래: 그림을 크게 흐려 어둡게
    vec3 s = vec3(0.); for (int i = 0; i < 10; i++){ float a = float(i) * 2.39996, r = .03 + .012 * float(i); s += textureLod(uImg, uIn.xy + clamp(q + vec2(cos(a), sin(a)) * r, .01, .99) * uIn.zw, 5.).rgb; }
    return s * .1 * .46; }
  float dep(vec2 p){ return texture(uAux, clamp(p, .002, .998)).r; }
  void main(){
    vec2 g = f - .5;
    if (uRoll != 0.){ float A = uAsp * uView.z / uView.w, cr = cos(uRoll), sr = sin(uRoll); g.x *= A; g = mat2(cr, sr, -sr, cr) * g; g.x /= A; }
    vec2 p0 = uView.xy + g * uView.zw;
    vec2 ov = max(-p0, p0 - 1.) / uView.zw; float outm = max(ov.x, ov.y);
    // 깊이만큼 앞뒤가 다르게 움직이게: 가까운 층부터 훑어 처음 만나는 곳을 그린다
    vec2 V = uPar.xy - (p0 - uView.xy) * uPar.z; vec2 p = p0;
    if (abs(V.x) + abs(V.y) > .0004){
      float l = 1., pl = 1., pd = dep(p0 + V * (1. - uPar.w)), d = pd; const float N = 14.;
      for (int i = 0; i < 14; i++){ if (d >= l) break; pl = l; pd = d; l -= 1. / N; d = dep(p0 + V * (l - uPar.w)); }
      float a = d - l, b = pl - pd, k = a + b > .0001 ? clamp(b / (a + b), 0., 1.) : 1.;
      p = p0 + V * (mix(pl, l, k) - uPar.w);
    }
    vec3 m = texture(uMsk, clamp(p, .002, .998)).rgb * uFx;
    if (m.r > .01 && uWat.x > 0.){
      float s = mix(1.9, .75, clamp(p.y, 0., 1.)); vec2 q = vec2(p.x * uAsp, p.y);
      float n1 = noise(q * vec2(7., 19.) * s + vec2(uT * .22, uT * .1)), n2 = noise(q * vec2(5., 23.) * s - vec2(uT * .13, uT * .21));
      vec2 w = vec2(sin(q.y * uWat.y * s + uT * uWat.z + n1 * 5.), .55 * sin(q.y * uWat.y * 1.3 * s - uT * uWat.z * .8 + q.x * 9. + n2 * 6.));
      p += w * uWat.x * m.r * vec2(1. / uAsp, 1.) * mix(.55, 1.25, clamp(p.y, 0., 1.));
    }
    if (m.b > .01 && uTree > 0.){
      vec2 q = vec2(p.x * uAsp, p.y); float n = noise(q * 7. + vec2(uT * .25, 0.)), gust = .55 + .45 * sin(uT * .37 + q.x * 1.3);
      p += vec2(sin(uT * 1.05 + q.y * 21. + n * 6.) + .5 * sin(uT * 1.9 + q.x * 27.), .55 * sin(uT * 1.3 + q.x * 19. + n * 5.)) * uTree * m.b * gust * vec2(1. / uAsp, 1.);
    }
    vec3 c = imgS(p);
    if (m.g > .01 && uSky.w > 0.){
      vec2 fl = uSky.xy * m.g; float h = fract(uT / uSky.w), h2 = fract(h + .5);
      vec3 s = mix(img(p - fl * (h - .5)), img(p - fl * (h2 - .5)), abs(h * 2. - 1.)); c = mix(c, s, smoothstep(0., .35, m.g));
    }
    float lum = dot(c, vec3(.3, .59, .11)); vec2 q = vec2(p.x * uAsp, p.y);
    if (m.r > .01 && uWat.w > 0.){
      float gl = noise(vec2(q.x * 88. + uT * 1.1, q.y * 310. - uT * .6)) * noise(vec2(q.x * 61. - uT * .9, q.y * 230. + uT * .8));  // 물비늘: 가늘고 납작하게, 밝은 물결 위에서만
      c += vec3(.95, .97, 1.) * smoothstep(.34, .72, gl) * m.r * uWat.w * smoothstep(.22, .62, lum) * .75;
    }
    if (uLumA.y > 0.){  // 밝은 점(등불·불꽃)만 저마다 흔들리게
      vec2 e = smoothstep(uLum.xy, uLum.xy + .05, p) * (1. - smoothstep(uLum.zw - .05, uLum.zw, p));
      float k = smoothstep(uLumA.x, uLumA.x + .16, lum) * e.x * e.y, n = flick(p * vec2(uAsp, 1.) * 20., uT * uLumA.z) * .6 + flick(p * vec2(uAsp, 1.) * 38. + 5., uT * uLumA.z * 1.7) * .4;
      c *= 1. + uFx * k * uLumA.y * (n * 2. - .85);
    }
    for (int i = 0; i < 8; i++){
      if (uGl[i].w == 0.) continue;
      vec2 r = (p - uGl[i].xy) * vec2(uAsp, 1.); float fi = float(i), sp = uGc[i].w;
      float fk = .74 + .2 * (noise(vec2(uT * sp, fi * 7.3)) * 2. - 1.) + .08 * sin(uT * sp * 2.3 + fi * 2.1);
      float e = exp(-dot(r, r) / (uGl[i].z * uGl[i].z)); c += uGc[i].rgb * e * uGl[i].w * fk * uFx * (.3 + lum * 1.2);
    }
    if (uRay.z > 0.){
      vec2 r = (p - uRay.xy) * vec2(uAsp, 1.); float a = atan(r.x, r.y + .0001), L = length(r);
      float n = noise(vec2(a * 9. + uT * .10, uT * .05)) * .6 + noise(vec2(a * 21. - uT * .13, 3.)) * .4;
      c += vec3(1., .95, .84) * pow(n, 2.2) * uRay.z * uFx * exp(-L * uRay.w) * smoothstep(.0, .08, L) * (.35 + lum);
    }
    if (uMist.x > 0.){
      float n = fbm(vec2(q.x * uMist.y - uT * uMist.z, q.y * uMist.y * 1.9 + uT * uMist.z * .25)); float hgt = uMist.w > 0. ? smoothstep(uMist.w - .35, uMist.w + .15, p.y) : 1. - smoothstep(-uMist.w - .15, -uMist.w + .35, p.y);
      c = mix(c, vec3(.80, .78, .74) * (.45 + lum), smoothstep(.42, .85, n) * uMist.x * hgt * uFx);
    }
    if (uDst.x > 0.){
      for (int L = 0; L < 2; L++){
        float fl = float(L), S = uDst.y * (1. + fl * .8); vec2 r = q * S + vec2(uT * uDst.z * (.5 + fl * .4), -uT * uDst.z * (.35 + fl * .25)) + fl * 13.7, id = floor(r);
        vec2 h = vec2(hash(id + 1.7), hash(id + 9.1)), ctr = .5 + (h - .5) * .7 + .08 * vec2(sin(uT * .6 + h.x * 40.), cos(uT * .5 + h.y * 40.));
        float tw = .5 + .5 * sin(uT * (.7 + h.x) + h.y * 60.), sz = mix(.018, .05, h.y);
        c += vec3(1., .93, .78) * smoothstep(sz, 0., length(fract(r) - ctr)) * step(.45, h.x) * tw * uDst.x * uFx * (.25 + lum);
      }
    }
    float vg = dot(g, g); c *= 1. - .3 * uFx * smoothstep(.12, .62, vg);
    float edge = smoothstep(-.0015, .0015, outm); if (edge > 0.) c = mix(c, amb(mix(vec2(.12), vec2(.88), f)), edge); o = vec4(c, 1.);
  }`;

  // ── 그리는 판: 한 장만 만들어, 지금 움직이는 그림 위로 옮겨 다닌다 ──
  let gl = null, cv = null, U = {}, broken = false;
  const tex = {};
  function glInit(){
    if (gl || broken) return !!gl;
    cv = document.createElement("canvas"); cv.className = "mv-cv"; cv.setAttribute("aria-hidden", "true");
    try { gl = cv.getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: "low-power" }); } catch (_) {}
    if (!gl){ broken = true; return false; }
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x) || "shader"); return x; };
    try {
      const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr) || "link");
      gl.useProgram(pr);
      const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const a = gl.getAttribLocation(pr, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
      const n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++){ const nm = gl.getActiveUniform(pr, i).name; U[nm.replace("[0]", "")] = gl.getUniformLocation(pr, nm); }
      ["uImg", "uAux", "uMsk"].forEach((k, i) => { gl.uniform1i(U[k], i); tex[k] = gl.createTexture(); });
    } catch (e) { console.warn("motion", e); gl = null; broken = true; return false; }
    cv.addEventListener("webglcontextlost", e => { e.preventDefault(); gl = null; broken = true; stop(); });
    return true;
  }
  function put(k, i, src, mip){
    gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[k]);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, src);
    if (mip) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }
  const sheets = new Map();
  function sheet(mvs){  // 장마다 한 장: 깊이·영역 지도를 바둑판으로 모은 그림
    const key = mvs.img; if (sheets.has(key)) return sheets.get(key);
    const p = new Promise((ok, no) => {
      const im = new Image(), local = mvs.img; im.decoding = "async";
      im.onload = () => ok(im); im.onerror = () => { if (im.getAttribute("src") !== local) im.src = local; else no(Error("sheet")); };
      im.src = mvs.ia && location.protocol !== "file:" ? mvs.ia : local;
    });
    sheets.set(key, p); return p;
  }
  function cell(im, mvs, i){
    const S = mvs.s, c = document.createElement("canvas"); c.width = c.height = S; const x = c.getContext("2d");
    if (i == null || i < 0){ x.fillStyle = "#000"; x.fillRect(0, 0, S, S); }
    else x.drawImage(im, (i % mvs.n) * S, Math.floor(i / mvs.n) * S, S, S, 0, 0, S, S);
    return c;
  }

  // ── 카메라: 열쇠 자리(자막 번호, x, y, 확대)를 매끄럽게 잇는다. 처음과 끝은 그림 전체 ──
  function plan(v, fa){
    const a = v.w / v.h, fit = Math.min(fa / a, a / fa), T = [LEAD]; v.c.forEach(c => T.push(T[T.length - 1] + wait(c)));
    const at = i => { const k = clamp(Math.floor(i), 0, v.c.length), r = i - k; return k >= v.c.length ? T[v.c.length] : mix(T[k], T[k + 1], r); };
    const end = T[v.c.length] + TAIL, K = [[0, .5, .5, fit]];
    v.k.forEach(([i, x, y, z], n) => K.push([Math.max(at(i), 2.3 + n * .2), x, y, z]));  // 처음 2초 남짓은 그림 전체에서 다가간다
    K.push([end - .7, .5, .5, fit], [end, .5, .5, fit]);
    return { a, fit, T, end, K };
  }
  function cam(P, fa, t, lift){
    const K = P.K; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
    const A = K[i], B = K[i + 1], u = clamp((t - A[0]) / Math.max(.01, B[0] - A[0]), 0, 1), w = clamp((u - .32) / .68, 0, 1), s = u * u * (3 - 2 * u), e = i === 0 || i >= K.length - 3 ? s : .1 * u + .9 * w * w * (3 - 2 * w);  // 닿은 자리에 잠시 머물렀다가 다음으로
    const z = Math.exp(mix(Math.log(A[3]), Math.log(B[3]), e));
    let vw = 1 / z, vh = 1 / z; if (P.a > fa) vw = fa / P.a / z; else vh = P.a / fa / z;
    let x = mix(A[1], B[1], e), y = mix(A[2], B[2], e) + vh * (lift || 0);  // lift: 자막에 가리는 만큼 바라보는 곳을 틀 위쪽에 둔다
    x = vw >= 1 ? .5 : clamp(x, vw / 2 + .004, 1 - vw / 2 - .004); y = vh >= 1 ? .5 : clamp(y, vh / 2 + .004, 1 - vh / 2 - .004);
    return { x, y, z, vw, vh };
  }

  // ── 재생 ──
  let cur = null, raf = 0, last = 0;
  const vis = new Map();
  function load(fig){
    const v = fig._mv; if (v.ready) return v.ready;
    const img = v.img;
    v.ready = Promise.all([
      img.complete && img.naturalWidth ? Promise.resolve() : new Promise((ok, no) => { img.loading = "eager"; img.addEventListener("load", ok, { once: true }); setTimeout(() => no(Error("img")), 20000); }),
      sheet(v.mvs)
    ]).then(([, sh]) => { v.dep = cell(sh, v.mvs, v.m.i); v.msk = cell(sh, v.mvs, v.m.j); return true; });
    v.ready.catch(() => { v.ready = null; });
    return v.ready;
  }
  const arr = (x, n) => { const r = new Float32Array(n); (x || []).slice(0, n).forEach((q, i) => { r[i] = q; }); return r; };
  function bind(v){  // 이 그림의 그림·지도·효과 값을 판에 올린다
    const m = v.m, fx = m.fx || {};
    put("uImg", 0, v.img, true); put("uAux", 1, v.dep, false); put("uMsk", 2, v.msk, false);
    gl.uniform4fv(U.uIn, m.a); gl.uniform1f(U.uAsp, v.P.a); gl.uniform1f(U.uSharp, .38);
    gl.uniform2f(U.uPx, 1 / (v.img.naturalWidth * m.a[2]), 1 / (v.img.naturalHeight * m.a[3]));
    v.w = fx.water ? [fx.water[0], fx.water[1] || 60, fx.water[2] || 1.4, fx.water[3] == null ? .5 : fx.water[3]] : [0, 60, 1.4, 0]; gl.uniform4fv(U.uWat, v.w);
    gl.uniform4fv(U.uSky, arr(fx.sky ? [fx.sky[0], fx.sky[1], 0, fx.sky[2] || 16] : [0, 0, 0, 0], 4));
    gl.uniform1f(U.uTree, fx.tree || 0);
    gl.uniform4fv(U.uLum, arr(fx.lum, 4)); gl.uniform4fv(U.uLumA, arr(fx.lum ? [fx.lum[4], fx.lum[5], fx.lum[6] || 3, 0] : [], 4));
    gl.uniform4fv(U.uDst, arr(fx.dust, 4)); gl.uniform4fv(U.uMist, arr(fx.mist, 4)); gl.uniform4fv(U.uRay, arr(fx.ray, 4));
    const G = new Float32Array(32), C = new Float32Array(32);
    (fx.glow || []).slice(0, 8).forEach((g, i) => { G.set(g.slice(0, 4), i * 4); C.set(g[4] || [1, .72, .38, 5], i * 4); });
    gl.uniform4fv(U.uGl, G); gl.uniform4fv(U.uGc, C);
  }
  function size(v){
    const r = v.box.getBoundingClientRect(); if (r.width < 10) return false;
    v.fa = r.width / r.height; v.P = plan({ w: v.m.a[2] * v.iw, h: v.m.a[3] * v.ih, c: v.m.c, k: v.m.k }, v.fa);
    if (gl){ let d = Math.min(window.devicePixelRatio || 1, 2); const mx = 1.15e6; d = Math.min(d, Math.sqrt(mx / (r.width * r.height)));
      const w = Math.round(r.width * d), h = Math.round(r.height * d); if (cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); }
    v.lift = Math.min(.17, 62 / r.height * .5);
    return true;
  }
  function draw(v){
    const t = v.t, P = v.P, k = cam(P, v.fa, t, v.lift), m = v.m, fx = m.fx || {};
    const inn = clamp((k.z - P.fit) / Math.max(.08, 1.12 - P.fit), 0, 1), amt = (m.p == null ? 1 : m.p) * inn * inn * (3 - 2 * inn);
    const run = v.run, fade = clamp(t / 1.6, 0, 1) * clamp((P.end - t) / 1.2, 0, 1);
    const sx = Math.sin(run * .42) * .0085 + (k.x - .5) * .034, sy = Math.sin(run * .31 + 1.1) * .0045 + (k.y - .5) * .02;
    if (gl){
      gl.uniform4f(U.uView, k.x, k.y, k.vw, k.vh); gl.uniform4f(U.uPar, sx * amt * 1.5, sy * amt * 1.5, clamp((k.z - 1) * .17, 0, .09) * (m.p == null ? 1 : m.p), .45);
      let hush = 1; if (fx.calm){ const c = clamp((t - P.T[fx.calm[0]]) / 3.2, 0, 1); hush = mix(1, fx.calm[1], c * c * (3 - 2 * c)); gl.uniform4f(U.uWat, v.w[0] * hush, v.w[1], v.w[2], v.w[3]); }  // 바람이 그치면 물결도 잦아든다
      gl.uniform1f(U.uT, run); gl.uniform1f(U.uFx, fade); gl.uniform1f(U.uRoll, fx.roll ? Math.sin(run * .55) * fx.roll * amt * fade * hush : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    } else {  // WebGL2가 없을 때: 그림을 옮기고 키우기만
      const s = k.z / P.fit; v.stage.style.transform = `translate(${((.5 - k.x) * s * 100).toFixed(3)}%,${((.5 - k.y) * s * 100).toFixed(3)}%) scale(${s.toFixed(4)})`;
    }
    let i = -1; for (let j = 0; j < m.c.length; j++) if (t >= P.T[j] && t < P.T[j + 1]) { i = j; break; }
    if (i !== v.ci){ v.ci = i; if (i < 0) v.cc.classList.remove("on"); else { v.cs.textContent = m.c[i].replace(/(\d)([–-])(?=\d)/g, "$1$2\u2060"); v.cc.classList.add("on"); } }
    v.bar.style.transform = `scaleX(${clamp(t / P.end, 0, 1).toFixed(4)})`;
  }
  const covered = () => document.hidden || !!document.querySelector("#ask:not([hidden]), #vw:not([hidden])");
  function tick(now){
    raf = 0; if (!cur) return;
    const dt = Math.min(.1, (now - last) / 1000); last = now;
    if (!cur.hold && !covered()){ cur.run += dt; cur.t += dt; if (cur.t >= cur.P.end){ cur.t = 0; } draw(cur); }
    raf = requestAnimationFrame(tick);
  }
  function icon(v){ v.fig.classList.toggle("is-hold", !!v.hold); v.btn.setAttribute("aria-label", v.hold ? "그림 움직이기" : "그림 멈추기"); v.btn.setAttribute("aria-pressed", String(!v.hold)); }
  function stop(){
    if (!cur) return; const v = cur; cur = null; if (raf) cancelAnimationFrame(raf); raf = 0;
    v.fig.classList.remove("is-on"); v.cc.classList.remove("on"); v.ci = -2; v.t = 0; v.bar.style.transform = "scaleX(0)"; if (v.stage) v.stage.style.transform = "";
  }
  async function play(fig, byHand){
    const v = fig._mv; if (cur === v) return; stop(); cur = v; v.hold = false; v.t = 0; v.ci = -2;
    try { await load(fig); } catch (_) { if (cur === v) cur = null; return; }
    if (cur !== v || !fig.isConnected) return;
    glInit();
    if (gl){ v.box.insertBefore(cv, v.cc); }
    if (!size(v)) { cur = null; return; }
    if (gl){ try { bind(v); } catch (e) { console.warn("motion", e); gl = null; broken = true; cv.remove(); } }  // 다른 곳 그림이라 못 읽으면 옮기기만
    v.run = v.run || Math.random() * 40; draw(v); fig.classList.add("is-on"); icon(v); last = performance.now(); if (!raf) raf = requestAnimationFrame(tick);
  }
  function choose(){  // 화면에 가장 많이, 가운데 가까이 보이는 그림 하나만 움직인다
    let best = null, bs = 0;
    for (const [fig, r] of vis){ if (!fig.isConnected){ vis.delete(fig); continue; } if (r < .5) continue;
      const b = fig._mv.box.getBoundingClientRect(), s = r - Math.abs((b.top + b.bottom) / 2 - innerHeight / 2) / innerHeight * .6; if (s > bs || !best){ bs = s; best = fig; } }
    if (cur && (!cur.fig.isConnected || (vis.get(cur.fig) || 0) < .2)) stop();
    if (best && (!cur || (cur.fig !== best && (vis.get(cur.fig) || 0) < .75)) && !best._mv.off && (!still || best._mv.want)) play(best);
  }
  let ct = 0; const later = () => { clearTimeout(ct); ct = setTimeout(choose, 220); };
  const io = "IntersectionObserver" in window ? new IntersectionObserver(es => { for (const e of es) if (e.target._mvf) vis.set(e.target._mvf, e.intersectionRatio); later(); }, { threshold: [0, .2, .5, .75, .95] }) : null;
  addEventListener("scroll", later, { passive: true });
  addEventListener("resize", () => { if (cur && size(cur)) draw(cur); });

  function setup(fig, m, mvs){
    const box = fig.querySelector(".mv-f"), img = box.querySelector("img"), stage = box.querySelector(".mv-s");
    const cc = document.createElement("div"); cc.className = "mv-cc"; cc.setAttribute("aria-hidden", "true"); const cs = document.createElement("span"); cc.append(cs);
    const bw = document.createElement("i"), bar = document.createElement("b"); bw.className = "mv-bar"; bw.append(bar);
    const btn = document.createElement("button"); btn.type = "button"; btn.className = "mv-b";
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="pz" d="M7 5h3.6v14H7zM13.4 5H17v14h-3.6z"/><path class="pl" d="M8 4.8v14.4L19.4 12z"/></svg>';
    box.append(cc, bw, btn);
    const v = fig._mv = { fig, box, img, stage, cc, cs, bar, btn, m, mvs, iw: +img.getAttribute("width"), ih: +img.getAttribute("height"), t: 0, ci: -2, hold: false };
    box._mvf = fig; v.btn.setAttribute("aria-label", "그림 움직이기");
    const toggle = () => {
      if (cur === v){ v.hold = !v.hold; v.off = v.hold; icon(v); if (!v.hold) last = performance.now(); }
      else { v.off = false; v.want = true; play(fig); }
    };
    btn.addEventListener("click", e => { e.stopPropagation(); toggle(); });
    box.addEventListener("click", e => { if (e.target === btn || img.classList.contains("img-on")) return; toggle(); });  // 꾹 눌러 고른 그림이면 그대로 둔다
    if (io) io.observe(box); if (still) fig.classList.add("is-hold");
  }
  window.gospelMotion = (panel, ep) => {  // 한 장을 그린 뒤 부른다
    stop(); vis.clear(); if (io) io.disconnect();
    if (!ep.mvs) return;
    ep.points.forEach((p, i) => { const fig = panel.querySelectorAll(".pt")[i]?.querySelector("figure.mv"); if (fig && p.mv) setup(fig, p.mv, ep.mvs); });
    later();
  };
  window.gospelMotion._ = { cam, plan, get cur(){ return cur; }, play, stop, draw, size, get gl(){ return gl; } };  // 점검용
  document.dispatchEvent(new Event("gospels:motion"));
})();
