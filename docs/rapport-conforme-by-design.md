# Musée 2046 — Conforme by design

> Livrable du défi « Conforme by design » (4 pages maximum une fois exporté en PDF).
> Remplacer chaque `[À COMPLÉTER]` avant l'export. Les mêmes valeurs se règlent
> par variables d'environnement (voir `musee/config.py`) et apparaissent alors
> automatiquement dans les mentions légales du site.

## 1. Accès

| | |
|---|---|
| URL du site | `[À COMPLÉTER : https://…]` |
| Statistiques (accès lecture, public) | `[URL]/statistiques` (aussi en terminal : `curl -sL [URL]/statistiques`) |
| Page à visiter pour le test du jury | `[URL]/oeuvre/philae` : la visite apparaît dans « Dernières visites » avec son heure |
| Mentions légales / confidentialité | `[URL]/mentions-legales` · `[URL]/confidentialite` |
| Code source | `[À COMPLÉTER : lien du dépôt]` |

## 2. Registre des activités de traitement (RGPD art. 30)

Responsable de traitement : `[À COMPLÉTER : équipe]` — contact `[À COMPLÉTER]`. Pas de DPO (non obligatoire).

| | Traitement 1 : Comptes « Ami·e du Musée » | Traitement 2 : Administration du site |
|---|---|---|
| Finalité | Examiner les demandes de compte, gérer le compte, sa prise en main et sa fermeture | Authentifier les administrateurs qui valident les demandes |
| Base légale (art. 6) | 6.1.b : mesures demandées par la personne (demande de compte) | 6.1.f : intérêt légitime (sécuriser l'administration) |
| Personnes concernées | Demandeurs et titulaires de compte | Membres de l'équipe |
| Données | Pseudonyme, motif (facultatif, libre), salle favorite, statut et historique horodaté, messages de la boîte de réception du site, identifiant de compte, jeton secret du lien personnel, choix de fermeture | Jeton de session aléatoire (cookie `admin_session`, en mémoire serveur) |
| Données NON collectées | Nom réel, e-mail, téléphone, IP, mot de passe | Identité, IP |
| Destinataires | Équipe (rôle administrateur) ; sous-traitant : hébergeur `[À COMPLÉTER : nom, pays]` | Aucun |
| Transferts hors UE | Aucun par l'application ; dépend de l'hébergeur `[À COMPLÉTER]` | Aucun |
| Durées | Demande refusée : 30 j. Compte : jusqu'à fermeture, puis 30 j (standard) ou 365 j (longue, au choix de la personne), puis suppression automatique | Fin de session navigateur, 8 h maximum ; perdu au redémarrage |
| Sécurité | Jeton aléatoire 144 bits, HTTPS chez l'hébergeur, CSP stricte, pas d'IP dans les journaux de l'application, fichier de données non servi | Comparaison à temps constant, cookie HttpOnly + SameSite=Strict (+ Secure en HTTPS), délai après échec |
| Droits | Accès + portabilité : export JSON depuis l'espace ; effacement : fermeture programmée ou demande au contact ; rectification : contact | Contact |

**Hors registre (aucune donnée personnelle), décrits par transparence :**
mesure d'audience (compteurs anonymes, voir §3), réponses au quiz et coups de
cœur (compteurs anonymes sans aucun lien avec une personne).

## 3. Mesure d'audience : exemptée, et pourquoi

**Choix : compteur maison, côté serveur** (`musee/stats.py`), statistiques publiques.

Pour chaque page vue, le serveur incrémente des compteurs (jour, page, type de
client « web » ou « terminal ») et ajoute une ligne `heure, page, type` au
journal des dernières visites, effacée après 24 h. Les chemins contenant un lien
personnel sont remplacés par `/compte/[lien personnel]`.

**Rien n'est lu ni écrit sur le terminal de l'internaute** (ni cookie, ni
stockage local, ni empreinte) : l'article 82 de la loi Informatique et Libertés,
qui encadre l'accès au terminal, ne s'applique pas. **Aucune donnée
personnelle** n'est collectée (ni IP, ni User-Agent, ni référent, ni
identifiant) : il n'y a ni réidentification possible ni suivi entre pages ou
entre sites. Nous respectons en outre les conditions d'exemption de la CNIL :
finalité strictement limitée à la mesure d'audience du site, données agrégées,
pas de recoupement, pas de transmission à des tiers, compteurs conservés 13 mois
maximum (purge au démarrage). **Aucune bannière de consentement n'est donc
nécessaire, et aucune n'est affichée.**

**Preuves**
- Code : `musee/stats.py` (ce qui est enregistré), `app.py` → `log_message`
  (journaux sans IP).
- En-têtes de réponse : aucun `Set-Cookie` pour un visiteur
  (`curl -sI [URL]/` le montre) ; le seul cookie est posé après connexion admin.
- Content-Security-Policy `default-src 'self'` : le navigateur refuserait
  toute ressource tierce.
- Test jury : visiter `[URL]/oeuvre/philae`, puis ouvrir `[URL]/statistiques` :
  la ligne `HH:MM:SS /oeuvre/philae web` apparaît.

## 4. Partage : sans pistage

**Choix : liens de partage simples** vers Bluesky, LinkedIn et Facebook, plus
Mastodon (la personne indique son instance, le navigateur ouvre
`https://<instance>/share`) et un bouton « Copier le lien ». Aucun script,
iframe, image ou police des réseaux n'est chargé : aucune donnée ne part vers
un réseau tant que la personne ne clique pas, et ces liens ne nécessitent donc
aucun consentement. Attributs `rel="noopener noreferrer nofollow"` et en-tête
`Referrer-Policy: no-referrer`.

## 5. Privacy by design : autres choix

- **Pas d'e-mail** pour les comptes : le lien personnel remplace identifiant et
  mot de passe, et la boîte de réception du site remplace l'envoi d'e-mails.
  Moins de données, pas de sous-traitant d'envoi d'e-mails.
- **Pseudonyme** plutôt que nom réel ; motif facultatif, limité à 300 caractères.
- **Effacement automatique** : planificateur toutes les 30 s (`musee/accounts.py`).
- **Portabilité** : export JSON en un clic.
- **Polices système, SVG inline** : aucune ressource externe (pas de Google Fonts).
- **Documents générés depuis une source unique** (`musee/legal.py`) : la page web
  et la version terminal affichent le même texte que ce rapport.

## 6. Points à vérifier avant mise en ligne

- [ ] Renseigner éditeur, directeur de publication, hébergeur (variables d'environnement).
- [ ] Vérifier la localisation des serveurs de l'hébergeur et sa politique de journaux.
- [ ] Changer `ADMIN_PASSWORD`.
- [ ] Servir le site en HTTPS (`BASE_URL=https://…`).
