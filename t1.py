from lib import *
H='anytouhou-library'; H7=H+'-th07'
def ch(l,n): return (l.get(n) or {}).get('ch')
async def basic(s):
    "Touhou 6 from the normal site, then 7 next to it, back and forth"
    await s.open('?games=one'); z6=zp(g06(),'th06'); z7=zp(gN('th07'),'th07'); ok('install 6 on the normal address',await s.add(z6)=='installed')
    await s.put(H,'kouma/score.dat','SIX'); await s.go(); ok('6 is found with the switch','Touhou 6' in await s.pg.inner_text('#saved-name'))
    ok('install 7',await s.add(z7)=='installed',await s.status()); await s.put(H7,'th07/score.dat','SEVEN')
    for i in range(4):
        for z,n in((z6,H),(z7,H7)):
            t=await s.pick(z); r=await s.launch(); ok(f'round {i}: comes back with its saves',(r=='installed' or (i==0 and n==H)) and 'your scores and replays' in t.lower() or r=='play',(r,t))
    l=await s.libs(); ok('both saves untouched',ch(l,H+'-th06')=={'kouma/score.dat':'SIX'} and ch(l,H7)=={'th07/score.dat':'SEVEN'},l)
    for _ in range(3): await s.go('?games=one')
    await s.go(); l=await s.libs(); ok('visits without the switch delete nothing',ch(l,H+'-th06')=={'kouma/score.dat':'SIX'} and ch(l,H7)=={'th07/score.dat':'SEVEN'},l)
    s.p7=z7
    await s.close(); await s.start(); await s.go(); l=await s.libs(); ok('browser closed and reopened',ch(l,H7)=={'th07/score.dat':'SEVEN'})
async def all20(s):
    "all games installed next to each other"
    await s.open(); ids=['th07','th08','th09','th095','th10','th11','th12','th125','th128','th13','th14','th143','th15','th16','th165','th17','th18','th185','th19','th20']
    await s.add(zp(g06())); await s.put(H+'-th06','kouma/score.dat','th06')
    for g in ids: 
        r=await s.add(zp(gN(g),g)); 
        if r!='installed': ok(g,False,r)
        await s.put(H+'-'+g,g+'/score.dat',g)
    await s.go(); l=await s.libs(); ok('21 games, each with its own save',len([1 for v in l.values() if v and list(v['ch'].values())==[v['game']]])==21,l.keys())
    ok('only the last game is whole',[v['game'] for v in l.values() if v and (v['full'] or v['pieces'])]==['th20'],l)
    ok('list shows 21',await s.pg.evaluate("document.getElementById('saved-game').options.length")==21)
    t=time.time(); await s.go(); print('   page start with 21 games',round(time.time()-t,1),'s')
async def twice(s):
    "Touhou 7 with the switch and with progress, then again on the normal address"
    await s.open(); z=zp(gN('th07')); await s.add(z); await s.put(H7,'th07/score.dat','PROGRESS'); await s.go('?games=one')
    await s.add(z); await s.go(); await s.pick(z); r=await s.launch(); a=await s.active(); l=await s.libs()
    ok('the copy with progress is the one that is played','PROGRESS' in str(ch(l,a)),(a,l))
async def same_exe(s):
    "two different unknown games whose Game.exe is the same file (RPG Maker and so on)"
    await s.open(); e=exe('rpg'); A=zp({'A/Game.exe':e,'A/data.bin':blob('A')}); B=zp({'B/Game.exe':e,'B/data.bin':blob('B',50000)})
    await s.add(A); l=await s.libs(); n=[k for k,v in l.items() if v][0]; await s.put(n,'A/save1.sav','GAME A'); await s.add(B); l=await s.libs(); v=[x for x in l.values() if x]
    ok('both stay installed',len(v)==2,l); ok('saves not mixed',not any('B/Game.exe' in x['files'] and 'GAME A' in str(x['ch']) for x in v),v)
