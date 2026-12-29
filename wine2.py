import os,sys; os.environ['URL']='http://localhost:8766/'
from lib import *
BR=os.environ['BR']; sys.argv=sys.argv[:1]; H7='anytouhou-library-th07'
e=lambda n:open(n,'rb').read(); O,M,D=e('orig.exe'),e('mod.exe'),e('version.dll'); READY="(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node&&!document.getElementById('run-exe').disabled}catch{return false}})()"
BASE="/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"
async def real(s):
    "real Wine: which copy starts, and is the mod loaded"
    d=blob('d',60000)
    cases=[('clean + mod DLL',{'P/th07.exe':O,'P/th07.dat':d,'P/version.dll':D},'','P','ORIG;',False),
     ('en and jp',{'en/th07.exe':M,'en/th07.dat':d,'jp/th07.exe':O,'jp/th07.dat':d},'','jp','ORIG;',False),
     ('.bak',{'P/th07.exe':M,'P/th07.dat':d,'P/version.dll':D,'P/th07.exe.bak':O},'','P','ORIG;',False),
     ('Japanese folder',{'東方妖々夢/th07.exe':M,'東方妖々夢/th07.dat':d,'東方妖々夢/原本/東方妖々夢.exe':O},'','東方妖々夢','ORIG;',False),
     ('only patched, with its DLL',{'P/th07.exe':M,'P/th07.dat':d,'P/version.dll':D},'','P','MOD;',True),
     ('switched off with original=0',{'P/th07.exe':M,'P/th07.dat':d,'P/version.dll':D,'P/th07.exe.bak':O},'&original=0','P','MOD;',True)]
    for name,f,q,root,want,mod in cases:
        for attempt in range(3):
            s.dir=tempfile.mkdtemp(); kw={'args':['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']} if s.b=='chromium' else {}
            s.ctx=await getattr(s.p,s.b).launch_persistent_context(s.dir,**kw); await s.ctx.add_init_script(JS); s.pg=await s.page(); await s.go('?games=many&english=0'+q); await s.pg.wait_for_function(BASE,timeout=180000)
            await s.pick(zp(f)); r=await s.launch(); 
            if r!='installed': ok(name,False,r); break
            await s.pg.wait_for_function(BASE,timeout=180000); await s.pg.click('#launch'); await s.pg.wait_for_function(READY,timeout=180000); st=await s.status(); await s.pg.click('#run-exe'); ch={}
            for _ in range(60):
                await asyncio.sleep(1); ch=(await s.libs())[H7]['ch']
                if ch.get(root+'/score.dat'): break
            await asyncio.sleep(3); ch=(await s.libs())[H7]['ch']; got=ch.get(root+'/score.dat'); lg=await s.pg.evaluate("(document.querySelectorAll('details').forEach(d=>d.open=true),document.getElementById('log-view').value)"); crash='Out of bounds memory' in lg or 'out of bounds' in lg
            open(f'pub/{BR}-{cases.index((name,f,q,root,want,mod))}-{attempt}.log','w').write(lg)
            await s.close()
            if got or not crash: break
            print('    emulator crash at start (known), once more')
        ok(name,got==want and (root+'/modloaded.txt' in ch)==mod,(got,list(ch),crash)); print('     ',st)
asyncio.run(run([real],BR))
