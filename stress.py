# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
# Starts the emulator again and again (reloading the same tab) and counts crashes and engine errors.
import sys, asyncio, tempfile, os, time, lab_mem
from playwright.async_api import async_playwright
Q, ZIP, EXE = sys.argv[1:4]; N = int(os.environ.get('N', '14'))
async def main():
    bad = {'crash': 0, 'error': 0, 'timeout': 0}; done = 0; t0 = time.time()
    async with async_playwright() as p:
        ctx = pg = None; fresh = True; crashed = []
        for i in range(N):
            if time.time() - t0 > 2100: break
            try:
                if fresh:
                    if ctx: await ctx.close()
                    ctx = await p.webkit.launch_persistent_context(tempfile.mkdtemp(), viewport={'width': 900, 'height': 700}); pg = await ctx.new_page(); crashed = []; errors = []
                    pg.on('crash', lambda *_: crashed.append(1)); pg.on('pageerror', lambda e: errors.append(str(e)[:120]))
                errors.clear()
                await pg.goto('http://localhost:8766/' + Q, wait_until='load'); await pg.wait_for_timeout(3000)
                await pg.wait_for_function("document.getElementById('base-status') && /cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)", timeout=120000)
                if fresh:
                    await pg.set_input_files('#zip', ZIP); await pg.wait_for_timeout(1000); await pg.click('#launch'); await pg.wait_for_timeout(15000); fresh = False
                if not await pg.evaluate("document.getElementById('launch').disabled"): await pg.click('#launch')
                await pg.wait_for_function("(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node && !document.getElementById('run-exe').disabled}catch{return false}})()", timeout=120000)
                await pg.wait_for_timeout(2000)
                await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                await pg.select_option('#exe', '/game/' + EXE); await pg.click('#run-exe'); await pg.wait_for_timeout(int(os.environ.get('RUN','14'))*1000)
                log = await pg.evaluate("document.getElementById('log-view').value")
                ran = '[bench] d3d frames start' in log or 'adaptive: fps' in log; done += 1
                if errors or not ran: bad['error'] += 1; fresh = True
                print(i, 'ran' if ran else 'NOT RUNNING', errors[:2]); 
                if i % 10 == 9: lab_mem.mem(f'start {i}')
            except Exception as e:
                k = 'crash' if crashed else 'timeout'; bad[k] += 1; fresh = True; print(os.popen('sudo dmesg | grep -i "segfault\\|trap\\|killed" | tail -2').read().strip()[:300]); print(i, k, str(e)[:160].replace('\n', ' '))
    print('RESULT', 'starts ok', done - bad['error'], bad)
asyncio.run(main())
