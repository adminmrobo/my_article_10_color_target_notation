
import json,sys,numpy as np,cv2,csv
from ultralytics import YOLO
from sklearn.cluster import KMeans
from skimage.color import rgb2lab,lab2rgb,deltaE_ciede2000 as dE
import os; ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep; POSE=YOLO('yolo11x-pose.pt'); SEG=YOLO('yolo11m-seg.pt'); KP=.3
def main_color(px):
    """가장 넓은 색의 중앙값. 밝기만 다른 그늘(CIEDE2000 12 미만)은 한 무리로 본다."""
    L=rgb2lab(px[None]/255.)[0]; S=L[np.random.default_rng(0).choice(len(L),min(6000,len(L)),replace=False)]
    km=KMeans(4,n_init=4,random_state=0).fit(S); n=np.bincount(km.labels_,minlength=4); C=km.cluster_centers_; g=list(range(4))
    for a in range(4):
        for b in range(a):
            if dE(C[a][None],C[b][None])[0]<12: g[a]=g[b]
    w=np.bincount(g,weights=n,minlength=4); t=int(w.argmax()); return np.median(S[np.isin(km.labels_,[i for i in range(4) if g[i]==t])],0)
def detect(a):
    p=POSE(a,verbose=False,conf=.25)[0]; s=SEG(a,verbose=False,classes=[0],conf=.25,retina_masks=True)[0]
    if s.masks is None or len(p.boxes)==0: return None
    M=s.masks.data[int(s.boxes.xywh[:,2:].prod(1).argmax())].cpu().numpy()>.5
    k=p.keypoints.data[int(p.boxes.xywh[:,2:].prod(1).argmax())].cpu().numpy(); return M,k
def masks(a,M,k,rng):
    h,w=a.shape[:2]; ok=k[:,2]>=KP; J=k[:,:2]; R={}
    allm=np.zeros((h,w),bool); allm|=M
    R['background']=~cv2.dilate(allm.astype(np.uint8),np.ones((15,15))).astype(bool)
    T=np.zeros((h,w),bool)
    if ok[[5,6,11,12]].all():
        q=J[[5,6,12,11]]; c=q.mean(0); q=c+(q-c)*[.8,.75]; t=np.zeros((h,w),np.uint8); cv2.fillPoly(t,[q.astype(np.int32)],1); T=(t>0)&M; R['top']=T
    b=np.zeros((h,w),np.uint8); sw=max(5,int(np.linalg.norm(J[5]-J[6])*.22)) if ok[[5,6]].all() else max(5,int(w*.05))
    for H,K in((11,13),(12,14)):
        if ok[H] and ok[K]: cv2.line(b,tuple(int(v) for v in J[H]+(J[K]-J[H])*rng[0]),tuple(int(v) for v in J[H]+(J[K]-J[H])*rng[1]),1,sw)
    R['bottom']=(b>0)&M&~T; return R
def load(p):
    a=cv2.imread(p); s=768/max(a.shape[:2]); return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else a
def color(a,m): return None if m.sum()<300 else main_color(a[...,::-1][m])
