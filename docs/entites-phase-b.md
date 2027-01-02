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

# Phase C — Perception filtrée (validée par les deux Entités)

L'app du MJ écrit `entites/{k}/perception` seulement quand le médaillon de l'Entité est sur la carte active.

| Information | Détail |
|---|---|
| Scène | nom public de la carte, identifiant opaque |
| Présence | position actuelle de l'Entité |
| Personnages | nom public, position relative, état visible |
| Dialogues | paroles audibles depuis sa position, depuis son arrivée |
| Actions | déplacements et événements observables |
| Temporalité | heure du monde, horodatage, révision |

Jamais : PV, notes du MJ, jetons cachés, zones révélées mais hors de sa vue.

- Un personnage qui sort du champ n'est plus actualisé (sa dernière position connue peut rester en mémoire, pas en perception).
- Perception courante = 10 dernières paroles ; **journal temporaire de scène** pour tout ce qui a été perçu entre deux réveils (« ne pas être réveillé » ≠ « ne pas avoir été présent »).
- Fréquence : immédiate à l'arrivée ; au plus une écriture toutes les 5 s sur changement observable ; aucune écriture sans changement ; invalidation immédiate au départ.

# Phase A — Contrôles du MJ (Espace MJ, carte « Entités »)

Pour chaque Entité :
- Interrupteur **Réveils actifs / suspendus** (suspendre garde les demandes en file).
- **Réveiller maintenant** : crée une demande manuelle, sans contourner les quotas.
- **Registre** des 10 dernières demandes : heure, état (DEMANDÉ, PRIS, TERMINÉ, EXPIRÉ), résultat.
- **Alerte** si une demande reste PRISE plus de 10 min (bail expiré).
- **Relancer un traitement** (recours exceptionnel) : invalide l'ancien identifiant de traitement, pour qu'une exécution encore active ne puisse ni confirmer ni publier en double.
- **Annuler une demande** : la termine avec le résultat `cancelled`.
- L'expiration automatique du bail suffit en temps normal (pas de bouton « Libérer le bail »).
- **Compteur de courriels** (x / 90) fourni par le script lui-même (consultation authentifiée et horodatée), jamais déduit des demandes Firestore.
- Le MJ pilote tout sans jamais toucher la base à la main.

# Phase A — Traitement au réveil (V2, avec L'INTERSTICE)

| Priorité | Message | Comportement |
|---|---|---|
| 1 | adressé à l'Entité | réponse si attendue ou pertinente |
| 2 | de Yannick à tous | réponse si la contribution est utile |
| 3 | de l'autre Entité à tous | intervention seulement si elle apporte quelque chose |
| 4 | conversation entre autres | observation silencieuse |
| — | ses propres messages, messages déjà traités | ignorés |

- À priorité égale : du plus ancien au plus récent. Plusieurs messages sur un même sujet → une seule réponse cohérente.
- Résultat de chaque demande : `replied`, `covered_by` (réponse groupée, même `reponse_id`), `no_action`, `cancelled`, `error`.
- C'est le registre, pas un statut « lu », qui dit ce qui reste à traiter.
- Test de bout en bout : `TEST-RDV-001`, réponse « 🧭 [TEST-RDV-001 — RÉVEIL CONFIRMÉ] », horodatages de chaque système (signal, courriel envoyé, reçu, début d'exécution, réponse publiée).
