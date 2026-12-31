// ── 기기 목소리(12/31 사용자: “클로드 없는 다른 사람도 이용할 수 있었으면 좋겠어. 배포하는 것처럼”) ──
  // 휴대폰이나 컴퓨터에 들어 있는 한국어 목소리(speechSynthesis)를 클로드의 tts와 같은 이름(speak·add·stop·pause·resume·setRate·onLine·onPosition·onState)으로 감싼다.
  // 그래서 줄 나누기, 밑줄, 장면 소리, 이어 듣기가 그대로 된다. 클로드 목소리가 없는 화면에서만 쓴다(안드로이드의 클로드 앱에는 이 목소리도 없다).
  // 다른 점(brief): 소리를 가운데에서 이을 수 없다. 안드로이드에서는 pause가 곧 끝냄이라서, 멈췄다 이으면 그 문장의 처음부터 읽고, 빠르기를 바꾸면 그 문장부터 새 빠르기로 읽는다
  async function deviceVoice(){
    const S = window.speechSynthesis, U = window.SpeechSynthesisUtterance; if (!S || typeof U !== "function" || !S.getVoices) return null;
    const good = v => /natural|online|neural/i.test(v.name) ? 3 : /google|yuna|유나/i.test(v.name) ? 2 : v.default ? 1 : 0;
    const pick = () => { try { return S.getVoices().filter(v => /^ko([-_]|$)/i.test(v.lang || "")).sort((a, b) => good(b) - good(a))[0] || null; } catch (_) { return null; } };
    let v = pick(); if (!v) v = await new Promise(ok => { let n = 0; const id = setInterval(() => { const x = pick(); if (x || ++n > 15){ clearInterval(id); ok(x); } }, 200); });  // 목소리 목록은 늦게 온다(크롬에서 0.5초쯤). 3초까지 기다린다
    if (!v) return null;
    const H = { line: [], position: [], state: [] }, on = k => f => { H[k].push(f); return () => { H[k] = H[k].filter(x => x !== f); }; }, tell = (k, e) => H[k].forEach(f => f(e)), now = () => performance.now();
    let Q = [], n = 0, run = 0, st = "idle", rate = 1, beat = 0, guard = 0, busy = 0, held = null, armed = false;  // Q: 맡은 줄들, n: 지금 읽는 줄. run: 이 번호가 바뀌면 앞의 말에서 오는 소식은 버린다. busy: 앞의 말을 끊은 뒤 이때까지 기다린다(크롬은 끊자마자 맡긴 말을 잃어버린다). held: 말하는 동안 잡아 두지 않으면 끝났다는 소식이 오지 않는다
    const set = (state, reason) => { if (state === st && !reason) return; st = state; tell("state", reason ? { state, reason } : { state }); };
    const quiet = () => { run++; clearInterval(beat); clearTimeout(guard); if (S.speaking || S.pending){ S.cancel(); busy = now() + 120; } };
    const finish = (reason, code) => { const calls = new Set(Q.map(q => q.c)); Q = []; n = 0; quiet(); set("idle", reason); for (const c of calls) if (c.left) c.no({ code, reason, message: code }); };
    function next(){
      const q = Q[n], my = ++run; clearInterval(beat); clearTimeout(guard); if (!q){ Q = []; n = 0; set("idle", "completed"); return; }
      const start = () => {
        if (my !== run) return; const u = held = new U(q.text), most = (q.text.length / 3 / rate + 8) * 1000; let t0 = 0, idle = 0; u.voice = v; u.lang = "ko-KR"; u.rate = rate;
        const done = () => { if (my !== run) return; n++; const c = q.c, last = !--c.left; next(); if (last) c.ok({ playedMs: 0 }); };
        const begin = () => { if (my !== run || t0) return; clearTimeout(guard); t0 = now(); set("speaking"); tell("line", { line: n, id: q.id }); beat = setInterval(() => { if (my !== run) return; tell("position", { ms: now() - t0, line: n, id: q.id }); if (now() - t0 > most){ S.cancel(); busy = now() + 120; done(); } else if (S.speaking || S.pending) idle = 0; else if (++idle > 8) done(); }, 100); };  // 다 읽고도 끝났다고 알려 주지 않는 기기가 있다. 0.8초 넘게 조용하면 끝난 것으로 본다. 말하는 중이라고 하면서 소리가 끊긴 채 멈춰 있으면(most: 아주 느린 목소리의 두 배쯤) 다음 문장으로 넘어간다
        u.onstart = begin; u.onend = () => { begin(); done(); };
        u.onerror = e => { if (my !== run) return; const w = e && e.error; w === "interrupted" || w === "canceled" ? finish("interrupted", "stopped") : finish("unavailable", { "not-allowed": "no_gesture", "audio-busy": "busy", network: "upstream_error" }[w] || "unavailable"); };
        guard = setTimeout(() => { if (my === run && !t0) S.speaking ? begin() : finish("unavailable", "unavailable"); }, 5000);  // 시작했다고 알려 주지 않는 기기
        if (S.paused) S.resume(); S.speak(u);
      };
      const w = Math.max(busy - now(), q.gapBeforeMs || 0); if (w > 0) setTimeout(start, w); else start();
    }
    const put = (what, opt, fresh) => new Promise((ok, no) => {
      const L = (Array.isArray(what) ? what : [{ text: String(what) }]).filter(x => x && x.text), c = { ok, no, left: L.length }; if (opt && opt.rate) rate = opt.rate; if (!L.length) return ok({ playedMs: 0 });
      if (fresh && Q.length) finish("replaced", "stopped"); const idle = !Q.length; Q.push(...L.map(x => ({ text: x.text, id: x.id, gapBeforeMs: x.gapBeforeMs, c }))); if (idle){ n = 0; set("starting"); next(); }
    });
    addEventListener("pagehide", () => { if (Q.length) finish("hidden", "stopped"); });  // 페이지를 떠나도 말이 이어지지 않게
    return {
      brief: true, voice: v.name || "ko", speak: (w, o) => put(w, o, true), add: (w, o) => put(w, o, false), stop: async () => { if (Q.length) finish("stopped", "stopped"); },
      pause: async () => { if (!Q.length || st === "paused") return; quiet(); set("paused"); }, resume: async () => { if (st === "paused") next(); }, setRate: async r => { rate = r; },
      onLine: on("line"), onPosition: on("position"), onState: on("state"),
      arm(){ if (armed) return; armed = true; try { const u = new U(" "); u.volume = 0; S.speak(u); } catch (_) {} }  // 아이폰은 손이 닿은 바로 그 순간에 한 번 말하게 해야 그다음부터 소리를 내준다
    };
  }
