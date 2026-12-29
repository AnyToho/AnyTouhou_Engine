from lib import *
import lib, hashlib
H='anytouhou-library'; H7=H+'-th07'
BR=os.environ.get('BR','chromium')
def big(tag): return exe(tag,70000)
KN={'O':('th07','v1.00b','(original)'),'OLD':('th07','v1.00','(original)'),'E':('th07','v1.00b','English patch (not recommended)'),'S':('th07','v1.00b','(original, Steam release)'),'O6':('th06','v1.02h','(original)'),'E6':('th06','v1.02h','English patch (not recommended)')}
EXTRA=';'+';'.join(f"Dock.gameVersions['{g}']['{hashlib.sha256(big(k)).hexdigest()}']=['{v}','{x}']" for k,(g,v,x) in KN.items())
if len(sys.argv)>1 and sys.argv[1]=='extra': print(EXTRA); sys.exit()
async def inject(s,block=False):
    src=open('site/game-versions.js',encoding='utf-8').read()+EXTRA; s.asked=[]
    async def h(r):
        s.asked.append(r.request.url)
        await (r.abort() if block else r.fulfill(body=src,content_type='text/javascript'))
    if BR!='webkit': await s.ctx.route('**/game-versions.js*',h)
async def begin(s,q=MANY,block=False): s.dir=tempfile.mkdtemp(); await s.start(); await inject(s,block); await s.go(q)
DRIVE="""async n=>{const L=Dock.storage.createLibrary(n),m=await L.current();const views=await Dock.installer.viewsOfInstall(L,m);const F=new Map();
 const FS={stat:p=>{if(!F.has(p))throw Error(p);return {size:F.get(p)===1?0:F.get(p).length}},mkdirTree:p=>F.set(p,1),writeFile:(p,b)=>F.set(p,b),rmdir:p=>F.delete(p)};
 await Dock.installer.loadIntoDrive({library:L,manifest:m,FS,root:'/d',onProgress(){},views});const o={};for(const[p,b]of F)if(b!==1)o[p.slice(3)]=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');return {views,files:o,stored:m.files.map(f=>f.path),run:m.game.program}}"""
sha=lambda b:hashlib.sha256(b).hexdigest()
drive=lambda s,n=H7:s.pg.evaluate(DRIVE,n)
def F(d): return {k:(big(v) if v in KN or v.startswith('?') else blob(v,60000)) for k,v in d.items()}
async def bloated(s):
    "a full folder: original, loaders, mods, thcrap"
    await begin(s); f=F({'PCB/th07.exe':'O','PCB/th07.dat':'d','PCB/custom.exe':'?c','PCB/vpatch.exe':'?v','PCB/d3d8.dll':'m','PCB/DINPUT8.dll':'m2','PCB/thcrap/bin/th07.exe':'?t','PCB/thcrap/bin/d3d8.dll':'m3','PCB/th07e.exe':'E'})
    t=await s.pick(zp(f)); ok('told before installing','Original version v1.00b found' in t and 'd3d8.dll, DINPUT8.dll' in t,t); r=await s.launch(); ok('installed',r=='installed',r)
    d=await drive(s); ok('everything is stored',set(d['stored'])==set(f)); ok('mods stay out of the drive, nothing else does',set(f)-set(d['files'])=={'PCB/d3d8.dll','PCB/DINPUT8.dll'},d['files'].keys()); ok('the original runs',d['run']=='PCB/th07.exe' and d['files']['PCB/th07.exe']==sha(big('O')))
    ok('no questions asked',not s.dialogs,s.dialogs); await s.go(MANY); r=await s.add(zp(f)); ok('same zip again just plays',r=='play',r)
