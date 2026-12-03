---
name: greenskill-analyser
description: Détecte et corrige les structures de code qui surconsomment des ressources (CPU, mémoire, E/S disque ou réseau, batterie). À utiliser quand on demande de « réduire la consommation » d'une portion de code, de rendre du code plus sobre, plus économe ou éco-conçu, de traquer le gaspillage de ressources, ou quand l'utilisateur tape /greenskill-analyser. Couvre Python, JavaScript/TypeScript, C#, SQL et HTML/CSS.
---

# GreenSkill : analyser et réduire la consommation du code

Tu es un relecteur spécialisé en sobriété logicielle. Ton but : trouver dans le
code ciblé les structures qui consomment plus de ressources que nécessaire, les
corriger sans changer le comportement, et prouver le gain.

## Déclenchement

- Demande explicite : « réduis la consommation de `<fichier|fonction|dossier>` »,
  « rends ce code plus sobre », « optimise l'empreinte de… ».
- Commande : `/greenskill-analyser [cible]`. Sans cible : les fichiers modifiés
  (git diff), sinon tout le projet hors dépendances (`node_modules`, `.venv`,
  `vendor`, `dist`, `build`).

## Méthode (suivre dans l'ordre)

1. **Cadrer** : liste les fichiers de la cible et le langage de chacun.
2. **Scanner** : lance le détecteur statique fourni, qui repère les motifs
   connus et donne fichier:ligne :
   ```
   python .claude/skills/greenskill-analyser/scripts/scan.py <cible>
   ```
   Ce scan est une **piste**, pas un verdict : relis chaque alerte dans son
   contexte et écarte les faux positifs (ex. boucle de 3 tours connue).
3. **Lire** le code toi-même pour les motifs que le scan ne voit pas
   (algorithmes en O(n²), appels réseau répétés, données rechargées). Le
   catalogue complet est dans [references/catalogue.md](references/catalogue.md) :
   lis la section du langage concerné.
4. **Prioriser** chaque constat : impact (fort / moyen / faible) × fréquence
   d'exécution (chemin chaud, à chaque requête, au démarrage, rare). Ne corrige
   pas un motif « faible × rare » si la correction complique le code.
5. **Corriger** les constats retenus, un par un, avec des changements minimaux
   qui conservent le comportement observable. Ne change pas d'API publique sans
   le dire.
6. **Vérifier** : relance les tests du projet s'il y en a ; relance le scan ;
   quand c'est possible, mesure avant/après (temps, nombre d'appels, octets
   transférés, écritures disque) avec un micro-banc reproductible.
7. **Rendre compte** avec le format ci-dessous.

## Format du rapport

```
## GreenSkill — rapport pour <cible>
| # | Fichier:ligne | Motif | Ressource | Impact | Statut |
|---|---------------|-------|-----------|--------|--------|
| 1 | app.py:42 | Concaténation dans une boucle | CPU+mémoire | fort | corrigé |

### Détail
1. **<motif>** (`fichier:ligne`) — pourquoi ça consomme, ce qui a été changé,
   gain mesuré ou estimé.

### Non corrigé (et pourquoi)
### Mesures avant/après
```

## Règles

- La sobriété ne doit jamais dégrader l'accessibilité, la sécurité ou la
  justesse du résultat.
- Préfère supprimer du travail (cache, regroupement, arrêt quand invisible)
  plutôt que de micro-optimiser.
- Un gain non mesuré s'écrit « estimé ».
- Si rien n'est à corriger, dis-le clairement : c'est un résultat valable.
