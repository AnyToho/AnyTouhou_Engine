# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
import asyncio, tempfile
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        for i in range(3):
            ctx = await p.webkit.launch_persistent_context(tempfile.mkdtemp()); pg = await ctx.new_page(); pg.on('crash', lambda *_: print('PAGE CRASH'))
            await pg.goto('http://localhost:8766/chain.html')
            try: print(await pg.evaluate('chain()'))
            except Exception as e: print('FAILED', str(e)[:200])
            await ctx.close()
asyncio.run(main())
