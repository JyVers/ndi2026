"""Vérifie la version terminal sur un serveur lancé.

    python tests/check_terminal.py http://localhost:8000

Contrôles : réponse text/plain, aucune balise HTML, < 10 s, aucune ligne de
plus de 80 colonnes (codes ANSI exclus), écrans et interaction disponibles.
"""
import re
import sys
import time
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
PATHS = ["/", "/aide", "/salles", "/salle/cosmos", "/salle/energie", "/salle/sante",
         "/salle/societe", "/oeuvre/philae", "/oeuvre/traducteur-lsf", "/visite",
         "/visite/21", "/frise", "/quiz", "/quiz/1", "/classement", "/statistiques",
         "/mentions-legales", "/confidentialite", "/accessibilite", "/jeu", "/compte",
         "/nimporte-quoi", "/anim"]
POSTS = [("/quiz/2", b"reponse=c"), ("/oeuvre/philae/coeur", b"")]


def fetch(path, data=None, color=True):
    url = BASE + path + ("" if color else "?nocolor")
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "curl/8.5.0", "Accept": "*/*"})
    t = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=12)
        body, status, ctype = r.read().decode("utf-8"), r.status, r.headers["Content-Type"]
    except urllib.error.HTTPError as e:
        body, status, ctype = e.read().decode("utf-8"), e.code, e.headers["Content-Type"]
    return body, status, ctype, time.time() - t


def check(path, data=None):
    errs = []
    for color in (True, False):
        body, status, ctype, dt = fetch(path, data, color)
        if not ctype.startswith("text/plain"):
            errs.append("type %s" % ctype)
        if re.search(r"<(html|body|div|p|a|br|span)\b", body, re.I):
            errs.append("balise HTML")
        if dt >= 10:
            errs.append("lent : %.1fs" % dt)
        for n, line in enumerate(ANSI.sub("", body.replace("\r", "")).split("\n"), 1):
            if len(line) > 80:
                errs.append("ligne %d : %d colonnes" % (n, len(line)))
        if path == "/anim":
            break
    print(("OK  " if not errs else "ERR ") + ("POST " if data is not None else "GET  ") + path,
          "" if not errs else errs[:4])
    return not errs


ok = all([check(p) for p in PATHS] + [check(p, d) for p, d in POSTS])
sys.exit(0 if ok else 1)
