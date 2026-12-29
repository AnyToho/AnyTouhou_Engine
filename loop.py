import os,sys; os.environ['URL']='http://localhost:8766/'
from lib import *
import lib
MODE=os.environ['MODE']; BR=os.environ['BR']; Q='?games=many&english=0' if MODE=='many' else '?english=0'; N=int(os.environ.get('N','30')); sys.argv=sys.argv[:1]
e=lambda n:open(n+'.exe','rb').read()
def G(n): f=gN(n); f[f'{n}/{n}.exe']=e(n); return f
READY="(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node&&!document.getElementById('run-exe').disabled}catch{return false}})()"
BASE="/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"
if MODE!='many': lib.JS=lib.JS.replace("Dock.games.identify(m.files).id","m.files[0].path.slice(0,4)")
async def loop(s):
    "many launches in a row"
    s.dir=tempfile.mkdtemp(); kw={'args':['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']} if s.b=='chromium' else {}; errs=[]
    async def start():
        s.ctx=await getattr(s.p,s.b).launch_persistent_context(s.dir,**kw); await s.ctx.add_init_script(lib.JS); s.pg=await s.page(); s.pg.on('pageerror',lambda x:errs.append(str(x)[:120])); await s.go(Q); await s.pg.wait_for_function(BASE,timeout=180000)
    async def inst(z):
        await s.pick(z); await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch')
        for _ in range(300):
            await asyncio.sleep(.2)
            try:
                if await s.pg.evaluate("!window.__old"): break
            except Exception: pass
        await s.ready()
    P0=os.environ.get('PROG','th07'); await start(); await inst(zp(G(P0)))
    if MODE=='many': await inst(zp(G('th128' if P0=='th07' else 'th07')))
    good=0; want={'th07':0,'th128':0}
    for i in range(N):
        errs.clear(); g=P0
        if i%3==0 and i: await s.close(); await start()
        if MODE=='many':
            g=('th07','th128')[i%2]; await s.pg.evaluate("document.getElementById('saved-games').open=true"); await s.pg.select_option('#saved-game','anytouhou-library-'+g); await s.pg.wait_for_timeout(300)
        await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch'); 
        try: await s.pg.wait_for_function(READY,timeout=120000)
        except Exception as x: print(i,g,'NOT READY',await s.status()); await s.close(); await start(); continue
        await s.pg.click('#run-exe'); v=0; want[g]+=1
        for _ in range(40):
            await asyncio.sleep(1); v=[int(b.split(':')[1]) for x in (await s.libs()).values() if x and x['files'][0].startswith(g+'/') for a,b in x['ch'].items() if a.endswith('score.dat')]
            if v==[want[g]]: break
        played=v==[want[g]]; good+=played
        print(f'{i} {g} {"ok" if played else "FAILED"} {v} want {want[g]} {errs[:2]}',flush=True)
        if not played:
            want[g]=v[0] if v else 0
            try: await s.pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await s.pg.wait_for_timeout(2500); open(f'pub/{MODE}{os.environ.get("SH","")}-{i}.log','w').write(await s.pg.evaluate("document.getElementById('log-view').value"))
            except Exception as x: print('no log',x)
        await s.pg.evaluate("window.__old=1;document.getElementById('stop').click()")
        for _ in range(150):
            await asyncio.sleep(.2)
            try:
                if await s.pg.evaluate("!window.__old"): break
            except Exception: pass
        await s.ready()
    print(f'RESULT {MODE}: {good} of {N} launches played')
asyncio.run(run([loop],BR))
