#!/usr/bin/env python3
"""Sprite Lab : préparation déterministe des pièces de sprites (aucune IA ici).

1) normaliser : un rendu ChatGPT (fond blanc, 4 croix magenta) -> vrai sprite 64 x 64, couleurs nettes.
2) extraire   : compare le sprite normalisé au mannequin et produit une couche RGBA (tête, tenue ou arme).

Exemples :
  python3 tools/sprites/sprites.py extraire --type tenue  rendu.png img/sprites/tenues/cuir-humain.png
  python3 tools/sprites/sprites.py extraire --type tete   rendu.png img/sprites/tetes/demi-orc.png
  python3 tools/sprites/sprites.py extraire --type arme   rendu.png img/sprites/armes/hache-humain.png
Options : --base img/sprites/bases/humain.png (mannequin de la morphologie), --cou 17 (ligne sous laquelle commence le corps).
"""
import sys, argparse
import sys
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
def crosses(im):
    mag=(im[:,:,0]>200)&(im[:,:,1]<90)&(im[:,:,2]>200)
    lab,n=ndimage.label(mag);cs=ndimage.center_of_mass(mag,lab,range(1,n+1));sz=ndimage.sum(mag,lab,range(1,n+1))
    return sorted([(c[1],c[0]) for c,s in zip(cs,sz) if s>50])
def sample(im,x0,y0,x1,y1,S=64,c0=3,span=58):
    """échantillonne chaque case de la grille sur toute sa surface : un trait noir fin (contour, plis des doigts)
    qui couvre au moins 30 % de la case l'emporte, sinon on prend la couleur médiane des pixels non noirs"""
    sx=(x1-x0)/span;sy=(y1-y0)/span;out=np.zeros((S,S,3),int)
    blk=im.sum(2)<160
    for j in range(S):
        for i in range(S):
            xa=x0+(i-c0)*sx;ya=y0+(j-c0)*sy;xb=xa+sx;yb=ya+sy
            X0,X1,Y0,Y1=int(round(xa+sx*0.12)),int(round(xb-sx*0.12)),int(round(ya+sy*0.12)),int(round(yb-sy*0.12))
            if X1<=0 or Y1<=0 or X0>=im.shape[1] or Y0>=im.shape[0]: out[j,i]=255;continue
            X0=max(0,X0);Y0=max(0,Y0);w=im[Y0:Y1,X0:X1].reshape(-1,3);b=blk[Y0:Y1,X0:X1].reshape(-1)
            if len(w)==0: out[j,i]=255;continue
            if b.mean()>=0.45: out[j,i]=np.median(w[b],axis=0)
            else:
                nb=w[~b];white=(nb.min(1)>232)
                out[j,i]=255 if white.mean()>0.5 else np.median(nb[~white],axis=0)
    return out
def quant_km(a,k=12,it=20):
    px=a.reshape(-1,3).astype(float);bg=(px.min(1)>225);px2=px[~bg]
    rng=np.random.default_rng(1);C=px2[rng.choice(len(px2),k,replace=False)]
    for _ in range(it):
        d=((px2[:,None]-C[None])**2).sum(2);l=d.argmin(1)
        for c in range(k):
            if (l==c).any():C[c]=px2[l==c].mean(0)
    d=((px[:,None]-C[None])**2).sum(2);l=d.argmin(1);q=C[l].round().astype(int);q[bg]=255
    # magenta et blanc purs
    q=q.reshape(a.shape);return q
def quant(a,k=None,tol=14):
    """regroupe seulement les couleurs très proches (garde les petits détails : défenses, boutons, yeux)"""
    px=a.reshape(-1,3).astype(float);bg=px.min(1)>232;out=px.copy();out[bg]=255
    cents=[];cnt=[]
    order=np.argsort(-np.bincount(np.unique(px[~bg].round(),axis=0,return_inverse=True)[1].ravel())) if (~bg).any() else []
    vals=px[~bg]
    for v in vals:
        for i,c in enumerate(cents):
            if ((c/cnt[i]-v)**2).sum()<tol*tol:cents[i]+=v;cnt[i]+=1;break
        else:cents.append(v.copy());cnt.append(1)
    C=np.array([c/n for c,n in zip(cents,cnt)])
    d=((vals[:,None]-C[None])**2).sum(2);out[~bg]=C[d.argmin(1)]
    return out.round().astype(int).reshape(a.shape)
def clean(q):
    S=q.shape[0];q=q.copy()
    for y in range(S):
        for x in range(S):
            if (abs(q[y,x]-np.array([255,0,255]))<80).all(): q[y,x]=255
    # pixels sombres -> noir de contour unique
    dark=q.sum(2)<150;q[dark]=[24,20,28]
    # couleurs rares (résidus d'anticrénelage) -> couleur voisine la plus fréquente
    from collections import Counter
    for _ in range(2):
        cnt=Counter(map(tuple,q.reshape(-1,3)))
        for y in range(S):
            for x in range(S):
                c=tuple(q[y,x])
                if cnt[c]<3:
                    nb=[tuple(q[Y,X]) for X,Y in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if 0<=X<S and 0<=Y<S and tuple(q[Y,X])!=c and cnt[tuple(q[Y,X])]>=3]
                    if nb:q[y,x]=Counter(nb).most_common(1)[0][0]
    # halo : pixel clair ou grisâtre (peu saturé) qui touche le fond -> fond (une seule passe, sans propagation)
    q0=q.copy()
    for y in range(S):
        for x in range(S):
            c=q0[y,x]
            if (c==255).all() or (c==[24,20,28]).all():continue
            nbg=any((not(0<=X<S and 0<=Y<S)) or (q0[Y,X]==255).all() for X,Y in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)))
            if nbg and (c.min()>175 or (c.max()-c.min())<45):q[y,x]=255
    # pixel clair isolé collé au fond -> fond (halo)
    for y in range(S):
        for x in range(S):
            if q[y,x].min()>200 and q[y,x].min()<255:
                if any((0<=X<S and 0<=Y<S and (q[Y,X]==255).all()) for X,Y in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))):q[y,x]=255
    return q
