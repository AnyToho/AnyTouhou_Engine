# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
# makes 5 runs with 40 bugs each (10 per level) plus 8 empty slots, shuffled. usage: gen.py seed outdir
import random,json,sys,os
seed=int(sys.argv[1]); out=sys.argv[2]; os.makedirs(out,exist_ok=True); R=random.Random(seed)
START,LEN=30000,4000
W=['bufferSubData','uniformMatrix4fv','vertexAttribPointer','getParameter','bindFramebuffer','blitFramebuffer','uniform4fv','bindBuffer','drawArrays','bindTexture','drawBuffers','useProgram','activeTexture','colorMask','disable','enable','scissor','clear']
E=['drawArrays','bindBuffer','uniform4fv','useProgram','bindTexture','activeTexture','colorMask','blitFramebuffer','disable']
C={1:'running due timers',2:'drawing windows',3:'looking for key presses',4:'switching between threads',5:'engine: main loop',7:'system call: read$',8:'system call: write$',9:'system call: epoll_wait',10:'system call: (403|clock_gettime64)',11:'system call: sched_yield',12:'system call: getrusage',13:'system call: (413|pselect6_time64)',14:'window system call 16',15:'EMULATED-HELPER',16:'EMULATED-HELPER',17:'engine side: glBufferSubData',18:'engine side: glUniformMatrix4fv',19:'engine side: eglSwapBuffers'}
G=['calcScore','moveShots','checkHits','sortItems','copyRows','findText','walkList','leafAdd|tinyCalls']
NAMES=['updateClock','refreshMenu','checkSave','pollPad','drawBadge','countCoins','syncState','trimCache','readHints','blinkCursor','resizeBox','fadeMusic','testLink','sortScores','loadIcons']
P=['page:timer','page:event','page:raf','page:message','page:idb']
def place(kind):
    if kind=='P':
        s=R.choice(P); n=R.choice(NAMES)+str(R.randrange(100)); return dict(site=s,name=n,expect='page: .*'+n)
    if kind=='W': f=R.choice(W); return dict(site='w:'+f,expect='^WebGL '+f+'$')
    if kind=='E': f=R.choice(E); return dict(site='eg:'+f,expect='engine side: gl'+f[0].upper()+f[1:]+'$')
    if kind=='C': k=R.choice(list(C)); return dict(site='c%d'%k,expect=C[k])
    k=R.randrange(8); return dict(guest=k,expect='plant.exe\\S* .*('+G[k]+')')
def steady(b,ms,every=1): # ms per picture on average
    if b.get('site','').startswith('page:') and b['site']!='page:raf': b['period']=max(25,round(16.7*every)); b['ms']=ms*b['period']/16.7
    elif 'guest' in b: b['us']=round(ms*1000*every); b['every']=every
    else: b['ms']=ms*every; b['every']=every
    b['about']=ms; return b
