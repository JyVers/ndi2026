# Catalogue des motifs de surconsommation

Chaque motif : **signe**, **pourquoi**, **correction**. L'identifiant (GS-xx)
est celui affiché par `scripts/scan.py`.

## Tous langages

| ID | Motif | Pourquoi | Correction |
|----|-------|----------|------------|
| GS-01 | Concaténation de chaînes dans une boucle | Chaînes immuables : copie à chaque tour, O(n²) | Accumuler dans une liste puis `join` (Python/JS), `StringBuilder` (C#) |
| GS-02 | Appel réseau / web service / requête SQL dans une boucle | Latence × n, charge serveur | Requête groupée (batch, `IN (...)`), `Promise.all`, cache |
| GS-03 | Lecture/écriture de fichier à chaque requête ou itération | E/S disque coûteuses | Cache en mémoire avec invalidation (mtime), écritures regroupées (debounce) |
| GS-04 | Attente active / `sleep` court en boucle (polling serré) | CPU réveillé pour rien | Événements, files, intervalle long, arrêt quand inutile |
| GS-05 | Recherche linéaire répétée (`x in list` dans une boucle) | O(n·m) | `set` / `dict` / `Map` construit une fois |
| GS-06 | Recalcul d'une valeur invariante dans une boucle | CPU | Sortir l'invariant de la boucle |
| GS-07 | Chargement complet d'un gros fichier/résultat en mémoire | RAM | Lecture en flux, pagination, générateurs |
| GS-08 | Journalisation verbeuse en production | E/S, stockage | Niveau de log, échantillonnage |
| GS-09 | Données inutiles collectées ou transférées | Réseau, stockage, RGPD | Minimisation : ne demander que le nécessaire |

## Python

- GS-01 `s += ...` dans `for`/`while` → `parts.append(...)` puis `"".join(parts)`.
- GS-05 `if x in ma_liste` dans une boucle → `ensemble = set(ma_liste)` avant.
- `json.dump` / `open(..., "w")` à chaque requête → marquer « sale » et écrire
  depuis un thread toutes les N secondes (voir `musee/store.py`).
- `re.compile` dans une fonction appelée souvent → au niveau module.
- `time.sleep(0.01)` en boucle → `threading.Event().wait(timeout)` ou planificateur.
- Liste en compréhension passée à `sum/any/all` → générateur.

## JavaScript / TypeScript (navigateur)

- `requestAnimationFrame` ou `setInterval` qui tournent quand l'onglet est
  caché ou l'élément hors écran → `visibilitychange` + `IntersectionObserver`.
- `getBoundingClientRect()` / `offsetTop` lus à chaque image → mettre en cache,
  recalculer seulement quand la mise en page change (layout thrashing).
- Écriture de style à chaque image alors que la valeur change peu → throttle.
- `fetch` en polling serré → intervalle raisonnable, arrêt sur état final,
  pas de requête quand `document.hidden`.
- Scripts tiers (polices, analytics, widgets sociaux) → auto-héberger ou
  supprimer ; un simple lien de partage ne charge rien.
- Charger un module lourd sur toutes les pages → chargement conditionnel.
- `innerHTML +=` dans une boucle → construire une chaîne/fragment puis insérer une fois.

## C#

- GS-01 `str += ...` dans une boucle → `StringBuilder`.
- `HttpClient` créé dans une boucle ou par requête → instance partagée / `IHttpClientFactory`.
- LINQ `.Count() > 0` → `.Any()` ; `.ToList()` intermédiaires inutiles.
- Requêtes EF dans une boucle (N+1) → `Include`, projection, requête groupée.
- `async void`, `.Result` / `.Wait()` bloquants → `await`.

## SQL

- `SELECT *` → colonnes utiles seulement.
- Requête dans une boucle applicative (N+1) → jointure ou `IN`.
- Filtre sur colonne non indexée appelée souvent → index.

## HTML / CSS / ressources

- Images non dimensionnées / non compressées → SVG, WebP/AVIF, `width/height`, `loading="lazy"`.
- Polices web externes → polices système.
- Pas de cache HTTP sur les ressources statiques → `Cache-Control` + `ETag`.
- Animations CSS permanentes → `prefers-reduced-motion`, animer seulement `transform`/`opacity`.
