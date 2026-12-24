#!/usr/bin/env python3
"""Marché privé : passage des clients (minuit et midi, heure de Toronto), joué par le compte robot.

Même tirage que l'appli (mpRoll dans index.html) : le résultat est fixé par la vente et le passage, donc l'appli
et ce script donnent toujours le même. Chaque écriture porte une précondition (updateTime) : si l'appli a déjà joué
le passage, l'écriture du script est refusée et rien n'est fait deux fois. Aucun secret ici : RDV_PASSWORD vient de
l'environnement (secret GitHub dans l'action « marche »).
"""
import json, math, os, sys, time, random, string, urllib.request, urllib.error, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
from rdv_admin import login, enc, dec, now_ts, BASE, PROJECT

MP_RIEN = 40
MP_SEUILS = [(0.6, 95), (0.7, 85), (0.8, 70), (0.9, 50), (0.95, 30), (1, 15)]
MP_NEGO = [5, 10, 15, 20]
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juill.", "août", "sept.", "oct.", "nov.", "déc."]
M32 = 0xFFFFFFFF
DRY = "--dry" in sys.argv

def imul(a, b): return (a * b) & M32
def mp_rand(key):
    h = 2166136261
    b = key.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8); h = imul(h, 16777619)
    t = (h + 0x6D2B79F5) & M32
    t = imul(t ^ (t >> 15), t | 1)
    t ^= (t + imul(t ^ (t >> 7), t | 61)) & M32
    return ((t ^ (t >> 14)) & M32) / 4294967296

def mp_achat(r):
    for x, p in MP_SEUILS:
        if r <= x + 1e-9: return p
    return 0

def slot_of(dt=None):
    d = (dt or datetime.datetime.now(datetime.timezone.utc)).astimezone(ZoneInfo("America/Toronto"))
    return (datetime.date(d.year, d.month, d.day) - datetime.date(1970, 1, 1)).days * 2 + (1 if d.hour >= 12 else 0)

