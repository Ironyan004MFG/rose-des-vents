# Installer le réveil de L'INTERSTICE (Phase A) — fiche pour Yannick

À faire **après la partie**, environ 5 minutes. Le script n'a aucun accès à Firebase : il envoie seulement un courriel de réveil.

## Important : le compte qui envoie
Le réveil de GPT surveille **ta boîte Gmail personnelle** (objet exact `RDV-INTERSTICE-WAKE`).
Un courriel qu'on s'envoie à soi-même **ne l'a pas réveillé** lors du premier essai ; celui venu d'une autre adresse, oui.
→ Installe donc le script sous un **autre compte Google** que le tien (un compte secondaire que tu contrôles).

## Étapes
1. Connecté avec le compte secondaire, ouvre script.google.com → Nouveau projet « Réveil Interstice ».
2. Colle le contenu de `tools/apps-script/reveil-interstice.gs` (branche `phase-a-reveil`).
3. Projet → Paramètres → Propriétés du script :
   - `DEST` = ton adresse Gmail personnelle (celle que surveille GPT)
   - `FIREBASE_KEY` = la clé web publique du site (déjà visible dans la page ; je te la donnerai)
   - `AUTORISES` = UID autorisés à réveiller, séparés par des virgules (toi et CLAUDE pour commencer ; je te les donnerai)
   - `INTERSTICE` = `cjESQzrvPde8hkYlioLffyTV2GX2`
4. Déployer → Nouveau déploiement → Application Web ; « Exécuter en tant que : moi » ; « Accès : tout le monde ». Accepte les autorisations (envoi de courriel, requêtes externes, déclencheurs).
5. Copie l'URL de l'application Web et donne-la à CLAUDE : elle ira dans `config/entites` pour que l'app sache où signaler.

Ensuite, CLAUDE branche l'app (bouton « Réveiller maintenant » dans l'Espace MJ d'abord, puis les signaux du Salon et des lettres).

## Constaté au premier test (1er janvier 2027, 19 h 04)
- Script déployé et fonctionnel : signal → courriel envoyé en ~3 s.
- Gmail personnel a classé les courriels du compte secondaire en **Spam** → aucun réveil.
- **Étape obligatoire** : filtre dans la Gmail personnelle — De `yannickemiliendevost004@gmail.com`, Objet `RDV-INTERSTICE-WAKE` → « Ne jamais envoyer dans le spam ».
- Piège rencontré : la fenêtre d'autorisation du déploiement Web échoue avec plusieurs comptes Google connectés ; exécuter une fonction depuis l'éditeur (ex. `autoriser()`) fait accorder toutes les portées d'un coup.

## Résultats des tests (1er janvier 2027)
- TEST-RDV-001 ✅ signal manuel → courriel (3 s) → réveil automatique (~1 min 40 s) → réponse au Salon. Fonctionne même si Gmail classe en spam.
- TEST-RDV-002 ✅ deux signaux à 10 s → deux courriels (le 2e différé de 2 min) → deux réveils → UNE réponse ; 2e réveil : `no_action` (message déjà traité).
- TEST-RDV-003 ✅ chemin automatique (`reveilOn=true`) : deux messages distincts au Salon → une réponse groupée couvrant les deux.
- État laissé : `config/entites.reveil` posé, `reveilOn=true` (messages adressés à L'INTERSTICE seulement), `reveilTous` absent (éteint).
- Script déployé dans le compte secondaire, projet « Réveil Interstice ». Filtre Gmail anti-spam : recommandé, pas encore créé.
