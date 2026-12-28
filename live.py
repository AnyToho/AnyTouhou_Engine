# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
import sys, json
from playwright.sync_api import sync_playwright
JS = r'''async (withOld) => {
  const R = Dock.thcrapRepos, S = Dock.thcrapStream, B = AnyTouhouEnglish, log = [];
  const local = async (a) => { const r = await fetch(a); return r.ok ? new Uint8Array(await r.arrayBuffer()) : null; };
  const t = performance.now();
  const s = await S.create({ game: 'th06', crc32: R.crc32, fetchLocal: local, log: (x) => log.push(x) });
  const f = await R.load({ fetchBytes: s.fetchBytes, game: 'th06', log: (x) => log.push(x) });
  await s.finish();
  const out = { ms: Math.round(performance.now() - t), count: s.count, isolated: crossOriginIsolated, credit: !document.getElementById('patch-credit').hidden, log };
  if (!f) return out;
  out.report = f.report;
  if (!withOld) return out;
  const old = await R.load({ fetchBytes: (a) => local(a), game: 'th06' });
  out.text = {};
  for (const [name, now] of Object.entries(f.patches)) {
    const was = old.patches[name] || {}, d = { boxes: 0, changed: 0, added: 0, removed: 0, odd: 0 };
    const walk = (n, w) => { for (const [k, v] of Object.entries(n)) { if (v && v.lines) { d.boxes++; if (!w || !w[k]) d.added++; else if (JSON.stringify(v.lines) !== JSON.stringify(w[k].lines)) d.changed++;
        const st = { replacedChars: 0 }; for (const l of v.lines) if (typeof l === 'string') B.toGameText(l, st); d.odd += st.replacedChars; } else if (v && typeof v === 'object') walk(v, w && w[k]); }
      for (const k of Object.keys(w || {})) if (!(k in n)) d.removed++; };
    walk(now, was); out.text[name] = d;
  }
  // A stand-in game archive with an empty entry of the right kind for every picture and layout file.
  const entries = [], names = Object.keys(f.images), sizes = {};
  for (const n of names) {
    let data;
    if (/\.png$/.test(n)) { let p; try { p = B.decodePng(f.images[n]); } catch (e) { sizes[n] = 'NOT READABLE ' + e.message; continue; }
      sizes[n] = p.width + 'x' + p.height; data = B.encodeRgbPng(new Uint8Array(p.width * p.height * 4), p.width, p.height, false);
      entries.push({ name: n.replace('.png', '_a.png'), data }); }
    else { sizes[n] = f.images[n].length + ' bytes'; data = new Uint8Array(64); }
    entries.push({ name: n, data });
  }
  out.sizes = sizes;
  try {
    const dat = B.buildPBG3(entries.map((e) => ({ name: e.name, size: e.data.length, extra: 0, z: B.lzss(e.data) })));
    const t2 = performance.now(); const said = [];
    const r = B.applyEnglish({ 'X.DAT': dat }, {}, (x) => said.push(x), f.images);
    out.bake = { ms: Math.round(performance.now() - t2), used: r.report.imagesUsed.length, skipped: r.report.imagesSkipped, missing: r.report.imagesMissing, failed: r.report.imagesFailed, archives: r.report.archives, said: said.slice(0, 12) };
  } catch (e) { out.bake = String(e.stack || e); }
  return out;
}'''
with sync_playwright() as p:
    b = getattr(p, sys.argv[1]).launch(); c = b.new_context(); g = c.new_page(); errs = []
    g.on('pageerror', lambda e: errs.append(str(e)))
    def go():
        g.goto('http://localhost:8767/?patch=stream'); g.wait_for_timeout(6000); g.wait_for_function('window.Dock && Dock.thcrapStream && window.AnyTouhouEnglish')
    go(); print('FIRST', json.dumps(g.evaluate(JS, True), indent=1))
    go(); print('SECOND', json.dumps(g.evaluate(JS, False), indent=1))
    g.evaluate("()=>{const o=fetch;window.fetch=(u,x)=>/thpatch|nmlgc\\.net/.test(String(u))?Promise.reject(new TypeError('offline')):o(u,x)}")
    print('SERVERS AWAY', json.dumps(g.evaluate(JS, False), indent=1)); print('page errors', errs)
