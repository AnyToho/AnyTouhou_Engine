from lib import *
from t1 import H,H7,ch
H6=H+'-th06'
async def full(s): return sorted(v['game'] for v in (await s.libs()).values() if v and (v['full'] or v['pieces']))
async def swap(s):
    "6 -> 7 -> 6: one game whole, saves of both, words on the page"
    await s.open(); z6=zp(g06(extra={'kouma/replay/old.rpy':b'FROM ZIP'})); z7=zp(gN('th07')); await s.add(z6); await s.put(H6,'kouma/score.dat','SIX'); await s.put(H6,'kouma/replay/a.rpy','RP6'); await s.put(H6,'kouma/anytouhou-run.exe','MZ'); await s.go()
    t=await s.pick(z7); ok('says what happens to 6','takes the place of' in t and 'scores and replays stay' in t,t); r=await s.launch(); l=await s.libs()
    ok('only 7 is whole',r=='installed' and await full(s)==['th07'],l); ok('6: saves, the unchanged replay from the zip too',ch(l,H6)=={'kouma/score.dat':'SIX','kouma/replay/a.rpy':'RP6','kouma/replay/old.rpy':'FROM ZIP'},ch(l,H6)); print('  ',await s.pg.inner_text('#saved-name'))
    ok('7 is the one Launch plays',(await s.launch())=='play'); await s.pg.evaluate("document.getElementById('saved-games').open=true"); await s.pg.select_option('#saved-game',H6); await s.pg.wait_for_timeout(400); print('  ',await s.pg.inner_text('#saved-name')); r=await s.launch(); ok('6 without its zip: told to choose it, nothing lost','Choose its .zip' in r and await full(s)==['th07'],r)
    await s.go(); ok('page start shows 7 again','Cherry' in await s.pg.inner_text('#saved-name') or '7' in await s.pg.inner_text('#saved-name'))
    await s.put(H7,'th07/score.dat','SEVEN'); t=await s.pick(z6); ok('6 recognised by its zip','go on with them' in t,t); r=await s.launch(); l=await s.libs(); ok('6 is back with all saves, 7 keeps its own',r=='installed' and await full(s)==['th06'] and ch(l,H6)=={'kouma/score.dat':'SIX','kouma/replay/a.rpy':'RP6','kouma/replay/old.rpy':'FROM ZIP'} and ch(l,H7)=={'th07/score.dat':'SEVEN'},l)
    await s.add(z7); r=await s.add(zp(g06('b','other name/'))); l=await s.libs(); ok('another copy of 6 in another folder: saves moved along',ch(l,H6)=={'other name/score.dat':'SIX','other name/replay/a.rpy':'RP6','other name/replay/old.rpy':'FROM ZIP'},ch(l,H6))
async def today(s):
    "the iPad now: 6 and 7 both whole from the version before (one of them at the old place)"
    for home in (True,False):
        if home: await s.open('?games=one')
        else: await s.close(); s.__init__(s.p,s.b); await s.open()
        await s.add(zp(g06())); h=H if home else H6; await s.put(h,'kouma/score.dat','SIX'); await s.put(h,'kouma/anytouhou-run.exe','MZ'); await s.go()
        # put 7 next to it the way build 20261230b left it
        await s.pg.evaluate("()=>{Dock.installer.freeGame=async()=>{throw new Error('off')}}"); r=await s.add(zp(gN('th07',big=9000000))); await s.put(H7,'th07/score.dat','SEVEN'); ok('both whole at first',await full(s)==['th06','th07'],await full(s)); await s.go()
        r=await s.launch(); l=await s.libs(); ok(f'starting 7 frees 6 (6 at the old place: {home})',r=='play' and await full(s)==['th07'] and ch(l,H6)=={'kouma/score.dat':'SIX'} and ch(l,H7)=={'th07/score.dat':'SEVEN'} and not l.get(H),(r,l))
async def crash(s):
    "the page dies at every storage step while 6 gives way to 7"
    seen=set()
    for home in (True,False):
        for k in range(0,40):
            await s.close(); s.__init__(s.p,s.b); await s.open('?games=one' if home else MANY); await s.add(zp(g06(extra={'kouma/replay/old.rpy':b'FROM ZIP'}))); h=H if home else H6
            for f,x in(('score.dat','SIX'),('replay/a.rpy','RP6'),('replay/b.rpy','RP7')): await s.put(h,'kouma/'+f,x)
            await s.go(); await s.pg.evaluate("""k=>{const f=Dock.installer.freeGame;Dock.installer.freeGame=a=>{let n=0;const T=IDBDatabase.prototype.transaction;IDBDatabase.prototype.transaction=function(...x){if(n++===k){window.__dead=true;IDBDatabase.prototype.transaction=()=>{throw new Error('dead')};throw new Error('dead')}return T.apply(this,x)};return f(a).then(r=>{window.__n=n;return r})}}""",k)
            await s.pick(zp(gN('th07'))); r=await s.launch(timeout=25)
            await s.close(); await s.start(); await s.go(); l=await s.libs(); six=[v for v in l.values() if v and v['game']=='th06']
            want={'kouma/score.dat':'SIX','kouma/replay/a.rpy':'RP6','kouma/replay/b.rpy':'RP7'}
            good=six and all(all(v['ch'].get(p)==x for p,x in want.items()) and (v['pieces']>0)==v['full'] and (v['full'] or v['ch'].get('kouma/replay/old.rpy')=='FROM ZIP') for v in six)
            if not good or not l.get(H7): ok(f'died at step {k} (old place: {home})',False,(r,l)); return
            r=await s.add(zp(g06())); L=await s.by('th06'); 
            if not any(v['full'] and all(v['ch'].get(p)==x for p,x in want.items()) for _,v in L) or await full(s)!=['th06']: ok(f'after dying at step {k} 6 comes back (old place: {home})',False,(r,L)); return
            whole=any(v['full'] for v in six); seen.add(whole)
            if not whole and k>6: break
        ok(f'old place {home}: every step 0-{k} survived, 6 came back each time',True)
    ok('both outcomes were seen (still whole / saves only)',seen=={True,False},seen)
