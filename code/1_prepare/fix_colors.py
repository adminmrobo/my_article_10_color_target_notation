import json,cv2,numpy as np,random,re
from skimage.color import rgb2lab,deltaE_ciede2000 as dE
from matplotlib.colors import XKCD_COLORS,to_rgb
from strip_colors import strip
BAD=re.compile(r'poop|poo|shit|puke|vomit|barf|booger|snot|piss|pee|diarrhea|bile|baby|ugly|flesh|skin|bruise|drab|dirt|mud|ruddy|toupe|very light|adobe|ice|dust|faded|perrywinkle|wintergreen')
BASIC=re.compile(r'(?:^| )(red|orange|yellow|green|blue|purple|pink|brown|black|white|gray|grey|navy|beige|cream|ivory|tan|teal|turquoise|maroon|burgundy|lavender|lilac|violet|olive|khaki|magenta)$')
N=[n for n in XKCD_COLORS if BASIC.search(n[5:]) and '/' not in n and not BAD.search(n.replace('very light',''))]; print(len(N)); XL=rgb2lab(np.array([[to_rgb(XKCD_COLORS[n]) for n in N]]))[0]
def name(h): c=rgb2lab(np.array([[[int(h[i:i+2],16)/255 for i in(1,3,5)]]]))[0]; d=dE(np.repeat(c,len(N),0),XL); i=int(d.argmin()); return N[i][5:],round(float(d[i]),1)
R=json.load(open('colors.json'))
OV={('new_20_sia','bottom'):(.50,.68),('o090_teacher','bottom'):(.86,.94),('o146_sia','bottom'):(.35,.93),('o180_haru','bottom'):(.34,.63),('o189_sia','bottom'):(.40,.73),('o192_haru','bottom'):(.62,.62),('o200_haru','bottom'):(.72,.80),('o208_moa','bottom'):(.68,.52),('o222_sia','bottom'):(.47,.41),('o228_moa','bottom'):(.71,.56),('o245_teacher','bottom'):(.46,.54),('o299_sia','bottom'):(.49,.47),('o328_haru','bottom'):(.47,.50),('new_36_teacher','top'):(.67,.45)}
tiles=[]
for (k,p),(x,y) in OV.items():
    a=cv2.imread(f'img_maker_lab/originals/2026-12-27/{k}.webp'); h,w=a.shape[:2]; X,Y,r=int(x*w),int(y*h),int(w*.03)
    q=a[max(0,Y-r):Y+r,max(0,X-r):X+r].reshape(-1,3); c=np.median(q,0).astype(int); R[k][p]=dict(hex='#%02x%02x%02x'%(c[2],c[1],c[0]),by='hand')
    t=a.copy(); cv2.rectangle(t,(X-r,Y-r),(X+r,Y+r),(0,0,255),6); t=cv2.resize(t,(200,300)); s=np.full((40,200,3),c,np.uint8); cv2.putText(s,k,(3,25),0,.5,(0,255,255),1); tiles.append(np.vstack([t,s]))
cv2.imwrite('hand_points.png',np.vstack([np.hstack(tiles[:7]),np.hstack(tiles[7:])]))
DROP={'o083_haru','new_28_sia','o187_teacher','o196_haru','o199_teacher','o143_teacher','o287_sia'}
json.dump({k:{p:dict(hex=v[p]['hex'],name=name(v[p]['hex'])[0],err=name(v[p]['hex'])[1]) for p in('top','bottom','background')} for k,v in R.items() if k not in DROP},open('colors2.json','w'),indent=0)
C=json.load(open('colors2.json')); print(len(C)); import collections; print(collections.Counter(v[p]['name'] for v in C.values() for p in v).most_common(200))
print('err',np.median([v[p]['err'] for v in C.values() for p in v]),max((v[p]['err'],k,p) for k,v in C.items() for p in v))