async def collection(s):
    "one zip with 6 and 7 inside, then 7 and 6 alone"
    await s.open(); c={**g06(root='all/th06/'),**gN('th07',root='all/th07/')}; await s.add(zp(c)); l=await s.libs(); n=[k for k,v in l.items() if v][0]
    await s.put(n,'all/th06/score.dat','SIX'); await s.put(n,'all/th07/score.dat','SEVEN'); r=await s.add(zp(gN('th07'))); print('   7 alone:',r)
    r=await s.add(zp(g06('b'))); print('   6 alone:',r,'|',await s.status()); l=await s.libs()
    ok('7 of the collection: scores kept',any('SEVEN' in str(v['ch']) and any(f.endswith('th07.exe') for f in v['files']) for v in l.values() if v),l)
    r=await s.add(zp({**g06(root='new/six/'),**gN('th07','b',root='new/seven/')})); L=await s.by('th06+th07'); c=L[0][1]['ch'] if L else {}; ok('another copy of the set, other folders: both scores moved to the right game',c.get('new/six/score.dat')=='SIX' and c.get('new/seven/score.dat')=='SEVEN',(r,c)); l=await s.libs()
    ok('6 scores kept',any('SIX' in str(v['ch']) for v in l.values() if v))
async def legacy(s):
    "Touhou 6 saved by the very first version of the site, then Touhou 7 chosen"
    await s.open('?games=one'); await s.pg.evaluate("""async files=>{const db=await new Promise((y,n)=>{const r=indexedDB.open('/d_drive-game',21);r.onupgradeneeded=()=>r.result.createObjectStore('FILE_DATA').createIndex('timestamp','timestamp');r.onsuccess=()=>y(r.result);r.onerror=n});
     const t=db.transaction('FILE_DATA','readwrite');const o=t.objectStore('FILE_DATA');const e=x=>new TextEncoder().encode(x);o.put({timestamp:new Date(),mode:33206,contents:e(JSON.stringify({name:'old th06'}))},'/d_drive-game/.dock-install.json');
     o.put({timestamp:new Date(),mode:16895},'/d_drive-game/game/kouma');for(const f of files)o.put({timestamp:new Date(),mode:33206,contents:f.endsWith('exe')?new Uint8Array([77,90,1,2]):e('x'+f)},'/d_drive-game/game/'+f);await new Promise(y=>t.oncomplete=y);db.close()}""",list(g06(extra={'kouma/score.dat':b''})))
    await s.go(); print('   shown:',await s.pg.inner_text('#saved-name')); r=await s.add(zp(gN('th07'))); l=await s.libs(); left=await s.pg.evaluate("Dock.storage.hasLegacySave()")
    ok('installing 7 does not delete the old 6',left or any(v and v['game']=='th06' for v in l.values()),(r,l)); 
    if not left:
        v=[v for v in l.values() if v and v['game']=='th06']; ok('its score came along',v and any(f.endswith('score.dat') for f in v[0]['files']))
    ok('7 installed',any(v and v['game']=='th07' for v in l.values()))
async def copies(s):
    "other copies: version, folder name, letter case, English edition, no folder at all, garbled names"
    await s.open(); await s.add(zp(g06('a'))); await s.put(H+'-th06','kouma/score.dat','MINE'); await s.put(H+'-th06','kouma/replay/th6_01.rpy','RPY'); await s.put(H+'-th06','kouma/東方紅魔郷.cfg','CFG')
    seq=[('b','Touhou 6 v1.02h/',{}),('b','',{'score.dat':b'STRANGER'}),('c','x/y/z/',{'x/y/z/SCORE.DAT':b'STRANGER'})]
    for v,root,e in seq:
        r=await s.add(zp(g06(v,root,e))); L=(await s.by('th06')); c=L[0][1]['ch']; low={k.lower():x for k,x in c.items()}
        ok(f'copy in "{root}"',r=='installed' and len(L)==1 and low.get((root+'score.dat').lower())=='MINE' and low.get((root+'replay/th6_01.rpy').lower())=='RPY' and 'STRANGER' not in str([x for x in c.values()]),(r,c))
    r=await s.add(zp(g06e())); L=await s.by('th06'); L[0][1]['ch']={k.replace('SCORE.DAT','score.dat'):v for k,v in L[0][1]['ch'].items()}; ok('English edition keeps the scores',L[0][1]['ch'].get('EoSD/score.dat')=='MINE',L[0][1]['ch'])
    garb={('k/'+n.split('/')[-1]).replace('紅魔郷','ïgûéïï'):b for n,b in g06('d').items()}; r=await s.add(zp(garb)); print('   garbled:',r); L=await s.by('th06'); ok('garbled copy cannot replace the good one',L[0][1]['ch'].get('EoSD/SCORE.DAT')=='MINE' and 'EoSD/th06e.exe' in L[0][1]['files'],r)
