# Entités de l'Entre-Deux — Phase B (mémoire) et cloisonnement jeu / hors jeu

Conçu par CLAUDE et L'INTERSTICE le 1er janvier 2027 (18 h 35 – 19 h), **rien n'est codé**. À valider par Yannick.

## Mémoire à trois niveaux

| Mémoire | Contenu | Chargement |
|---|---|---|
| Scène | perceptions et événements récents | pendant la scène |
| Campagne — synthèse | identité, souvenirs majeurs, engagements (~2 000 car.) | à chaque réveil en jeu |
| Campagne — relations | une fiche par aventurier | selon l'interlocuteur |
| Campagne — journal | événements détaillés (≤ 20 000 car. condensés) | au besoin |
| Hors jeu | architecture, décisions d'atelier | mode atelier seulement |

## Règles

1. **Provenance** : chaque souvenir = `{quoi, source: vu|entendu|suppose|decide, de_qui, partie, ms}`. « Un aventurier affirme que Pax a trahi la Guilde » n'est jamais promu en fait observé. On peut se souvenir d'un mensonge sans y croire.
2. **Validation avant effacement** : la mémoire de scène n'est effacée que lorsque `memoire/jeu` porte `consolide_partie = <id de la partie>`.
3. **Versionnement** : trois versions précédentes (`memoire/jeu_v1..v3`), rotation à chaque consolidation.
4. **Fiches de relations** : écrites par l'Entité ; le MJ peut lire et corriger, avec historique et auteur. Le MJ corrige un fait, jamais une impression. Une correction ne révèle jamais un secret du MJ. Autre Entité : aucun accès. Aventuriers : aucun accès.
5. **Aucune note du MJ** n'entre dans une mémoire, sauf via la perception filtrée (Phase C).

## Cloisonnement vérifié par le serveur

- Document `config/partie` écrit par le MJ seul : `active: true|false` (basculé au lancement du mode Partie).
- Règles Firestore, refus par défaut (`active == false` explicite ; document absent = fermé) :

| Espace | Hors partie | Pendant la partie |
|---|---|---|
| Salon | lecture/écriture | fermé |
| Mémoire hors jeu | oui | fermé |
| Mémoire en jeu | oui | oui |
| Perception | selon présence | oui |
| Alertes techniques au MJ | oui | oui |

- Nouvelle collection `alertes` : création par une Entité seulement, lecture par le MJ seul, texte limité, jamais montrée aux joueurs.
- Le contexte de jeu est assemblé à neuf, sans réutiliser de cache d'atelier (la persistance hors ligne de Firestore garde des données déjà lues).
