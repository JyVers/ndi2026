"""Version terminal du musée (défi « curl-moi ça »).

Règles : texte brut UTF-8, 80 colonnes maximum (vérifié par
tests/check_terminal.py), couleurs ANSI désactivables avec ?nocolor ou
l'en-tête NO_COLOR. Pas d'emoji (double largeur) : uniquement des caractères
de dessin de boîte, de largeur 1.
"""
import re
import textwrap
import time

from . import accounts, content, legal, stats, store

W = 80
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def vlen(s):
    return len(ANSI.sub("", s))


class Screen:
    def __init__(self, base, color=True):
        self.base = base
        self.color = color
        self.lines = []

    # -- couleurs ----------------------------------------------------------
    def c(self, s, code):
        return "\x1b[%sm%s\x1b[0m" % (code, s) if self.color else s

    def gold(self, s): return self.c(s, "1;38;5;221")
    def cyan(self, s): return self.c(s, "38;5;117")
    def dim(self, s): return self.c(s, "38;5;245")
    def pink(self, s): return self.c(s, "38;5;211")
    def green(self, s): return self.c(s, "38;5;114")
    def bold(self, s): return self.c(s, "1")

    # -- mise en page ------------------------------------------------------
    def add(self, s=""):
        self.lines.append(s)

    def para(self, text, indent=2, width=W - 2):
        for line in textwrap.wrap(text, width=width - indent) or [""]:
            self.add(" " * indent + line)

    def rule(self, ch="─"):
        self.add(self.dim(ch * W))

    def title(self, text, sub=None):
        inner = W - 4
        self.add(self.dim("╭" + "─" * (W - 2) + "╮"))
        self.add(self.dim("│ ") + self.gold(text.ljust(inner)[:inner]) + self.dim(" │"))
        if sub:
            for line in textwrap.wrap(sub, inner):
                self.add(self.dim("│ ") + self.cyan(line.ljust(inner)) + self.dim(" │"))
        self.add(self.dim("╰" + "─" * (W - 2) + "╯"))

    def h(self, text):
        self.add()
        self.add(self.gold("▌ " + text))

    def cmd(self, path, desc, method=""):
        left = ("curl -sL %s%s%s" % (method, self.base, path))
        if vlen(left) + len(desc) + 4 > W:
            self.add("  " + self.cyan(left))
            self.add("      " + self.dim(desc))
        else:
            self.add("  " + self.cyan(left) + "  " + self.dim(desc))

    def bar(self, n, maxi, width=30):
        full = 0 if maxi == 0 else round(width * n / maxi)
        return self.pink("█" * full) + self.dim("·" * (width - full))

    def footer(self):
        self.add()
        self.rule()
        self.add(self.dim("  Accueil : curl -sL %s" % self.base))
        self.add(self.dim("  Aide    : curl -sL %s/aide" % self.base))
        self.add(self.dim("  Version web : ouvrez la même adresse dans un navigateur."))

    def render(self):
        return "\n".join(self.lines) + "\n"


# ---------------------------------------------------------------- bannière
FONT = {
    "M": ["█   █", "██ ██", "█ █ █", "█   █", "█   █"],
    "U": ["█   █", "█   █", "█   █", "█   █", " ███ "],
    "S": [" ████", "█    ", " ███ ", "    █", "████ "],
    "E": ["█████", "█    ", "████ ", "█    ", "█████"],
    "2": [" ███ ", "█   █", "  ██ ", " █   ", "█████"],
    "0": [" ███ ", "█  ██", "█ █ █", "██  █", " ███ "],
    "4": ["█  █ ", "█  █ ", "█████", "   █ ", "   █ "],
    "6": [" ███ ", "█    ", "████ ", "█   █", " ███ "],
    " ": ["  ", "  ", "  ", "  ", "  "],
}
GRADIENT = ["38;5;229", "38;5;222", "38;5;215", "38;5;209", "38;5;204"]

PINGU = [
    "   ,---.  ",
    "  ( o o ) ",
    "  /  v  \\ ",
    " ( (   ) )",
    "  `-^-^-' ",
]


