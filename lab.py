# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
import sys, asyncio, re, json, subprocess, tempfile, os
from playwright.async_api import async_playwright
Q, ZIP, EXE, OUT = sys.argv[1:5]
WARM = int(os.environ.get('WARM', '100'))
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout
def mem_linux(tag):
    best=None
    for pid in [p for p in os.listdir('/proc') if p.isdigit()]:
        try:
            cmd=open(f'/proc/{pid}/cmdline').read()
            if 'WebProcess' not in cmd: continue
            sm=open(f'/proc/{pid}/smaps').read()
        except Exception: continue
        regs=[]; cur=None
        for l in sm.splitlines():
            m=re.match(r'^([0-9a-f]+)-([0-9a-f]+) (\S+) \S+ \S+ (\d+) *(.*)',l)
            if m: cur={'sz':(int(m[2],16)-int(m[1],16))>>10,'pr':m[3],'n':m[5],'Rss':0,'Anonymous':0}; regs.append(cur)
            else:
                k=l.split(':')
                if k[0] in('Rss','Anonymous'): cur[k[0]]=int(k[1].split()[0])
        cat={}
        for r in regs:
            if 'x' in r['pr'] and not r['n'].startswith('/'): c='JIT code'
            elif r['n'].startswith('[heap'): c='heap'
            elif r['n'].startswith('/'): c='files'
            elif r['sz']>=500*1024 : c='wasm memory/huge region'
            else: c='other anonymous'
            cat[c]=cat.get(c,0)+(r['Rss'] if c!='files' else r['Anonymous'])
        tot=sum(cat.values())>>10
        if best is None or tot>best[0]: best=(tot,cat,sorted(regs,key=lambda r:-r['Rss'])[:12],pid)
    if not best: print(tag,'no process'); return
    print('==',tag,'private MB',best[0],{k:v>>10 for k,v in best[1].items()})
    for r in best[2]: print('   ',r['Rss']>>10,'of',r['sz']>>10,r['pr'],r['n'][:60])
def mem(tag):
    if sys.platform!='darwin': return mem_linux(tag)
    best = None
    for pid in sh("pgrep -f 'WebKit.WebContent|WebContent'").split():
        t = sh(f"sudo vmmap -summary {pid} 2>/dev/null")
        m = re.search(r'Physical footprint:\s+([\d.]+)([KMG])', t)
        if not m: continue
        v = float(m[1]) * {'K': 1/1024, 'M': 1, 'G': 1024}[m[2]]
        if best is None or v > best[0]: best = (v, pid, t)
    if not best: print(tag, 'no process'); return
    open(f'{OUT}.{tag}.vmmap.txt', 'w').write(best[2])
    print('==', tag, 'footprint MB', round(best[0]))
    for l in best[2].splitlines():
        if re.search(r'Physical footprint|JIT|WebKit|MALLOC|WebAssembly|Memory Tag|Gigacage|JS |IOSurface|IOAccel|TOTAL|REGION|mapped file|libpas|VM_ALLOC', l): print('   ', l)
NUDGE = """async()=>{for(let i=0;i<10;i++){new ArrayBuffer(32<<20);await new Promise(r=>setTimeout(r,200))}return 1}"""
async def main():
    async with async_playwright() as p:
        ctx = await p.webkit.launch_persistent_context(tempfile.mkdtemp(), viewport={'width': 900, 'height': 700})
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: print('pageerror', str(e)[:300])); pg.on('crash', lambda *_: print('PAGE CRASH'))
        seen = set()
        async def opened():
            await pg.goto('http://localhost:8766/' + Q, wait_until='load'); await pg.wait_for_timeout(5000)
            await pg.wait_for_function("document.getElementById('base-status') && /cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)", timeout=180000)
            await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        async def play():
            if not await pg.evaluate("document.getElementById('launch').disabled"): await pg.click('#launch')
            await pg.wait_for_function("(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node && !document.getElementById('run-exe').disabled}catch{return false}})()", timeout=180000)
            await pg.wait_for_timeout(3000)
            await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        async def lean():
            for l in (await pg.evaluate("document.getElementById('log-view').value")).splitlines():
                if 'Lean: mem' in l and l not in seen: seen.add(l); print('   ', l[:240])
        async def times():
            import datetime
            ls=(await pg.evaluate("document.getElementById('log-view').value")).splitlines()
            def at(p):
                for l in ls:
                    if re.search(p,l): h,m,x=l[:12].split(':'); return int(h)*3600+int(m)*60+float(x)
            a,b=at('Running '),at('d3d frames start')
            print('   start to first frame:', round(b-a,1) if a and b else (a,b), 's')
        async def run():
            await pg.select_option('#exe', '/game/' + EXE); await pg.click('#run-exe')
        await opened()
        await pg.set_input_files('#zip', ZIP); await pg.wait_for_timeout(1500)
        await pg.click('#launch'); await pg.wait_for_timeout(20000)
        await play(); await run(); await pg.wait_for_timeout(45000); mem('0-first-visit'); await times(); await lean()
        await opened(); await play(); mem('1-loaded'); await lean(); await run()
        await pg.wait_for_timeout(40000); mem('2-early'); await times(); await lean()
        await pg.wait_for_timeout(WARM * 1000); mem('3-steady'); await lean()
        if os.environ.get('NUDGE'):
            await pg.evaluate(NUDGE); await pg.wait_for_timeout(12000); mem('4-nudged')
        for _ in range(3):
            await pg.request_gc(); await pg.wait_for_timeout(1500)
        await pg.wait_for_timeout(8000); mem('5-forced-gc')
        log = await pg.evaluate("document.getElementById('log-view').value"); open(OUT + '.log', 'w').write(log)
        for pat, n in (('Lean: mem', 12), ('JIT cache: wasm', 1), ('Device memory', 1), (r'\[freeze\]|\[stall\]', 14), ('Engine build', 1), (r'\[memory\] added', 1), ('adaptive: fps', 26), (r'\[MIPS\]', 1), ('WASM JIT batching', 1), ('Error|FAILED|Aborted', 4)):
            for l in [l for l in log.splitlines() if re.search(pat, l)][-n:]: print(l[:500])
        await ctx.close()
try: asyncio.run(main())
except Exception as e: print('FAILED', str(e)[:600])
