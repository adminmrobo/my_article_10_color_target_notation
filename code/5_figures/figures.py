# 논문 그림 10장을 다시 그린다. 먼저 code/4_analyze/analyze.py를 실행한다.  python code/5_figures/figures.py
import os,json,numpy as np,pandas as pd,matplotlib as mpl; mpl.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep; OR=ROOT+'data/original/'; IM=ROOT+'results/images/'; RF=ROOT+'data/refs/'
plt.rcParams.update({'font.size':9,'axes.titlesize':9,'axes.labelsize':9,'legend.fontsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'axes.titlelocation':'left','axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'savefig.dpi':250,'savefig.bbox':'tight'})
def panel_letter(ax,t,dx=-.1,dy=1.02): ax.text(dx,dy,t,transform=ax.transAxes,fontsize=10,weight='bold',va='bottom')
def save(fig,name,w=None): fig.savefig(ROOT+'figures/'+name); plt.close(fig)
S={x['id']:x for x in map(json.loads,open(ROOT+'data/scenes.jsonl',encoding='utf-8'))}
E=pd.read_csv(ROOT+'results/distances.csv'); U=E[E.use]; P=U.groupby(['model','scene','cond'])[['d','dn']].mean().reset_index()
D=P.pivot(index=['model','scene'],columns='cond',values='d'); N=P.pivot(index=['model','scene'],columns='cond',values='dn'); R=U.pivot(index=['model','region','scene'],columns='cond',values='d')
ok=sorted(set(D.loc['flux2'].index)&set(D.loc['qwen21'].index)); T={};G={}
for m in('flux2','qwen21'):
    d=D.loc[m].loc[ok]; T[m]=(d.name_target+d.code_target-d.name_list-d.code_list)/2; G[m]=(d.name_list+d.name_target-d.code_list-d.code_target)/2
def ci(x): x=np.asarray(x); B=np.random.default_rng(20270101).integers(0,len(x),(10000,len(x))); return x.mean(),*np.percentile(x[B].mean(1),[2.5,97.5])
OV=['o266_moa','o285_sia','o288_moa','o286_haru']; eff=((T['flux2']+T['qwen21'])/2).sort_values(); e2=eff[~eff.index.isin(OV)]
CN=['none','name_list','code_list','name_target','code_target']; CL=['No color info','Names','Codes','Names + target','Codes + target']
MC={'flux2':'#0072B2','qwen21':'#C55A00'}; ML={'flux2':'FLUX.2 [klein] 4B','qwen21':'Qwen-Image-2.1'}; MK={'flux2':'o','qwen21':'s'}
ID={'haru':'ID01','sia':'ID02','moa':'ID03','teacher':'ID04'}
def lab(s): a=s.split('_'); return ('new'+a[1] if a[0]=='new' else a[0]),ID[a[-1]]
def im(p,h=480):
    x=Image.open(p).convert('RGB'); x.thumbnail((2000,h)); return np.asarray(x)
def pic(ax,p,h=480):
    ax.imshow(im(p,h)); ax.set_xticks([]); ax.set_yticks([]); [z.set_visible(False) for z in ax.spines.values()]
GREY='#6B6B6B'
# ---------- 1 design
sid='o132_sia'; s=S[sid]; C=s['colors']
fig=plt.figure(figsize=(7.0,4.3)); bg=fig.add_axes([0,0,1,1]); bg.set_xlim(0,1); bg.set_ylim(0,1); bg.axis('off')
def box(x,y,w,h,t,dash=False,fc='white',tc='black'):
    bg.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=.012',fc=fc,ec=MC['flux2'] if dash else '#333333',lw=1.1,ls='--' if dash else '-')); bg.text(x+.012,y+h-.02,t,va='top',fontsize=8,weight='bold',color=tc)
box(.01,.70,.37,.28,'Reference image'); a=fig.add_axes([.03,.715,.09,.205]); pic(a,ROOT+'data/'+s['ref'])
bg.text(.14,.90,'same for all conditions\ngrey T-shirt and shorts,\nso that the reference gives\nno color for the garments',va='top',fontsize=7,color=GREY,linespacing=1.4)
box(.01,.44,.37,.235,'Base prompt'); bg.text(.022,.605,'same for all conditions, color words removed\n"... She wears a blazer over a ribbed\nturtleneck sweater, paired with a skirt that\nends mid-thigh. ..."',va='top',fontsize=7,color=GREY,linespacing=1.4)
box(.01,.02,.37,.395,'Color sentence (differs)',dash=True)
bg.text(.022,.335,'Colors in the picture: ...',fontsize=7,color=GREY,va='center'); bg.text(.115,.285,'Names',fontsize=7,weight='bold'); bg.text(.245,.285,'Codes',fontsize=7,weight='bold')
for i,r in enumerate(('top','bottom','background')):
    y=.225-.055*i; bg.add_patch(Rectangle((.022,y-.006),.03,.035,fc=C[r]['hex'],ec='#777',lw=.5)); bg.text(.115,y,C[r]['name'],fontsize=7); bg.text(.245,y,C[r]['hex'],fontsize=7)
