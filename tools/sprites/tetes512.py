#!/usr/bin/env python3
"""Rose des Vents : têtes isolées ChatGPT (planche + calque de peau magenta) -> couches <nom>-tete.png et <nom>-tete-peau.png.

    python3 tetes512.py <planche-tetes.png> <calque-magenta.png> <homme|femme> nom1,nom2,nom3,nom4 "x,y,x,y;..."

ChatGPT dessine chaque tête sur le gabarit de la tête chauve, mais pas toujours à la bonne taille. On cale donc chaque tête
sur le gabarit par les YEUX : le centre des deux yeux (repère donné à ±8 px, affiné sur l'iris) est posé sur les yeux de la
tête chauve, avec la mise à l'échelle qui va avec. Le calque magenta (même dessin, peau en magenta) subit le même calage
et donne le masque de peau exact de la tête (recoloration par race dans le moteur).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planche512 import *

ICI = os.path.dirname(os.path.abspath(__file__)); SPR = os.path.join(ICI, '..', '..', 'img', 'sprites')
# yeux de la tête chauve du mannequin (centres des iris) : la tête du nain est celle de l'homme, celle de la naine celle de la femme
YEUX = {'homme': ((235.1, 68.9), (274.4, 69.0)), 'femme': ((234.5, 78.3), (276.1, 78.0))}

def croix_seules(a):
    """croix magenta seulement (pas la peau magenta d'un calque) : petite, carrée, à moitié vide"""
    mag = (a[:, :, 0] > 200) & (a[:, :, 1] < 90) & (a[:, :, 2] > 200); lab, n = ndimage.label(mag); c = []
    for sl, k in zip(ndimage.find_objects(lab), range(1, n + 1)):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start; z = (lab[sl] == k).sum()
        if 15 <= h <= 70 and 15 <= w <= 70 and 0.25 < z / (h * w) < 0.65 and abs(h - w) < 12:
            cy, cx = ndimage.center_of_mass(lab[sl] == k); c.append((sl[1].start + cx, sl[0].start + cy))
    return c

def grille(path):
    """les 16 croix donnent 4 colonnes et 4 rangées (ChatGPT ne coupe pas toujours la planche aux quarts)"""
    c = croix_seules(np.array(Image.open(path).convert('RGB')).astype(int))
    def groupes(v):
        v = sorted(v); cut = sorted(sorted(range(1, len(v)), key=lambda i: v[i] - v[i - 1])[-3:]); out = []; p = 0
        for q in cut + [len(v)]: out.append(float(np.mean(v[p:q]))); p = q
        return out
    return groupes([p[0] for p in c]), groupes([p[1] for p in c])

def cellules(path, g, garder_magenta=False):
    im = Image.open(path).convert('RGB'); gx, gy = g; res = []
    for j in range(2):
        for i in range(2):
            x0, x1 = gx[2 * i], gx[2 * i + 1]; y0, y1 = gy[2 * j], gy[2 * j + 1]
            sx = (TC[1] - TC[0]) / (x1 - x0); sy = (TC[1] - TC[0]) / (y1 - y0)
            o = np.array(im.transform((T, T), Image.AFFINE, (1 / sx, 0, x0 - TC[0] / sx, 0, 1 / sy, y0 - TC[0] / sy), resample=Image.BICUBIC, fillcolor=(255, 255, 255))).astype(int)
            if not garder_magenta: o[(o[:, :, 0] > 215) & (o[:, :, 2] > 215) & (o[:, :, 1] < 70)] = 255
            for (cx, cy) in ((26, 26), (486, 26), (26, 486), (486, 486)): o[cy - 18:cy + 19, cx - 18:cx + 19] = 255
            o[:12] = 255; o[-12:] = 255; o[:, :12] = 255; o[:, -12:] = 255
            bas = o[440:, 40:220]; bas[bas.min(2) > 150] = 255                     # « AI-generated content »
            res.append(o)
    return res

def calque_aligne(o, q):
    """le calque reprend la grille de la planche ; recalage fin (1-2 px) sur les traits noirs"""
    d0 = o.sum(2) < 200; d1 = q.sum(2) < 200; best = (-1, 0, 0)
    for dy in range(-10, 11):
        for dx in range(-10, 11):
            v = (np.roll(np.roll(d1, dy, 0), dx, 1) & d0).sum()
            if v > best[0]: best = (v, dx, dy)
    q = np.roll(np.roll(q, best[2], 0), best[1], 1)
    return (q[:, :, 0] > 170) & (q[:, :, 2] > 170) & (q[:, :, 1] < 120)

def iris(o, p):
    x, y = int(round(p[0])), int(round(p[1])); win = o[y - 8:y + 9, x - 8:x + 9].sum(2) < 260; ys, xs = np.nonzero(win)
    return (x - 8 + xs.mean(), y - 8 + ys.mean()) if len(ys) >= 4 else (x, y)

def caler(o, mg, yeux, sexe):
    l, r = iris(o, yeux[0]), iris(o, yeux[1]); gl, gr = YEUX[sexe]
    s = np.hypot(gr[0] - gl[0], gr[1] - gl[1]) / np.hypot(r[0] - l[0], r[1] - l[1])
    mx, my = (l[0] + r[0]) / 2, (l[1] + r[1]) / 2; gx, gy = (gl[0] + gr[0]) / 2, (gl[1] + gr[1]) / 2
    M = (1 / s, 0, mx - gx / s, 0, 1 / s, my - gy / s)
    A = rgba(np.array(Image.fromarray(o.astype(np.uint8)).transform((T, T), Image.AFFINE, M, resample=Image.BICUBIC, fillcolor=(255, 255, 255))).astype(int))
    pm = np.array(Image.fromarray((mg * 255).astype(np.uint8)).transform((T, T), Image.AFFINE, M, resample=Image.BILINEAR)) > 127
    pm = ndimage.binary_opening(pm) & (A[:, :, 3] > 128)
    # garder seulement la tête (la plus grande pièce) : poussières et restes de croix partent
    lb, n = ndimage.label(A[:, :, 3] > 0, structure=np.ones((3, 3)))
    if n > 1:
        sz = ndimage.sum(A[:, :, 3] > 0, lb, range(1, n + 1)); keep = lb == (1 + int(np.argmax(sz))); A[~keep] = 0; pm &= keep
    return A, pm, round(float(s), 3)

if __name__ == '__main__':
    pl, cq, sexe, noms, yx = sys.argv[1:6]
    noms = noms.split(','); Y = [tuple(map(float, t.split(','))) for t in yx.split(';')]
    g = grille(pl); cs = cellules(pl, g); cm = cellules(cq, g, garder_magenta=True)
    for k, nom in enumerate(noms):
        mg = calque_aligne(cs[k], cm[k]); A, pm, s = caler(cs[k], mg, ((Y[k][0], Y[k][1]), (Y[k][2], Y[k][3])), sexe)
        Image.fromarray(A).save(os.path.join(SPR, 'personnages', nom + '-tete.png'), optimize=True)
        Image.fromarray((pm * 255).astype(np.uint8)).convert('1').save(os.path.join(SPR, 'personnages', nom + '-tete-peau.png'), optimize=True)
        print(nom, 'échelle', s, 'peau', int(pm.sum()))
