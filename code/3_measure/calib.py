
from regions import *
S=[json.loads(l) for l in open(ROOT+'data/scenes.jsonl',encoding='utf-8')]; R={r:{} for r in((.15,.45),(.05,.30),(0.,.20))}; top=[];bg=[];miss=0
hx=lambda h: rgb2lab(np.array([[[int(h[i:i+2],16)/255 for i in(1,3,5)]]]))[0]
for s in S:
    a=load(ROOT+'data/original/'+s['id']+'.webp'); d=detect(a)
    if d is None: miss+=1; continue
    for r in R:
        m=masks(a,*d,r); c=color(a,m['bottom']); R[r][s['id']]=None if c is None else float(dE(c[None],hx(s['colors']['bottom']['hex']))[0])
    for n,o in(('top',top),('background',bg)):
        c=color(a,m[n]) if n in m else None; o.append(np.nan if c is None else float(dE(c[None],hx(s['colors'][n]['hex']))[0]))
print('no detection',miss)
for r,v in R.items(): x=np.array([np.nan if q is None else q for q in v.values()]); print('bottom',r,'missing',int(np.isnan(x).sum()),'median %.1f'%np.nanmedian(x),'<15: %d'%(x<15).sum())
for n,o in(('top',top),('background',bg)): x=np.array(o); print(n,'missing',int(np.isnan(x).sum()),'median %.1f'%np.nanmedian(x),'<15: %d'%(x<15).sum())