bg.text(.022,.035,'with or without the target words\ntop, bottom, background',fontsize=7,color=GREY,linespacing=1.3)
for m,y in(('flux2',.745),('qwen21',.255)):
    bg.add_patch(FancyBboxPatch((.44,y-.07),.115,.14,boxstyle='round,pad=0,rounding_size=.012',fc='#222222',ec='none')); bg.text(.4975,y,{'flux2':'FLUX.2\n[klein] 4B\n4 steps','qwen21':'Qwen-\nImage-2.1\n25 steps'}[m],ha='center',va='center',color='white',fontsize=7,linespacing=1.3)
    for y0 in(.84,.557,.217): bg.annotate('',xy=(.437,y),xytext=(.383,y0),arrowprops=dict(arrowstyle='-|>',color='#888',lw=.8,mutation_scale=7))
    bg.annotate('',xy=(.578,y),xytext=(.558,y),arrowprops=dict(arrowstyle='-|>',color='#444',lw=1,mutation_scale=7))
    for k,c in enumerate(CN):
        a=fig.add_axes([.583+.0835*k,y-.1,.08,.2]); pic(a,f'{IM}{m}/{sid}__{c}.webp'); a.set_title(CL[k].replace(' + ','\n+ ').replace('No color info','No color\ninfo'),fontsize=7,loc='center',pad=3)
bg.text(.4975,.5,'same seed\nsame size',ha='center',va='center',fontsize=7,color=GREY)
bg.text(.79,.5,'10 images per scene, 100 scenes, 1,000 images',ha='center',va='center',fontsize=7,color=GREY)
save(fig,'fig01_design.png')
# ---------- 3 region effects
fig,axs=plt.subplots(1,2,figsize=(6.5,2.7),sharey=True,layout='constrained'); rows=['All regions','Top','Bottom','Background']; out=[]
for ax,(k,tt) in zip(axs,(('t','With target − without target'),('g','Names − codes'))):
    for m,o in(('flux2',-.14),('qwen21',.14)):
        for i,r in enumerate(rows):
            if i==0: x=(T if k=='t' else G)[m]
            else:
                q=R.loc[m,r.lower()].dropna(); x=(q.name_target+q.code_target-q.name_list-q.code_list)/2 if k=='t' else (q.name_list+q.name_target-q.code_list-q.code_target)/2
            a,l,h=ci(x); ax.errorbar(a,i+o,xerr=[[a-l],[h-a]],fmt=MK[m],color=MC[m],ms=5,lw=1.3,label=ML[m] if i==0 else None)
    ax.axvline(0,color='#777',lw=.8); ax.axhline(.5,color='#ddd',lw=.6); ax.set_title(tt); ax.set_xlim(-6.2,3); ax.set_xlabel('Mean effect on color difference\n(CIEDE2000; negative = closer)'); ax.grid(axis='x',color='#eee',lw=.6)
axs[0].set_yticks(range(4),rows); axs[0].invert_yaxis(); panel_letter(axs[0],'a',dx=-.12); panel_letter(axs[1],'b',dx=-.07); h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='outside lower center',ncols=2)
save(fig,'fig03_region_effects.png')
# ---------- 4 ecdf
fig,axs=plt.subplots(1,2,figsize=(6.5,3.0),sharey=True,layout='constrained'); CC={'name':'#7A3E9D','code':'#2E7D5B'}
for ax,m,p in zip(axs,('flux2','qwen21'),'ab'):
    d=D.loc[m].loc[ok]
    for c,l in zip(CN[1:],CL[1:]):
        x=np.sort(d[c]-d['none']); ax.step(np.r_[-31,x,21],np.r_[0,np.arange(1,len(x)+1)/len(x),1],where='post',color=CC[c[:4]],ls='-' if 'target' in c else (0,(4,2)),lw=1.5,label=l)
    ax.axvline(0,color='#777',lw=.8); ax.set_xlim(-31,21); ax.set_ylim(-.02,1.02); ax.set_title(ML[m]); ax.set_xlabel('Change in color difference (CIEDE2000)\n← closer to original | farther →'); ax.grid(color='#eee',lw=.6); panel_letter(ax,p,dx=-.1)