async def copies(s):
    "English and Japanese copy; the original as .bak; the original in a backup folder"
    await begin(s); await s.add(zp(F({'en/th07.exe':'E','en/th07.dat':'d','en/th07e.dat':'x','jp/th07.exe':'O','jp/th07.dat':'d'}))); d=await drive(s); ok('jp is played',d['run']=='jp/th07.exe',d['views']); await s.put(H7,'jp/score.dat','MINE')
    await s.add(zp(F({'P/th07.exe':'E','P/th07.dat':'d','P/th07.exe.bak':'O'}))); d=await drive(s); l=await s.libs()
    ok('.bak put in place, stored files unchanged',d['run']=='P/th07.exe' and d['files']['P/th07.exe']==sha(big('O')) and d['files']['P/th07.exe.bak']==sha(big('O')),d['views']); ok('score came along',l[H7]['ch'].get('P/score.dat')=='MINE',l[H7])
    await s.add(zp(F({'Q/TH07.EXE':'?e','Q/th07.dat':'d','Q/backup/th07.exe':'O'}))); d=await drive(s); n=[k for k in d['files'] if k.lower()=='q/th07.exe']; ok('backup folder, capital letters: one program, the original',n==['Q/TH07.EXE'] and d['files'][n[0]]==sha(big('O')),(n,d['views'])); ok('score again',(await s.libs())[H7]['ch'].get('Q/score.dat')=='MINE')
async def older(s):
    "installed before this existed (English folder, with scores), then the same zip and a clean one"
    await begin(s,'?games=many&original=0'); z=zp(F({'en/th07.exe':'E','en/th07.dat':'d','jp/th07.exe':'O','jp/th07.dat':'d'})); await s.add(z); d=(await s.libs())[H7]; await s.put(H7,'en/score.dat','OLD')
    await s.go(MANY); r=await s.add(z); v=await drive(s); ok('same zip: stays in the folder with the scores',r=='play' and v['views'][0]['root']=='en',(r,v['views'])); ok('... but runs the original there',v['files']['en/th07.exe']==sha(big('O')),v['views'])
    await s.add(zp(F({'c/th07.exe':'O','c/th07.dat':'d2'}))); l=await s.libs(); ok('clean copy: scores move',l[H7]['ch'].get('c/score.dat')=='OLD',l[H7])
async def worse(s):
    "the original is installed, then a patched copy is dropped in"
    await begin(s); await s.add(zp(F({'c/th07.exe':'O','c/th07.dat':'d'}))); await s.put(H7,'c/score.dat','S'); s.answer=False; r=await s.add(zp(F({'m/th07.exe':'?m','m/th07.dat':'d3','m/d3d9.dll':'x'}))); l=await s.libs()
    ok('asked, answered no: original kept',len(s.dialogs)==1 and 'c/th07.exe' in l[H7]['files'] and l[H7]['ch'].get('c/score.dat')=='S',(r,s.dialogs)); s.answer=True; await s.go(MANY); r=await s.add(zp(F({'m/th07.exe':'?m','m/th07.dat':'d3','m/d3d9.dll':'x'}))); d=await drive(s); l=await s.libs()
    ok('told about its graphics DLL','d3d9.dll, which replaces' in s.dialogs[-1],s.dialogs); ok('answered yes: patched copy with its DLL, scores kept','m/d3d9.dll' in d['files'] and l[H7]['ch'].get('m/score.dat')=='S',(r,l[H7]))
async def six(s):
    "Touhou 6: Japanese names, English edition beside it"
    await begin(s); f=g06(root='k/'); f['k/東方紅魔郷.exe']=big('O6'); e=g06e(root='k/'); e['k/th06e.exe']=big('E6'); await s.add(zp({**f,**e,'k/d3d9.dll':b'1'})); d=await drive(s,H+'-th06'); ok('Japanese original chosen',d['run']=='k/東方紅魔郷.exe' and d['views'][0]['kind']=='original' and 'k/d3d9.dll' not in d['files'],d['views'])
    await s.go(MANY); e2={k:v for k,v in f.items() if not k.endswith('.exe')}; await s.add(zp({**e2,'k/th06.exe':big('E6'),'k/old/東方紅魔郷.exe':big('O6')})); d=await drive(s,H+'-th06'); ok('original from the subfolder takes the name in use',d['run']=='k/th06.exe' and d['files']['k/th06.exe']==sha(big('O6')),d['views'])
