from lib import *
BR=os.environ.get('BR','chromium'); L='?games=many&lazy=1&lazymin=100'; H7='anytouhou-library-th07'
KINDS="""async n=>{const L=Dock.storage.createLibrary(n),m=await L.current();const o={};for(const[i,f]of m.files.entries()){const k=[];const parts=[];for(let c=0;c<f.chunks;c++){const x=await L.getChunk(m.id,i,c);k.push(x instanceof Blob?'B':'b');parts.push(x)}
 const a=new Uint8Array(await new Blob(parts).arrayBuffer());o[f.path]=[k.join(''),a.length===f.size&&Dock.archive.crc32(a)===f.crc]}return o}"""
big=9_500_000
def z(): return zp(gN('th07',big=big))
kinds=lambda s:s.pg.evaluate(KINDS,H7)
async def fresh(s):
    "a new install writes the big file in its final form"
    await s.open(L); await s.add(z()); k=await kinds(s); ok('big file as Blobs, small ones not',k['th07/thbgm.dat']==['BBB',True] and k['th07/th07.exe']==['b',True],k)
    await s.pg.evaluate("window.__t=[];new MutationObserver(()=>__t.push(document.getElementById('dock-status').textContent)).observe(document.getElementById('dock-status'),{childList:true})"); await s.pg.click('#launch'); await s.pg.wait_for_function("__t.some(x=>/Checking Boxedwine/.test(x))",timeout=20000); ok('first launch has nothing to prepare',not any('Preparing' in x for x in await s.pg.evaluate('__t')))
async def older(s):
    "installed the old way: prepared once, also after closing the page in the middle"
    await s.open('?games=many&lazy=0'); await s.add(z()); k=await kinds(s); ok('old form',k['th07/thbgm.dat'][0]=='bbb',k); await s.put(H7,'th07/score.dat','MINE')
    await s.go(L); await s.pg.evaluate("(async()=>{const L=Dock.storage.createLibrary('anytouhou-library-th07'),m=await L.current(),i=m.files.findIndex(f=>/thbgm/.test(f.path));await L.putChunk(m.id,i,0,new Blob([await L.getChunk(m.id,i,0)]))})()"); k=await kinds(s); ok('half done',k['th07/thbgm.dat'][0]=='Bbb',k)
    await s.pg.evaluate("window.__t=[];new MutationObserver(()=>__t.push(document.getElementById('dock-status').textContent)).observe(document.getElementById('dock-status'),{childList:true})"); await s.pg.click('#launch'); await s.pg.wait_for_function("__t.some(x=>/Checking Boxedwine/.test(x))",timeout=30000); t=[x for x in await s.pg.evaluate('__t') if 'Preparing' in x]; print('   ',t); ok('progress shown up to 100%',t and '100%' in t[-1],t)
    await s.go(L); k=await kinds(s); ok('finished and intact, score kept',k['th07/thbgm.dat']==['BBB',True] and (await s.libs())[H7]['ch'].get('th07/score.dat')=='MINE',k)
async def noblob(s):
    "a browser that cannot store Blobs, and one that is full"
    await s.open(L,init="const p=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){if(v instanceof Blob)throw new DOMException('no blobs','DataCloneError');return p.call(this,v,k)}"); r=await s.add(z()); k=await kinds(s); ok('falls back',r=='installed' and k['th07/thbgm.dat']==['bbb',True],(r,k)); await s.close()
    await s.open(L,init="const p=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){if(v instanceof Blob)throw new DOMException('full','QuotaExceededError');return p.call(this,v,k)}"); r=await s.add(z()); ok('full: clear message, nothing half installed',r not in('installed','play') and not any((await s.libs()).values()),r); print('   ',r[:160])
async def plain(s):
    "the normal address stores as before"
    await s.open('?lazy=1&lazymin=100'); await s.add(z()); k=await s.pg.evaluate(KINDS,'anytouhou-library'); ok('all plain',all(set(v[0])=={'b'} and v[1] for v in k.values()),k)
async def download(s):
    "downloads while the game loads: refused on an iPad with the switch, allowed otherwise"
    for q,ipad,want in((MANY,True,False),('',True,True),(MANY,False,True)):
        init="Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5});Object.defineProperty(navigator,'userAgent',{get:()=>'Macintosh Safari'});" if ipad else ''
        init+="HTMLAnchorElement.prototype.click=function(){window.__dl=(window.__dl||0)+1};"
        await s.open(q,init=init); await s.add(zp(gN('th07'))); await s.pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await s.pg.evaluate("document.getElementById('log-download').click()"); a=await s.pg.evaluate('window.__dl'); await s.pg.evaluate("window.__dl=0"); await s.pg.click('#launch'); await s.pg.wait_for_timeout(300); await s.pg.evaluate("document.getElementById('log-download').click()"); b=bool(await s.pg.evaluate('window.__dl')); ok(f'{q or "normal"} ipad={ipad}',a and b==want,(a,b)); await s.close()
    await s.open('')
if __name__=='__main__': asyncio.run(run([fresh,older,noblob,plain,download],BR))
