# Musée 2046 — Nuit de l'Info 2026

Le musée des réussites de l'Humanité, de 2006 à 2046 : des découvertes réelles
(2006-2026) et des « souvenirs du futur » (2027-2046, fiction signalée), en
4 salles thématiques, avec visite guidée, frise, quiz, expo éphémère du jour,
coups de cœur et un mini-jeu.

**Aucune dépendance** : Python 3.9+ et sa bibliothèque standard.

```powershell
python app.py
```

Puis http://localhost:8000 dans un navigateur, ou `curl.exe -sL http://localhost:8000` dans un terminal.
Admin : http://localhost:8000/admin (mot de passe `nuit2046` par défaut, à changer via `ADMIN_PASSWORD`).

## Défis couverts

| Défi | Où le trouver |
|------|---------------|
| **Sujet national** : musée des réussites | `musee/content.py`, toutes les pages |
| **Conforme by design** (RGPD) | `/mentions-legales`, `/confidentialite`, `/statistiques` (audience maison, sans cookie, publique), boutons de partage sans pistage dans le pied de page ; livrable : `docs/rapport-conforme-by-design.md` (à exporter en PDF ≤ 4 pages) |
| **Jour 1 → Dernier jour** | `/compte` → `/admin` → suivi temps réel → récapitulatif + prise en main → fermeture programmée, rappel, effacement ; `musee/accounts.py` ; choix : `docs/choix-conception-cycle-de-vie.md` |
| **GreenSkill** | `.claude/skills/greenskill-analyser/` (`/greenskill-analyser`), rapport : `docs/greenskill-rapport.md` |
| **curl-moi ça** | Même URL, rendu texte 80 colonnes pour curl (`musee/term.py`) ; écrans `/salles`, `/salle/<id>`, `/oeuvre/<id>`, `/visite/<n>`, `/frise`, `/quiz`, `/classement`, `/statistiques` ; interactions `-d reponse=b` et `/oeuvre/<id>/coeur` visibles aussi sur le web ; animation `/anim` (6 s) ; contrôle : `python tests/check_terminal.py http://localhost:8000` |
| **Le pingouin prend la page !** | Section « Jeu » de l'accueil (`static/game.js`) : Pingu marche sur `<hr>`, `<h3>`, `<li>`, `<p>`, rebondit sur un `<button>`, ouvre un `<details>` d'un coup de tête, fait apparaître un `<blockquote>`, franchit une porte `<form>` à remplir et sort par un `<a>` |

## Configuration (variables d'environnement)

`PORT`, `BASE_URL` (ex. `https://musee2046.example.org`), `ADMIN_PASSWORD`,
`DATA_FILE`, et pour les mentions légales : `EDITEUR_NOM`, `EDITEUR_CONTACT`,
`DIRECTEUR_PUBLICATION`, `HEBERGEUR_NOM`, `HEBERGEUR_ADRESSE`,
`HEBERGEUR_CONTACT`, `HEBERGEUR_PAYS`.

## Déploiement

Le défi curl exige un serveur (pas d'hébergement statique). Le `Dockerfile`
fonctionne sur tout hébergeur de conteneurs (Render, Fly.io, Railway, Scaleway,
Clever Cloud, Alwaysdata…). Montez un volume sur `/app/data` pour garder les
données. Le site doit rester en ligne jusqu'au vendredi 11 décembre.
Testez ensuite depuis un autre réseau : `curl.exe -sL --max-time 10 https://votre-site`.

## Structure

```
app.py                 serveur HTTP + routes + détection navigateur / terminal
musee/content.py       collections, salles, quiz
musee/pages.py         rendu HTML        musee/term.py   rendu terminal
musee/accounts.py      cycle de vie des comptes + planificateur
musee/stats.py         mesure d'audience anonyme
musee/legal.py         mentions, confidentialité, accessibilité (source unique)
musee/store.py         stockage JSON à écritures groupées
static/                CSS, JS, jeu, mascotte
docs/                  livrables écrits des défis
tests/                 contrôle de la version terminal
```
