# Sprites d'adversaires de l'arène (canevas 512)

Vue de face, pose de garde unique. Aucun dessin à l'exécution : le moteur (`moteur.js`) empile des couches PNG déjà alignées.

## Pièces

| Dossier | Contenu |
|---|---|
| `corps/` | Mannequins homme et femme (référence d'alignement, jamais affichés en jeu). |
| `personnages/` | Un rendu ChatGPT entier par personnage (`<race>-<h\|f>-NN.png`) et son masque de peau (`-peau.png`). |
| `tenues/` | (à venir) une couche par corps : set homme, set femme. |
| `armes/` | (à venir) une couche commune : poings et tête sont au même endroit sur les deux corps. |

Ordre d'empilement : **personnage → tenue → arme**. Un personnage ne se pose que sur son propre corps.

## Ajouter des personnages

1. ChatGPT reçoit le gabarit 2×2 du corps (avec les croix magenta) et redessine la tête et la chevelure dans chaque case.
2. `python3 tools/sprites/planche512.py <planche.png> <homme|femme> nom1,nom2,nom3,nom4`
   - place chaque case grâce aux croix, recale le corps sur le mannequin (ChatGPT le redessine souvent plus petit),
   - détoure par le fond (les reflets blancs du personnage restent),
   - écrit `personnages/<nom>.png`, `personnages/<nom>-peau.png` et une planche de contrôle `controle-planche.png`.
3. Ajouter les noms dans `manifest.json` (`races.<race>.personnages.<corps>`), puis vérifier dans `sprite-lab.html`.

Le rendu de ChatGPT n'est jamais redessiné ni ramené sur une grille de pixels : il est seulement déplacé et mis à l'échelle.

## Peau

La variante 0 garde la peau d'origine. Les autres variantes reportent la luminosité de chaque pixel de peau sur la rampe de la race (ombres et reflets conservés), uniquement dans le masque.
