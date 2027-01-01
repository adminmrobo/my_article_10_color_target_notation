
from regions import *
m=sys.argv[1]; S=[json.loads(l) for l in open(ROOT+'data/scenes.jsonl',encoding='utf-8')]
import os
out=ROOT+'results/measured_'+m+'.csv'; f=open(out,'w',newline=''); w=csv.writer(f); w.writerow('model scene cond region L a b n'.split())
for s in S:
    for c in('none','name_list','code_list','name_target','code_target'):
        a=load(ROOT+f"results/images/{m}/{s['id']}__{c}.webp"); d=detect(a); R=masks(a,*d,(.05,.30)) if d else {}
        for r in('top','bottom','background'):
            k=R.get(r); v=None if k is None else color(a,k); w.writerow([m,s['id'],c,r]+(['','',''] if v is None else [round(float(x),3) for x in v])+[0 if k is None else int(k.sum())])
        f.flush()
print('done',m)
