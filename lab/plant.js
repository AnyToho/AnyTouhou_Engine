// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (c) 2026 ToFo (GitHub: AnyToho)
// LAB ONLY. Hides known delays on the page, in the WebGL functions and in the lab engine, and keeps the true amounts.
(() => {
  const plan = window.__PLAN || { bugs: [], start: 14000, len: 4000 };
  const now = performance.now.bind(performance), nativeTimeout = window.setTimeout.bind(window);
  const P = window.__P = { t0: 0, pic: 0, slot: -1, truth: plan.bugs.map(() => ({ ms: 0, n: 0 })), active: new Map(), log: [] };
  const spin = (ms) => { const a = now(); while (now() - a < ms); return now() - a; };
  let x = 1; const tiny = (n) => { for (let i = 0; i < n; i++) x = (x * 1664525 + 1013904223) | 0; };
  function hit(site) {
    const list = P.active.get(site); if (!list) return;
    for (const b of list) {
      const T = P.truth[b.id];
      if (b.tiny) { tiny(b.tiny); T.n++; continue; }
      if (b.done === P.pic || P.pic % (b.every || 1)) continue;
      if (b.once) { if (T.n >= b.once || now() - P.t0 < b.at + T.n * 700) continue; }
      b.done = P.pic; T.ms += spin(b.ms); T.n++;
    }
  }
  const siteOf = (b) => b.site;
  window.plantWrap = (site, f) => function () { hit(site); return f.apply(this, arguments); };
  const tick = setInterval.bind(window)(() => { if (window.Module && typeof Module === 'object' && !Module.plant) Module.plant = (n) => hit('c' + n); }, 200);
  let gl = null;
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) for (const [name, d] of Object.entries(Object.getOwnPropertyDescriptors(C.prototype))) {
    if (typeof d.value !== 'function' || name === 'constructor') continue;
    const f = d.value, site = 'w:' + name;
    C.prototype[name] = name === 'flush' ? function () { gl = this; picture(); hit(site); return f.call(this); } : function () { if (P.active.size) hit(site); return f.apply(this, arguments); };
  }
  function picture() {
    const t = now();
    if (!P.t0) P.t0 = t;
    P.pic++;
    const age = t - P.t0 - plan.start, slot = age < 0 ? -1 : Math.floor(age / plan.len), inside = age - slot * plan.len, on = slot >= 0 && inside > 250 && inside < plan.len - 750 ? slot : -1;
    if (on !== P.slot) { end(); P.slot = on; if (on >= 0) begin(on); }
    for (const b of P.calls || []) for (let i = 0; i < b.calls; i++) { gl[b.fn](b.arg); P.truth[b.id].n++; } // through the tracker's own wrapper: more calls, as a wasteful program would make
  }
  let stops = [];
  function end() { for (const s of stops) s(); stops = []; P.active = new Map(); P.calls = null; }
  function begin(slot) {
    for (const b of plan.bugs.filter((q) => q.slot === slot)) {
      const T = P.truth[b.id], work = () => { T.ms += spin(b.ms); T.n++; };
      const named = (f) => { const o = { [b.name]: function () { f(); } }; return o[b.name]; };
      if (b.calls) { (P.calls = P.calls || []).push(b); continue; }
      if (b.site === 'page:timer') { const id = window.setInterval(named(work), b.period); stops.push(() => clearInterval(id)); }
      else if (b.site === 'page:event') { const t = new EventTarget(), f = named(work); t.addEventListener('go', f); let on = true; const go = () => { if (on) { t.dispatchEvent(new Event('go')); nativeTimeout(go, b.period); } }; nativeTimeout(go, 1); stops.push(() => { on = false; }); }
      else if (b.site === 'page:raf') { let on = true, k = 0; const f = { [b.name]() { if (!on) return; if (k++ % (b.every || 1) === 0) work(); window.requestAnimationFrame(f); } }[b.name]; window.requestAnimationFrame(f); stops.push(() => { on = false; }); }
      else if (b.site === 'page:message') { const c = new MessageChannel(); let on = true; c.port1.onmessage = named(work); const go = () => { if (on) { c.port2.postMessage(0); nativeTimeout(go, b.period); } }; nativeTimeout(go, 1); stops.push(() => { on = false; }); }
      else if (b.site === 'page:idb') { let on = true; const r = indexedDB.open('plantdb', 1); r.onupgradeneeded = () => r.result.createObjectStore('s'); const f = named(work); r.addEventListener('success', () => { const db = r.result; const go = () => { if (!on) { db.close(); return; } const q = db.transaction('s').objectStore('s').get('a'); q.onsuccess = f; nativeTimeout(go, b.period); }; go(); }); stops.push(() => { on = false; }); }
      else if (b.site === 'x:microtask') { const f = { [b.name]: async function () { await null; work(); } }[b.name]; const id = window.setInterval(f, b.period); stops.push(() => clearInterval(id)); }
      else if (b.site === 'x:native') { let on = true; const go = () => { if (on) { work(); nativeTimeout(go, b.period); } }; nativeTimeout(go, 1); stops.push(() => { on = false; }); }
      else if (b.site === 'x:gc') { let keep = []; const id = window.setInterval(named(() => { const a = now(); for (let i = 0; i < b.objects; i++) keep.push({ i, s: 'x' + i }); if (keep.length > 4 * b.objects) keep = []; T.ms += now() - a; T.n++; }), b.period); stops.push(() => { clearInterval(id); keep = []; }); }
      else if (b.site === 'x:worker') { const w = [0, 1].map(() => new Worker(URL.createObjectURL(new Blob(['for(;;);'])))); T.n++; stops.push(() => w.forEach((k) => k.terminate())); }
      else { if (b.once) b.at = now() - P.t0 + 200 + b.wait; if (!P.active.has(b.site)) P.active.set(b.site, []); P.active.get(b.site).push(b); }
    }
  }
})();