def banner(s):
    word = "MUSEE 2046"
    rows = []
    for r in range(5):
        row = " ".join(FONT[ch][r] for ch in word)
        rows.append(row)
    for i, row in enumerate(rows):
        s.add("  " + s.c(row, GRADIENT[i]) + "   " + s.cyan(PINGU[i]))


# ------------------------------------------------------------------ écrans
def home(s):
    banner(s)
    s.add()
    s.add("  " + s.bold("Musée 2046") + s.dim("  ·  le musée des réussites de l'Humanité, 2006 → 2046"))
    s.rule()
    s.para("1. Vingt ans de découvertes réelles (2006-2026) et vingt ans de "
           "souvenirs du futur (2027-2046), réunis dans quatre salles.")
    s.para("2. Visitez-le librement, suivez la visite guidée, jouez au quiz "
           "et offrez des coups de cœur aux pièces qui vous inspirent.")
    s.para("3. Le même musée, les mêmes données : dans votre navigateur ou "
           "ici, dans votre terminal. Ouvert à toutes et tous.")
    pdj = content.piece_du_jour()
    s.h("Expo éphémère du jour")
    s.add("  %s  %s" % (s.pink(str(pdj["annee"])), s.bold(pdj["titre"])))
    s.add("        " + s.dim(pdj["court"]))
    s.h("Commandes disponibles")
    s.cmd("/salles", "les 4 salles thématiques")
    s.cmd("/salle/cosmos", "une salle et ses pièces")
    s.cmd("/oeuvre/philae", "une pièce en détail")
    s.cmd("/visite", "la visite guidée, pas à pas")
    s.cmd("/frise", "la frise 2006 → 2046")
    s.cmd("/quiz", "le quiz (réponses : -d reponse=b)")
    s.cmd("/classement", "les pièces préférées du public")
    s.cmd("/oeuvre/philae/coeur", "offrir un coup de cœur", "-d '' ")
    s.cmd("/anim", "le voyage de Pingu (animation, 6 s)")
    s.cmd("/statistiques", "la mesure d'audience, publique")
    s.cmd("/confidentialite", "ce que le site fait de vos données")
    s.footer()


def aide(s):
    s.title("Aide", "Toutes les commandes du musée, à copier-coller. Ajoutez "
            "?nocolor pour désactiver les couleurs.")
    s.h("Visiter")
    s.cmd("/", "accueil")
    s.cmd("/salles", "liste des salles")
    for r in content.ROOMS:
        s.cmd("/salle/" + r["id"], r["nom"])
    s.cmd("/oeuvre/<id>", "détail d'une pièce")
    s.cmd("/visite/<n>", "étape n de la visite guidée (1 à %d)" % len(content.TIMELINE))
    s.cmd("/frise", "frise chronologique")
    s.h("Participer (modifie aussi la version web)")
    s.cmd("/quiz/1", "lire la question 1")
    s.cmd("/quiz/1", "répondre", "-d reponse=b ")
    s.cmd("/oeuvre/<id>/coeur", "coup de cœur", "-d '' ")
    s.cmd("/classement", "classement des coups de cœur")
    s.h("Le reste")
    s.cmd("/anim", "animation")
    s.cmd("/jeu", "le jeu de Pingu (version web)")
    s.cmd("/statistiques", "audience")
    s.cmd("/mentions-legales", "mentions légales")
    s.cmd("/confidentialite", "politique de confidentialité")
    s.cmd("/accessibilite", "déclaration d'accessibilité")
    s.footer()


def tag(s, e):
    return s.green("[réel]") if e["type"] == "reel" else s.pink("[futur]")


def salles(s):
    s.title("Les salles du musée", "Quatre salles thématiques, de 2006 à 2046.")
    for r in content.ROOMS:
        ex = content.room_exhibits(r["id"])
        s.h("%s  %s" % (r["nom"], s.dim("(%d pièces)" % len(ex))))
        s.para(r["accroche"], indent=4)
        s.add("    " + s.cyan("curl -sL %s/salle/%s" % (s.base, r["id"])))
    s.footer()


