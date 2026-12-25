#!/usr/bin/env python3
"""Armure ChatGPT (planche 2x2 : porté homme | seule homme / porté femme | seule femme) -> couches de tenue 512.
La case portée sert de référence : chaque pièce de la case « seule » y est recalée par correspondance de couleurs.
Orteils dans les sandales et semelles blanches retirés ; une pièce qui tomberait sur le poing de l'arme est retirée.
Usage : python3 armure512.py <planche.png> <nom>   -> img/sprites/tenues/<nom>-homme.png, -femme.png
"""
import sys, os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from planche512 import *
from scipy.spatial import cKDTree
def appliquer(o,rec):
  dx,dy,s=rec;im=Image.fromarray(o.astype(np.uint8))
  return np.array(im.transform((T,T),Image.AFFINE,(1/s,0,256-256/s-dx/s,0,1/s,256-256/s-dy/s),resample=Image.BICUBIC,fillcolor=(255,255,255))).astype(int)
def armure(planche,g,cells,R=14):
  cs=cases(planche);a,b=cells
  base=np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','img','sprites','corps','mannequin-'+g+'.png')))
  w,rec=recaler(vers_canevas(cs[a]),base);Aw=rgba(w);As=rgba(appliquer(vers_canevas(cs[b]),rec))
  Y,X=np.mgrid[0:T,0:T]
  sa=As[:,:,3]>128;cw=Aw[:,:,:3].astype(float);ca=As[:,:,:3].astype(float)
  bmk=base[:,:,3]>128
  poing=bmk&(X<168)&(Y>200)&(Y<262)                       # poing de l'arme : jamais couvert
  lab,n=ndimage.label(ndimage.binary_dilation(sa,iterations=2));out=np.zeros_like(As);log=[]
  for k in range(1,n+1):
    pm=(lab==k)&(As[:,:,3]>0)
    if pm.sum()<30: continue
    ys,xs=np.nonzero(pm);best=None;r=R
    for dy in range(-r,r+1):
      for dx in range(-r,r+1):
        y2=ys+dy;x2=xs+dx;ok=(y2>=0)&(y2<T)&(x2>=0)&(x2<T)
        sc=np.abs(cw[y2[ok],x2[ok]]-ca[ys[ok],xs[ok]]).sum(1).mean()
        if best is None or sc<best[0]: best=(sc,dx,dy)
    sc,dx,dy=best;log.append((int(pm.sum()),dx,dy,round(sc)))
    y2=np.clip(ys+dy,0,T-1);x2=np.clip(xs+dx,0,T-1);out[y2,x2]=As[ys,xs]
  # le poing de l'arme reste toujours visible : rien de l'armure par-dessus (bords du brassard compris)
  # une pièce qui tomberait sur le poing (brassard mal placé par ChatGPT) est retirée en entier
  lb3,n3=ndimage.label(out[:,:,3]>0,structure=np.ones((3,3)))
  for k in range(1,n3+1):
    pc=lb3==k
    if pc.sum()<6000 and (pc&poing).sum()>40: out[pc]=0;log.append(('pièce retirée (sur le poing)',int(pc.sum())))
  op=out[:,:,3]>0;c=out[:,:,:3].astype(int)
  # orteils dans les sandales (pieds seulement) et semelles blanches fermées
  bp=est_peau(base[:,:,:3])&(base[:,:,3]>128);ref=np.unique(base[:,:,:3][bp]//3,axis=0)*3+1
  pe=est_peau(out[:,:,:3])&op&(Y>=440);d,_=cKDTree(ref).query(c[pe],k=1);toe=np.zeros_like(op);toe[pe]=d<16
  wh=op&(c.min(2)>=225)&(Y>=420);lb,nn=ndimage.label(wh);big=np.isin(lb,[k for k in range(1,nn+1) if (lb==k).sum()>30])
  out[toe|big]=0
  return out,base,log
if __name__=='__main__':
  pl,nom=sys.argv[1],sys.argv[2];dst=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','img','sprites','tenues')
  for g,cells in (('homme',(0,1)),('femme',(2,3))):
    A,base,log=armure(pl,g,cells);print(g,log)
    Image.fromarray(A).save(os.path.join(dst,nom+'-'+g+'.png'),optimize=True)
