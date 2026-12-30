import asyncio, io, os, random, sys, tempfile, zipfile, zlib, json, time, traceback
from playwright.async_api import async_playwright
URL=os.environ.get('URL','http://localhost:8790/')
MANY='?x=1'+os.environ.get('XQ','')
def exe(tag,n=3000): 
    r=random.Random(tag); return b'MZ'+bytes(r.randrange(256) for _ in range(n))
def blob(tag,n=40000):
    return random.Random(tag).randbytes(n)
P=['CM','ED','IN','MD','ST','TL']
def g06(v='a',root='kouma/',extra=None,big=0):
    f={root+'東方紅魔郷.exe':exe('06'+v)}
    for p in P: f[f'{root}紅魔郷{p}.DAT']=blob('06'+p)
    if big: f[root+'bgm/th06_01.wav']=blob('bgm'+v,big)
    f.update(extra or {}); return f
def g06e(root='EoSD/',extra=None):
    f={root+'th06e.exe':exe('06e')}
    for p in P: f[f'{root}th06e_{p}.DAT']=blob('06e'+p)
    f.update(extra or {}); return f
def gN(n,v='a',root=None,extra=None,big=0):
    root=f'{n}/' if root is None else root
    f={f'{root}{n}.exe':exe(n+v),f'{root}{n}.dat':blob(n+v,60000)}
    if big: f[root+'thbgm.dat']=blob('b'+n+v,big)
    f.update(extra or {}); return f
Z=os.path.abspath('z'); os.makedirs(Z,exist_ok=True); _c=0
def zp(files,name=None):
    global _c; _c+=1; p=f'{Z}/{os.getpid()}_{name or "g"}{_c}.zip'
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for k,v in files.items(): z.writestr(k,v)
    return p