def salle(s, room):
    ex = content.room_exhibits(room["id"])
    s.title("Salle « %s »" % room["nom"], room["accroche"])
    coeurs = store.read()["coeurs"]
    s.add()
    s.add("  " + s.dim("ANNÉE  TYPE     PIÈCE" + " " * 39 + "COEURS"))
    s.add("  " + s.dim("─" * 76))
    for e in ex:
        titre = e["titre"] if len(e["titre"]) <= 47 else e["titre"][:46] + "…"
        type_txt = tag(s, e) + (" " if e["type"] == "futur" else "  ")
        s.add("  %s   %s %s %s" % (s.pink(str(e["annee"])), type_txt,
                                    titre.ljust(48), s.gold(("♥ %d" % coeurs.get(e["id"], 0)).rjust(6))))
        s.add("                  " + s.dim("/oeuvre/" + e["id"]))
    s.footer()


def oeuvre(s, e):
    room = content.ROOMS_BY_ID[e["salle"]]
    n = store.read()["coeurs"].get(e["id"], 0)
    s.title("%d · %s" % (e["annee"], e["titre"]), e["court"])
    s.add("  %s  Salle : %s   %s" % (tag(s, e), room["nom"], s.gold("♥ %d coup(s) de cœur" % n)))
    if e["type"] == "futur":
        s.add("  " + s.dim("Souvenir du futur : cette pièce est une fiction."))
    s.add()
    s.para(e["texte"])
    s.add()
    s.add("  " + s.dim("Qui : ") + e["qui"])
    s.h("Et ensuite ?")
    s.cmd("/oeuvre/%s/coeur" % e["id"], "offrir un coup de cœur", "-d '' ")
    s.cmd("/salle/" + room["id"], "retour à la salle")
    s.footer()


def visite(s, n):
    tl = content.TIMELINE
    e = tl[n - 1]
    s.title("Visite guidée · étape %d / %d" % (n, len(tl)),
            "Suivez le fil du temps, de 2006 à 2046.")
    prog = round(60 * n / len(tl))
    s.add("  " + s.gold("━" * prog) + s.dim("━" * (60 - prog)) + "  %d %%" % round(100 * n / len(tl)))
    s.add()
    s.add("  %s  %s  %s" % (s.pink(str(e["annee"])), tag(s, e), s.bold(e["titre"])))
    s.add()
    s.para(e["texte"])
    s.add()
    if n < len(tl):
        s.cmd("/visite/%d" % (n + 1), "étape suivante")
    else:
        s.add("  " + s.green("Fin de la visite ! Le futur est à construire."))
    if n > 1:
        s.cmd("/visite/%d" % (n - 1), "étape précédente")
    s.footer()


def frise(s):
    s.title("Frise 2006 → 2046", "Le passé réel en vert, les souvenirs du futur en rose.")
    s.add()
    axis = ["─"] * 41
    for e in content.TIMELINE:
        axis[e["annee"] - 2006] = "●"
    line = ""
    for i, ch in enumerate(axis):
        line += (s.green(ch) if 2006 + i <= 2026 else s.pink(ch)) if ch == "●" else s.dim(ch)
    s.add("  2006 " + line + " 2046")
    s.add("       " + s.dim("passé réel" + " " * 12 + "▲ 2026" + " " * 6 + "souvenirs du futur"))
    s.add()
    for e in content.TIMELINE:
        t = e["titre"] if len(e["titre"]) <= 56 else e["titre"][:55] + "…"
        mark = s.green("│") if e["type"] == "reel" else s.pink("┆")
        s.add("  %s %s %s %s" % (s.pink(str(e["annee"])), mark, t.ljust(57), s.dim(e["salle"][:8])))
    s.footer()


