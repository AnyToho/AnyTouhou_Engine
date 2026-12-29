import os,sys; os.environ['URL']='http://localhost:8766/'
from lib import *
import lib, re as _re
from t1 import H,H7,ch
Q='?games=many&english=0'; BR=os.environ['BR']; sys.argv=sys.argv[:1]
e=lambda n:open(n+'.exe','rb').read()
def six(root): 
    f=g06('a',root); f[root+'東方紅魔郷.exe']=e('th06'); return f
def N(n,root): f=gN(n,'a',root); f[f'{root}{n}.exe']=e(n); return f
async def real(s):
    "real Wine, programs that count up in score.dat, a replay and AppData"
    s.dir=tempfile.mkdtemp(); kw={'args':['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']} if s.b=='chromium' else {}
    async def start():
        s.ctx=await getattr(s.p,s.b).launch_persistent_context(s.dir,**kw); await s.ctx.add_init_script(JS); s.pg=await s.page(); await s.go(Q)
    await start(); base="/cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)"; await s.pg.wait_for_function(base,timeout=180000)
    async def play(z,prog,label):
        t0=time.time()
        if z:
            await s.pick(z); await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch')
        else: await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch')
        ready="(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node&&!document.getElementById('run-exe').disabled}catch{return false}})()"
        for _ in range(900):
            await asyncio.sleep(.2)
            try: r=await s.pg.evaluate(f"[!window.__old,{ready},document.getElementById('dock-status').classList.contains('error')&&document.getElementById('dock-status').textContent]")
            except Exception: continue
            if r[1]: break
            if r[2]: return 'ERROR '+r[2]
            if r[0]: 
                try: await s.ready(); await s.pg.wait_for_function(base,timeout=60000)
                except Exception: continue
                await s.pg.evaluate("window.__old=1"); await s.pg.click('#launch')
        else: return 'never ready '+await s.status()
        sel=await s.pg.evaluate("document.getElementById('exe').value"); before=json.dumps(await s.libs(),sort_keys=True); await s.pg.click('#run-exe'); 
        for _ in range(60):
            await asyncio.sleep(1.5); l=await s.libs()
            if json.dumps(l,sort_keys=True)!=before: break
        await asyncio.sleep(4); open(f'pub/{label}.log','w').write(await s.pg.evaluate("(document.querySelectorAll('details').forEach(d=>d.open=true),document.getElementById('log-view').value)"))
        await s.pg.evaluate("window.__old=1"); await s.pg.evaluate("document.getElementById('stop').click()")
        for _ in range(200):
            await asyncio.sleep(.2)
            try:
                if await s.pg.evaluate("!window.__old"): break
            except Exception: pass
        await s.ready(); l=await s.libs(); print('   ',label,sel,round(time.time()-t0),'s',{k:{a:b for a,b in v['ch'].items() if b!='<dir>'} for k,v in l.items() if v},flush=True); return l
    A=zp(six('kouma/')); A2=zp(six('Touhou 6 other/')); S=zp(N('th07','th07/')); T=zp(N('th128','gfw/'))
    def val(l,n): return sorted(b for b in l[n]['ch'].values() if b!='<dir>' and ':' in b) if isinstance(l,dict) and l.get(n) else l
    H6=H+'-th06'; H128=H+'-th128'
    l=await play(A,'','1-six'); ok('6 played once',val(l,H6)==['th06:1']*2,val(l,H6))
    l=await play(S,'','2-seven'); ok('7 played once, 6 untouched',val(l,H7)==['th07:1']*2 and val(l,H6)==['th06:1']*2,l)
    l=await play(A,'','3-six'); ok('6 again from its zip: it reads its old score and goes on',val(l,H6)==['th06:2']*2 and val(l,H7)==['th07:1']*2,l)
    l=await play(A2,'','4-six-other'); ok('another copy of 6: goes on from the same score',val(l,H6)==['th06:3']*2,l)
    await s.close(); await start()
    await s.pg.evaluate("document.getElementById('saved-games').open=true"); await s.pg.select_option('#saved-game',H7); await s.pg.wait_for_timeout(500)
    l=await play(None,'','5-seven-list'); ok('browser restarted, 7 from the list: goes on',val(l,H7)==['th07:2']*2 and val(l,H6)==['th06:3']*2,l)
    l=await play(T,'','6-gfw'); ok('12.8 next to them',val(l,H128)==['th128:1']*2 and val(l,H7)==['th07:2']*2,l)
    app="new Promise(y=>{const r=indexedDB.open('/root-w11');r.onsuccess=()=>{const q=r.result.transaction('FILE_DATA').objectStore('FILE_DATA');const k=q.getAllKeys();k.onsuccess=()=>{const o={};const f=k.result.filter(x=>/ShanghaiAlice.*score/i.test(x));if(!f.length)y(o);for(const x of f){const g=q.get(x);g.onsuccess=()=>{o[x]=new TextDecoder().decode(g.result.contents);if(Object.keys(o).length===f.length){r.result.close();y(o)}}}}}})"
    k=await s.pg.evaluate(app); print('   AppData:',k); v=sorted(k.values()); ok('scores in the shared Wine drive counted separately',v==['th06:3','th07:2','th128:1'],v)
    await s.pg.click('#clear-save'); await s.pg.wait_for_timeout(2500); k=await s.pg.evaluate(app); l=await s.libs(); ok('clearing 12.8 removes only its scores',sorted(k.values())==['th06:3','th07:2'] and not l.get(H128) and l.get(H7) and l.get(H6),(k,l.keys()))
asyncio.run(run([real],BR))
