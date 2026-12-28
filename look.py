# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (c) 2026 ToFo (GitHub: AnyToho)
# Speed and sound quality of every run in a folder: fits the pure test tones and reports what is left over (noise, clicks).
import sys, glob, json, re, os, statistics as st
import numpy as np
TONES = {'mus': ([1000], [3000]), 'all': ([1000, 500, 1500, 2000], [3000, 500, 1500, 2000]), 'zero': ([], []), 'none': ([], [])}
def fit(x, rate, tones):
    n = len(x); t = np.arange(n) / rate; cols = [np.ones(n)]
    for f in tones: cols += [np.sin(2*np.pi*f*t), np.cos(2*np.pi*f*t)]
    A = np.stack(cols, 1); c, *_ = np.linalg.lstsq(A, x, rcond=None); r = x - A @ c
    return [float(np.hypot(c[1+2*i], c[2+2*i])) for i in range(len(tones))], r
for j in sorted(glob.glob(sys.argv[1] + '/*.json')):
    b = j[:-5]; m = json.load(open(j)); log = open(b + '.log').read(); u = [float(v) for v in re.findall(r'units per second=([\d.]+)', log)]
    s = f"{os.path.basename(b):34} speed {st.median(u):7.0f} ({min(u):.0f}-{max(u):.0f}, {len(u)})" if u else f"{os.path.basename(b):34} NO RESULT"
    x = np.fromfile(b + '.f32', dtype=np.float32); ch = m['channels'] or 1; x = x[:len(x)//ch*ch].reshape(-1, ch); k = [k for k in TONES if k in os.path.basename(b)][0]
    s += f" rate {m['rate']} rec {len(x)/(m['rate'] or 1):.1f}s"
    if TONES[k][0] and len(x) > 12 * m['rate']:
        seg = x[len(x)//2 : len(x)//2 + m['rate']*4].astype(np.float64)
        for c in range(min(ch, 2)):
            amp, r = fit(seg[:, c], m['rate'], TONES[k][c]); p = sum(a*a/2 for a in amp)
            s += f" | {'LR'[c]} " + ' '.join(f'{a*32768:.0f}' for a in amp) + f" SNR {10*np.log10(p/max(np.mean(r*r),1e-20)):.1f} dB worst {np.abs(r).max()*32768:.1f}"
    elif len(x): s += f" peak {np.abs(x).max()*32768:.1f}"
    o=re.search(r'(\d+):(\d+):([\d.]+) .*openAudio',log); f=re.search(r'(\d+):(\d+):([\d.]+) .*\[bench\] finished',log)
    if o and f:
        a,b2=[int(q[1])*3600+int(q[2])*60+float(q[3]) for q in (o,f)]; s+=f' of {b2-a:.1f}s'
    if 'stands still' in log: s+=' OUTPUT STOOD STILL'
    d = (m['snap'] or {}).get('devices') or []
    if d: s += f" | gaps {d[0]['starvationEpisodes']} ({d[0]['starvedFrames']} frames) state {m['snap']['state']}"
    print(s)
