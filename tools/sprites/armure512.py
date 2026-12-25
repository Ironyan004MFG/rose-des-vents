#!/usr/bin/env python3
"""Rose des Vents : armure ChatGPT -> corps armuré entier (512) pour le Sprite Lab.

    python3 armure512.py <planche.png> <nom> [homme:0,femme:2]

La planche est celle de ChatGPT : cases « portée » (mannequin qui porte l'armure). On garde le corps armuré TEL QUEL
(aucune découpe de pièces : brassards, épaulières, sandales restent exactement comme dessinés), recalé sur le mannequin.
La tête du mannequin est retirée au-dessus du cou : en jeu, la tête du personnage est collée dessus.
Sortie : img/sprites/tenues/<nom>-<corps>.png et <nom>-<corps>-peau.png (peau des bras et jambes, accordée au personnage).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planche512 import *

ICI = os.path.dirname(os.path.abspath(__file__)); SPR = os.path.join(ICI, '..', '..', 'img', 'sprites')

def cou(base):
    bm = base[:, :, 3] > 128
    return min((np.ptp(np.nonzero(bm[y])[0]) if bm[y].any() else 999, y) for y in range(80, 170))[1]

def recaler_zones(o, base):
    """recalage sur ce que l'armure ne change pas : la tête, les mains et le contour des bras, les pieds"""
    am = Image.fromarray(((rgba(o)[:, :, 3] > 128) * 255).astype(np.uint8)); bm = base[:, :, 3] > 128
    Y, X = np.mgrid[0:T, 0:T]
    yn = cou(base)
    zone = (Y < yn) | ((Y > 150) & (Y < 300) & ((X < 190) | (X > 325))) | (Y > 470)
    def score(s, dx, dy):
        M = (1 / s, 0, 256 - 256 / s - dx / s, 0, 1 / s, 256 - 256 / s - dy / s)
        sh = np.array(am.transform((T, T), Image.AFFINE, M, resample=Image.NEAREST)) > 128
        return ((sh ^ bm) & zone).sum()
    best = (1e18, 0, 0, 1.0)
    for s in np.arange(0.85, 1.21, 0.02):
        for dy in range(-40, 41, 4):
            for dx in range(-30, 31, 4):
                v = score(s, dx, dy)
                if v < best[0]: best = (v, dx, dy, s)
    _, bx, by, bs = best
    for s in np.arange(bs - 0.02, bs + 0.021, 0.005):
        for dy in range(by - 4, by + 5):
            for dx in range(bx - 4, bx + 5):
                v = score(s, dx, dy)
                if v < best[0]: best = (v, dx, dy, s)
    v, dx, dy, s = best
    im = Image.fromarray(o.astype(np.uint8))
    out = im.transform((T, T), Image.AFFINE, (1 / s, 0, 256 - 256 / s - dx / s, 0, 1 / s, 256 - 256 / s - dy / s), resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    return np.array(out).astype(int), (int(dx), int(dy), round(float(s), 3))

def peau_armure(A, base):
    """peau visible du corps armuré : la couleur de la peau du mannequin, assez claire ; le cuir (plus sombre) et le bronze (plus jaune) restent exclus"""
    op = A[:, :, 3] > 128; c = A[:, :, :3].astype(float); r, g, b = c[:, :, 0], c[:, :, 1], c[:, :, 2]
    m = op & est_peau(A[:, :, :3]) & (c.sum(2) > 220) & (b >= 0.42 * r)
    fh = ndimage.binary_fill_holes(m); tr = fh & ~m; lt, nt = ndimage.label(tr)
    for k in range(1, nt + 1):
        z = lt == k
        if z.sum() <= 25 and c[z].sum(1).mean() > 250: m |= z            # petits trous clairs (reflets) : peau
    lb, n = ndimage.label(m)
    if n:
        sz = ndimage.sum(m, lb, range(1, n + 1)); m = np.isin(lb, [k + 1 for k, z in enumerate(sz) if z >= 150])   # reflets du cuir isolés : pas de la peau
    # ombres, plis et lignes de la peau (clavicules, muscles) enfermés dans la peau : recolorés aussi
    zone = ndimage.binary_closing(m, structure=np.ones((3, 3)), iterations=3) & op
    chaud = (r > g) & (g >= b * 0.9) & (c.sum(2) > 150) & (b >= 0.38 * r)
    return m | (zone & chaud)

def corps_arme(planche, corps, case):
    base = np.array(Image.open(os.path.join(SPR, 'corps', 'mannequin-' + corps + '.png')).convert('RGBA'))
    o, rec = recaler_zones(vers_canevas(cases(planche)[case]), base); A = rgba(o)
    pm = peau_armure(A, base)
    yn = cou(base); bm = base[:, :, 3] > 128
    wn = np.ptp(np.nonzero(bm[yn])[0]); Y, X = np.mgrid[0:T, 0:T]
    garde_cou = (Y >= yn - 8) & (abs(X - 256) <= wn // 2 + 2)          # le cou reste sous le fondu de la tête
    efface = (Y < yn + 2) & ~garde_cou
    A[efface] = 0; pm[efface] = False                                   # tête du mannequin retirée
    return A, pm, rec

if __name__ == '__main__':
    pl, nom = sys.argv[1], sys.argv[2]
    spec = sys.argv[3] if len(sys.argv) > 3 else 'homme:0,femme:2'
    os.makedirs(os.path.join(SPR, 'tenues'), exist_ok=True)
    for it in spec.split(','):
        corps, case = it.split(':'); A, pm, rec = corps_arme(pl, corps, int(case))
        Image.fromarray(A).save(os.path.join(SPR, 'tenues', nom + '-' + corps + '.png'), optimize=True)
        Image.fromarray((pm * 255).astype(np.uint8)).convert('1').save(os.path.join(SPR, 'tenues', nom + '-' + corps + '-peau.png'), optimize=True)
        print(corps, 'recalage', rec)
