import os; os.environ['URL']='http://localhost:8766/'
from lib import *
import lib
async def main():
    br=os.environ['BR']
    async with async_playwright() as p:
        s=S(p,br); s.dir=tempfile.mkdtemp(); s.ctx=await getattr(p,br).launch_persistent_context(s.dir); await s.ctx.add_init_script(JS); s.pg=await s.page()
        dat=open('th07.dat','rb').read(); z='g7.zip'; bgm=os.urandom(1<<20)*60
        with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED) as f:
            f.writestr('PCB/th07.exe',exe('x')); f.writestr('PCB/th07.dat',dat); f.writestr('PCB/thbgm.dat',b'ZWAV'+bgm); f.writestr('PCB/th07e.dat',dat)
        for q,away in (('?games=many&lazy=1',0),('?games=many&lazy=1',1),('',0),('?english=0',0)):
            await s.go(q); await s.pg.wait_for_function("/cached|ready|Loaded/i.test(document.getElementById('base-status').textContent)",timeout=200000)
            if not q or q=='?english=0' or not away:
                await s.pick(z)
            await s.pg.evaluate("""([away])=>{window.__n={live:0};const f=window.fetch;window.fetch=(u,...a)=>{if(/thpatch|nmlgc/.test(String(u))){__n.live++;if(away)return Promise.reject(new TypeError('offline'))}return f(u,...a)};window.__old=1}""",[away])
            await s.pg.click('#launch'); t=time.time(); st=''
            while time.time()-t<240:
                await asyncio.sleep(.3)
                try: st=await s.pg.evaluate("[!!window.__old,document.getElementById('dock-status').textContent,document.getElementById('run-exe').disabled]")
                except Exception: continue
                if not st[0]:
                    await s.ready(); await s.pg.wait_for_function("/cached|ready|Loaded/i.test(document.getElementById('base-status').textContent)",timeout=60000)
                    await s.pg.evaluate("([away])=>{window.__n={live:0};const f=window.fetch;window.fetch=(u,...a)=>{if(/thpatch|nmlgc/.test(String(u))){__n.live++;if(away)return Promise.reject(new TypeError('offline'))}return f(u,...a)};window.__old=1}",[away]); await s.pg.click('#launch'); continue
                if 'Press Run' in st[1] or 'press Run' in st[1]: break
            r=await s.pg.evaluate("""()=>{const B=AnyTouhouEnglish,g='/d_drive-game/game/PCB/';const rd=(n)=>{const st=FS.stat(g+n);const o=FS.open(g+n,'r');const b=new Uint8Array(st.size);let p=0;while(p<st.size){const k=FS.read(o,b,p,Math.min(65536,st.size-p),p);if(!k)break;p+=k}FS.close(o);return b};
              const own=(n)=>{const c=FS.lookupPath(g+n).node.contents;return c?c.length:0};const d=rd('th07.dat'),p=B.parsePBG4(d);const e=p&&p.entries.find(x=>x.name==='msg1.dat');const t=e?new TextDecoder('latin1').decode(B.entryData(d,e)):'';const ee=p&&p.entries.find(x=>x.name==='end00.end');const te=ee?new TextDecoder('latin1').decode(B.entryData(d,ee)):'';
              return {status:document.getElementById('dock-status').textContent,patchCalls:__n.live,inMemory:{dat:own('th07.dat'),bgm:own('thbgm.dat'),e:own('th07e.dat')},entries:p&&p.entries.length,english:(t.match(/[A-Za-z]{4,}/g)||[]).length,ending:(te.match(/[A-Za-z]{4,}/g)||[]).length,bgmcrc:(()=>{const b=rd('thbgm.dat');return [b.length,Dock.archive.crc32(b)]})(),ecrc:Dock.archive.crc32(rd('th07e.dat'))}}""")
            r['bgm ok']=r['bgmcrc']==[len(bgm)+4,zlib.crc32(b'ZWAV'+bgm)]; r['th07e untouched']=r['ecrc']==zlib.crc32(dat)
            print(br,repr(q),'servers away' if away else '',json.dumps(r)); 
            lg=await s.pg.evaluate("(document.querySelectorAll('details').forEach(d=>d.open=true),document.getElementById('log-view').value)"); print('\n'.join('   '+x[:260] for x in lg.split('\n') if '[english]' in x)[:3500],flush=True)
        await s.close()
asyncio.run(main())
