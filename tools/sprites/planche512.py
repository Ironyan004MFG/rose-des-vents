#!/usr/bin/env python3
"""Rose des Vents : planche ChatGPT 2x2 -> personnages entiers sur le canevas 512 du Sprite Lab.

    python3 planche512.py <planche.png> <homme|femme> nom1,nom2,nom3,nom4 [--out img/sprites]

Pour chaque case :
  1. les 4 croix magenta placent la case sur le canevas 512 (croix en 26 / 486) ;
  2. le corps est recalé sur le mannequin (échelle + translation : ChatGPT redessine souvent le corps plus petit) ;
  3. transparence par remplissage depuis les bords : les reflets blancs DANS le personnage restent opaques ;
  4. masque de peau (couche -peau.png) : la peau reliée au torse, pour la recoloration par race dans le moteur.
Le rendu de ChatGPT n'est jamais redessiné ni ramené sur une grille : il est seulement déplacé et mis à l'échelle.
Sortie : personnages/<nom>.png, personnages/<nom>-peau.png et un contrôle controle-<planche>.png (contour du mannequin en cyan).
"""
import sys, os, argparse
import numpy as np
from PIL import Image
from scipy import ndimage

T = 512; TC = (26, 486)
ICI = os.path.dirname(os.path.abspath(__file__))

def croix(a):
    mag = (a[:, :, 0] > 200) & (a[:, :, 1] < 90) & (a[:, :, 2] > 200)
    lab, n = ndimage.label(mag)
    cs = ndimage.center_of_mass(mag, lab, range(1, n + 1)); sz = ndimage.sum(mag, lab, range(1, n + 1))
    return sorted([(c[1], c[0]) for c, s in zip(cs, sz) if s > 50])

