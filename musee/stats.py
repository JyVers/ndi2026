"""Mesure d'audience maison, côté serveur, sans cookie ni donnée personnelle.

Ce qui est enregistré pour chaque page vue :
  - le jour, le chemin de la page (normalisé : les liens personnels sont
    masqués), le type de client (« web » ou « terminal ») ;
  - pour le journal « dernières visites » : l'heure, le chemin et le type
    de client, conservés 24 h, pour que le jury puisse vérifier sa visite.

Ce qui n'est JAMAIS enregistré : adresse IP, User-Agent, référent, cookie,
identifiant, empreinte. Aucune lecture/écriture sur le terminal de
l'internaute : l'article 82 de la loi Informatique et Libertés ne
s'applique donc pas, et les données sont anonymes dès la collecte.
"""
import datetime
import re
import time

from . import config, store

_TOKEN_PATHS = re.compile(r"^/compte/(suivi/)?[A-Za-z0-9_-]{16,}(/.*)?$")
_EXCLUDED = ("/static/", "/api/", "/admin", "/favicon", "/robots.txt")


def normalise(path):
    if _TOKEN_PATHS.match(path):
        return "/compte/[lien personnel]"
    return path[:80]


def should_count(path):
    return not path.startswith(_EXCLUDED)


def record(path, client):
    if not should_count(path):
        return
    now = time.time()
    day = datetime.date.today().isoformat()
    page = normalise(path)
    with store.transaction() as db:
        s = db["stats"]
        jour = s["jours"].setdefault(day, {"total": 0, "pages": {}})
        jour["total"] += 1
        jour["pages"][page] = jour["pages"].get(page, 0) + 1
        s["clients"][client] = s["clients"].get(client, 0) + 1
        s["recentes"].append([now, page, client])
        limit = now - config.RETENTION_RECENT_VISITS_HOURS * 3600
        if s["recentes"] and s["recentes"][0][0] < limit:
            s["recentes"] = [v for v in s["recentes"] if v[0] >= limit]
        if len(s["recentes"]) > 200:
            del s["recentes"][:-200]


def purge_old_days():
    cutoff = (datetime.date.today() - datetime.timedelta(days=config.STATS_DAYS_KEPT)).isoformat()
    with store.transaction() as db:
        for d in [d for d in db["stats"]["jours"] if d < cutoff]:
            del db["stats"]["jours"][d]


def summary():
    db = store.read()
    s = db["stats"]
    days = sorted(s["jours"].items(), reverse=True)
    today = datetime.date.today().isoformat()
    total = sum(d["total"] for _, d in days)
    pages = {}
    for _, d in days:
        for p, n in d["pages"].items():
            pages[p] = pages.get(p, 0) + n
    top = sorted(pages.items(), key=lambda kv: -kv[1])[:10]
    return {
        "total": total,
        "aujourdhui": s["jours"].get(today, {}).get("total", 0),
        "jours": [(d, v["total"]) for d, v in days[:14]],
        "top": top,
        "clients": dict(s["clients"]),
        "recentes": [
            (time.strftime("%H:%M:%S", time.localtime(t)), p, c)
            for t, p, c in reversed(s["recentes"][-15:])
        ],
    }
