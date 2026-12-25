#!/usr/bin/env python3
"""Validation d'une tête : rendu ×8 de ChatGPT -> tête 64 × 64 + planche de contrôle.

  python3 tools/sprites/valider_tete.py rendu.png demi-orc img/sprites/tetes/demi-orc-01.png planche.png

La planche montre : le rendu d'origine, la conversion 64 × 64 agrandie, la carte des écarts
(les cases où la conversion s'éloigne du dessin d'origine sont en rouge), puis la tête posée sur le
mannequin dans les deux poses et avec chaque variante de peau de la race.
"""
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import sprites as S
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "img", "sprites")

def isskin(c):
    r, g, b = [int(v) for v in c]
    return r > g > b and r > 90 and 0.5 <= g / r <= 0.82 and 0.33 <= b / r <= 0.65

def recolor(o, ramp):
    if not ramp: return o
    o = o.copy(); m = o[:, :, 3] == 255
    cols = {tuple(int(v) for v in c) for c in o[m][:, :3]}; sk = [c for c in cols if isskin(c)]
    if not sk: return o
    lo = min(sum(c) for c in sk); hi = max(sum(c) for c in sk)
    for c in sk:
        t = (sum(c) - lo) / max(1, hi - lo); o[m & (o[:, :, :3] == np.array(c)).all(2), :3] = ramp[min(len(ramp) - 1, int(t * (len(ramp) - 0.001)))]
    return o

def over(o, L):
    o = o.copy(); o[L[:, :, 3] == 1, 3] = 0; m = L[:, :, 3] == 255; o[m] = L[m]; return o

def ecarts(im, q, g):
    """pour chaque case de la grille : la couleur dominante du rendu d'origine diffère-t-elle de la conversion ?"""
    x0, y0, x1, y1 = g; sx = (x1 - x0) / 58; sy = (y1 - y0) / 58; bad = np.zeros((64, 64), bool)
    for j in range(64):
        for i in range(64):
            xa = x0 + (i - 3) * sx; ya = y0 + (j - 3) * sy
            w = im[int(ya + sy * .15):int(ya + sy * .85), int(xa + sx * .15):int(xa + sx * .85)].reshape(-1, 3)
            if len(w) == 0: continue
            d = np.abs(w - q[j, i]).sum(1)
            bad[j, i] = (d < 70).mean() < 0.35        # moins d'un tiers de la case ressemble à la couleur retenue
    return bad

def main(rendu, race, sortie, planche):
    M = json.load(open(os.path.join(ROOT, "manifest.json")))
    base_r = np.array(Image.open(os.path.join(ROOT, M["morphos"]["humain"]["poses"]["repos"])).convert("RGBA"))
    base_g = np.array(Image.open(os.path.join(ROOT, M["morphos"]["humain"]["poses"]["garde"])).convert("RGBA"))
    im = np.array(Image.open(rendu).convert("RGB")).astype(int)
    c = S.crosses(im); v = c[:4]; xs = sorted(p[0] for p in v); ys = sorted(p[1] for p in v)
    g = ((xs[0] + xs[1]) / 2, (ys[0] + ys[1]) / 2, (xs[2] + xs[3]) / 2, (ys[2] + ys[3]) / 2)
    q = S.clean(S.quant(S.sample(im, *g)))
    L = S.extraire(q, base_r, "tete")
    Image.fromarray(L).save(sortie)
    bad = ecarts(im, q, g) & (np.arange(64)[:, None] < 20)
    K = 8
    orig = Image.fromarray(im.astype(np.uint8)).crop((int(g[0] - 3 * (g[2] - g[0]) / 58), int(g[1] - 3 * (g[3] - g[1]) / 58), int(g[2] + 3 * (g[2] - g[0]) / 58), int(g[3] + 3 * (g[3] - g[1]) / 58))).resize((512, 512), Image.NEAREST)
    conv = Image.fromarray(q.astype(np.uint8)).resize((512, 512), Image.NEAREST)
    carte = conv.copy(); d = ImageDraw.Draw(carte)
    for j, i in zip(*np.where(bad)): d.rectangle([i * K, j * K, i * K + K - 1, j * K + K - 1], outline=(255, 0, 0), width=2)
    head = lambda x: x.crop((112, 0, 400, 160)).resize((288 * 2, 160 * 2), Image.NEAREST)
    tiles = [("Rendu d'origine", head(orig)), ("Conversion 64 × 64", head(conv)), ("Écarts : " + str(int(bad.sum())) + " cases", head(carte))]
    for pose, B in (("repos", base_r), ("garde", base_g)):
        for k, ramp in enumerate(M["races"].get(race, {}).get("peaux", [None])):
            o = recolor(over(B, L), ramp); bg = Image.new("RGBA", (64, 64), (236, 236, 236, 255)); bg.alpha_composite(Image.fromarray(o))
            tiles.append((pose + " · peau " + str(k + 1), bg.convert("RGB").resize((256, 256), Image.NEAREST)))
    W = 3 * 590; H = 340 + ((len(tiles) - 3 + 5) // 6) * 290
    P = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(P)
    for n, (t, img) in enumerate(tiles[:3]): P.paste(img, (n * 590, 20)); d.text((n * 590, 2), t, fill=(0, 0, 0))
    for n, (t, img) in enumerate(tiles[3:]): x = (n % 6) * 290; y = 360 + (n // 6) * 290; P.paste(img, (x, y)); d.text((x, y - 16), t, fill=(0, 0, 0))
    P.save(planche); print("OK :", sortie, "· écarts :", int(bad.sum()), "cases")

if __name__ == "__main__":
    main(*sys.argv[1:5])
