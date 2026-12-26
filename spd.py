# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
# Runs one of our own test programs on the site in WebKit and prints its result lines.
import sys, asyncio, re, tempfile, os
from playwright.async_api import async_playwright
Q, ZIP, EXE, SECS, PAT = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
async def main():
    async with async_playwright() as p:
        ctx = await p.webkit.launch_persistent_context(tempfile.mkdtemp(), viewport={'width': 900, 'height': 700}); 
        if os.environ.get('HOOKJS'): await ctx.add_init_script(open(os.environ['HOOKJS']).read())
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: print('pageerror', str(e)[:200])); pg.on('crash', lambda *_: print('PAGE CRASH'))
        await pg.goto('http://localhost:8766/' + Q, wait_until='load'); await pg.wait_for_timeout(5000)
        ok = "document.getElementById('base-status') && /cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"
        await pg.wait_for_function(ok, timeout=180000); await pg.set_input_files('#zip', ZIP); await pg.wait_for_timeout(1500); await pg.click('#launch'); await pg.wait_for_timeout(15000)
        if not await pg.evaluate("document.getElementById('launch').disabled"): await pg.click('#launch')
        await pg.wait_for_function("(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node && !document.getElementById('run-exe').disabled}catch{return false}})()", timeout=180000)
        await pg.wait_for_timeout(3000); await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=!d.querySelector('#log-view'))")
        await pg.select_option('#exe', '/game/' + EXE); await pg.click('#run-exe'); await pg.wait_for_timeout(SECS * 1000)
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(1500)
        log = await pg.evaluate("document.getElementById('log-view').value")
        for l in [l for l in log.splitlines() if re.search(PAT + r'|\[MIPS\]|FAILED|Aborted', l)][-16:]: print(l[:260])
        await ctx.close()
try: asyncio.run(main())
except Exception as e: print('FAILED', str(e)[:500])
