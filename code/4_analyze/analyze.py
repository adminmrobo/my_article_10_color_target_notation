# 측정한 색(results/measured_*.csv)에서 색 차이를 계산하고 가설을 검정한다.  python code/4_analyze/analyze.py
import os,json,numpy as np,pandas as pd
from scipy.stats import wilcoxon,spearmanr
from skimage.color import rgb2lab,deltaE_ciede2000 as dE
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep
S=[json.loads(l) for l in open(ROOT+'data/scenes.jsonl',encoding='utf-8')]; REG=['top','bottom','background']; CN=['none','name_list','code_list','name_target','code_target']; MOD=('flux2','qwen21')
OVERLAP=['o266_moa','o285_sia','o288_moa','o286_haru']   # 앞 논문의 원본과 같은 장면
hx=lambda h:rgb2lab(np.array([[[int(h[i:i+2],16)/255 for i in(1,3,5)]]]))[0,0]
T={(s['id'],r):hx(s['colors'][r]['hex']) for s in S for r in REG}
D=pd.concat([pd.read_csv(ROOT+f'results/measured_{m}.csv') for m in MOD])
V={(r.model,r.scene,r.cond,r.region):np.array([r.L,r.a,r.b]) for r in D.itertuples() if not np.isnan(r.L)}
rows=[]
for m in MOD:
    for s in(x['id'] for x in S):
        ok=[r for r in REG if all((m,s,c,r) in V for c in CN)]
        for r in ok:
            for c in CN: rows.append((m,s,r,c,float(dE(V[m,s,c,r],T[s,r])),float(dE(V[m,s,c,r],V[m,s,'none',r])),len(ok),'background' in ok and len(ok)>=2))
E=pd.DataFrame(rows,columns='model scene region cond d dn nreg use'.split()); E.to_csv(ROOT+'results/distances.csv',index=False)
tg=lambda x:(x.name_target+x.code_target-x.name_list-x.code_list)/2   # 대상을 적은 효과
nt=lambda x:(x.name_list+x.name_target-x.code_list-x.code_target)/2   # 색 이름 - 색 코드
def ci(v): B=np.random.default_rng(20270101).integers(0,len(v),(10000,len(v))); return '%.2f [%.2f, %.2f]'%(v.mean(),*np.percentile(np.asarray(v)[B].mean(1),[2.5,97.5]))
def run(E,lab):
    A=E[E.use].groupby(['model','scene','cond'])[['d','dn']].mean().unstack('cond'); d,dn=A['d'],A['dn']; both=sorted(set(d.loc['flux2'].index)&set(d.loc['qwen21'].index))
    F,Q,f,q=(x.loc[m].loc[both] for x,m in((d,'flux2'),(d,'qwen21'),(dn,'flux2'),(dn,'qwen21')))
    X={'H1':(tg(F)+tg(Q))/2,'H2':nt(Q)-nt(F),'H3':(nt(f)+nt(q))/2}; P={k:wilcoxon(v).pvalue for k,v in X.items()}; h={}; mx=0
    for i,k in enumerate(sorted(P,key=P.get)): mx=max(mx,min(1,P[k]*(3-i))); h[k]=mx
    print(f'\n## {lab}: {len(both)} scenes')
    for k,v in X.items(): print(k,ci(v),'Holm p %.3g'%h[k],'dz %.2f'%(v.mean()/v.std()))
    return F,Q,f,q
F,Q,f,q=run(E,'Main analysis')
print('\nMean difference from the target colors'); print(pd.DataFrame({'flux2':F.mean(),'qwen21':Q.mean()}).loc[CN].round(2))
print('\nMean change from the image without color information'); print(pd.DataFrame({'flux2':f.mean(),'qwen21':q.mean()}).loc[CN].round(2))
for n,x in(('flux2',F),('qwen21',Q)):
    print(f'\n{n}: with - without target {ci(tg(x))} | names - codes {ci(nt(x))}')
    for c in CN[1:]: y=x[c]-x.none; print('  ',c,'- none',ci(y),'p %.3g'%wilcoxon(y).pvalue,'| closer by 2+ %d, less than 2 %d, farther by 2+ %d'%((y<=-2).sum(),(abs(y)<2).sum(),(y>=2).sum()))
print('\nBy region'); print(E[E.use].groupby(['model','region','cond']).d.mean().unstack('cond')[CN].round(2).assign(n=E[E.use].groupby(['model','region']).scene.nunique()))
z=spearmanr(tg(F),tg(Q)); print('\nTarget effect, rank correlation between models %.2f (p = %.3f)'%(z.statistic,z.pvalue))
run(E[E.nreg==3],'All three regions measured'); run(E[~E.scene.isin(OVERLAP)],'Without overlapping scenes'); run(E[E.region!='background'],'Garments only'); run(E[E.region=='background'],'Background only')