def level(L,i):
    if L==1: return [steady(place('PPWWWEEECCCCGGG'[R.randrange(15)]),R.uniform(1.5,5))]
    if L==2:
        if i%5==0:
            k=[8,9,10,11,12,13,14][(i//5+R.randrange(7))%7]
            ex={8:'askTime|clock_gettime|(403)|ntdll|KERNEL|kernelbase',9:'pollKeys|user32|win32u|winex11|wineserver',10:'drawMore|d3d8|wined3d|adaptive|WebGL|engine side|opengl|libGL',11:'lockTex|d3d8|wined3d|WebGL|engine side|adaptive|opengl|libGL',12:'saveBits|system call|ntdll|kernelbase|KERNEL|write',13:'translating|compiling|decoding|makeCode',14:'waiting'}[k]
            us={8:1200,9:1200,10:1200,11:1500,12:1200,13:1,14:9000}[k]; ev={13:10,14:R.randint(4,8)}.get(k,1)
            return [dict(guest=k,us=us,every=ev,expect=ex,whole=1,about=us/1000/ev,name='special%d'%k,**(dict(nosize=1) if k in (10,11,14) else {}))]
        b=place('PWWEECCCGG'[R.randrange(10)]); return [steady(b,R.uniform(0.3,1.2),1 if i%2 else R.randint(3,12))]
    if L==3:
        t=i%10
        if t<4: return [steady(place('WWEECCGGG'[R.randrange(9)]),R.uniform(0.06,0.25))]
        if t<7:
            a=steady(place('PWEC'[R.randrange(4)]),R.uniform(0.2,1.5)); b=steady(place('WCGG'[R.randrange(4)]),R.uniform(0.2,1.5),R.choice([1,1,4]))
            if a['expect']==b['expect']: b=steady(place('G'),0.8)
            return [a,b]
        if t<9: f,arg=R.choice([('getParameter',3379),('isEnabled',3042),('getError',0),('checkFramebufferStatus',36160)]); return [dict(site='w:'+f,fn=f,arg=arg,calls=R.randint(40,200),expect='^WebGL '+f+'$',count=1,about=0)]
        b=place('WEC'[R.randrange(3)]); b.update(ms=R.uniform(8,20),once=3,wait=R.randrange(500),spike=1,about=0); return [b]
    t=i%50
    if t<8: return [steady(place('WECG'[R.randrange(4)]),R.uniform(0.012,0.045))]
    if t<16: b=place('WEC'[R.randrange(3)]); b.update(ms=R.uniform(4,12),once=1,wait=R.randrange(1500),spike=1,about=0); return [b]
    if t<24:
        l=[];
        while len(l)<3:
            b=steady(place('PWECG'[R.randrange(5)]),R.uniform(0.15,1.0))
            if all(b['expect']!=q['expect'] for q in l): l.append(b)
        return l
    if t<30: n='late'+R.choice(NAMES)+str(R.randrange(100)); return [dict(site='x:microtask',name=n,period=50,ms=R.uniform(2,6),expect='page: .*'+n)]
    if t<35: return [dict(site='x:native',period=50,ms=R.uniform(2,6),expect='waiting|handed|UNNAMED')]
    if t<40: return [dict(guest=15,us=1,every=1,expect='walkList|EMULATED-HELPER',name='farApart')]
    if t<43: return [dict(site='x:worker',expect='EVERYTHING-SLOWER',nosize=1)]
    if t<46: return [steady(dict(site='c22',expect='the tracker itself'),R.uniform(0.3,2))]
    if t<48: return [dict(site='c23',tiny=R.choice([300,800]),expect='the tracker itself',nosize=1)]
    n='make'+R.choice(NAMES)+str(R.randrange(100)); return [dict(site='x:gc',name=n,period=50,objects=20000,expect='page: .*'+n)]
allb={L:[level(L,i) for i in range(50)] for L in (1,2,3,4)}
for L in allb: R.shuffle(allb[L])
for r in range(5):
    slots=[(L,allb[L][r*10+k]) for L in allb for k in range(10)]+[(0,[]) for _ in range(8)]
    R.shuffle(slots); js=[]; guest=[]; key=[]
    for s,(L,bugs) in enumerate(slots):
        ks=[]
        for b in bugs:
            b=dict(b); b['slot']=s
            if 'guest' in b: b['gid']=len(guest); guest.append(b)
            else: b['id']=len(js); js.append(b)
            ks.append(b)
        key.append(dict(slot=s,level=L,bugs=ks))
    json.dump(dict(start=START,len=LEN,bugs=js),open(f'{out}/plan{r}.json','w'))
    json.dump(key,open(f'{out}/key{r}.json','w'),indent=1)
    open(f'{out}/table{r}.h','w').write('#define START %d\n#define LEN %d\n#define SLOTS %d\nstatic const BUG bugs[] = { %s };\n'%(START,LEN,len(slots),', '.join('{%d,%d,%d,%d}'%(b['slot'],b['guest'],b['us'],b['every']) for b in guest)))