def slot_lbl(s):
    d = datetime.date(1970, 1, 1) + datetime.timedelta(days=s // 2)
    return f"{d.day} {MOIS[d.month - 1]}, " + ("midi" if s % 2 else "minuit")

def roll(x, s):
    k = f"{x['id']}|{s}|"
    if mp_rand(k + "c") * 100 < MP_RIEN: return None
    prix, val = float(x.get("prix") or 0), float(x.get("valeur") or 1)
    r = min(1, prix / max(1, val)); Q = max(1, int(math.floor(float(x.get("qte") or 1))))
    q = 1 + min(Q - 1, math.floor(mp_rand(k + "q") * Q)) if Q > 1 else 1
    base = max(1, math.floor(prix * q / Q))
    if mp_rand(k + "a") * 100 < mp_achat(r): return {"k": "achat", "q": q, "po": base}
    pct = MP_NEGO[min(3, math.floor(mp_rand(k + "n") * 4))]
    return {"k": "contre", "q": q, "pct": pct, "po": max(1, math.floor(base * (100 - pct) / 100))}

def req(method, url, body, tok):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                               headers={"Content-Type": "application/json", "Authorization": "Bearer " + tok})
    try:
        with urllib.request.urlopen(r) as f: t = f.read().decode(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        return {"_err": e.code, "_msg": e.read().decode()[:300]}

DOCS = BASE  # .../documents
ROOT = f"projects/{PROJECT}/databases/(default)/documents"
def name(path): return f"{ROOT}/{path}"
def upd(path, data, pre=None, mask=None):
    w = {"update": {"name": name(path), "fields": {k: (v if isinstance(v, dict) and len(v) == 1 and "timestampValue" in v else enc(v)) for k, v in data.items()}},
         "updateMask": {"fieldPaths": mask or list(data.keys())}}
    if pre: w["currentDocument"] = pre
    return w

def pay(x, s, po):
    key = f"mp-{x['id']}-{s}"
    return {"update": {"name": name(f"feuilles/{x['aid']}"), "fields": {"proprietaire": enc(x["uid"]), "recus": {"mapValue": {"fields": {key: enc(
        {"n": ("Vente au Marché privé : " + x["nom"])[:120], "coins": {"po": int(po)}, "src": "Marché privé", "annule": False})}}}}},
        "updateMask": {"fieldPaths": ["proprietaire", f"recus.`{key}`"]}}

def sold(x, q, po, log, s, pre):
    Q = max(1, int(x.get("qte") or 1)); q = min(Q, max(1, q)); now_ms = int(time.time() * 1000); W = []
    if q >= Q:
        W.append(upd(f"marchePrive/{x['id']}", {"statut": "vendu", "acheteur": "un client", "prixFinal": po, "venduMs": now_ms, "contre": None,
                                          "log": log, "vu": s, "majLe": now_ts()}, pre))
        return W
    V, P = float(x.get("valeur") or 1), float(x.get("prix") or 1)
    vr = max(1, int(V - math.floor(V * q / Q))); pr = max(1, min(vr, int(P - math.floor(P * q / Q))))
    item = dict(x.get("item") or {}); it_s = dict(item, qte=q); it_r = dict(item, qte=Q - q)
    nid = "".join(random.choice(string.ascii_letters + string.digits) for _ in range(20))
    W.append({"update": {"name": name(f"marchePrive/{nid}"), "fields": {k: enc(v) for k, v in {
        "aid": x["aid"], "uid": x["uid"], "vendeur": x.get("vendeur", ""), "nom": x["nom"], "qte": q,
        "valeur": max(po, int(math.floor(V * q / Q)) or 1), "prix": po, "desc": "", "item": it_s, "statut": "vendu", "acheteur": "un client",
        "prixFinal": po, "venduMs": now_ms, "contre": None, "log": [], "ms": now_ms}.items()} | {"majLe": now_ts()}},
        "currentDocument": {"exists": False}})
    W.append(upd(f"marchePrive/{x['id']}", {"qte": Q - q, "valeur": vr, "prix": pr, "item": it_r, "contre": None, "log": log, "vu": s, "majLe": now_ts()}, pre))
    return W

def process(tok, raw, cur):
    x = {"id": raw["name"].split("/")[-1]}; x.update({k: dec(v) for k, v in raw.get("fields", {}).items()})
    for k in ("prix", "valeur", "qte", "vu"):
        if isinstance(x.get(k), str): x[k] = float(x[k])
    if x.get("statut") != "ouvert" or x.get("contre") or int(x.get("vu") or 0) >= cur: return None
    log = list(x.get("log") or []); s0 = max(int(x.get("vu") or 0) + 1, cur - 59); res = None
    for s in range(s0, cur + 1):
        res = roll(x, s)
        if res: break
    pre = {"updateTime": raw["updateTime"]}
    if not res:
        W = [upd(f"marchePrive/{x['id']}", {"vu": cur, "majLe": now_ts()}, pre)]; what = "personne"
    else:
        Q = int(x.get("qte") or 1); lot = f" {res['q']} sur {Q}" if Q > 1 else ""
        if res["k"] == "achat":
            log = (log + [f"{slot_lbl(s)} : un client achète{lot} pour {res['po']} po."])[-12:]
            W = [pay(x, s, res["po"])] + sold(x, res["q"], res["po"], log, s, pre); what = f"achat{lot} {res['po']} po"
        else:
            log = (log + [f"{slot_lbl(s)} : un client propose {res['po']} po" + (f" pour{lot}" if lot else "") + f" (−{res['pct']} %)."])[-12:]
            W = [upd(f"marchePrive/{x['id']}", {"contre": {"po": res["po"], "pct": res["pct"], "q": res["q"], "slot": s}, "vu": s, "log": log, "majLe": now_ts()}, pre)]
            what = f"contre-offre {res['po']} po{lot}"
    print(f"{x.get('vendeur')} · {x['nom']} : {what}")
    if DRY: return None
    r = req("POST", f"{DOCS}:commit", {"writes": W}, tok)
    if "_err" in r: print("  (déjà joué par l'appli, ou refusé)", r["_err"]); return None
    return res is not None and res["k"] == "achat"

def main():
    tok, cur = login(), slot_of()
    for _ in range(100):  # une vente peut avoir plusieurs passages en retard (lots vendus en partie)
        r = req("GET", f"{DOCS}/marchePrive?pageSize=300", None, tok)
        if "_err" in r: sys.exit(f"Lecture impossible : {r['_err']}")
        todo = [d for d in r.get("documents", []) if dec(d["fields"].get("statut", {"stringValue": ""})) == "ouvert"]
        again = False
        for d in todo:
            if process(tok, d, cur): again = True
        if not again or DRY: break
    print("Passage", slot_lbl(cur), "fait.")

if __name__ == "__main__":
    main()
