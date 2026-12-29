from lib import *
from t1 import H
SEED=int(os.environ.get('SEED','1')); STEPS=int(os.environ.get('STEPS','150'))
G={}
for g in ('th07','th08','th10'): 
    for v,root in(('a',f'{g}/'),('b',f'{g} v1.1/'),('c','')): G.setdefault(g,[]).append((zp(gN(g,v,root,{root+'score.dat':b'STRANGER'} if v=='b' else None)),root))
G['th06']=[(zp(g06('a')),'kouma/'),(zp(g06('b','k2/')),'k2/'),(zp(g06e()),'EoSD/')]
E=exe('same'); G['u1']=[(zp({'one/Game.exe':E,'one/d.bin':blob('1')}),'one/')]; G['u2']=[(zp({'two/Game.exe':E,'two/d.bin':blob('2',50000)}),'two/')]
async def session(s):
    "random long session compared with a simple model"
    R=random.Random(SEED); home=R.random()<.5; await s.open('' if home else MANY)
    model={}; act=None; count=0; hist=[]
    gone=set()
    def moved(g,root,r): # a score that came inside the old copy is carried over too
        old,sv=model.get(g,('',{}))
        if r=='installed' and 'v1.1' in old and 'score.dat' not in sv and (g,'score.dat') not in gone: sv['score.dat']='STRANGER'
        model[g]=(root,sv)
    async def check():
        l=[v for v in (await s.libs()).values() if v]; 
        real={}
        for v in l:
            g=v['game']; g={'one':'u1','two':'u2'}.get(v['files'][0].split('/')[0],g) if g.startswith('other') else g
            if g in real: return f'{g} twice'
            real[g]={k:x for k,x in v['ch'].items() if x!='<dir>'}
        exp={g:{root+k:x for k,x in sv.items()} for g,(root,sv) in model.items()}
        for d in (real,exp):
            for g in d: d[g]={k:x for k,x in d[g].items() if x!='<deleted>'}
        return None if real==exp else (real,exp)
    if home: await s.add(G['th06'][0][0]); model['th06']=('kouma/',{}); act='th06'; await s.go()
    for i in range(STEPS):
        op=R.choices(['install','save','del','reload','clear','plain','reopen','cancel','switch'],[8,8,1,1,.7,.7,.4,1,1])[0]; g=R.choice(list(G)); hist.append((op,g))
        if op=='install':
            z,root=R.choice(G[g]); r=await s.add(z); 
            if r not in('installed','play'): ok(f'seed {SEED} step {i} install {g}',False,r); return
            if r=='play' and (g not in model or model[g][0]!=root): ok(f'seed {SEED} step {i}: went to play a wrong copy',False,(g,root,model)); return
            moved(g,root,r); act=g
        elif op in('save','del') and g in model:
            root,sv=model[g]; count+=1; f=R.choice(['score.dat','replay/r1.rpy','replay/r2.rpy','x.cfg','bestshot/bs1.dat','log.txt'])
            n=[k for k,v in (await s.libs()).items() if v and {'one':'u1','two':'u2'}.get(v['files'][0].split('/')[0],v['game'])==g][0]
            if op=='save': sv[f]=f'{g}-{count}'; gone.discard((g,f)); await s.put(n,root+f,sv[f])
            elif f in sv and f!='log.txt': await s.put(n,root+f,None); (sv.pop(f),gone.add((g,f)))
        elif op=='reload': await s.go()
        elif op=='plain': await s.go(''); await s.go()
        elif op=='reopen': await s.close(); await s.start(); await s.go()
        elif op=='clear' and model:
            t=await s.pg.inner_text('#saved-name'); await s.pg.click('#clear-save'); await s.pg.wait_for_timeout(900); await s.ready(); (model.pop(act,None),[gone.discard(x) for x in list(gone) if x[0]==act])
            a=await s.pg.evaluate("document.getElementById('saved-game').value"); l=await s.libs(); await s.go(); v=l.get(a); act=None
            if v: act={'one':'u1','two':'u2'}.get(v['files'][0].split('/')[0],v['game'])
        elif op=='cancel':
            z,root=R.choice(G[g]); s.before=set((await s.libs()).keys()); await s.pick(z); await s.pg.evaluate("window.__old=1;setTimeout(()=>document.getElementById('install-cancel').click(),%d)"%R.randrange(5,120)); r=await s.launch()
            if r in('installed','play'): moved(g,root,r); act=g
        elif op=='switch' and len(model)>1:
            g=R.choice(list(model)); n=[k for k,v in (await s.libs()).items() if v and {'one':'u1','two':'u2'}.get(v['files'][0].split('/')[0],v['game'])==g][0]
            await s.go(); await s.pg.evaluate("document.getElementById('saved-games').open=true"); await s.pg.select_option('#saved-game',n); await s.pg.wait_for_timeout(300); act=g
        e=await check()
        if e: ok(f'seed {SEED} step {i} {hist[-4:]}',False,e); return
    ok(f'seed {SEED}: {STEPS} random steps match the model (started on the normal address: {home})',True)
if __name__=='__main__': asyncio.run(run([session],os.environ.get('BR','chromium')))
