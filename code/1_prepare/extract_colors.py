import json,numpy as np,cv2
from ultralytics import YOLO
from sklearn.cluster import KMeans
from skimage.color import rgb2lab,lab2rgb,deltaE_ciede2000 as dE
from matplotlib.colors import XKCD_COLORS,to_rgb
seg=YOLO('yolo11m-seg.pt'); ok=json.load(open('ok.json')); N=list(XKCD_COLORS); XL=rgb2lab(np.array([[to_rgb(XKCD_COLORS[n]) for n in N]]))[0]
def main(px,seed=0):
    L=rgb2lab(px[None]/255.)[0]; rs=np.random.default_rng(0); S=L[rs.choice(len(L),min(6000,len(L)),replace=False)]
    km=KMeans(4,n_init=4,random_state=0).fit(S); n=np.bincount(km.labels_,minlength=4); 
    # 가까운 무리(밝기만 다른 그늘)를 합친 뒤 가장 넓은 무리의 중앙값
    C=km.cluster_centers_; g=list(range(4))
    for a in range(4):
        for b in range(a):
            if dE(C[a][None],C[b][None])[0]<12: g[a]=g[b]
    w=np.bincount(g,weights=n,minlength=4); top=int(w.argmax()); m=np.isin(km.labels_,[i for i in range(4) if g[i]==top]); c=np.median(S[m],0)
    return c,w[top]/w.sum()
def name(c): d=dE(np.repeat(c[None],len(N),0),XL); i=int(d.argmin()); return N[i][5:],float(d[i])
hx=lambda c:'#%02x%02x%02x'%tuple(int(round(v*255)) for v in np.clip(lab2rgb(c[None,None])[0,0],0,1))
R={}
for k in ok:
    f=f'img_maker_lab/originals/2026-12-27/{k}.webp'; a=cv2.imread(f); h,w=a.shape[:2]; rgb=a[...,::-1]
    d=json.load(open(f'img_maker_lab/labels/original/2026-12-27/{k}.json',encoding='utf-8')); J={j['name']:np.array(j['xy'])*[w,h] for j in d['people'][0]['joints_coco17']['value'] if j['visible']}
    r=seg(a,verbose=False,classes=[0],conf=.25,retina_masks=True)[0]
    if r.masks is None: print('no seg',k); continue
    i=int(r.boxes.xywh[:,2:].prod(1).argmax()); M=r.masks.data[i].cpu().numpy()>.5
    ls,rs_,lh,rh=(J[x] for x in('left_shoulder','right_shoulder','left_hip','right_hip')); q=np.array([ls,rs_,rh,lh]); c=q.mean(0); q=(c+(q-c)*[.8,.75])
    T=np.zeros((h,w),np.uint8); cv2.fillPoly(T,[q.astype(np.int32)],1); T=(T>0)&M
    B=np.zeros((h,w),np.uint8); sw=max(8,int(np.linalg.norm(ls-rs_)*.22)); mh=(lh+rh)/2
    for s in('left','right'):
        if s+'_knee' in J: H,K=J[s+'_hip'],J[s+'_knee']; cv2.line(B,tuple((H+(K-H)*.15).astype(int)),tuple((H+(K-H)*.45).astype(int)),1,sw)
    B=(B>0)&M&~T; G=~cv2.dilate(M.astype(np.uint8),np.ones((25,25))).astype(bool)
    e={}
    for n,m in(('top',T),('bottom',B),('background',G)):
        if m.sum()<1500: e=None; print('small',k,n,int(m.sum())); break
        L,sh=main(rgb[m]); nm,er=name(L); e[n]=dict(hex=hx(L),name=nm,name_err=round(er,1),share=round(float(sh),2))
    if e: R[k]=e
json.dump(R,open('colors.json','w'),indent=0); print(len(R))
