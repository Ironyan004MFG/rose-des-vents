// Rose des Vents : moteur d'assemblage des sprites d'adversaires (vue de face, canevas 512 x 512).
// Un personnage = un rendu ChatGPT entier (tête + corps), recalé sur le mannequin de son corps (homme / femme).
// Avec une tête isolée (<nom>-tete.png + <nom>-tete-peau.png) : corps de la tenue entière, ou corps nu du mannequin (tenue « aucune »), puis la tête par-dessus.
// Ordre : personnage, tenue, devant (barbe, tresses), arme. Tenue « entière » : corps armuré complet, puis la tête du personnage collée dessus. Rien n'est redessiné : les couches sont seulement empilées (alpha doux).
// La peau est recolorée selon la variante choisie, uniquement là où le masque <personnage>-peau.png est blanc.
(function(G){"use strict";
const S=512;let M=null,ROOT="";const IMG={},MASK={},DEV={},TETE={},TPEAU={};
function hash(t){let h=2166136261;t=String(t||"");for(let i=0;i<t.length;i++){h^=t.charCodeAt(i);h=Math.imul(h,16777619)>>>0;}return h;}
function loadImg(url){return new Promise((ok,ko)=>{const i=new Image();i.onload=()=>{const c=document.createElement("canvas");c.width=i.width;c.height=i.height;const g=c.getContext("2d");g.drawImage(i,0,0);ok(g.getImageData(0,0,i.width,i.height));};i.onerror=()=>ko(new Error("Image introuvable : "+url));i.src=url;});}
const maskUrl=u=>u.replace(/\.png$/,"-peau.png"),devUrl=u=>u.replace(/\.png$/,"-devant.png"),teteUrl=u=>u.replace(/\.png$/,"-tete.png");
function persos(race,corps){const R=M.races[race];return (R&&R.personnages&&R.personnages[corps])||[];}
function allUrls(){const u=new Set();Object.values(M.corps).forEach(c=>u.add(c.mannequin));
  Object.values(M.races).forEach(r=>Object.values(r.personnages||{}).forEach(l=>l.forEach(p=>u.add(p))));
  ["tenues","armes"].forEach(k=>Object.values(M[k]).forEach(t=>Object.values(t.couches||{}).forEach(x=>u.add(x))));return [...u];}
async function ensure(urls){await Promise.all(urls.filter(u=>u&&!IMG[u]).map(async u=>{IMG[u]=await loadImg(ROOT+u);
  if(/^personnages\//.test(u)){try{MASK[u]=await loadImg(ROOT+maskUrl(u));}catch(e){MASK[u]=null;}
    if(((M.devant||[]).indexOf(u))>=0){try{DEV[u]=await loadImg(ROOT+devUrl(u));}catch(e){DEV[u]=null;}}
    try{TETE[u]=await loadImg(ROOT+teteUrl(u));}catch(e){TETE[u]=null;}
    try{TPEAU[u]=TETE[u]?await loadImg(ROOT+teteUrl(u).replace(/\.png$/,"-peau.png")):null;}catch(e){TPEAU[u]=null;}}
  else if(/^tenues\//.test(u)){try{MASK[u]=await loadImg(ROOT+maskUrl(u));}catch(e){MASK[u]=null;}}}));}
// tout : charge toutes les images (Sprite Lab). Sinon rien n'est chargé avant compose (voir prepare).
async function load(manifestUrl,tout){ROOT=manifestUrl.replace(/[^/]*$/,"");M=await (await fetch(manifestUrl,{cache:"no-cache"})).json();if(tout)await ensure(allUrls());return M;}
function setLayer(url,imageData,mask){IMG[url]=imageData;if(mask!==undefined)MASK[url]=mask;}
// une arme ou un casque se partage : le nain prend ceux de l'homme, la naine ceux de la femme (même haut du corps)
function layerKey(kind,key,corps){const t=M[kind][key];if(!t||!t.couches)return null;const c=M.corps[corps]||{},alt=kind==="armes"?c.armes:null;return t.couches[corps]||(alt&&t.couches[alt])||t.couches.commun||null;}
function persoKey(o){const l=persos(o.race,o.corps);return l.length?l[Math.min(l.length-1,o.perso||0)]:null;}
function urlsOf(o){return [persoKey(o),layerKey("tenues",o.tenue,o.corps),layerKey("tenues","aucune",o.corps),layerKey("armes",o.arme,o.corps),M.corps[o.corps].mannequin];}
async function prepare(o){await ensure(urlsOf(o));}
// alpha doux : les bords anticrénelés du rendu restent lisses
function over(out,L,recolor,mask){if(!L)return;const d=L.data,o=out.data,m=mask&&mask.data;for(let i=0;i<d.length;i+=4){const a=d[i+3];if(!a)continue;let r=d[i],g=d[i+1],b=d[i+2];
  if(recolor&&m&&m[i]>127){const c=recolor(r,g,b);r=c[0];g=c[1];b=c[2];}
  if(a===255){o[i]=r;o[i+1]=g;o[i+2]=b;o[i+3]=255;continue;}
  const A=a/255,oa=o[i+3]/255,na=A+oa*(1-A);if(na<=0)continue;
  o[i]=(r*A+o[i]*oa*(1-A))/na;o[i+1]=(g*A+o[i+1]*oa*(1-A))/na;o[i+2]=(b*A+o[i+2]*oa*(1-A))/na;o[i+3]=na*255;}}
// recoloration continue : la luminosité de chaque pixel de peau est reportée sur la rampe de la variante (ombres et reflets conservés)
function makeRecolor(ramp,L,mask){if(!ramp||!L||!mask)return null;const d=L.data,m=mask.data,h=new Uint32Array(766);let n=0;
  for(let i=0;i<d.length;i+=4){if(m[i]>127&&d[i+3]>127){h[d[i]+d[i+1]+d[i+2]]++;n++;}}if(!n)return null;
  let acc=0,lo=0,hi=765;for(let s=0;s<766;s++){acc+=h[s];if(acc>=n*0.02){lo=s;break;}}acc=0;for(let s=765;s>=0;s--){acc+=h[s];if(acc>=n*0.02){hi=s;break;}}
  const k=ramp.length-1;return (r,g,b)=>{let t=(r+g+b-lo)/Math.max(1,hi-lo);t=Math.max(0,Math.min(1,t))*k;const j=Math.min(k-1,Math.floor(t)),f=t-j,A=ramp[j],B=ramp[j+1];
    return [A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f,A[2]+(B[2]-A[2])*f];};}
// peau du corps armuré accordée à la peau d'origine du personnage : même luminosité relative, couleurs prises sur le personnage
function matchRecolor(P,PM,B,BM){if(!P||!PM||!B||!BM)return null;const N=32,acc=new Float64Array(N*3),cnt=new Uint32Array(N);
  const pr=pct(P,PM),br=pct(B,BM);if(!pr||!br)return null;const d=P.data,m=PM.data;
  for(let i=0;i<d.length;i+=4){if(m[i]>127&&d[i+3]>127){const t=Math.max(0,Math.min(N-1,Math.floor((d[i]+d[i+1]+d[i+2]-pr[0])/Math.max(1,pr[1]-pr[0])*N)));acc[t*3]+=d[i];acc[t*3+1]+=d[i+1];acc[t*3+2]+=d[i+2];cnt[t]++;}}
  const tab=[];let last=null;for(let t=0;t<N;t++){if(cnt[t]){last=[acc[t*3]/cnt[t],acc[t*3+1]/cnt[t],acc[t*3+2]/cnt[t]];}tab.push(last);}
  let first=tab.find(x=>x);for(let t=0;t<N;t++){if(!tab[t])tab[t]=first;}
  return (r,g,b)=>{let t=(r+g+b-br[0])/Math.max(1,br[1]-br[0])*(N-1);t=Math.max(0,Math.min(N-1,t));const j=Math.min(N-2,Math.floor(t)),f=t-j,A=tab[j],C=tab[j+1];return [A[0]+(C[0]-A[0])*f,A[1]+(C[1]-A[1])*f,A[2]+(C[2]-A[2])*f];};}
function pct(L,mask){const d=L.data,m=mask.data,h=new Uint32Array(766);let n=0;for(let i=0;i<d.length;i+=4){if(m[i]>127&&d[i+3]>127){h[d[i]+d[i+1]+d[i+2]]++;n++;}}if(!n)return null;
  let a=0,lo=0,hi=765;for(let s=0;s<766;s++){a+=h[s];if(a>=n*0.02){lo=s;break;}}a=0;for(let s=765;s>=0;s--){a+=h[s];if(a>=n*0.02){hi=s;break;}}return [lo,hi];}
// tête collée sur le corps armuré : sous le cou, jamais par-dessus une pièce d'armure (seulement sur la peau ou le fond)
function overTete(out,H,rc,PM,B,BM,yc){if(!H)return;const h=H.data,o=out.data,pm=PM&&PM.data,b=B.data,bm=BM&&BM.data,row=S*4;
  for(let i=0;i<h.length;i+=4){const a=h[i+3];if(!a)continue;if(i>=yc*row&&b[i+3]>0&&!(bm&&bm[i]>127))continue;let r=h[i],g=h[i+1],bb=h[i+2];
    if(rc&&pm&&pm[i]>127){const c=rc(r,g,bb);r=c[0];g=c[1];bb=c[2];}
    const A=a/255,oa=o[i+3]/255,na=A+oa*(1-A);o[i]=(r*A+o[i]*oa*(1-A))/na;o[i+1]=(g*A+o[i+1]*oa*(1-A))/na;o[i+2]=(bb*A+o[i+2]*oa*(1-A))/na;o[i+3]=na*255;}}
// o = {corps, race, perso (index), peau (index), tenue, arme, couches:{perso,tenue,arme} (false pour masquer), auSol (pieds sur la ligne de sol commune)}
function compose(o){const R=M.races[o.race],pk=persoKey(o),P=pk?IMG[pk]:null,show=o.couches||{};
  const peaux=R.peaux||[null],ramp=peaux[Math.min(peaux.length-1,o.peau||0)]||null,rc=makeRecolor(ramp,P,pk?MASK[pk]:null);
  const ten=IMG[layerKey("tenues",o.tenue,o.corps)],arm=IMG[layerKey("armes",o.arme,o.corps)];
  const TT=M.tenues[o.tenue],tk=layerKey("tenues",o.tenue,o.corps);
  // tête isolée (ChatGPT, calée par les yeux, avec son calque de peau) : corps de la tenue (ou corps nu du mannequin), puis la tête entière par-dessus
  if(pk&&TETE[pk]&&TPEAU[pk]){const H=TETE[pk],HM=TPEAU[pk],k2=(TT&&TT.entier&&tk&&IMG[tk]&&show.tenue!==false)?tk:layerKey("tenues","aucune",o.corps),B=k2?IMG[k2]:null,BM=k2?MASK[k2]:null,out=new ImageData(S,S);
    if(B&&show.perso!==false||B&&k2===tk){const rb=ramp?makeRecolor(ramp,B,BM):matchRecolor(H,HM,B,BM);over(out,B,rb,BM);}
    if(show.perso!==false)over(out,H,ramp?makeRecolor(ramp,H,HM):null,HM);
    if(show.arme!==false)over(out,arm,null);return o.auSol?poser(out,o.corps):out;}
  if(TT&&TT.entier&&tk&&IMG[tk]&&show.tenue!==false){const B=IMG[tk],BM=MASK[tk],out=new ImageData(S,S);
    const rb=ramp?makeRecolor(ramp,B,BM):matchRecolor(P,pk?MASK[pk]:null,B,BM);
    over(out,B,rb,BM);if(show.perso!==false&&pk)overTete(out,TETE[pk]||P,rc,MASK[pk],B,BM,(M.corps[o.corps].cou||117)+2);
    if(show.devant!==false&&pk&&DEV[pk])over(out,DEV[pk],null);if(show.arme!==false)over(out,arm,null);return o.auSol?poser(out,o.corps):out;}
  const out=new ImageData(S,S);if(show.perso!==false)over(out,P,rc,pk?MASK[pk]:null);if(show.tenue!==false&&ten){over(out,ten,null);if(show.devant!==false&&pk&&DEV[pk])over(out,DEV[pk],null);}if(show.arme!==false)over(out,arm,null);
  return o.auSol?poser(out,o.corps):out;}
// pose le personnage sur la ligne de sol commune (500) : un nain, dont les pieds sont plus hauts, paraît plus petit
const SOL=500;function decalage(corps){const c=M.corps[corps]||{};return c.sol?SOL-c.sol:0;}
function poser(img,corps){const dy=decalage(corps);if(!dy)return img;const out=new ImageData(S,S),a=img.data,b=out.data,row=S*4;
  for(let y=0;y<S;y++){const ty=y+dy;if(ty<0||ty>=S)continue;b.set(a.subarray(y*row,(y+1)*row),ty*row);}return out;}
// un adversaire tiré de son nom : toujours le même pour le même nom
function fromName(name,c){const h=hash(name),pk=(a,s)=>a[(h>>>s)%a.length];c=c||{};
  const corpsL=c.corps?[c.corps]:Object.keys(M.corps);let corps=pk(corpsL,3);
  let races=c.race?[c.race]:Object.keys(M.races).filter(r=>persos(r,corps).length);if(!races.length){corps=corpsL.find(k=>Object.keys(M.races).some(r=>persos(r,k).length))||corps;races=Object.keys(M.races).filter(r=>persos(r,corps).length);}
  const race=pk(races,0),np=persos(race,corps).length||1;
  const ten=Object.keys(M.tenues).filter(k=>k==="aucune"||layerKey("tenues",k,corps)),arm=Object.keys(M.armes).filter(k=>k==="aucune"||layerKey("armes",k,corps));
  return {corps,race,perso:(h>>>23)%np,peau:(h>>>7)%((M.races[race].peaux||[null]).length),tenue:c.tenue||pk(ten,11),arme:c.arme||pk(arm,17)};}
// contrôles automatiques d'une couche (alignement mesuré sur le mannequin du corps, sous le cou)
function check(L,nom,corps){const m=[];if(!L)return m;if(L.width!==S||L.height!==S){m.push(nom+" : taille "+L.width+"×"+L.height+" au lieu de 512×512");return m;}
  const d=L.data;let px=0;for(let i=3;i<d.length;i+=4)if(d[i]>127)px++;if(!px){m.push(nom+" : couche vide");return m;}
  const B=corps&&IMG[(M.corps[corps]||{}).mannequin];
  if(B&&/^Personnage/.test(nom)){const b=B.data;let x=0,n=0;for(let y=150;y<500;y++)for(let i=0;i<S;i++){const k=(y*S+i)*4+3,p=d[k]>127,q=b[k]>127;if(q)n++;if(p!==q)x++;}
    const pc=Math.round(100*x/Math.max(1,n));m.push(nom+(pc<=12?" : OK, aligné sur le mannequin "+corps+" (écart "+pc+" %)":" : écart de "+pc+" % avec le mannequin "+corps+" (armures et armes risquent de mal tomber)"));}
  else m.push(nom+" : OK ("+px+" pixels)");return m;}
function draw(canvas,imgData,scale){scale=scale||1;const w=Math.round(S*scale);canvas.width=w;canvas.height=w;const g=canvas.getContext("2d");g.imageSmoothingEnabled=true;g.imageSmoothingQuality="high";
  const t=document.createElement("canvas");t.width=S;t.height=S;t.getContext("2d").putImageData(imgData,0,0);g.drawImage(t,0,0,w,w);}
G.RDVSprites={load,decalage,prepare,compose,fromName,check,draw,setLayer,hash,layerKey,persos,persoKey,get manifest(){return M;},get images(){return IMG;},get masks(){return MASK;},get devants(){return DEV;},get tetes(){return TETE;},get tetesPeau(){return TPEAU;},S};
})(window);