def render(q,K=8):
    S=q.shape[0];img=Image.fromarray(q.astype(np.uint8)).resize((S*K,S*K),Image.NEAREST);d=ImageDraw.Draw(img)
    for (x,y) in ((24,24),(S*K-24,24),(24,S*K-24),(S*K-24,S*K-24)):
        d.rectangle([x-12,y-2,x+12,y+2],fill=(255,0,255));d.rectangle([x-2,y-12,x+2,y+12],fill=(255,0,255))
    return img

from scipy import ndimage as _nd
def normaliser(src,base=None):
    """recale sur les croix, puis affine le recalage sur le mannequin lui-même (ChatGPT déplace parfois un peu les croix)"""
    im=np.array(Image.open(src).convert('RGB')).astype(int);c=crosses(im)
    if len(c)<4: raise SystemExit("Il faut les 4 croix magenta dans le rendu.")
    v=c[:4];xs=sorted(p[0] for p in v);ys=sorted(p[1] for p in v)
    x0,y0,x1,y1=(xs[0]+xs[1])/2,(ys[0]+ys[1])/2,(xs[2]+xs[3])/2,(ys[2]+ys[3])/2
    if base is not None:
        Bc=base[:,:,:3].astype(int).copy();Bc[base[:,:,3]==0]=255;Bk=Bc.sum(2)<150
        def score(g):
            a=sample(im,*g);k=a.sum(2)<200;return (k^Bk).sum()   # contours noirs qui ne coïncident pas
        best=(score((x0,y0,x1,y1)),(x0,y0,x1,y1));step=(x1-x0)/58*0.5
        for _ in range(3):
            improved=False
            for i in range(4):
                for dlt in (-step,step):
                    g=list(best[1]);g[i]+=dlt;sc=score(tuple(g))
                    if sc<best[0]:best=(sc,tuple(g));improved=True
            if not improved:step/=2
        x0,y0,x1,y1=best[1]
    a=sample(im,x0,y0,x1,y1);return clean(quant(a))
def extraire(A,base,typ,cou=17):
    B=base[:,:,:3].astype(int);Bbg=base[:,:,3]==0;S=64;Y,X=np.mgrid[0:S,0:S]
    nw=A.min(2)<245;diff=(np.abs(A-B).sum(2)>60)&nw
    lab,n=_nd.label(diff);sz=_nd.sum(diff,lab,range(1,n+1))
    for i,s in enumerate(sz):
        if s<3:diff[lab==i+1]=False
    L=np.zeros((S,S,4),np.uint8)
    if typ=="tete":
        zone=(Y<cou)&(diff.any(0)[None,:]|True)
        # la tête est remplacée en entier dans la zone au-dessus du cou, hors de ce qui touche l'arme (colonnes éloignées du visage)
        cols=np.where((~Bbg[:cou]).any(0))[0];x0,x1=cols.min()-3,cols.max()+3
        zone=(Y<cou)&(X>=x0)&(X<=x1)
        m=zone&nw;lab3,n3=_nd.label(m,structure=np.ones((3,3)));
        if n3>1:
            big=1+int(np.argmax(_nd.sum(m,lab3,range(1,n3+1))));m=lab3==big   # on garde la tête, pas les morceaux d'autre chose
        L[m,:3]=A[m];L[m,3]=255;L[zone&~nw&~Bbg,3]=1
    elif typ=="tenue":
        d=_nd.binary_fill_holes(_nd.binary_closing(diff,iterations=1))|diff;d&=(Y>=cou-2)&nw
        blk=A.sum(2)<150;d|=_nd.binary_dilation(d)&blk&(Y>=cou-2)
        # petits îlots couleur peau (le rendu a retouché la peau du mannequin) : on les laisse au mannequin
        r,g,b=A[:,:,0],A[:,:,1],A[:,:,2];skin=(r>g)&(g>b)&(r-b>45)&(r+g+b>330)&d
        lab2,n2=_nd.label(skin);sz2=_nd.sum(skin,lab2,range(1,n2+1))
        for i,s_ in enumerate(sz2):
            comp=lab2==i+1
            if s_<6 and not (_nd.binary_dilation(comp)&d&~skin).sum()>2:d[comp]=False
        L[d,:3]=A[d];L[d,3]=255
    else:
        # l'arme est tenue dans la main gauche de l'image : on ne garde que la zone à gauche du torse
        # (ailleurs, les petites différences sont des retouches involontaires du rendu)
        zone=X<=24
        d=diff&zone;d=_nd.binary_fill_holes(d)&nw&zone
        L[d,:3]=A[d];L[d,3]=255;L[~nw&~Bbg&zone,3]=1
    return L
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action",choices=["normaliser","extraire"]);ap.add_argument("rendu");ap.add_argument("sortie")
    ap.add_argument("--type",choices=["tete","tenue","arme"]);ap.add_argument("--base",default="img/sprites/bases/humain.png");ap.add_argument("--cou",type=int,default=17)
    a=ap.parse_args();q=normaliser(a.rendu,np.array(Image.open(a.base).convert('RGBA')))
    if a.action=="normaliser":
        Image.fromarray(q.astype(np.uint8)).save(a.sortie)
    else:
        if not a.type: raise SystemExit("--type requis")
        L=extraire(q,np.array(Image.open(a.base).convert('RGBA')),a.type,a.cou);Image.fromarray(L).save(a.sortie)
    print("OK :",a.sortie)
