# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
import asyncio, sys, tempfile, lab_mem
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        ctx = await p.webkit.launch_persistent_context(tempfile.mkdtemp()); pg = await ctx.new_page()
        await pg.goto('http://localhost:8766/micro.html')
        async def step(tag, js):
            try: r = await pg.evaluate(js)
            except Exception as e: r = str(e)[:300]
            for _ in range(2):
                try: await pg.request_gc()
                except Exception as e: print('gc', str(e)[:80])
                await pg.wait_for_timeout(1500)
            print(tag, r); lab_mem.mem(tag)
        await step('start', '1'); await step('load', 'load()'); await step('prep', 'prep()')
        await step('compile', 'compile()'); await step('inst1', 'inst(1)'); await step('inst4', 'inst(3)'); await step('dropbytes', 'dropBytes()'); await step('wait', 'new Promise(r=>setTimeout(r,20000))')
        await ctx.close()
asyncio.run(main())