def cases(path):
    im = Image.open(path).convert('RGB'); W, H = im.size
    return [im.crop((i * W // 2, j * H // 2, (i + 1) * W // 2, (j + 1) * H // 2)) for j in range(2) for i in range(2)]

def vers_canevas(im, garder_magenta=False):
    a = np.array(im).astype(int); c = croix(a)
    if len(c) < 4: raise SystemExit('croix magenta manquantes dans une case')
    # une croix par coin : la plus proche du coin attendu (ignore les logos ou marques magenta, ex. « AI-generated content »)
    W, H = im.size; att = [(TC[0] * W / T, TC[0] * H / T), (TC[1] * W / T, TC[0] * H / T), (TC[0] * W / T, TC[1] * H / T), (TC[1] * W / T, TC[1] * H / T)]
    c = [min(c, key=lambda p: (p[0] - ex) ** 2 + (p[1] - ey) ** 2) for ex, ey in att]
    xs = sorted(x for x, _ in c); ys = sorted(y for _, y in c)
    x0, x1 = (xs[0] + xs[1]) / 2, (xs[2] + xs[3]) / 2; y0, y1 = (ys[0] + ys[1]) / 2, (ys[2] + ys[3]) / 2
    sx = (TC[1] - TC[0]) / (x1 - x0); sy = (TC[1] - TC[0]) / (y1 - y0)
    out = im.transform((T, T), Image.AFFINE, (1 / sx, 0, x0 - TC[0] / sx, 0, 1 / sy, y0 - TC[0] / sy), resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    o = np.array(out).astype(int)
    if not garder_magenta: o[(o[:, :, 0] > 215) & (o[:, :, 2] > 215) & (o[:, :, 1] < 70)] = 255      # magenta pur des croix seulement (gardé pour un calque de peau)
    for (cx, cy) in ((26, 26), (486, 26), (26, 486), (486, 486)): o[cy - 16:cy + 17, cx - 16:cx + 17] = 255
    o[:10] = 255; o[-10:] = 255; o[:, :10] = 255; o[:, -10:] = 255             # filet gris entre les cases
    return o

def rgba(a):
    a = a.astype(int); near = a.min(2) >= 238
    lab, n = ndimage.label(near)
    bord = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); bord.discard(0)
    out = np.isin(lab, list(bord)); ring = ndimage.binary_dilation(out) & ~out
    # fond enfermé entre les cheveux et l'épaule : grande zone blanche fermée -> transparente (les yeux et reflets sont petits)
    lab2, n2 = ndimage.label(near & ~out)
    if n2:
        sz2 = ndimage.sum(near & ~out, lab2, range(1, n2 + 1))
        trou = np.isin(lab2, [k + 1 for k, z in enumerate(sz2) if z > 150]) & (a.min(2) >= 245)
        out = out | trou; ring = ndimage.binary_dilation(out) & ~out
    al = np.where(out, 0, 255).astype(float); w = a.min(2); al[ring] = np.clip((250 - w[ring]) * 255 / 40, 0, 255)
    return np.dstack([a.astype(np.uint8), al.astype(np.uint8)])

def recaler(o, base, y0=110, y1=300):
    am = Image.fromarray(((rgba(o)[:, :, 3] > 128) * 255).astype(np.uint8)); bm = base[:, :, 3] > 128
    def score(s, dx, dy):
        M = (1 / s, 0, 256 - 256 / s - dx / s, 0, 1 / s, 256 - 256 / s - dy / s)
        sh = np.array(am.transform((T, T), Image.AFFINE, M, resample=Image.NEAREST)) > 128
        return (sh[y0:y1] ^ bm[y0:y1]).sum()
    best = (1e18, 0, 0, 1.0)
    for s in np.arange(0.85, 1.26, 0.03):
        for dy in range(-50, 51, 5):
            for dx in range(-30, 31, 5):
                v = score(s, dx, dy)
                if v < best[0]: best = (v, dx, dy, s)
    _, bx, by, bs = best
    for s in np.arange(bs - 0.03, bs + 0.031, 0.005):
        for dy in range(by - 5, by + 6):
            for dx in range(bx - 5, bx + 6):
                v = score(s, dx, dy)
                if v < best[0]: best = (v, dx, dy, s)
    v, dx, dy, s = best
    im = Image.fromarray(o.astype(np.uint8))
    out = im.transform((T, T), Image.AFFINE, (1 / s, 0, 256 - 256 / s - dx / s, 0, 1 / s, 256 - 256 / s - dy / s), resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    return np.array(out).astype(int), (int(dx), int(dy), round(float(s), 3))

def est_peau(c):
    r, g, b = [c[:, :, i].astype(float) for i in range(3)]
    G = g / np.maximum(r, 1); B = b / np.maximum(r, 1)
    return (r > g) & (g > b) & (r > 90) & (G >= 0.5) & (G <= 0.85) & (B >= 0.33) & (B <= 0.72)

def masque_peau(A, base):
    """peau = pixels dont la couleur est celle de la peau du corps (oreilles et reflets compris) ;
    cheveux, cornes, pagne, bijoux, yeux et dents restent exclus"""
    from scipy.spatial import cKDTree
    op = A[:, :, 3] > 128; c = A[:, :, :3].astype(float)
    p = est_peau(A[:, :, :3]) & op
    gm = est_peau(base[:, :, :3]) & (base[:, :, 3] > 128)
    Y, X = np.mgrid[0:T, 0:T]
    zone = (Y >= 150) | ((Y >= 82) & (Y < 96) & (abs(X - 256) < 14))   # corps + nez (jamais moustache, barbe ni crâne) (jamais le haut du crâne, où il y a cheveux et cornes)
    graine = ndimage.binary_erosion(gm, iterations=5) & p & zone
    ref = np.unique((c[graine] // 3).astype(int), axis=0) * 3 + 1
    r, g, b = c[:, :, 0], c[:, :, 1], c[:, :, 2]
    G = g / np.maximum(r, 1); B = b / np.maximum(r, 1)
    cand = op & (r > g) & (g >= b) & (r > 90) & (G >= 0.45) & (G <= 0.95) & (B >= 0.3) & (B <= 0.9)   # peau + reflets rosés
    d, _ = cKDTree(ref).query(c[cand], k=1)
    m = np.zeros_like(op); m[cand] = d < 18
    # au-dessus des oreilles, rien hors du crâne du mannequin (cornes, chignons)
    m &= ~((Y < 62) & ~ndimage.binary_dilation(base[:, :, 3] > 128, iterations=2))
    # tête : seule la peau reliée au nez compte (front, joues, cou), plus les oreilles sur les côtés ;
    # les mèches brunes, moustaches et barbes de la couleur d'une ombre de peau restent exclues
    tete = m & (Y < 150)
    lab_t, n_t = ndimage.label(ndimage.binary_opening(tete, structure=np.ones((3, 3))))
    nez = (Y >= 82) & (Y < 100) & (abs(X - 256) < 16)
    cou = (Y >= 140) & (Y < 150) & (abs(X - 256) < 60)                    # haut du torse : relié au corps
    garde = np.isin(lab_t, list(set(np.unique(lab_t[nez | cou])) - {0}))
    if n_t:
        sz = ndimage.sum(np.ones_like(lab_t), lab_t, range(1, n_t + 1))
        for k, z in enumerate(sz, 1):
            ys, xs = np.nonzero(lab_t == k)
            if z >= 40 and 50 <= ys.mean() <= 130 and abs(xs.mean() - 256) > 42: garde |= lab_t == k      # oreilles
    garde = ndimage.binary_dilation(garde, structure=np.ones((3, 3))) & tete
    m = (m & (Y >= 150)) | garde
    # filaments et mèches couleur peau (cheveux, reflets des cornes) : retirés par ouverture, bords de la peau rendus ensuite
    o = ndimage.binary_opening(m, structure=np.ones((3, 3)), iterations=2)
    m = m & ndimage.binary_dilation(o, structure=np.ones((3, 3)), iterations=2)
    lab, n = ndimage.label(m)
    if n:
        sz = ndimage.sum(m, lab, range(1, n + 1)); m = np.isin(lab, [k + 1 for k, z in enumerate(sz) if z >= 60])
    # zone de peau : trous bouchés (reflets, rougeurs, jointures) et bord anticrénelé vers le trait noir
    # seuls les PETITS trous comptent (reflets, rougeurs) : une moustache, des sourcils ou une mèche sont de grands trous et restent exclus
    fh = ndimage.binary_fill_holes(ndimage.binary_closing(m, structure=np.ones((3, 3)), iterations=2))
    trous = fh & ~m; lt, nt = ndimage.label(trous)
    petits = np.zeros_like(m)
    if nt:
        st = ndimage.sum(trous, lt, range(1, nt + 1)); petits = np.isin(lt, [k + 1 for k, z in enumerate(st) if z <= 60])
    zone = ndimage.binary_dilation(m | petits, structure=np.ones((3, 3)), iterations=1) & op
    mx = c.max(2); mn = c.min(2); som = c.sum(2)
    chaud = (r >= g) & (g >= b * 0.85) & (mx - mn >= 18) & (som >= 110)          # famille peau : reflets pêche, rougeurs, ombres, bord vers le trait
    gris = (mx - mn < 18)                                                    # blancs des yeux, dents, trait noir
    dore = (B < 0.3) & (G > 0.55) & (mx > 150)                               # bijoux dorés
    violet = (b > g + 8)                                                     # tatouages, lèvres colorées
    reflet = (som >= 600) & (Y >= 150)                                       # reflets presque blancs sur le corps (jamais le visage : blancs des yeux, dents)
    return m | (zone & ((chaud & ~gris & ~dore & ~violet) | reflet))

def couche_devant(A, base, pm):
    """barbes, tresses et mèches qui tombent DEVANT le torse : couche dessinée par-dessus l'armure.
    = ce qui, sous le menton et sur le corps, n'est pas de la peau et est relié à la tête ;
    les traits fins (contours du cou, des épaules) sont exclus, seules les masses (barbe, tresse) restent"""
    op = A[:, :, 3] > 128; bm = base[:, :, 3] > 128
    Y, X = np.mgrid[0:T, 0:T]
    larg = [(np.ptp(np.nonzero(bm[y])[0]) if bm[y].any() else 999, y) for y in range(80, 170)]
    yn = min(larg)[1]                                                     # cou le plus étroit du mannequin
    c = A[:, :, :3].astype(float)
    non_peau = ~pm
    cand = op & (Y >= yn - 4) & non_peau
    tete = op & (Y < yn - 4) & non_peau
    lab, n = ndimage.label(cand | tete, structure=np.ones((3, 3)))
    m = np.isin(lab, list(set(np.unique(lab[tete])) - {0})) & cand
    m &= ndimage.binary_dilation(est_peau(base[:, :, :3]) & bm, iterations=3)          # devant le corps nu du mannequin
    bc = base[:, :, :3].astype(int); gr = bm & (bc.max(2) - bc.min(2) < 20) & (bc.sum(2) > 300) & (bc.sum(2) < 640) & (Y > 180)   # pagne gris du mannequin (pas les yeux)
    rows = np.nonzero(gr.sum(1) >= 25)[0]; yl = rows.min() if len(rows) else 300            # première ligne vraiment couverte par le pagne
    m &= (Y < yl - 3) & (abs(X - 256) < 80)                                # torse seulement (ni poignets, ni pagne)
    # seules les masses comptent : ouverture (retire les traits de 1 à 4 px), puis bords rendus
    m &= ~(op & ~ndimage.binary_erosion(op, iterations=7))                 # jamais le contour extérieur du personnage
    o = ndimage.binary_opening(m, structure=np.ones((3, 3)), iterations=3)
    m = m & ndimage.binary_dilation(o, structure=np.ones((3, 3)), iterations=3)
    lab, n = ndimage.label(m)
    if n:
        sz = ndimage.sum(m, lab, range(1, n + 1)); cx = ndimage.center_of_mass(m, lab, range(1, n + 1))
        m = np.isin(lab, [k + 1 for k, (z, cc) in enumerate(zip(sz, cx)) if z >= 80 and (z >= 300 or abs(cc[1] - 256) < 40)])   # petits bouts isolés sur les côtés : retirés
    out = np.zeros_like(A); out[m] = A[m]
    return out

def couche_tete(A, base, pm, dv):
    """tête à coller sur un corps armuré entier : tout ce qui est au-dessus du cou, la barbe et les tresses (couche devant),
    et les cheveux longs qui pendent hors du corps, reliés à la tête"""
    op = A[:, :, 3] > 0; bm = base[:, :, 3] > 128
    Y, X = np.mgrid[0:T, 0:T]
    larg = [(np.ptp(np.nonzero(bm[y])[0]) if bm[y].any() else 999, y) for y in range(80, 170)]
    yn = min(larg)[1]
    # ligne des épaules du mannequin : première ligne sous le cou où il s'élargit nettement
    wn = min(larg)[0]; ys = next((y for y in range(yn, yn + 60) if np.ptp(np.nonzero(bm[y])[0]) > wn + 40), yn + 20)
    tete = op & (Y < yn + 2)
    # cou du personnage jusqu'aux épaules (même corps que l'armure : il tombe pile), et le menton/la mâchoire qui descend plus bas
    col = op & (Y >= yn + 2) & (Y < ys + 3) & (abs(X - 256) <= wn // 2 + 4)
    dif = ndimage.uniform_filter(np.abs(A[:, :, :3].astype(float) - base[:, :, :3].astype(float)).sum(2), 5)
    mach = op & (Y >= yn + 2) & (Y < ys + 12) & (abs(X - 256) < wn // 2 + 40) & (dif > 70)
    lab0, n0 = ndimage.label(tete | col | mach, structure=np.ones((3, 3)))
    tete = tete | ((col | mach) & np.isin(lab0, list(set(np.unique(lab0[tete])) - {0})))
    tete = ndimage.binary_fill_holes(tete) & op
    # cheveux qui descendent sous le cou (devant ou derrière les épaules) : non-peau, reliés à la tête, en masses
    # (le moteur ne les dessine que là où l'armure laisse voir la peau ou le fond : jamais par-dessus une pièce d'armure)
    pagne = (A[:, :, :3].max(2).astype(int) - A[:, :, :3].min(2) < 18) & (A[:, :, :3].sum(2) > 300) & (Y > 200)
    dehors = op & (Y >= yn + 2) & (Y < 330) & ~pm & ~pagne & ~ndimage.binary_dilation(pm & (Y >= yn + 2), iterations=4)   # pas le contour des mains et des bras
    lab, n = ndimage.label(tete | dehors, structure=np.ones((3, 3)))
    dehors &= np.isin(lab, list(set(np.unique(lab[tete])) - {0}))
    o = ndimage.binary_opening(dehors, iterations=2); dehors &= ndimage.binary_dilation(o, iterations=2)
    m = (tete | dehors) & ~(dv[:, :, 3] > 0)          # la barbe/les tresses restent dans la couche devant, dessinée en dernier
    out = np.zeros_like(A); out[m] = A[m]
    # la peau du cou s'efface en fondu de (cou - 6) à (cou + 8) : le cou du corps armuré prend le relais sans ligne de coupe
    y0, y1 = yn - 6, yn + 8
    f = np.clip((y1 - Y) / float(y1 - y0), 0, 1)
    zone = pm & (Y >= y0) & (abs(X - 256) <= wn // 2 + 6) & ~mach
    out[:, :, 3] = np.where(zone, (out[:, :, 3] * f).astype(np.uint8), out[:, :, 3])
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('planche'); ap.add_argument('corps', choices=['homme', 'femme', 'nain', 'naine']); ap.add_argument('noms')
    ap.add_argument('--out', default=os.path.join(ICI, '..', '..', 'img', 'sprites'))
    a = ap.parse_args(); noms = a.noms.split(',')
    base = np.array(Image.open(os.path.join(a.out, 'corps', 'mannequin-' + a.corps + '.png')).convert('RGBA'))
    os.makedirs(os.path.join(a.out, 'personnages'), exist_ok=True)
    vignettes = []
    for nm, c in zip(noms, cases(a.planche)):
        o, rec = recaler(vers_canevas(c), base); A = rgba(o); pm = masque_peau(A, base)
        Image.fromarray(A).save(os.path.join(a.out, 'personnages', nm + '.png'), optimize=True)
        Image.fromarray((pm * 255).astype(np.uint8)).convert('1').save(os.path.join(a.out, 'personnages', nm + '-peau.png'), optimize=True)
        dv = couche_devant(A, base, pm); fdv = os.path.join(a.out, 'personnages', nm + '-devant.png')
        if (dv[:, :, 3] > 0).sum() >= 80: Image.fromarray(dv).save(fdv, optimize=True)
        elif os.path.exists(fdv): os.remove(fdv)
        tt = couche_tete(A, base, pm, dv if (dv[:, :, 3] > 0).sum() >= 80 else np.zeros_like(dv))
        Image.fromarray(tt).save(os.path.join(a.out, 'personnages', nm + '-tete.png'), optimize=True)
        bm = base[:, :, 3] > 128; xor = int(((A[:, :, 3] > 128)[150:500] ^ bm[150:500]).sum())
        print(nm, 'recalage', rec, 'écart corps', xor)
        bg = Image.new('RGBA', (T, T), (240, 240, 240, 255)); bg.alpha_composite(Image.fromarray(A))
        v = np.array(bg); e = bm & ~ndimage.binary_erosion(bm); v[e] = (0, 200, 255, 255)
        m = np.array(bg); m[pm] = (m[pm] * 0.4 + np.array([255, 0, 170, 255]) * 0.6).astype(np.uint8)
        dm = dv[:, :, 3] > 0; m[dm] = (m[dm] * 0.3 + np.array([0, 220, 120, 255]) * 0.7).astype(np.uint8)
        vignettes.append((Image.fromarray(v).convert('RGB').crop((80, 0, 432, 512)), Image.fromarray(m).convert('RGB').crop((80, 0, 432, 512))))
    s = Image.new('RGB', (len(vignettes) * 362, 1034), 'white')
    for i, (v, m) in enumerate(vignettes): s.paste(v, (i * 362, 0)); s.paste(m, (i * 362, 522))
    s.save('controle-planche.png')
    print('contrôle : controle-planche.png (haut : contour du mannequin en cyan ; bas : peau en rose, couche devant en vert)')

if __name__ == '__main__': main()