def quiz_index(s):
    s.title("Quiz du musée", "%d questions. Répondez avec -d reponse=<lettre>." % len(content.QUIZ))
    for i, q in enumerate(content.QUIZ, 1):
        s.add("  %s %s" % (s.gold("%d." % i), q["q"]))
        s.add("     " + s.cyan("curl -sL %s/quiz/%d" % (s.base, i)))
    s.footer()


def quiz_stats_lines(s, i):
    q = content.QUIZ[i - 1]
    counts = store.read()["quiz"].get(str(i), {})
    total = sum(counts.values())
    s.add("  " + s.dim("Réponses du public (%d) :" % total))
    for k, v in q["choix"].items():
        n = counts.get(k, 0)
        good = s.green(" ✓") if k == q["bonne"] and total else "  "
        s.add("   %s) %s %s %3d%s" % (k, v[:28].ljust(28), s.bar(n, max(total, 1), 30), n, good))


def quiz_q(s, i, answered=None):
    q = content.QUIZ[i - 1]
    s.title("Quiz · question %d / %d" % (i, len(content.QUIZ)), q["q"])
    s.add()
    if answered:
        ok = answered == q["bonne"]
        s.add("  " + (s.green("✓ Bonne réponse !") if ok else
                      s.pink("✗ Raté. La bonne réponse était %s) %s."
                             % (q["bonne"], q["choix"][q["bonne"]]))))
        s.add("  " + s.dim("Pour en savoir plus : ") + s.cyan("/oeuvre/" + q["oeuvre"]))
        s.add()
        quiz_stats_lines(s, i)
        s.add()
        if i < len(content.QUIZ):
            s.cmd("/quiz/%d" % (i + 1), "question suivante")
        else:
            s.add("  " + s.green("Quiz terminé, merci ! Les résultats sont aussi sur le site web."))
    else:
        for k, v in q["choix"].items():
            s.add("   %s) %s" % (s.gold(k), v))
        s.add()
        s.cmd("/quiz/%d" % i, "répondre (ici : b)", "-d reponse=b ")
    s.footer()


def coeur(s, e):
    n = store.read()["coeurs"].get(e["id"], 0)
    heart = [
        "   ██   ██   ",
        "  ████ ████  ",
        "  █████████  ",
        "   ███████   ",
        "     ███     ",
        "      █      ",
    ]
    s.add()
    for row in heart:
        s.add("     " + s.pink(row))
    s.add()
    s.add("  Merci ! %s a maintenant %s." % (s.bold(e["titre"]), s.gold("%d coup(s) de cœur" % n)))
    s.add("  " + s.dim("Le compteur est le même sur le site web : %s/oeuvre/%s" % (s.base, e["id"])))
    s.cmd("/classement", "voir le classement")
    s.footer()


def classement(s):
    coeurs = store.read()["coeurs"]
    ranked = sorted(content.EXHIBITS, key=lambda e: (-coeurs.get(e["id"], 0), e["annee"]))[:10]
    s.title("Classement des coups de cœur", "Les 10 pièces préférées du public.")
    maxi = max([coeurs.get(e["id"], 0) for e in ranked] + [1])
    s.add()
    for i, e in enumerate(ranked, 1):
        n = coeurs.get(e["id"], 0)
        t = e["titre"] if len(e["titre"]) <= 34 else e["titre"][:33] + "…"
        s.add("  %s %s %s %s" % (s.gold("%2d." % i), t.ljust(34), s.bar(n, maxi, 30), str(n).rjust(4)))
    s.footer()


def statistiques(s):
    st = stats.summary()
    s.title("Mesure d'audience", "Compteur maison, sans cookie, sans IP, sans "
            "identifiant. Données anonymes, publiques.")
    s.add()
    s.add("  Pages vues au total : %s   aujourd'hui : %s" % (s.gold(str(st["total"])), s.gold(str(st["aujourdhui"]))))
    s.add("  Navigateur : %d   Terminal : %d" % (st["clients"].get("web", 0), st["clients"].get("terminal", 0)))
    s.h("14 derniers jours")
    maxi = max([n for _, n in st["jours"]] + [1])
    for d, n in st["jours"]:
        s.add("  %s %s %5d" % (d, s.bar(n, maxi, 50), n))
    s.h("Pages les plus vues")
    for p, n in st["top"]:
        s.add("  %6d  %s" % (n, p[:68]))
    s.h("Dernières visites (effacées après 24 h)")
    for t, p, c in st["recentes"]:
        s.add("  %s  %-9s %s" % (t, c, p[:56]))
    s.footer()


