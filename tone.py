import sys,json,numpy as np
for n in sys.argv[1:]:
    j=json.load(open(n+'.json'));x=np.fromfile(n+'.f32','<f4').reshape(-1,j['channels']);print(n,j['rate'],'Hz',round(len(x)/j['rate'],1),'s peak',round(float(abs(x).max()),3),'lost',j['lost'])
