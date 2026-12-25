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
async def main():
    async with async_playwright() as p:
        ctx = await p.webkit.launch_persistent_context(tempfile.mkdtemp(), viewport={'width': 900, 'height': 700})
        print('webkit', ctx.browser.version if ctx.browser else '?')
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: print('pageerror', str(e)[:300])); pg.on('crash', lambda *_: print('PAGE CRASH'))
        await pg.goto('http://localhost:8766/' + Q, wait_until='load')
        print(await pg.evaluate("navigator.userAgent"))
        await pg.wait_for_timeout(5000)
        await pg.wait_for_function("document.getElementById('base-status') && /cached|ready|Downloaded|loaded/i.test(document.getElementById('base-status').textContent)", timeout=180000)
        await pg.set_input_files('#zip', ZIP); await pg.wait_for_timeout(1500)
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        await pg.click('#launch'); await pg.wait_for_timeout(20000)
        await pg.wait_for_function("document.getElementById('launch')", timeout=60000)
        if not await pg.evaluate("document.getElementById('launch').disabled"): await pg.click('#launch')
        await pg.wait_for_function("(()=>{try{return !!window.FS.lookupPath('/boxedwine.zip').node && !document.getElementById('run-exe').disabled}catch{return false}})()", timeout=180000)
        mem('1-loaded')
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        if os.environ.get('GCLOAD'):
            for _ in range(3): await pg.request_gc(); await pg.wait_for_timeout(1000)
            mem('1b-gc')
        await pg.select_option('#exe', '/game/' + EXE); await pg.click('#run-exe')
        await pg.wait_for_timeout(35000); mem('2-early')
        await pg.wait_for_timeout(WARM * 1000); mem('3-steady')
        for _ in range(3):
            await pg.request_gc(); await pg.wait_for_timeout(1500)
        mem('4-gc')
        try:
            r = await pg.evaluate('''()=>{const h=new Uint32Array((Module.HEAPU32||HEAPU32).buffer);const n=h.length>>12;let z=0;for(let i=0;i<n;i++){for(let j=i<<12,e=j+4096;j<e;j++)if(h[j]){z++;break;}}return {heapMB:h.length*4/1048576,touched16kMB:z*16/1024,title:document.title}}''')
            print(json.dumps(r))
        except Exception as e: print('heap', str(e)[:200])
        log = await pg.evaluate("document.getElementById('log-view').value"); open(OUT + '.log', 'w').write(log)
        for pat in ('Engine build', r'\[memory\] added', 'adaptive: fps', r'\[MIPS\]', 'Error|FAILED|Aborted'):
            for l in [l for l in log.splitlines() if re.search(pat, l)][-1:]: print(l[:600])
        await pg.screenshot(path=OUT + '.png')
        await ctx.close()
try: asyncio.run(main())
except Exception as e: print('FAILED', str(e)[:600])
