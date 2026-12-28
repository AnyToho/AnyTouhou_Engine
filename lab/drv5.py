import sys, asyncio, re, json, os, time
from playwright.async_api import async_playwright
# usage: drv.py query zip exe warm secs out   env HOOK=file POST=js PROF=1 HEADFUL..
PORT=os.environ.get('PORT','8767')
Q,ZIP,EXE,WARM,SECS,OUT=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--autoplay-policy=no-user-gesture-required'])
        ctx=await b.new_context(viewport={'width':900,'height':700})
        if os.environ.get('HOOK'): await ctx.add_init_script((('window.__PLAN='+open(os.environ['PLAN']).read()+';') if os.environ.get('PLAN') else '')+open(os.environ['HOOK']).read())
        pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',str(e)[:200]))
        await pg.goto('http://localhost:'+PORT+'/'+Q,wait_until='load')
        await pg.wait_for_function("/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)",timeout=120000)
        await pg.set_input_files('#zip',ZIP); await pg.wait_for_timeout(1500)
        await pg.click('#launch'); await pg.wait_for_timeout(6000)
        try: await pg.wait_for_load_state('load',timeout=30000)
        except Exception: pass
        await pg.wait_for_function("/cached|ready|loaded/i.test(document.getElementById('base-status').textContent)",timeout=120000)
        if not await pg.evaluate("document.getElementById('launch').disabled"): await pg.click('#launch')
        await pg.wait_for_function("!document.getElementById('run-exe').disabled",timeout=120000)
        if os.environ.get('TWICE'):
            await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=!d.querySelector('#log-view'))")
            await pg.select_option('#exe','/game/'+EXE); await pg.click('#run-exe'); await pg.wait_for_timeout(35000)
            await pg.reload(); await pg.wait_for_function("/cached|ready|loaded/i.test(document.getElementById('base-status').textContent)",timeout=120000)
            await pg.click('#launch'); await pg.wait_for_function("!document.getElementById('run-exe').disabled",timeout=120000)
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=!d.querySelector('#log-view'))")
        await pg.select_option('#exe','/game/'+EXE)
        cdp=await ctx.new_cdp_session(pg)
        async def prof():
            await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval',{'interval':250}); await cdp.send('Profiler.start')
        boot=os.environ.get('PROFBOOT')
        if boot: await prof()
        if os.environ.get('PRE'): print('pre',await pg.evaluate(open(os.environ['PRE']).read()))
        await pg.click('#run-exe')
        await pg.wait_for_timeout(WARM*1000)
        if os.environ.get('SHOT'): await pg.screenshot(path=OUT+'.png')
        if os.environ.get('PLAN'): json.dump(await pg.evaluate('({truth:__P.truth,pic:__P.pic})'),open(OUT+'.js.json','w'))
        t=time.time()
        await pg.click('#stop'); await pg.wait_for_function("!document.getElementById('track-save').hidden||/could not/.test(document.getElementById('status')?.textContent||'')",timeout=300000)
        print('file made in %.1f s'%(time.time()-t))
        try:
            async with pg.expect_download(timeout=20000) as d: await pg.click('#track-save')
            await (await d.value).save_as(OUT+'.zip')
        except Exception as e: print('no file',str(e)[:300])
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(1200)
        log=await pg.evaluate("document.getElementById('log-view').value"); open(OUT+'.log','w').write(re.sub(r'\x1b\[[?0-9]*[a-zA-Z]','',log))
        await b.close()
asyncio.run(main())
