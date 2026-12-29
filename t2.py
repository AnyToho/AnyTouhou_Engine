from lib import *
import signal, subprocess
from t1 import H,H7,ch
# fault at the n-th storage write of an install: mode 'fail' = that write is refused (as with full storage), 'hang' = the page stops dead there and the whole browser is killed
FAULT="""(()=>{let n=0;window.__fault=null;window.__n=()=>n;for(const k of ['put','delete']){const o=IDBObjectStore.prototype[k];IDBObjectStore.prototype[k]=function(...a){
 const f=window.__fault;if(f){n++;if(n===f.at){if(f.mode==='hang'){document.title='HANG';window.__hang();return o.apply(this,a)}const r=o.apply(this,a);if(f.sticky)f.at++;this.transaction.abort();return r}}return o.apply(this,a)}}
 window.__hang=()=>{const t=performance.now();const x=new XMLHttpRequest();x.open('GET','/__hang?'+Math.random(),false);try{x.send()}catch{};while(performance.now()-t<60000);}})()"""
SAVES={'th07/score.dat':'KEEP','th07/replay/a.rpy':'R1','th07/replay/b.rpy':'R2','th07/th07.cfg':'CFG'}
def want(root): return {root+k[5:]:v for k,v in SAVES.items()}
def intact(l):
    v=l.get(H7); 
    if not v: return False
    c={k:x for k,x in v['ch'].items() if x!='<dir>'}; return c in(want('th07/'),want('other/')) and all(any(f.startswith(r) for f in v['files']) for r in {k.split('/')[0]+'/' for k in c})
A=zp(gN('th07')); B=zp(gN('th07','b',root='other/',big=9000000)); N8=zp(gN('th08',big=9000000))
async def prep(s,init=FAULT):
    await s.open(init=init); await s.add(A)
    for k,v in SAVES.items(): await s.put(H7,k,v)
async def refuse(s):
    "storage refuses the n-th write, for every n, once and from then on"
    await prep(s); n=1; done=0; res=set()
    while n<60:
        for sticky in (False,True):
            await s.go(); await s.pick(B); await s.pg.evaluate("f=>{window.__fault=f}",{'at':n,'mode':'fail','sticky':sticky}); r=await s.launch(); 
            l=await s.libs(); await s.go(); l2=await s.libs()
            if not(intact(l) and intact(l2)): ok(f'write {n} sticky={sticky}',False,(r,l2))
            else: done+=1
            res.add(r[:110]); 
            if r in('installed','play') : await s.add(A) if (l2[H7]['files'][0]).startswith('other/') else None
        l=await s.libs(); reached=r!='installed' or True
        n+=1
        if n>28: break
    ok(f'{done} refused writes, scores and game intact every time',done==56,done); [print('     ',x) for x in sorted(res)]
async def killed(s):
    "browser killed at the n-th write, for every n, while installing another copy and while installing a new game"
    await prep(s); good=0; tot=0; hits=0; seen=set()
    for z,name in((B,'other copy'),(N8,'new game')):
        for n in range(1,27):
            await s.go(); await s.pick(z); await s.pg.evaluate("f=>{window.__fault=f}",{'at':n,'mode':'hang'}); hit=[]; s.pg.on('request',lambda q:hit.append(1) if '__hang' in q.url else None); await s.pg.click('#launch')
            for _ in range(120):
                await asyncio.sleep(.05)
                if hit: break
            hits+=bool(hit); await asyncio.sleep(.1)
            subprocess.run(['pkill','-9','-f',s.dir if s.b=='chromium' else 'ms-playwright/webkit']); await asyncio.sleep(.4)
            await s.close(); await s.start(FAULT); await s.go(); l=await s.libs(); tot+=1; st=await s.status(); seen.add(re_(st))
            if intact(l) and (not l.get(H+'-th08') or len(l[H+'-th08']['files'])==3): good+=1
            else: ok(f'{name}, killed at write {n}',False,(st,l))
            stale=await s.pg.evaluate("""async()=>{let n=0;for(const d of await indexedDB.databases()){if(!d.name.startsWith('anytouhou-library'))continue;const db=await new Promise(y=>{const r=indexedDB.open(d.name);r.onsuccess=()=>y(r.result)});n+=await new Promise(y=>{const q=db.transaction('installs').objectStore('installs').count();q.onsuccess=()=>y(q.result)});db.close()}return n}""")
            if stale!=len([1 for v in l.values() if v]): ok(f'nothing left behind ({name} {n})',False,stale)
            if l[H7]['files'][0].startswith('other/'): await s.add(A)
            if l.get(H+'-th08'): await s.pg.evaluate("n=>Dock.storage.deleteDatabase(n)",H+'-th08')
    print('   kills that hit the exact write:',hits); ok(f'{good} of {tot} kills survived',good==tot); [print('     ',x) for x in sorted(seen)]
import re
def re_(t): return re.sub(r'\d+[\d.,]*','N',t)[:140]
if __name__=='__main__': asyncio.run(run([refuse,killed],os.environ.get('BR','chromium')))
