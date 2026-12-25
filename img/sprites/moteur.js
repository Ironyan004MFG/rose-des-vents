// Rose des Vents : moteur d'assemblage des sprites d'adversaires (vue de face, 64 x 64).
// Couches RGBA alignées sur le mannequin de leur morphologie. Alpha 255 = pixel, alpha 1 = efface le mannequin, alpha 0 = rien.
// Ordre : base, tête, tenue, arme. La peau (base, tête, main de l'arme) est recolorée selon la race ; la tenue jamais.
(function(G){"use strict";
const S=64;let M=null,ROOT="";const IMG={};
function hash(t){let h=2166136261;t=String(t||"");for(let i=0;i<t.length;i++){h^=t.charCodeAt(i);h=Math.imul(h,16777619)>>>0;}return h;}
function loadImg(url){return new Promise((ok,ko)=>{const i=new Image();i.onload=()=>{const c=document.createElement("canvas");c.width=i.width;c.height=i.height;const g=c.getContext("2d");g.drawImage(i,0,0);ok(g.getImageData(0,0,i.width,i.height));};i.onerror=()=>ko(new Error("Image introuvable : "+url));i.src=url;});}
async function load(manifestUrl){ROOT=manifestUrl.replace(/[^/]*$/,"");M=await (await fetch(manifestUrl,{cache:"no-cache"})).json();
  const urls=new Set();Object.values(M.morphos).forEach(m=>Object.values(m.poses||{}).forEach(u=>urls.add(u)));Object.values(M.races).forEach(r=>{(r.tetes||[]).forEach(u=>u&&urls.add(u));if(r.tete)urls.add(r.tete);});
  ["tenues","armes"].forEach(k=>Object.values(M[k]).forEach(t=>Object.values(t.couches||{}).forEach(u=>urls.add(u))));
  await Promise.all([...urls].map(async u=>{IMG[u]=await loadImg(ROOT+u);}));return M;}
function setLayer(url,imageData){IMG[url]=imageData;}
function isSkin(r,g,b){if(!(r>g&&g>b&&r>90))return false;const G=g/r,B=b/r;return G>=0.5&&G<=0.82&&B>=0.33&&B<=0.65;} // teinte de peau ; le bois (bleu très bas) et le gris en sont exclus
function poseOf(o){return o.pose||((M.armes[o.arme]||{}).pose)||"repos";}
function layerKey(kind,key,morpho,pose){const t=M[kind][key];return t&&t.couches&&t.couches[morpho+"/"+pose]||null;}
function layerOf(kind,key,morpho,pose){const k=layerKey(kind,key,morpho,pose);return k?IMG[k]:null;}
function over(out,L,recolor){if(!L)return;const d=L.data,o=out.data;for(let i=0;i<d.length;i+=4){const a=d[i+3];if(a===1){o[i+3]=0;continue;}if(a<128)continue;let r=d[i],g=d[i+1],b=d[i+2];if(recolor){const c=recolor(r,g,b);if(c){r=c[0];g=c[1];b=c[2];}}o[i]=r;o[i+1]=g;o[i+2]=b;o[i+3]=255;}}
function makeRecolor(ramp,layers){if(!ramp)return null;let lo=1e9,hi=-1;layers.forEach(L=>{if(!L)return;const d=L.data;for(let i=0;i<d.length;i+=4){if(d[i+3]<128)continue;const r=d[i],g=d[i+1],b=d[i+2];if(isSkin(r,g,b)){const s=r+g+b;if(s<lo)lo=s;if(s>hi)hi=s;}}});
  if(hi<0)return null;return (r,g,b)=>{if(!isSkin(r,g,b))return null;const t=(r+g+b-lo)/Math.max(1,hi-lo);return ramp[Math.min(ramp.length-1,Math.floor(t*(ramp.length-0.001)))];};}
// o = {race, peau (index), tenue, arme, couches:{base,tete,tenue,arme} (false pour masquer)}
function compose(o){const R=M.races[o.race],mo=R.morpho,pose=poseOf(o),base=IMG[(M.morphos[mo].poses||{})[pose]||(M.morphos[mo].poses||{}).repos],tetes=R.tetes||(R.tete?[R.tete]:[]),tk=tetes.length?tetes[Math.min(tetes.length-1,o.tete||0)]:null,tete=tk?IMG[tk]:null,ten=layerOf("tenues",o.tenue,mo,pose),arm=layerOf("armes",o.arme,mo,pose),show=o.couches||{};
  const ramp=(R.peaux||[null])[Math.min((R.peaux||[null]).length-1,o.peau||0)]||null,rc=makeRecolor(ramp,[base,tete,arm]);
  const out=new ImageData(S,S);if(show.base!==false)over(out,base,rc);if(show.tete!==false)over(out,tete,rc);if(show.tenue!==false)over(out,ten,null);if(show.arme!==false)over(out,arm,rc);return out;}
// un adversaire tiré de son nom : toujours le même pour le même nom
function fromName(name,contraintes){const h=hash(name),pk=(a,s)=>a[(h>>>s)%a.length],c=contraintes||{};
  const races=c.race?[c.race]:Object.keys(M.races),race=pk(races,0),mo=M.races[race].morpho;
  const arm=Object.keys(M.armes).filter(k=>k==="aucune"||layerKey("armes",k,mo,M.armes[k].pose||"repos")),arme=c.arme||pk(arm,17),pose=(M.armes[arme]||{}).pose||"repos";
  const ten=Object.keys(M.tenues).filter(k=>k==="aucune"||layerKey("tenues",k,mo,pose));
  const nt=(M.races[race].tetes||(M.races[race].tete?[1]:[])).length||1;
  return {race,peau:(h>>>7)%((M.races[race].peaux||[null]).length),tete:(h>>>23)%nt,tenue:c.tenue||pk(ten,11),arme};}
// contrôles automatiques d'une couche
function check(L,nom){const m=[];if(!L)return m;if(L.width!==S||L.height!==S)m.push(nom+" : taille "+L.width+"×"+L.height+" au lieu de 64×64");
  const cols=new Set();let semi=0,px=0;const d=L.data;for(let i=0;i<d.length;i+=4){const a=d[i+3];if(a===255){px++;cols.add((d[i]<<16)|(d[i+1]<<8)|d[i+2]);}else if(a!==0&&a!==1)semi++;}
  if(semi)m.push(nom+" : "+semi+" pixels semi-transparents (flou)");if(cols.size>32)m.push(nom+" : "+cols.size+" couleurs (trop, signe de flou)");if(!px)m.push(nom+" : couche vide");
  return m.length?m:[nom+" : OK ("+px+" pixels, "+cols.size+" couleurs)"];}
function draw(canvas,imgData,zoom){zoom=zoom||1;canvas.width=S*zoom;canvas.height=S*zoom;const g=canvas.getContext("2d");g.imageSmoothingEnabled=false;const t=document.createElement("canvas");t.width=S;t.height=S;t.getContext("2d").putImageData(imgData,0,0);g.drawImage(t,0,0,S*zoom,S*zoom);}
G.RDVSprites={load,compose,fromName,check,draw,setLayer,hash,poseOf,layerKey,get manifest(){return M;},get images(){return IMG;},S};
})(window);
