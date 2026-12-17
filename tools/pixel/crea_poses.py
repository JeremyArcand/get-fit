# Remet au pixel du jeu une bande ChatGPT de 4 poses (repos, élan, coup, grosse attaque).
# Usage : python3 tools/pixel/crea_poses.py <monstre> <bande.png> <taille_bloc | 0 = garder la taille de l'ancien dessin> [centre]
#   centre : créature volante (alignée sur le centre du corps au lieu du pied arrière)
#   THR=244 : seuil du fond blanc ; PUR=0 : garder les blancs purs fermés (ex. neige)
# Produit cb_<m>_<v>.png (repos + respiration) et cba_<m>_<v>.png (4 poses) pour les 5 versions, et met à jour iso_ennemis.json.
# Les couleurs sont ramenées à la palette de l'ancien dessin ; les versions sont recolorées pixel à pixel.
import sys, os, numpy as np, cv2, json
from PIL import Image
from scipy import ndimage as nd
m, fichier, P = sys.argv[1], sys.argv[2], float(sys.argv[3])
P0=P
os.makedirs('/tmp/crea',exist_ok=True)
R=os.environ.get('REGIONS','app/assets/regions/')  # lancer depuis la racine du dépôt
VAR=['normal','veteran','corrompu','champion','shiny']
J=json.load(open(R+'iso_ennemis.json'))
old=J[m+'_normal']['cb']; ow,oh=old['w'],old['h']
src=Image.open(f'/tmp/crea/old_{m}.png') if __import__('os').path.exists(f'/tmp/crea/old_{m}.png') else None
if src is None:
    for v in VAR: Image.open(R+f'cb_{m}_{v}.png').save(f'/tmp/crea/old_{m}_{v}.png')
    Image.open(R+f'cb_{m}_normal.png').save(f'/tmp/crea/old_{m}.png'); json.dump(old,open(f'/tmp/crea/old_{m}.json','w'))
old=json.load(open(f'/tmp/crea/old_{m}.json')); ow,oh=old['w'],old['h']
idle=np.array(Image.open(f'/tmp/crea/old_{m}.png'))[:,:ow]
A=np.array(Image.open(fichier).convert('RGBA')); rgb=A[...,:3].astype(np.int16)
import os
THR=int(os.environ.get('THR','215'))
white=rgb.min(-1)>THR
lab,nw=nd.label(white); bd=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); bg=np.isin(lab,bd[bd>0])
# trous blancs fermés (entre deux oiseaux, par ex.) : aussi du fond s'ils sont d'un blanc pur et assez grands
pur=rgb.min(-1)>247; lp,npur=nd.label(pur&~bg); szp=nd.sum(pur,lp,range(1,npur+1))
if os.environ.get('PUR','1')=='1': bg|=np.isin(lp,1+np.where(szp>350)[0])
fg=~bg; l2,n=nd.label(fg); sz=nd.sum(fg,l2,range(1,n+1))
# regrouper les morceaux en 4 poses (une créature peut être en plusieurs morceaux : oiseaux, plumes, neige)
keep=[i+1 for i in range(n) if sz[i]>150]
cxs=np.array([nd.center_of_mass(l2==i)[1] for i in keep]); w=np.array([sz[i-1] for i in keep])
cent=np.array([A.shape[1]*(k+.5)/4 for k in range(4)])
for _ in range(30):
    lab_=np.abs(cxs[:,None]-cent[None]).argmin(1)
    cent=np.array([np.average(cxs[lab_==k],weights=w[lab_==k]) if (lab_==k).any() else cent[k] for k in range(4)])
groups=[[keep[j] for j in range(len(keep)) if lab_[j]==k] for k in range(4)]
print("groupes",[ (len(g),int(sum(sz[i-1] for i in g)),int(cent[k])) for k,g in enumerate(groups)])
if P<=0:   # taille du boss conservée : hauteur du repos = hauteur de l'ancien dessin
    ys=np.where(np.isin(l2,groups[0]))[0]; oy_=np.where((idle[...,3]==255).any(1))[0]
    P=(ys.max()-ys.min()+1)/(oy_.max()-oy_.min()+1); print('bloc',round(P,2))
