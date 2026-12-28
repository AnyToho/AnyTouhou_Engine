import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        for m in ('resume','once','loop','const'):
            for busy in (0,40):
                ctx=await p.webkit.launch(); g=await ctx.new_page(); await g.goto(f'http://localhost:8766/a.html?m={m}&busy={busy}'); await g.click('#b'); await g.wait_for_timeout(13000)
                print('==',m,'busy',busy); print('\n'.join(await g.evaluate('L')),flush=True); print('-- click'); n=len(await g.evaluate('L')); await g.mouse.click(400,400); await g.wait_for_timeout(3000); print('\n'.join((await g.evaluate('L'))[n:]),flush=True); await ctx.close()
asyncio.run(main())
