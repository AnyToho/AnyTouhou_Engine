import os,sys
from lib import *
import lib
BR=os.environ['BR']; sys.argv=sys.argv[:1]; N=444516656; H7='anytouhou-library-th07'
BASE="/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"
READY="/Press Run|Ready\\. Check the program/.test(document.getElementById('dock-status').textContent)&&document.getElementById('exe').options.length>0"
LAG="window.__m=0;window.__s=0;(()=>{let p=performance.now();setInterval(()=>{const n=performance.now(),d=n-p-50;p=n;if(d>__m)__m=d;if(d>250)__s+=d},50)})()"
async def race(s):
    "old and new with a 444 MB file"
    music=random.Random(7).randbytes(1<<20)*(N//(1<<20))+random.Random(8).randbytes(N%(1<<20)); a,c=1,0
    for o in range(0,N,1<<20):
        for i in range(o,min(o+(1<<20),N),4096): a=(a+music[i])%65521; c=(c+a)%65521
    want=f'{N} {a} {c}'; p='z/big.zip'
    with zipfile.ZipFile(p,'w',zipfile.ZIP_STORED) as z: z.writestr('th07/th07.exe',open('orig.exe','rb').read()); z.writestr('th07/th07.dat',blob('d',60000)); z.writestr('th07/thbgm.dat',music)
    del music
    for rnd in range(4):
        for name,port in(('old',8767),('new',8766)):
            lib.URL=f'http://localhost:{port}/'; s.dir=tempfile.mkdtemp(); kw={'args':['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']} if BR=='chromium' else {}
            s.ctx=await getattr(s.p,BR).launch_persistent_context(s.dir,**kw); await s.ctx.add_init_script(JS); await s.ctx.add_init_script(LAG); s.pg=await s.page(); await s.go('?games=many&lazy=1&english=0'); await s.pg.wait_for_function(BASE,timeout=180000)
            await s.pg.set_input_files('#zip',p); await s.pg.wait_for_timeout(1500); await s.pg.evaluate("window.__old=1"); t=time.time(); await s.pg.click('#launch'); m=[0,0]
            while time.time()-t<400:
                await asyncio.sleep(.2)
                try:
                    r=await s.pg.evaluate("window.__old?[__m,__s]:null")
                    if r is None: break
                    m=r
                except Exception: pass
            inst=time.time()-t; await s.ready(); await s.pg.wait_for_function(BASE,timeout=180000); await s.pg.evaluate("__m=0;__s=0"); t=time.time(); await s.pg.click('#launch'); await s.pg.wait_for_function(READY,timeout=400000); lau=time.time()-t; L=await s.pg.evaluate("[__m,__s]"); await s.pg.click('#run-exe'); got=None
            for _ in range(120):
                await asyncio.sleep(1); got=await s.pg.evaluate("(async()=>{const L=Dock.storage.createLibrary('anytouhou-library-th07');const m=await L.current();const r=await L.getChange(m.id,'th07/score.dat');return r?new TextDecoder().decode(r.data):null})()")
                if got: break
            print(f'   {name}: install {inst:.1f} s (longest stop {m[0]:.0f} ms), first launch {lau:.1f} s (longest stop {L[0]:.0f} ms, stops together {L[1]:.0f} ms)',flush=True); ok(name+': the game reads the right music',got==want,(got,want)); await s.close()
asyncio.run(run([race],BR))