def legal_page(s, titre, sections):
    s.title(titre)
    for h, paras in sections:
        s.h(h)
        for p in paras:
            s.para(p, indent=4)
    s.footer()


def web_only(s, what):
    s.title(what, "Cette partie du musée est réservée à la version web.")
    s.add()
    s.para("Ouvrez %s dans un navigateur. Tout le reste du musée est "
           "disponible ici : tapez curl -sL %s/aide" % (s.base, s.base))
    s.add()
    for row in PINGU:
        s.add("      " + s.cyan(row))
    s.footer()


def jeu(s):
    s.title("Le jeu de Pingu", "Un jeu de plateforme dont les plateformes sont les "
            "éléments HTML de la page d'accueil.")
    s.add()
    s.para("Pingu doit sauver 5 souvenirs du futur avant qu'ils ne s'effacent. "
           "Il marche sur des titres et des paragraphes, monte une liste à "
           "puces, rebondit sur un bouton et ouvre une porte en remplissant un "
           "formulaire. Le jeu se joue dans un navigateur, sur la page "
           "d'accueil, section « Jeu ».")
    s.add()
    for row in PINGU:
        s.add("      " + s.cyan(row))
    s.add()
    s.cmd("/anim", "en attendant : le voyage de Pingu en animation")
    s.footer()


def not_found(s):
    s.title("404 · Salle introuvable", "Ce souvenir s'est peut-être déjà effacé.")
    s.add()
    s.para("Essayez curl -sL %s/aide pour la liste des commandes." % s.base)
    s.footer()


def web_only_screen(base, color, what):
    s = Screen(base, color)
    web_only(s, what)
    return s.render()


# --------------------------------------------------------------- animation
def animation_frames(s):
    """Pingu voyage de 2006 à 2046. Environ 6 s, bien sous la limite de 10 s."""
    width = 70
    frames = []
    steps = 41
    for i in range(steps):
        x = round(i * (width - 10) / (steps - 1))
        year = 2006 + i
        sky = []
        for r in range(5):
            row = " " * x + PINGU[r]
            sky.append("    " + s.cyan(row.ljust(width)[:width]))
        e = next((e for e in content.TIMELINE if e["annee"] == year), None)
        caption = "%d  %s" % (year, e["titre"] if e else "")
        caption = caption[:width]
        col = s.green if year <= 2026 else s.pink
        ground = s.gold("▀" * (x + 5)) + s.dim("▀" * (width - x - 5))
        frame = sky + ["    " + ground, "    " + col(caption.ljust(width))]
        frames.append(frame)
    return frames


def animation_end(s):
    s.add()
    s.add("    " + s.gold("Arrivé en 2046 ! ") + "Le futur ne s'efface pas : il se construit.")
    s.cmd("/visite", "découvrir les pièces rencontrées en chemin")
    s.footer()


def stream_animation(write, base, color):
    """Écrit l'animation image par image (réponse en flux, ~6 secondes)."""
    s = Screen(base, color)
    s.title("Le voyage de Pingu, 2006 → 2046")
    write(s.render())
    frames = animation_frames(Screen(base, color))
    height = len(frames[0])
    for k, fr in enumerate(frames):
        if k and color:
            write("\x1b[%dA" % height)  # remonte le curseur : on redessine en place
        if k and not color:
            continue  # sans ANSI : on n'affiche que la première et la dernière image
        write("\n".join(fr) + "\n")
        time.sleep(0.14)
    if not color:
        write("\n".join(frames[-1]) + "\n")
    end = Screen(base, color)
    animation_end(end)
    write(end.render())
