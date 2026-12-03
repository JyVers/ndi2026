"""Détecteur statique GreenSkill : repère des motifs de surconsommation.

Usage : python scan.py <fichier-ou-dossier> [...]
Sortie : une ligne par alerte « fichier:ligne  GS-xx  message ».
C'est une aide au relecteur : chaque alerte doit être confirmée en contexte.
"""
import os
import re
import sys

SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "vendor", "dist", "build", "__pycache__"}
EXT = {".py": "py", ".js": "js", ".mjs": "js", ".ts": "js", ".tsx": "js", ".jsx": "js", ".cs": "cs"}

LOOP = {
    "py": re.compile(r"^\s*(for|while)\b"),
    "js": re.compile(r"\b(for|while)\s*\(|\.forEach\(|\.map\("),
    "cs": re.compile(r"\b(for|foreach|while)\s*\("),
}
IN_LOOP = [
    ("GS-01", "concaténation de chaîne dans une boucle", {
        "py": re.compile(r"\b\w+\s*\+=\s*(f?[\"']|str\()"),
        "js": re.compile(r"\b\w+\s*\+=\s*[`\"']|innerHTML\s*\+="),
        "cs": re.compile(r"\b\w+\s*\+=\s*(\$?\"|.*\.ToString\(\))"),
    }),
    ("GS-02", "appel réseau ou requête dans une boucle", {
        "py": re.compile(r"\b(requests\.(get|post|put)|urlopen|httpx\.|\.execute\()"),
        "js": re.compile(r"\b(fetch|axios\.\w+|\.query)\("),
        "cs": re.compile(r"\b(GetAsync|PostAsync|SendAsync|ExecuteReader|ExecuteNonQuery|new HttpClient)\b"),
    }),
    ("GS-03", "E/S fichier dans une boucle", {
        "py": re.compile(r"\bopen\(|json\.dump\("),
        "js": re.compile(r"\b(readFileSync|writeFileSync|localStorage\.setItem)\("),
        "cs": re.compile(r"\bFile\.(Read|Write|Append)\w*\("),
    }),
    ("GS-05", "recherche linéaire répétée (x in liste)", {
        "py": re.compile(r"\bif\s+\w+\s+(not\s+)?in\s+\w+_?(list|liste|items)\b"),
        "js": re.compile(r"\.(indexOf|includes)\(.*\)\s*[!=<>]|\.find\("),
        "cs": re.compile(r"\.Contains\(|\.IndexOf\("),
    }),
    ("GS-06", "lecture de mise en page à chaque itération", {
        "js": re.compile(r"getBoundingClientRect\(|offset(Top|Left|Width|Height)\b"),
    }),
]
ANYWHERE = [
    ("GS-04", "attente active / sondage serré", {
        "py": re.compile(r"time\.sleep\(\s*0?\.\d+\s*\)"),
        "js": re.compile(r"setInterval\([^,]+,\s*([0-9]{1,3})\s*\)"),
        "cs": re.compile(r"Thread\.Sleep\(\s*\d{1,2}\s*\)"),
    }),
    ("GS-07", "lecture complète d'un fichier en mémoire", {
        "py": re.compile(r"open\([^)]*\)\.read\(\)|\b(f|fh|fp|file)\.read\(\)|readlines\(\)"),
        "cs": re.compile(r"File\.ReadAll(Text|Lines|Bytes)\("),
    }),
    ("GS-09", "ressource tierce chargée (police, script, widget)", {
        "js": re.compile(r"https://(fonts\.googleapis|www\.googletagmanager|connect\.facebook|platform\.twitter)"),
        "py": re.compile(r"https://(fonts\.googleapis|www\.googletagmanager|connect\.facebook)"),
    }),
    ("GS-RAF", "boucle d'animation : vérifier l'arrêt quand caché (visibilitychange)", {
        "js": re.compile(r"requestAnimationFrame\("),
    }),
    ("GS-CS1", "Count() > 0 : préférer Any()", {
        "cs": re.compile(r"\.Count\(\)\s*>\s*0"),
    }),
]


def indent(line):
    return len(line) - len(line.lstrip())


def scan_file(path, lang):
    out = []
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return out
    text = "\n".join(lines)
    loop_stack = []  # (indentation, ligne) des boucles ouvertes (heuristique)
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        ind = indent(line)
        loop_stack = [l for l in loop_stack if ind > l[0] or (lang != "py" and n - l[1] < 25)]
        in_loop = bool(loop_stack)
        for gid, msg, pats in IN_LOOP:
            p = pats.get(lang)
            if in_loop and p and p.search(line):
                out.append((path, n, gid, msg))
        for gid, msg, pats in ANYWHERE:
            p = pats.get(lang)
            if p and p.search(line):
                out.append((path, n, gid, msg))
        if LOOP[lang].search(line):
            loop_stack.append((ind, n))
    if lang == "js" and "requestAnimationFrame(" in text and "visibilitychange" not in text:
        out.append((path, 1, "GS-RAF!", "requestAnimationFrame sans gestion de visibilitychange"))
    return out


def walk(target):
    if os.path.isfile(target):
        yield target
        return
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            yield os.path.join(root, f)


def main(targets):
    alerts = []
    for t in targets or ["."]:
        for path in walk(t):
            lang = EXT.get(os.path.splitext(path)[1])
            if lang:
                alerts += scan_file(path, lang)
    for path, n, gid, msg in alerts:
        print("%s:%d  %-7s %s" % (path, n, gid, msg))
    print("\n%d alerte(s). À confirmer en contexte (voir references/catalogue.md)." % len(alerts))


if __name__ == "__main__":
    main(sys.argv[1:])
