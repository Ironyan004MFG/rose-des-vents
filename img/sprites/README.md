# Sprites d'arène : format des pièces

Le Sprite Lab (`sprite-lab.html`) assemble les adversaires de l'arène à partir de pièces. Ce document est le contrat entre la direction artistique (les rendus) et le moteur (`img/sprites/moteur.js`).

## Deux familles de sprites

- **Joueurs** : un sprite perso par aventurier, vu de dos en buste, affiché tel quel (fond retiré). Pas de découpage.
- **Adversaires** : vus de face en pied, assemblés par le moteur à partir de pièces. Ce document les concerne.

## La grille

- 64 × 64 vrais pixels par sprite, affichés agrandis sans lissage.
- Une **morphologie** = un mannequin (`bases/<morpho>.png`). Toutes les pièces d'une morphologie sont dessinées sur ce mannequin, au pixel près.
- Morphologies actuelles : `humain`. Prévues : `nain` (petit, large, trapu ; mannequin à part, tenues à part).
- Deux poses par morphologie : `repos` (`bases/humain.png`, bras le long du corps) et `garde` (`bases/humain-garde.png`, bras armé plié, poing à hauteur de poitrine). Une arme déclare sa pose dans `manifest.json` ; ses couches et celles des tenues portées avec elle sont dessinées sur le mannequin de cette pose (clé `humain/garde`).

## Les pièces (PNG RGBA 64 × 64)

| Pièce | Dossier | Contenu |
|---|---|---|
| Mannequin | `bases/` | le corps nu de la morphologie, peau neutre, pagne gris |
| Tête de race | `tetes/` | la tête entière (remplace celle du mannequin) |
| Tenue | `tenues/<tenue>-<morpho>.png` | vêtements et armure, sans peau |
| Arme | `armes/<arme>-<morpho>.png` | l'arme et la main qui la tient |

- Alpha 255 = pixel ; **alpha 1 = efface le mannequin dessous** ; alpha 0 = rien.
- Ordre d'assemblage : mannequin → tête → tenue → arme (la main passe devant la tenue).
- La peau (mannequin, tête, main de l'arme) est recolorée selon la race. La tenue ne l'est jamais : éviter le cuir de la même teinte que la peau.
- **Une arme se tient dans la main du mannequin, sans bouger le bras.**

## Produire une pièce

1. Dans une nouvelle conversation ChatGPT, joindre le mannequin officiel de la morphologie (avec ses 4 croix magenta) et demander UNE seule pièce, sans rien changer d'autre (même cadrage, croix et fond blanc gardés).
2. Extraire la pièce (déterministe, aucune IA) :

```
python3 tools/sprites/sprites.py extraire --type tenue rendu.png img/sprites/tenues/<tenue>-humain.png
python3 tools/sprites/sprites.py extraire --type tete  rendu.png img/sprites/tetes/<race>.png
python3 tools/sprites/sprites.py extraire --type arme  rendu.png img/sprites/armes/<arme>-humain.png
```

3. Déclarer la pièce dans `manifest.json` et vérifier dans le Sprite Lab (contrôles automatiques, toutes les combinaisons).