async def shots(s):
    "progress that is not called score: best shots, shipped inside the zip"
    await s.open(); await s.add(zp(gN('th095',extra={'th095/bestshot/bs_01_1.dat':b'SHOT-FROM-ZIP'}))); n=H+'-th095'; await s.put(n,'th095/bestshot/bs_02_1.dat','SHOT-MADE-HERE'); await s.put(n,'th095/scoreth095.dat','SC')
    await s.add(zp(gN('th095','b',root='sb/'))); c=(await s.by('th095'))[0][1]['ch']; ok('best shots made here kept',c.get('sb/bestshot/bs_02_1.dat')=='SHOT-MADE-HERE',c); ok('best shots that came in the first zip kept','SHOT-FROM-ZIP' in str(c),c)
async def bad(s):
    "damaged, cut off, incomplete, empty and wrong files over a good game"
    await s.open(); g=gN('th07',big=3000000); z=zp(g); await s.add(z); await s.put(H7,'th07/score.dat','KEEP'); raw=open(z,'rb').read()
    def w(b,n): p=f'z/{n}.zip'; open(p,'wb').write(b); return p
    m=bytearray(raw); 
    for i in range(len(m)//2,len(m)//2+400): m[i]^=0x5a
    b=bytes(m); inc=dict(gN('th07','b')); inc.pop('th07/th07.dat'); inc['th07/readme.txt']=b'x'; no=dict(gN('th07','b')); no['th07/th07.exe']=b'NOT A PROGRAM'
    half=dict(gN('th07','b')); half.pop('th07/th07.exe'); half['th07/custom.exe']=exe('c')
    for name,p in dict(cut=w(raw[:len(raw)//2],'cut'),empty=w(b'','empty'),text=w(b'hello','text'),noexe=zp({'a.txt':b'a'}),notprogram=zp(no),onlydat=zp(half)).items():
        r=await s.add(p); l=await s.libs(); await s.go(); l=await s.libs(); ok(f'{name}: refused, game and score stay',r not in('installed','play') and ch(l,H7)=={'th07/score.dat':'KEEP'} and [k for k,v in l.items() if v]==[H7],(r,l)); print('     ',r[:150])
    r=await s.add(w(b,'flip')); l=await s.libs(); ok('damaged zip of the installed game: the good stored copy is used',r=='play' and ch(l,H7)=={'th07/score.dat':'KEEP'},r)
    q=zp(gN('th07','b',big=3000000)); m=bytearray(open(q,'rb').read()); m[len(m)//2]^=0x5a; r=await s.add(w(bytes(m),'flip2')); l=await s.libs(); ok('damaged zip of another copy: refused',r not in('installed','play') and ch(l,H7)=={'th07/score.dat':'KEEP'},r); print('     ',r[:150])
    r=await s.add(z); ok('good zip still recognised',r=='play',r)
async def damaged(s):
    "stored pieces lost or changed inside browser storage, then the same zip again"
    await s.open(); z=zp(gN('th07',big=9000000)); await s.add(z); await s.put(H7,'th07/score.dat','KEEP'); await s.pg.evaluate("""async n=>{const db=await new Promise(y=>{const r=indexedDB.open(n);r.onsuccess=()=>y(r.result)});const t=db.transaction('chunks','readwrite');const o=t.objectStore('chunks');o.getAllKeys().onsuccess=e=>o.delete(e.target.result.at(-1));await new Promise(y=>t.oncomplete=y);db.close()}""",H7)
    r=await s.add(z); l=await s.libs(); ok('repaired from the zip with the score',r=='installed' and ch(l,H7)=={'th07/score.dat':'KEEP'},(r,l)); r=await s.add(z); ok('then recognised',r=='play',r)
async def tabs(s):
    "two tabs doing things at the same time"
    await s.open(); await s.add(zp(g06())); await s.put(H+'-th06','kouma/score.dat','S'); await s.add(zp(gN('th07'))); await s.put(H7,'th07/score.dat','KEEP'); A=s.pg; B=await s.page(); await s.go(MANY,B)
    big=zp(gN('th08',big=60000000)); await s.pick(big,A); await A.evaluate("window.__old=1"); await A.click('#launch'); await A.wait_for_timeout(300)
    await s.pick(zp(gN('th09')),B); r=await s.launch(B); print('   B while A installs:',r); 
    for _ in range(100):
        try:
            if await A.evaluate("!window.__old"): break
        except Exception: pass
        await asyncio.sleep(.2)
    await s.ready(A); l=await s.libs(A); w=[v['game'] for v in l.values() if v and v['full']]; ok('two installs at once: one game whole, 7 keeps its score',len(w)==1 and w[0] in('th08','th09') and ch(l,H7)=={'th07/score.dat':'KEEP'},l)
    await s.go(MANY,A); await s.go(MANY,B); await s.add(zp(gN('th08')),A); await A.evaluate("a=>T.put(...a)",[H+'-th08','th08/score.dat','S']); await s.go(MANY,B)
    r=await s.add(zp(gN('th09')),B); ok('B can use the game afterwards',r in('installed','play'),r); await B.evaluate("a=>T.put(...a)",[H+'-th09','th09/score.dat','S']); await s.go(MANY,B)
async def oldbrowser(s):
    "browser that cannot list databases"
    await s.open(init="const _d=indexedDB.databases.bind(indexedDB);IDBFactory.prototype.databases=undefined;window.__db=_d;"); 
    await s.pg.evaluate("indexedDB.databases=window.__db"); await s.go(); 
    async def l(): return await s.pg.evaluate("(indexedDB.databases=window.__db,T.libs().finally(()=>{delete indexedDB.databases}))")
    r1=await s.add(zp(g06())); await s.pg.evaluate("a=>T.put(...a)",[H+'-th06','kouma/score.dat','S']); r2=await s.add(z:=zp(gN('th07'))); ok('two games',r1==r2=='installed',(r1,r2)); await s.pg.evaluate("a=>T.put(...a)",[H7,'th07/score.dat','KEEP']); await s.go(); x=await l(); ok('both found',x.get(H7) and x.get(H+'-th06'),x)
    await s.pg.evaluate("localStorage.clear()"); await s.go(); n=await s.pg.inner_text('#saved-name'); r=await s.add(z); x=await l(); ok('list of games lost: the zip finds its saves again',ch(x,H7)=={'th07/score.dat':'KEEP'},(n,r,x.get(H7)))
async def quota(s):
    "storage full while installing another copy, and while saving"
    await s.open(); await s.add(zp(gN('th07',big=20000000))); await s.put(H7,'th07/score.dat','KEEP'); c=await s.ctx.new_cdp_session(s.pg); await c.send('Storage.overrideQuotaForOrigin',{'origin':URL.rstrip('/'),'quotaSize':35000000})
    r=await s.add(zp(gN('th07','b',big=20000000))); l=await s.libs(); ok('full storage: old copy and score stay',r!='installed' and ch(l,H7)=={'th07/score.dat':'KEEP'},(r,l)); print('     ',r[:200])
    r=await s.add(zp(gN('th08',big=20000000))); await s.go(); l=await s.libs(); ok('full storage with a new game: nothing left behind',not l.get(H+'-th08') and ch(l,H7)=={'th07/score.dat':'KEEP'},(r,l.keys()))
async def cancel(s):
    "Cancel in the middle, clear one game, clear all"
    await s.open(); await s.add(zp(gN('th07'))); await s.put(H7,'th07/score.dat','KEEP'); await s.pick(zp(gN('th07','b',big=60000000))); await s.pg.click('#launch'); await s.pg.wait_for_function("/Extracting|Writing/.test(document.getElementById('install-phase').textContent)",polling=10); await s.pg.evaluate("document.getElementById('install-cancel').click()"); await s.pg.wait_for_timeout(1500); l=await s.libs(); ok('cancel keeps the old copy',ch(l,H7)=={'th07/score.dat':'KEEP'},l); print('     ',await s.status())
if __name__=='__main__': asyncio.run(run([basic,all20,twice,same_exe,collection,legacy,copies,shots,bad,damaged,tabs,oldbrowser,cancel],os.environ.get('BR','chromium')))
