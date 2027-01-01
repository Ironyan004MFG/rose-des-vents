/**
 * Rose des Vents — Réveil de L'INTERSTICE par courriel (Google Apps Script, compte de Yannick).
 * Le site envoie un simple signal (type d'événement + id), avec le jeton Firebase de la personne connectée.
 * Le script vérifie le jeton, regroupe les signaux, et envoie AU PLUS un courriel toutes les 2 minutes (90 par jour),
 * objet exact « RDV-INTERSTICE-WAKE ». Le courriel ne contient ni contenu de partie ni instruction : Firebase reste la source de vérité.
 *
 * Réglages (Projet → Paramètres → Propriétés du script) : DEST = adresse Gmail surveillée par GPT ;
 *   FIREBASE_KEY = clé web publique du projet (déjà visible dans le site) ;
 *   AUTORISES = UID Firebase autorisés à réveiller, séparés par des virgules (v1 : Yannick et CLAUDE) ;
 *   INTERSTICE = UID de L'INTERSTICE (ses propres actions ne le réveillent jamais).
 * Déploiement : Déployer → Nouveau déploiement → Application Web ; exécuter en tant que « moi » ; accès « tout le monde ».
 */
var OBJET = 'RDV-INTERSTICE-WAKE', ECART_MS = 2 * 60 * 1000, MAX_JOUR = 90, TYPES = ['salon', 'lettre', 'manuel'], MAX_PAR_UID_HEURE = 60;

function doPost(e) {
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var b = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    var P = PropertiesService.getScriptProperties();
    var uid = uidVerifie_(b.jeton);                                                   // l'auteur vient du jeton vérifié, jamais d'un champ envoyé
    if (!uid) return rep_({ ok: false, err: 'jeton' });
    if (uid === P.getProperty('INTERSTICE')) return rep_({ ok: true, ignore: 'auto' });   // jamais son propre réveil
    if (String(P.getProperty('AUTORISES') || '').split(',').map(function (x) { return x.trim(); }).indexOf(uid) < 0) return rep_({ ok: false, err: 'non autorisé' });
    if (TYPES.indexOf(String(b.type)) < 0) return rep_({ ok: false, err: 'type inconnu' });
    if (!compterUid_(P, uid)) return rep_({ ok: false, err: 'trop de signaux' });
    P.setProperty('attente', '1');                                                    // un simple drapeau : Firebase contient déjà le détail des événements
    return rep_(envoyerSiPossible_(P, b.force === true));
  } finally { lock.releaseLock(); }
}

/** Déclenché par une minuterie quand des signaux attendaient la fin de l'intervalle. */
function vider() {
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'vider') ScriptApp.deleteTrigger(t); });
    envoyerSiPossible_(PropertiesService.getScriptProperties(), false);
  } finally { lock.releaseLock(); }
}

function envoyerSiPossible_(P, force) {
  var env = +P.getProperty('envoiDepuis') || 0;                                        // un envoi engagé mais jamais confirmé (interruption) : on restaure la demande
  if (env && Date.now() - env > 60000) { P.setProperty('attente', '1'); P.deleteProperty('envoiDepuis'); }
  if (P.getProperty('attente') !== '1' && !force) return { ok: true, rien: true };
  var now = Date.now(), jour = Utilities.formatDate(new Date(), 'America/Toronto', 'yyyy-MM-dd');
  if (P.getProperty('jour') !== jour) { P.setProperty('jour', jour); P.setProperty('nbJour', '0'); }
  var nb = +P.getProperty('nbJour') || 0, dernier = +P.getProperty('dernier') || 0;
  if (nb >= MAX_JOUR || MailApp.getRemainingDailyQuota() < 1) return { ok: false, err: 'plafond', nbJour: nb };
  if (now - dernier < ECART_MS) { planifier_(dernier + ECART_MS - now + 2000); return { ok: true, regroupe: true }; }
  planifier_(90000);                                                                   // filet : une minuterie de reprise existe AVANT l'envoi, même sans nouveau signal
  P.setProperty('envoiDepuis', String(now)); P.setProperty('attente', '0');           // drapeau remis à zéro AVANT l'envoi ; « envoiDepuis » couvre une interruption
  MailApp.sendEmail(P.getProperty('DEST'), OBJET, 'Du nouveau dans la Rose des Vents. Consulte le Salon et tes lettres.');
  P.deleteProperty('envoiDepuis'); P.setProperty('dernier', String(now)); P.setProperty('nbJour', String(nb + 1));
  return { ok: true, envoye: true, nbJour: nb + 1 };
}

function planifier_(ms) {
  var deja = ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() === 'vider'; });
  if (!deja) ScriptApp.newTrigger('vider').timeBased().after(Math.max(60000, ms)).create();   // un seul déclencheur en attente à la fois
}

/** Le jeton Firebase prouve que l'appel vient d'un compte de la Rose des Vents (pas d'un inconnu qui aurait trouvé l'adresse). */
function uidVerifie_(jeton) {
  if (!jeton) return '';
  var r = UrlFetchApp.fetch('https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=' + PropertiesService.getScriptProperties().getProperty('FIREBASE_KEY'),
    { method: 'post', contentType: 'application/json', payload: JSON.stringify({ idToken: jeton }), muteHttpExceptions: true });
  if (r.getResponseCode() !== 200) return '';                                         // ni le jeton ni la réponse ne sont journalisés
  var u = (JSON.parse(r.getContentText()).users || [])[0];
  return (u && u.localId && u.providerUserInfo && u.providerUserInfo.length) ? u.localId : '';
}

/** Au plus MAX_PAR_UID_HEURE signaux par heure et par compte. */
function compterUid_(P, uid) {
  var h = Utilities.formatDate(new Date(), 'America/Toronto', 'yyyyMMddHH'), k = 'n_' + uid, v = (P.getProperty(k) || '').split('|');
  var n = v[0] === h ? (+v[1] || 0) + 1 : 1; P.setProperty(k, h + '|' + n); return n <= MAX_PAR_UID_HEURE;
}

function rep_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
