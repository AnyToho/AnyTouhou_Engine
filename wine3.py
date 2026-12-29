# which DLL names beside a program does this Wine take from the game folder?
import os,sys; os.environ['URL']='http://localhost:8766/'
from lib import *
BR=os.environ['BR']; sys.argv=sys.argv[:1]; H7='anytouhou-library-th07'
e=lambda n:open(n,'rb').read(); O,M,D=e('orig.exe'),e('mod.exe'),e('version.dll'); READY="(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node&&!document.getElementById('run-exe').disabled}catch{return false}})()"
BASE="/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"
async def real(s):
    "real Wine: which copy starts, and is the mod loaded"
    d=blob('d',60000); NAMES='d3d8 d3d9 d3d11 dxgi ddraw dinput dinput8 dsound opengl32 winmm version xinput1_3 xinput9_1_0 d3dx9_43 msvcrt mymod'.split(); mods={f'P/{n}.dll':D for n in NAMES}
    for name,f,q in [('original with 16 mod DLLs',{'P/th07.exe':O,'P/th07.dat':d,**mods},''),('patched with 16 mod DLLs',{'P/th07.exe':M,'P/th07.dat':d,**mods},''),('original, switched off',{'P/th07.exe':O,'P/th07.dat':d,**mods},'&original=0')]:
        for attempt in range(3):
            s.dir=tempfile.mkdtemp(); kw={'args':['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']} if s.b=='chromium' else {}
            s.ctx=await getattr(s.p,s.b).launch_persistent_context(s.dir,**kw); await s.ctx.add_init_script(JS); s.pg=await s.page(); await s.go('?games=many&english=0'+q); await s.pg.wait_for_function(BASE,timeout=180000)
            await s.pick(zp(f)); r=await s.launch(); await s.pg.wait_for_function(BASE,timeout=180000); await s.pg.click('#launch'); await s.pg.wait_for_function(READY,timeout=180000); await s.pg.click('#run-exe'); got=None
            for _ in range(90):
                await asyncio.sleep(1); got=await s.pg.evaluate("(async()=>{const L=Dock.storage.createLibrary('anytouhou-library-th07');const m=await L.current();const r=await L.getChange(m.id,'P/score.dat');return r?new TextDecoder().decode(r.data):null})()")
                if got and 'END' in got: break
            await s.close()
            if got: break
        ok(name+' ran',got and 'END' in got,got); print('     ',got)
asyncio.run(run([real],BR))