axs[0].set_ylabel('Cumulative share of scenes'); h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='outside lower center',ncols=4)
save(fig,'fig04_cumulative.png')
# ---------- 2 results
fig,ax=plt.subplots(1,2,figsize=(7.0,2.9),layout='constrained')
for a,Z,cs,yl,top in((ax[0],D,CN,'Difference from target color\n(CIEDE2000, lower = closer)',28),(ax[1],N,CN[1:],'Change from the image\nwithout color info (CIEDE2000)',19)):
    for m,o in(('flux2',-.13),('qwen21',.13)):
        q=np.array([ci(Z.loc[m].loc[ok][c]) for c in cs]); a.errorbar(np.arange(len(cs))+o,q[:,0],yerr=[q[:,0]-q[:,1],q[:,2]-q[:,0]],fmt=MK[m],color=MC[m],ms=5,lw=1.3,capsize=2.5,label=ML[m])
    a.set_xticks(range(len(cs)),[CL[CN.index(c)].replace(' + ',' +\n').replace('color info','color\ninfo') for c in cs]); a.set_ylabel(yl); a.set_ylim(0,top); a.grid(axis='y',color='#E5E5E5',lw=.6); a.set_axisbelow(True)
panel_letter(ax[0],'a'); panel_letter(ax[1],'b'); h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,loc='outside lower center',ncols=2)
save(fig,'fig02_results.png')
# ---------- 5 names and codes
fig,axs=plt.subplots(1,2,figsize=(6.5,3.35),sharey=True,sharex=True,layout='constrained')
for ax,m,p in zip(axs,('flux2','qwen21'),'ab'):
    d=D.loc[m].loc[ok]; x=(d.name_list+d.name_target)/2-d.none; y=(d.code_list+d.code_target)/2-d.none
    ax.plot([-28,16],[-28,16],color='#999',ls='--',lw=.8); ax.axhline(0,color='#ccc',lw=.7); ax.axvline(0,color='#ccc',lw=.7); ax.scatter(x,y,s=16,marker=MK[m],color=MC[m],alpha=.65,lw=0)
    ax.set_xlim(-28,16); ax.set_ylim(-28,16); ax.set_aspect('equal'); ax.set_title(ML[m]); ax.set_xlabel('Change with names (CIEDE2000)'); ax.text(-16,-25,'dashed line: equal change',fontsize=7,color=GREY); panel_letter(ax,p,dx=-.1)
axs[0].set_ylabel('Change with codes (CIEDE2000)')
save(fig,'fig05_names_codes.png')

# ---------- 6, 7 images
def grid(picks,tags,name):
    n=len(picks); H=2.55*n+.3; fig=plt.figure(figsize=(7.0,H)); gs=fig.add_gridspec(2*n,7,width_ratios=[1,1.35,1,1,1,1,1],left=.01,right=.995,top=1-.35/H,bottom=.22/H,wspace=.05,hspace=.16)
    for i,(sid,tg) in enumerate(zip(picks,tags)):
        a=fig.add_subplot(gs[2*i,0]); pic(a,OR+sid+'.webp',360)
        if i==0: a.set_title('Original',fontsize=8,loc='center')
        a=fig.add_subplot(gs[2*i+1,0]); a.axis('off'); q=lab(sid); a.text(.5,.95,f'{tg}\nScene {q[0]}, {q[1]}\neffect of target\n{eff[sid]:+.2f}'.replace('-','−'),ha='center',va='top',fontsize=7,transform=a.transAxes,linespacing=1.5)
        a=fig.add_subplot(gs[2*i:2*i+2,1]); a.axis('off'); a.set_xlim(0,1); a.set_ylim(0,1)
        if i==0: a.set_title('Target colors',fontsize=8,loc='center')
        for j,r in enumerate(('top','bottom','background')):
            c=S[sid]['colors'][r]; y=.80-.27*j; a.add_patch(Rectangle((.08,y),.24,.1,fc=c['hex'],ec='#777',lw=.5)); a.text(.38,y+.1,r.capitalize(),fontsize=7,weight='bold',va='top'); a.text(.38,y+.04,c['hex'],fontsize=7,va='top',color='#333'); a.text(.08,y-.02,c['name'],fontsize=7,va='top',color='#333')
        for j,m in enumerate(('flux2','qwen21')):
            a=fig.add_subplot(gs[2*i+j,1]); a.axis('off'); a.text(1.0,.5,{'flux2':'FLUX.2','qwen21':'Qwen'}[m],rotation=90,ha='right',va='center',fontsize=8,color=MC[m],weight='bold',transform=a.transAxes)
            for k,c in enumerate(CN):
                a=fig.add_subplot(gs[2*i+j,2+k]); pic(a,f'{IM}{m}/{sid}__{c}.webp',360)
                if i==0 and j==0: a.set_title(CL[k].replace(' + ','\n+ ').replace('No color info','No color\ninfo'),fontsize=8,loc='center')
                a.set_xlabel('%.1f'%D.loc[(m,sid),c],fontsize=7,labelpad=2)
    return fig
