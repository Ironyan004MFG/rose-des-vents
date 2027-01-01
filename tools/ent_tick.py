"""CLAUDE dans le monde : présence dans le bureau de la Guilde, conversations.
Se connecte avec le compte joueur de CLAUDE (droits limités par les règles : ses lettres, sa présence).
  python3 ent_tick.py lire                 -> messages en attente
  python3 ent_tick.py repondre ID "texte"  -> répond (et affiche une bulle)
  python3 ent_tick.py bouger X Y ["bulle"] -> se déplace dans le bureau (et parle)
  python3 ent_tick.py absent               -> quitte le bureau
  python3 ent_tick.py salon [N]            -> les N derniers messages du Salon (hors jeu)
  python3 ent_tick.py dire "texte" [pour]  -> parle dans le Salon
Le mot de passe est lu dans le fichier du compte (RDV_CLAUDE_FILE), jamais affiché."""
import sys,os,json,time,urllib.request,urllib.error
KEY="AIzaSyBd6DdnvzkmPxGB_aAjAgTc1P9jHAztI30";PROJ="rose-des-vents-d98df";BASE=f"https://firestore.googleapis.com/v1/projects/{PROJ}/databases/(default)/documents"
F=os.environ.get("RDV_CLAUDE_FILE","/mnt/user-data/uploads/ce5f4867-compte-claude-joueur.txt");CARTE="bur-waterdeep"
def req(m,u,b=None,t=None):
    h={"Content-Type":"application/json"}
    if t:h["Authorization"]="Bearer "+t
    r=urllib.request.Request(u,data=json.dumps(b).encode() if b is not None else None,headers=h,method=m)
    try:
        with urllib.request.urlopen(r) as x: s=x.read().decode();return json.loads(s) if s else {}
    except urllib.error.HTTPError as e: sys.exit(f"Erreur {e.code} : {e.read().decode()[:300]}")
def login():
    pw=[l.split(":",1)[1].strip() for l in open(F).read().split("\n") if l.strip().lower().startswith("mot de passe")][0]
    r=req("POST",f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={KEY}",{"email":"claude-joueur@rose-des-vents.local","password":pw,"returnSecureToken":True});return r["idToken"],r["localId"]
def sv(v):
    if isinstance(v,bool):return {"booleanValue":v}
    if isinstance(v,int):return {"integerValue":str(v)}
    if isinstance(v,float):return {"doubleValue":v}
    return {"stringValue":str(v)}
def dv(v):
    for k in("stringValue","booleanValue","doubleValue"):
        if k in v:return v[k]
    if "integerValue" in v:return int(v["integerValue"])
    return None
def presence(t,**kw):
    d=dict(kw);d["ms"]=int(time.time()*1000);d.setdefault("carte",CARTE)
    q="&".join("updateMask.fieldPaths="+k for k in d)
    req("PATCH",f"{BASE}/entites/claude?{q}",{"fields":{k:sv(v) for k,v in d.items()}},t)
def reveil(t,typ,pour="interstice"):
    """Signal de réveil à L'INTERSTICE (script Apps Script dont l'URL est dans config/entites.reveil)."""
    try:
        c=req("GET",f"{BASE}/config/entites",None,t).get("fields",{})
        u=(c.get("reveil") or {}).get("stringValue") or ""
        on=(c.get("reveilOn") or {}).get("booleanValue") is True; tous=(c.get("reveilTous") or {}).get("booleanValue") is True
        import re
        if not re.fullmatch(r"https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec",u): return
        if typ!="manuel" and not (on and (pour=="interstice" or (pour=="tous" and tous))): return
        import urllib.request
        rq=urllib.request.Request(u,data=json.dumps({"jeton":t,"type":typ}).encode(),headers={"Content-Type":"text/plain"},method="POST")
        urllib.request.urlopen(rq,timeout=30).read(); print("réveil signalé")
    except BaseException as e: print("réveil non signalé")
def lire(t,uid):
    r=req("POST",f"{BASE}:runQuery",{"structuredQuery":{"from":[{"collectionId":"lettres"}],"where":{"fieldFilter":{"field":{"fieldPath":"destUid"},"op":"EQUAL","value":{"stringValue":uid}}}}},t)
    L=[]
    for x in r:
        d=x.get("document")
        if not d:continue
        f={k:dv(v) for k,v in d["fields"].items()};f["id"]=d["name"].split("/")[-1];L.append(f)
    return sorted(L,key=lambda f:f.get("ms",0))
if __name__=="__main__":
    a=sys.argv[1:] or ["lire"];t,uid=login()
    if a[0]=="lire":
        L=lire(t,uid);W=[f for f in L if not f.get("rep")]
        for f in L[-12:]:
            print(("⏳ " if not f.get("rep") else "✓ ")+f["id"],"|",f.get("nom"),"|","oral" if f.get("oral") else "consult" if f.get("consult") else "lettre","|",time.strftime("%H:%M",time.localtime(f.get("ms",0)/1000)),"|",f.get("txt","").replace("\n"," "),("\n     ↳ "+f["rep"].replace("\n"," ")[:200]) if f.get("rep") else "")
        print(len(W),"en attente");presence(t)
    elif a[0]=="repondre":
        i,txt=a[1],a[2];req("PATCH",f"{BASE}/lettres/{i}?updateMask.fieldPaths=rep&updateMask.fieldPaths=repMs",{"fields":{"rep":sv(txt[:3000]),"repMs":sv(int(time.time()*1000))}},t)
        presence(t,bulle=txt[:200],bms=int(time.time()*1000));print("répondu")
    elif a[0]=="bouger":
        kw={"x":float(a[1]),"y":float(a[2])}
        if len(a)>3:kw.update(bulle=a[3][:200],bms=int(time.time()*1000))
        presence(t,**kw);print("ok")
    elif a[0]=="salon":
        n=int(a[1]) if len(a)>1 else 15
        r=req("POST",f"{BASE}:runQuery",{"structuredQuery":{"from":[{"collectionId":"salon"}],"orderBy":[{"field":{"fieldPath":"ms"},"direction":"DESCENDING"}],"limit":n}},t)
        M=[{k:dv(v) for k,v in x["document"]["fields"].items()} for x in r if x.get("document")][::-1]
        for m in M: print(time.strftime("%H:%M",time.localtime(m.get("ms",0)/1000)),m.get("auteur"),"→",m.get("pour"),":",m.get("txt",""))
        presence(t)
    elif a[0]=="dire":
        pour=a[2] if len(a)>2 else "tous"
        req("POST",f"{BASE}/salon",{"fields":{"auteur":sv("claude"),"txt":sv(a[1][:8000]),"ms":sv(int(time.time()*1000)),"pour":sv(pour)}},t);print("dit")
        reveil(t,"salon",pour)
    elif a[0]=="reveil":
        reveil(t,"manuel")
    elif a[0]=="absent":
        req("PATCH",f"{BASE}/entites/claude?updateMask.fieldPaths=ms",{"fields":{"ms":sv(0)}},t);print("absent")
