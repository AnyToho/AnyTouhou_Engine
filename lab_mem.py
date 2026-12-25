# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
import os, re
def mem(tag):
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