JS="""window.T={
 async libs(){const d=(await indexedDB.databases()).map(x=>x.name).filter(n=>n.startsWith('anytouhou-library'));const o={};
  for(const n of d.sort()){const L=Dock.storage.createLibrary(n);const m=await L.current();const ch={};if(m)for(const p of await L.changePaths(m.id)){const r=await L.getChange(m.id,p);ch[p]=r.deleted?'<deleted>':r.dir?'<dir>':new TextDecoder().decode(r.data).slice(0,60)}
   o[n]=m?{game:Dock.games.identify(m.files).id,name:m.name,id:m.id,files:m.files.map(f=>f.path),full:!m.savesOnly,pieces:await L.countChunks(m.id),ch}:null;}return o},
 async put(n,p,t){const L=Dock.storage.createLibrary(n);const m=await L.current();await L.saveChanges(m.id,[[p,t===null?{deleted:true}:{data:new TextEncoder().encode(t).buffer}]])},
};"""
class S:
    def __init__(s,p,browser): s.p=p; s.b=browser; s.dialogs=[]; s.answer=True
    async def open(s,q=MANY,init=None):
        s.dir=tempfile.mkdtemp(); await s.start(init); return await s.go(q)
    async def start(s,init=None):
        kw={'executable_path':'/usr/bin/google-chrome'} if s.b=='chromium' and os.path.exists('/usr/bin/google-chrome') else {}
        s.ctx=await getattr(s.p,s.b).launch_persistent_context(s.dir,**kw)
        await s.ctx.route('**/huggingface.co/**',lambda r:r.abort()); await s.ctx.route('**/*.zip*',lambda r:r.abort() if 'TinyCore' in r.request.url or 'base.zip' in r.request.url else r.continue_())
        await s.ctx.add_init_script(JS); 
        if init: await s.ctx.add_init_script(init)
        s.pg=await s.page()
    async def page(s):
        pg=await s.ctx.new_page(); 
        async def d(x):
            s.dialogs.append(x.message)
            try: await (x.accept() if s.answer else x.dismiss())
            except Exception: pass
        pg.on('dialog',lambda x:asyncio.ensure_future(d(x))); pg.on('pageerror',lambda e:print('   PAGEERROR',str(e)[:200])); return pg
    async def ready(s,pg=None):
        pg=pg or s.pg
        for _ in range(4):
            try:
                await pg.wait_for_function("window.crossOriginIsolated&&window.Dock&&Dock.games&&window.T&&!/Checking/.test(document.getElementById('saved-name').textContent)&&!document.getElementById('launch').disabled&&document.readyState==='complete'",timeout=20000); await pg.wait_for_timeout(500)
                if await pg.evaluate("!!window.T&&!/Checking/.test(document.getElementById('saved-name').textContent)"): return
            except Exception as e: err=e
        print('   STUCK at',pg.url,await pg.evaluate("[window.crossOriginIsolated,!!navigator.serviceWorker?.controller,sessionStorage.getItem('anytouhou-setup-tries'),document.getElementById('saved-name')?.textContent,document.getElementById('launch')?.disabled,document.getElementById('dock-status')?.textContent,!!window.T,document.readyState]")); raise err
    q=MANY
    async def go(s,q=MANY,pg=None):
        s.q=q
        await (pg or s.pg).goto(URL+q,wait_until='load'); await s.ready(pg); return s
    async def status(s,pg=None): return await (pg or s.pg).evaluate("document.getElementById('dock-status').textContent")
    async def pick(s,z,pg=None):
        pg=pg or s.pg; await pg.set_input_files('#zip',z); await pg.wait_for_timeout(500); return await pg.evaluate("document.getElementById('picked').textContent")
    async def launch(s,pg=None,timeout=60):
        pg=pg or s.pg; await pg.evaluate("window.__old=1;window.__st=[];new MutationObserver(()=>__st.push(document.getElementById('dock-status').textContent)).observe(document.getElementById('dock-status'),{childList:true,characterData:true,subtree:true})")
        await pg.click('#launch'); t=time.time()
        while time.time()-t<timeout:
            try: r=await pg.evaluate("window.__old?[__st.some(x=>/Checking Boxedwine|base Wine image…$/.test(x)),document.getElementById('dock-status').classList.contains('error')&&__st.length>0&&!document.getElementById('launch').disabled,document.getElementById('dock-status').textContent]:null")
            except Exception: r='nav'
            if r is None: await s.ready(pg); return 'installed'
            if r!='nav' and r[0]: await s.go(s.q,pg); return 'play'
            if r!='nav' and r[1]: return r[2]
            await asyncio.sleep(.05)
        return 'TIMEOUT '+str(r)
    async def add(s,z,pg=None): await s.pick(z,pg); return await s.launch(pg)
    async def libs(s,pg=None): return await (pg or s.pg).evaluate("T.libs()")
    async def by(s,game): return [(n,v) for n,v in (await s.libs()).items() if v and v['game']==game]
    async def put(s,n,p,t): await s.pg.evaluate("a=>T.put(...a)",[n,p,t])
    async def active(s): return await s.pg.evaluate("localStorage.getItem('anytouhou-active-game')")
    async def log(s): return await s.pg.evaluate("Object.values(localStorage).join('\\n')")
    async def close(s):
        try: await s.ctx.close()
        except Exception: pass
R=[]
def ok(name,cond,info=''):
    R.append((name,bool(cond))); print(('  ok    ' if cond else '  BREAK ')+name+('' if cond else f'   -> {info}'),flush=True)
async def run(tests,browser='chromium'):
    only=sys.argv[1:] 
    async with async_playwright() as p:
        for t in tests:
            if only and t.__name__ not in only: continue
            print('#',t.__name__,'-',t.__doc__,flush=True); s=S(p,browser)
            try: await asyncio.wait_for(t(s),1500)
            except Exception as e: ok(t.__name__+' ran',False,traceback.format_exc()[-700:])
            await s.close()
    print(sum(c for _,c in R),'ok,',sum(not c for _,c in R),'broken')