save(grid([e2.index[0],e2.index[-1]],['(a) Largest decrease','(b) Largest increase'],''),'fig06_extremes.png',7.0)
save(grid([e2.index[i] for i in(22,45,68)],['(a) Rank 23','(b) Rank 46','(c) Rank 69'],''),'fig07_ranked.png',7.0)
# ---------- 8, 9, 10 data
fig=plt.figure(figsize=(6.9,1.45)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,6.9); ax.set_ylim(0,1.45); ax.axis('off')
B=[('347','Originals','public set,\nfour\ncharacters'),('113','Eligible','one person,\ngarments seen\nand named'),('103','Checked','10 excluded\nby color\nor region'),('100','Scenes','random draw,\nfixed seed'),('1,000','Images','5 conditions\n× 2 models'),('95','Analyzed','measured in\nboth models')]
for i,(a,b,c) in enumerate(B):
    x=.03+1.166*i; k=i in(3,4); ax.add_patch(FancyBboxPatch((x,.04),.99,1.36,boxstyle='round,pad=0,rounding_size=.05',fc='white',ec='#222' if k else '#999',lw=1.8 if k else .9)); ax.text(x+.495,1.18,a,ha='center',va='center',fontsize=12,weight='bold'); ax.text(x+.495,.9,b,ha='center',va='center',fontsize=8,weight='bold'); ax.text(x+.495,.4,c,ha='center',va='center',fontsize=7,color=GREY,linespacing=1.3)
    if i<5: ax.annotate('',xy=(x+1.16,.72),xytext=(x+1.0,.72),arrowprops=dict(arrowstyle='-|>',color='#555',lw=.9,mutation_scale=8))
save(fig,'fig08_flow.png',6.9)
fig,axs=plt.subplots(1,8,figsize=(6.6,1.9),gridspec_kw=dict(left=.005,right=.995,top=.99,bottom=.11,wspace=.06,width_ratios=[.62,1]*4))
for i,k in enumerate(ID):
    x=next(s for s in S if s.endswith(k) and s in ok and s not in OV)
    pic(axs[2*i],RF+k+'_shorts_body.png',500); pic(axs[2*i+1],OR+x+'.webp',500)
    a=axs[2*i]; r=a.images[0].get_array(); nz=np.where((r<245).any(2).any(0))[0]; a.set_xlim(nz[0]-8,nz[-1]+8)
    for a,t in((axs[2*i],ID[k]),(axs[2*i+1],'Scene '+lab(x)[0])): a.set_anchor('S'); a.set_xlabel(t,fontsize=7)
save(fig,'fig09_characters.png',6.6)
ids=sorted(S,key=lambda s:(s.startswith('new'),s)); fig,axs=plt.subplots(8,13,figsize=(7.0,7.3),gridspec_kw=dict(left=.003,right=.997,top=.998,bottom=.022,wspace=.05,hspace=.2))
for a in axs.flat: a.axis('off')
for a,s0 in zip(axs.flat,ids):
    x=Image.open(OR+s0+'.webp').convert('RGB'); w,h=x.size; t=min(w,h*2/3); x=x.crop((int((w-t)/2),0,int((w+t)/2),h)); x.thumbnail((400,210)); a.axis('on'); a.imshow(x); a.set_xticks([]); a.set_yticks([]); [z.set_visible(False) for z in a.spines.values()]; a.set_xlabel(lab(s0)[0]+('*' if s0 in OV else ''),fontsize=7,labelpad=1)
save(fig,'fig10_scenes.png',7.0)
