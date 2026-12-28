# run.sh dir runnumbers...
D=$1; shift; cd /home/claude/w/plant
for r in "$@"; do cp $D/table$r.h table.h; sh mk.sh $D/game$r.zip >/tmp/mk.log 2>&1 || { grep error /tmp/mk.log; exit 1; }
PORT=8768 PLAN=$D/plan$r.json HOOK=plant.js timeout 420 python3 drv5.py "?track=1&trackmb=96&d3d8wrap=merge" $D/game$r.zip plant.exe 250 0 $D/out$r 
rm -rf $D/x$r; mkdir $D/x$r; unzip -q $D/out$r.zip raw.bin log.txt summary.txt -d $D/x$r
python3 - $D $r <<'P'
import sys,re,json
d,r=sys.argv[1:]; log=open(f'{d}/x{r}/log.txt').read()
g=[dict(ms=float(m[2]),n=int(m[3])) for m in re.finditer(r'\[truth\] (\d+) (-?[\d.]+) (\d+)',log)]
j=json.load(open(f'{d}/out{r}.js.json')); json.dump(dict(guest=g,js=j['truth']),open(f'{d}/truth{r}.json','w'))
print('run',r,'game bugs',len(g),'page bugs',len(j['truth']),'never happened',sum(1 for t in g+j['truth'] if not t['n']),'pictures',j['pic']); print(' '.join(m for m in re.findall(r'\[unit\] \d+ [\d.]+',log)))
P
node detect.js $D/x$r/raw.bin $D/found$r.json; done
