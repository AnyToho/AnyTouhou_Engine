# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
# Runs one sound test program on the site, records what the engine hands to the browser's sound output, and saves the log.
import sys, asyncio, re, tempfile, os, json, base64
from playwright.async_api import async_playwright
BROWSER, Q, EXE, OUT = sys.argv[1:5]; SECS = int(os.environ.get('SECS', '75'))
HOOK = """(() => { const rec = window.__rec = { chunks: [], rate: 0, channels: 0, lost: 0, late: [] };
 let last = 0; const t = setInterval(() => { const a = window.Module && Module.boxedwineAudio; if (!a || a.__hook) return; a.__hook = 1; const q = a.queue;
  a.queue = function (id, pointer, frames) { const d = a.devices.get(id); const w = d ? Atomics.load(d.control, 1) >>> 0 : 0; const r = q.call(this, id, pointer, frames);
   if (d && r) { rec.rate = d.rate; rec.channels = d.channels; const n = r * d.channels, c = new Float32Array(n); for (let i = 0; i < r; i++) for (let k = 0; k < d.channels; k++) c[i * d.channels + k] = d.pcm[((w + i) & (d.capacity - 1)) * d.channels + k]; rec.chunks.push(c); } else rec.lost++; return r; }; }, 5); })()"""
async def guarded():
    try: await asyncio.wait_for(main(), SECS + 170)
    except Exception as e:
        print('FAILED', type(e).__name__, str(e)[:300], flush=True)
        try: open(OUT + '.end.log', 'w').write(await asyncio.wait_for(PG.evaluate("document.getElementById('log-view').value + '\\n' + document.body.innerText.slice(0, 1500)"), 10))
        except Exception as x: print('no log', x)
async def main():
    import time; T0=time.time()
    def say(*a): print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
    async with async_playwright() as p:
        kw = {'args': ['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader']} if BROWSER == 'chromium' else {}
        ctx = await getattr(p, BROWSER).launch_persistent_context(tempfile.mkdtemp(), viewport={'width': 900, 'height': 700}, **kw)
        await ctx.add_init_script(HOOK); pg = await ctx.new_page(); globals()['PG'] = pg
        pg.on('pageerror', lambda e: print('pageerror', str(e)[:200])); pg.on('crash', lambda *_: print('PAGE CRASH'))
        say('page'); await pg.goto('http://localhost:8766/' + Q, wait_until='load'); await pg.wait_for_timeout(4000)
        ok = "document.getElementById('base-status') && /cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"
        await pg.wait_for_function(ok, timeout=180000); say('base ready'); await pg.set_input_files('#zip', 'snd.zip'); await pg.wait_for_timeout(1500); await pg.click('#launch'); await pg.wait_for_timeout(10000)
        await pg.wait_for_function(ok, timeout=180000)
        if not await pg.evaluate("document.getElementById('launch').disabled"): await pg.click('#launch')
        await pg.wait_for_function("(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node && !document.getElementById('run-exe').disabled}catch{return false}})()", timeout=180000)
        await pg.wait_for_timeout(2000); await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=!d.querySelector('#log-view'))")
        say('running'); await pg.select_option('#exe', '/game/' + EXE); await pg.click('#run-exe')
        for i in range(SECS):
            await pg.wait_for_timeout(1000)
            if i % 2 == 0 and i < 40:
                open(OUT + '.fail.log', 'w').write(await pg.evaluate("document.getElementById('log-view').value")) if await pg.evaluate("(document.querySelectorAll('details').forEach(d=>{if(d.querySelector('#log-view'))d.open=true}),1)") else 0
            if i == 40:
                try: await pg.mouse.click(450, 350)
                except Exception: pass
        midi = await pg.evaluate("(()=>{const m=window.Module&&Module.anytouhouMidiPlayer;return m?[m.count,m.ready]:null})()")
        if midi and midi[0]: print('MIDI messages', midi)
        snap = await pg.evaluate("(()=>{const a=window.Module&&Module.boxedwineAudio;return a?a.snapshot():null})()")
        pcm = await pg.evaluate("(()=>{const r=window.__rec;let n=0;for(const c of r.chunks)n+=c.length;const o=new Float32Array(n);n=0;for(const c of r.chunks){o.set(c,n);n+=c.length}const b=new Uint8Array(o.buffer);let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768));return {rate:r.rate,channels:r.channels,lost:r.lost,data:btoa(s)}})()")
        open(OUT + '.f32', 'wb').write(base64.b64decode(pcm['data']))
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(1500)
        log = await pg.evaluate("document.getElementById('log-view').value"); open(OUT + '.log', 'w').write(re.sub(r'\x1b\[[?0-9]*[a-zA-Z]', '', log))
        json.dump({'rate': pcm['rate'], 'channels': pcm['channels'], 'lost': pcm['lost'], 'snap': snap}, open(OUT + '.json', 'w'))
        say('done'); await asyncio.wait_for(ctx.close(), 20)
try: asyncio.run(guarded())
except Exception as e: print('FAILED', type(e).__name__, str(e)[:500])
os._exit(0)
