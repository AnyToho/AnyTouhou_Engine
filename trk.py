import os,sys; os.environ['URL']='http://localhost:8766/'
from lib import *
Q='?track=1&english=0'
async def main():
    async with async_playwright() as p:
        s=S(p,'chromium'); s.dir=tempfile.mkdtemp()
        s.ctx=await p.chromium.launch_persistent_context(s.dir,args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'],accept_downloads=True)
        await s.ctx.add_init_script(JS); s.pg=await s.page(); s.pg.on('console',lambda m:None); await s.go(Q)
        base="/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"; await s.pg.wait_for_function(base,timeout=180000)
        f=gN('th07','a','th07/'); f['th07/th07.exe']=open('th07.exe','rb').read()
        await s.pick(zp(f)); await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch')
        for _ in range(900):
            await asyncio.sleep(.2)
            try: r=await s.pg.evaluate("[!window.__old,(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node&&!document.getElementById('run-exe').disabled}catch{return false}})()]")
            except Exception: continue
            if r[1]: break
            if r[0]:
                try: await s.ready(); await s.pg.wait_for_function(base,timeout=60000)
                except Exception: continue
                await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch')
        print('ready:',await s.status(),flush=True); await s.pg.click('#run-exe'); await asyncio.sleep(75)
        log=await s.pg.evaluate("(document.querySelectorAll('details').forEach(d=>d.open=true),document.getElementById('log-view').value)"); open('pub/log.txt','w').write(log)
        await s.pg.screenshot(path='pub/shot.png')
        await s.pg.evaluate("document.getElementById('stop').click()"); 
        await s.pg.wait_for_function("document.getElementById('track-save')&&!document.getElementById('track-save').disabled",timeout=240000)
        print('button:',await s.pg.evaluate("document.getElementById('track-save').textContent"),'| status:',await s.status(),flush=True)
        async with s.pg.expect_download() as d: await s.pg.evaluate("document.getElementById('track-save').click()")
        x=await d.value; await x.save_as('pub/tracker.zip'); print('saved',os.path.getsize('pub/tracker.zip'))
asyncio.run(main())