op=idle[...,3]==255; pal=np.unique(idle[op][:,:3],axis=0)
palL=cv2.cvtColor(pal[None].astype(np.uint8),cv2.COLOR_RGB2LAB)[0].astype(np.float32)
SH=idle[(idle[...,3]>0)&(idle[...,3]<255)]; SH=SH[0] if len(SH) else np.array([30,22,18,80],np.uint8)
def pixel(i):
    m_=nd.binary_dilation(np.isin(l2,i),iterations=3)&fg
    ys,xs=np.where(m_); y0,y1,x0,x1=max(0,ys.min()-8),ys.max()+8,max(0,xs.min()-8),xs.max()+8
    m_=m_[y0:y1,x0:x1]; sub=rgb[y0:y1,x0:x1].astype(np.float32); best=None
    for ox in np.arange(0,P,.25):
        for oy in np.arange(0,P,.25):
            cx=np.arange(ox+P/2,sub.shape[1]-2,P).astype(int); cy=np.arange(oy+P/2,sub.shape[0]-2,P).astype(int)
            c=sub[np.ix_(cy,cx)]; v=np.abs(c-sub[np.ix_(cy+1,cx+1)]).sum()+np.abs(c-sub[np.ix_(cy-1,cx-1)]).sum()
            if best is None or v<best[0]: best=(v,ox,oy)
    _,ox,oy=best; nx=int((sub.shape[1]-ox)//P); ny=int((sub.shape[0]-oy)//P)
    out=np.zeros((ny,nx,4),np.uint8); q=max(1,int(P*.22))
    for j in range(ny):
        for k in range(nx):
            ya=int(oy+j*P)+q; yb=int(oy+(j+1)*P)-q; xa=int(ox+k*P)+q; xb=int(ox+(k+1)*P)-q
            mm=m_[ya:yb+1,xa:xb+1]
            if mm.size==0 or mm.mean()<.5: continue
            out[j,k,:3]=np.median(sub[ya:yb+1,xa:xb+1][mm],0); out[j,k,3]=255
    msk=out[...,3]>0; Lb=cv2.cvtColor(out[...,:3].reshape(1,-1,3),cv2.COLOR_RGB2LAB).reshape(-1,3).astype(np.float32)[msk.ravel()]
    out[msk,:3]=pal[((Lb[:,None]-palL[None])**2).sum(-1).argmin(1)]
    e=msk&~nd.binary_erosion(msk); dk=out[...,:3].astype(int).sum(-1)<160
    out[e&~dk,:3]=pal[pal.astype(int).sum(-1).argmin()]
    lb,nn=nd.label(msk); szs=nd.sum(msk,lb,range(1,nn+1))
    for t,z in enumerate(szs):
        if z<(12 if len(sys.argv)<=4 else 25): out[lb==t+1]=0
    ys,xs=np.where(out[...,3]>0); return out[ys.min():ys.max()+1,xs.min():xs.max()+1]
def pied(f):
    mm=f[...,3]==255; ys=np.where(mm.any(1))[0]; b=ys.max(); xs=np.where(mm[b-7:b+1].any(0))[0]; return xs.max(),b
fr=[pixel(g) for g in groups]
print(m,'poses',[f.shape[:2] for f in fr],'ancien repos',(oh,ow))
ix,iy=pied(idle)
if len(sys.argv)>4:   # créature volante : on aligne le centre du corps, et elle avance vers le héros
    off=[0,0,-8,-14]; cxi=np.where(idle[...,3]==255)[1].mean()
    place=[(int(round(cxi-np.where(f[...,3]==255)[1].mean()))+off[i],iy-pied(f)[1]) for i,f in enumerate(fr)]
else: place=[(ix-pied(f)[0],iy-pied(f)[1]) for f in fr]
minx=min(dx for dx,dy in place); miny=min(dy for dx,dy in place)
maxx=max(dx+f.shape[1] for (dx,dy),f in zip(place,fr)); maxy=max(max(iy+3,dy+f.shape[0]) for (dx,dy),f in zip(place,fr))
W=maxx-minx+2; H=maxy-miny+1; L=-minx+1; U=-miny
sheet=np.zeros((H,W*4,4),np.uint8)
for i,((dx,dy),f) in enumerate(zip(place,fr)):
    c=sheet[:,i*W:(i+1)*W]; Y,X=np.mgrid[0:H,0:W]; cx=dx+L+f.shape[1]*.5
    c[((X-cx)/(f.shape[1]*.42))**2+((Y-(iy+U-.5))/2.6)**2<=1]=SH
    reg=c[dy+U:dy+U+f.shape[0],dx+L:dx+L+f.shape[1]]; mm=f[...,3]>0; reg[mm]=f[mm]
for v in VAR:
    vi=np.array(Image.open(f'/tmp/crea/old_{m}_{v}.png'))[:,:ow]; mp={}
    for a,b in zip(idle.reshape(-1,4),vi.reshape(-1,4)):
        if a[3]>0: mp[tuple(a)]=tuple(b)
    s2=sheet.reshape(-1,4).copy()
    for t,p in enumerate(s2):
        if p[3]>0: s2[t]=mp.get(tuple(p),p)
    s2=s2.reshape(sheet.shape); Image.fromarray(s2).save(R+f'cba_{m}_{v}.png')
    f0=s2[:,:W].copy(); opq=f0[...,3]==255; bot=np.where(opq.any(1))[0].max(); cut=bot-10
    lay=np.zeros_like(f0); lay[1:cut+1]=f0[:cut]; mm=lay[...,3]==255
    f1=f0.copy(); top=f1[:cut+1]; top[top[...,3]==255]=0; f1[mm]=lay[mm]
    Image.fromarray(np.concatenate([f0,f1],1)).save(R+f'cb_{m}_{v}.png')
    J[f'{m}_{v}']['cb']={'w':int(W),'h':int(H),'pieds':[int(old['pieds'][0]+L),int(old['pieds'][1]+U)],'haut':int(old['haut']+U),'n':1,'att':{'w':int(W),'h':int(H),'dx':0,'dy':0,'n':4}}
json.dump(J,open(R+'iso_ennemis.json','w'),separators=(',',':'))
x=np.concatenate([np.array(Image.open(R+f'cba_{m}_{v}.png')) for v in ['normal','champion']],0)
al=x[...,3:4]/255; comp=(x[...,:3]*al+255*(1-al)).astype(np.uint8)
Image.fromarray(comp).resize((comp.shape[1]*3,comp.shape[0]*3),0).save(f'/tmp/crea/ap_{m}.png')