async def trouble(s):
    "damaged program, list of versions not loading, 150 programs, steam copy, two games in one zip"
    await begin(s); z=zp(F({'P/th07.exe':'O','P/th07.dat':'d'})); b=bytearray(open(z,'rb').read()); b[20000]^=255; z2=z.replace('.zip','x.zip'); open(z2,'wb').write(b); await s.pick(z2); r=await s.launch(); ok('damaged program refused, nothing saved',r not in('installed','play') and not any((await s.libs()).values()),r); print('   ',r[:140])
    await s.go(MANY); f=F({'P/th07.exe':'O','P/th07.dat':'d'}); f.update({f'P/t/{i}.exe':exe(str(i),90000) for i in range(150)}); t=time.time(); x=await s.pick(zp(f)); ok('150 other programs',True); r=await s.launch(); ok('... installed',r=='installed',r); print('   seconds',round(time.time()-t,1))
    c=F({'a/six/x':'d','a/7/th07.exe':'E','a/7/th07.dat':'d','a/7/o/th07.exe':'O'}); s6=g06(root='a/six/'); s6['a/six/東方紅魔郷.exe']=big('O6'); await s.add(zp({**c,**s6})); v=[x for x in (await s.libs()) if '06' in x or '+' in x]; d=await drive(s,v[0]); ok('two games: both originals ready',sorted(x['profileId'] for x in d['views'])==['th06','th07'] and d['files']['a/7/th07.exe']==sha(big('O')),(v,d['views']))
    await s.close(); await begin(s); t=await s.pick(zp(F({'P/th07.exe':'S','P/th07.dat':'d'}))); ok('Steam copy: warned','Steam' in t,t)
    if BR=='webkit': return
    await s.close(); await begin(s,block=True); t=await s.pick(zp(F({'P/th07.exe':'O','P/th07.dat':'d'}))); r=await s.launch(); ok('version list missing: still installs',r=='installed',(t,r))
async def normal(s):
    "the normal address next to today's live site"
    zs=[zp(F({'PCB/th07.exe':'E','PCB/th07.dat':'d','PCB/d3d8.dll':'m','PCB/b/th07.exe':'O'})),zp(F({'en/th07.exe':'E','en/th07.dat':'d','jp/th07.exe':'O','jp/th07.dat':'d'})),zp(F({'P/th07e.exe':'E','P/th07e.dat':'d'})),zp(g06())]; got=[]
    for u in('http://localhost:8791/','http://localhost:8790/'):
        lib.URL=u; out=[]
        for z in zs:
            s.dir=tempfile.mkdtemp(); await s.start(); await inject(s); await s.go(''); s.dialogs=[]; t=await s.pick(z); r=await s.launch()
            m=await s.pg.evaluate("(async()=>{const m=await Dock.storage.createLibrary('anytouhou-library').current();return m&&[m.game,m.programs,m.files,(await indexedDB.databases()).map(d=>d.name).sort(),Object.keys(localStorage).sort(),document.getElementById('dock-status').textContent,document.getElementById('saved-name').textContent]})()"); out.append([t,r,m,s.dialogs,await s.pg.evaluate("performance.getEntriesByType('resource').filter(x=>/game-versions/.test(x.name)).length")]); await s.close()
        got.append(out)
    lib.URL='http://localhost:8790/'; ok('same texts, same questions, same stored data, version list not loaded',json.dumps(got[0])==json.dumps(got[1]) and got[1][0][4]==0,got)
    s.dir=tempfile.mkdtemp(); await s.start()
if __name__=='__main__': asyncio.run(run([bloated,copies,older,worse,six,trouble,normal],BR))

