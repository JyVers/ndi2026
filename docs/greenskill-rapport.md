# GreenSkill : rapport sur le code du Musée 2046

Skill : `.claude/skills/greenskill-analyser/` (SKILL.md, catalogue, détecteur
`scripts/scan.py`). Elle se déclenche avec `/greenskill-analyser [cible]` ou
une demande du type « réduis la consommation de `musee/store.py` ».

Commande lancée :

```
python .claude/skills/greenskill-analyser/scripts/scan.py app.py musee static
```

## Corrections appliquées pendant le développement

| # | Fichier | Motif (catalogue) | Correction | Gain |
|---|---------|-------------------|------------|------|
| 1 | `musee/store.py` | GS-03 écriture disque à chaque requête | Base marquée « sale », écrite au plus toutes les 5 s par un thread | 1 écriture par lot au lieu d'une par visite (estimé : ×100 en charge) |
| 2 | `app.py` (`static`) | GS-03 lecture disque à chaque requête | Cache mémoire invalidé par `mtime` + `ETag`/`304` + `Cache-Control` | Plus aucune relecture ; 0 octet transféré sur revisite |
| 3 | `static/game.js` | GS-06 `getBoundingClientRect` à chaque image | Rectangles calculés une fois, recalculés seulement quand le décor change | ~12 lectures de layout par image → 1 (la sortie) |
| 4 | `static/game.js` | GS-RAF boucle d'animation permanente | Pas de boucle avant « Jouer », arrêt en pause/fin, `visibilitychange` + `IntersectionObserver` | 0 % CPU quand le jeu n'est pas visible |
| 5 | `static/game.js` | Écriture de style à chaque image | Opacité des souvenirs mise à jour toutes les 250 ms | ÷15 écritures de style |
| 6 | `static/app.js` | GS-04 polling | 5 s, seulement onglet visible, arrêt sur statut final | Pas de requête en arrière-plan |
| 7 | `static/app.js` | Chargement inutile | `game.js` chargé seulement sur la page qui contient le jeu | −1 requête et −10 ko ailleurs |
| 8 | Site | GS-09 ressources tierces | Polices système, SVG inline, liens de partage simples | 0 requête tierce |

## Alertes restantes, examinées et conservées

| Fichier:ligne | Alerte | Décision |
|---|---|---|
| `app.py` (connexion admin) | GS-04 `sleep(0.5)` | Volontaire : ralentit le brute-force, exécuté seulement après un échec |
| `musee/term.py` (`stream_animation`) | GS-04 `sleep(0.14)` | Volontaire : cadence de l'animation (6 s au total, bornée) |
| `static/app.js` | GS-02 `fetch` répété | Déjà sobre (voir n° 6) |
| `static/game.js` | GS-RAF | Faux positif : la visibilité est gérée (n° 4) |

## Mesures

Poids d'une page d'accueil : HTML ~12 ko + CSS ~11 ko + JS ~2 ko + jeu ~10 ko,
non compressés, 4 requêtes, 0 tierce partie. Version terminal : ~3 ko.