DISK="""async ([limit,err,honest])=>{const use={};for(const v of Object.values(await T.libs()))if(v&&v.full){}
 for(const d of await indexedDB.databases())if(d.name.startsWith('anytouhou-library')){const m=await Dock.storage.createLibrary(d.name).current();if(m&&!m.savesOnly)use[m.id]=m.totalBytes}
 const sum=()=>Object.values(use).reduce((a,b)=>a+b,0);sessionStorage.setItem('hits','0');sessionStorage.setItem('peak','0');sessionStorage.setItem('tries','0');
 const P=IDBObjectStore.prototype,p=P.put,d=P.delete;
 P.put=function(v,k){if(this.name==='chunks'){const n=v.size??v.byteLength;if(sum()+n>limit){sessionStorage.setItem('hits',+sessionStorage.getItem('hits')+1);throw new DOMException('disk full',err)}use[k[0]]=(use[k[0]]||0)+n;sessionStorage.setItem('peak',Math.max(+sessionStorage.getItem('peak'),sum()))}return k===undefined?p.call(this,v):p.call(this,v,k)};
 P.delete=function(k){if(this.name==='chunks')delete use[k.lower[0]];return d.call(this,k)};
 if(navigator.storage)navigator.storage.estimate=async()=>honest?{quota:limit,usage:sum()}:{quota:19e9,usage:sum()};
 const f=Dock.installer.install;Dock.installer.install=a=>{sessionStorage.setItem('tries',+sessionStorage.getItem('tries')+1);return f(a)}}"""
async def room(s):
    "device full: honest estimate, and one that promises room there is not (iPad), with both error names"
    for honest in (True,False):
        for err in ('QuotaExceededError','UnknownError'):
            await s.close(); s.__init__(s.p,s.b); await s.open()
            if honest and not await s.pg.evaluate('!!navigator.storage'): print('   no estimate in this browser'); continue
            w=f'[estimate honest {honest}, {err}] '
            await s.add(zp(gN('th07',big=20000000))); await s.put(H7,'th07/score.dat','KEEP')
            async def tight(z,limit=30000000,ask=True):
                s.dialogs.clear(); s.answer=ask; await s.pg.evaluate(DISK,[limit,err,honest]); r=await s.add(z); t=await s.pg.evaluate("['tries','hits','peak'].map(k=>+sessionStorage.getItem(k))"); return r,t,await s.libs()
            r,t,l=await tight(zp(gN('th08',big=20000000))); ok(w+'8 fits after 7 gave way, no question',r=='installed' and t[0]==2 and (t[1]==0)==honest and await full(s)==['th08'] and ch(l,H7)=={'th07/score.dat':'KEEP'} and not s.dialogs,(r,t,s.dialogs,l))
            r,t,l=await tight(zp(gN('th07','b',big=20000000))); ok(w+'and back',r=='installed' and t[0]==2 and await full(s)==['th07'] and ch(l,H7)=={'th07/score.dat':'KEEP'},(r,t,l))
            r,t,l=await tight(zp(gN('th07','c',big=20000000))); ok(w+'another copy of the same game',r=='installed' and t[0]==2 and ch(l,H7)=={'th07/score.dat':'KEEP'},(r,t,l))
            r,t,l=await tight(zp(gN('th10',big=60000000))); ok(w+'never fits: honest message, saves stay',"To make room" in r and "not enough free storage" in r and "Clear Saved" not in r and t[0]==2 and ch(l,H7)=={'th07/score.dat':'KEEP'} and await full(s)==[],(r,t,l)); print('     ',s.dialogs,r[:300])
            await s.go(); print('     ',await s.pg.inner_text('#saved-name')); r=await s.add(zp(gN('th07','c',big=20000000))); l=await s.libs(); ok(w+'7 put back with its saves',r=='installed' and ch(l,H7)=={'th07/score.dat':'KEEP'},(r,l))
async def appdata2(s):
    "13 keeps its scores in the Wine drive: it stays listed, and clearing 7 leaves them"
    await s.open(); await s.add(zp(gN('th13'))); await s.pg.evaluate("""async()=>{const db=await new Promise(y=>{const r=indexedDB.open('/root-w11',21);r.onupgradeneeded=()=>r.result.createObjectStore('FILE_DATA').createIndex('timestamp','timestamp');r.onsuccess=()=>y(r.result)});const t=db.transaction('FILE_DATA','readwrite');t.objectStore('FILE_DATA').put({timestamp:new Date(),mode:33206,contents:new Uint8Array([1])},'/root-w11/home/username/.wine/drive_c/users/username/AppData/Roaming/ShanghaiAlice/th13/scoreth13.dat');await new Promise(y=>t.oncomplete=y);db.close()}""")
    await s.add(zp(gN('th07'))); l=await s.libs(); ok('13 still listed',l.get(H+'-th13') and await full(s)==['th07'],l)
if __name__=='__main__': asyncio.run(run([swap,today,appdata2],os.environ.get('BR','chromium')))
