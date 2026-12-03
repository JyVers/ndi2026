"""Rendu HTML du musée. Aucune ressource tierce : polices système, SVG
inline, un seul CSS et un seul JS servis par nous-mêmes."""
import html
import urllib.parse

from . import accounts, config, content, legal, stats, store

e = html.escape

PINGU_SVG = (
    '<svg viewBox="0 0 34 40" width="34" height="40" aria-hidden="true" focusable="false">'
    '<ellipse cx="17" cy="23" rx="14" ry="16" fill="#14213d"/>'
    '<ellipse cx="17" cy="26" rx="9" ry="12" fill="#f8f9fa"/>'
    '<circle cx="12.5" cy="13" r="3.2" fill="#fff"/><circle cx="21.5" cy="13" r="3.2" fill="#fff"/>'
    '<circle cx="13.2" cy="13.4" r="1.6" fill="#111"/><circle cx="20.8" cy="13.4" r="1.6" fill="#111"/>'
    '<path d="M13 18 L17 22 L21 18 Z" fill="#ffb703"/>'
    '<ellipse cx="11" cy="38.5" rx="5" ry="1.8" fill="#ffb703"/>'
    '<ellipse cx="23" cy="38.5" rx="5" ry="1.8" fill="#ffb703"/>'
    '<path d="M3 20 Q-1 28 4 33" stroke="#14213d" stroke-width="4" fill="none" stroke-linecap="round"/>'
    '<path d="M31 20 Q35 28 30 33" stroke="#14213d" stroke-width="4" fill="none" stroke-linecap="round"/>'
    '<path d="M8 6 Q17 -2 26 6 L24 8 Q17 3 10 8 Z" fill="#ffd166"/>'
    "</svg>"
)

NAV = [
    ("/salles", "Salles"),
    ("/visite", "Visite guidée"),
    ("/frise", "Frise"),
    ("/quiz", "Quiz"),
    ("/#jeu", "Jeu de Pingu"),
    ("/compte", "Devenir Ami·e"),
]


def share_block(url, title):
    u = urllib.parse.quote(url, safe="")
    t = urllib.parse.quote(title + " – " + config.APP_NAME, safe="")
    links = [
        ("Bluesky", "https://bsky.app/intent/compose?text=%s%%20%s" % (t, u)),
        ("LinkedIn", "https://www.linkedin.com/sharing/share-offsite/?url=%s" % u),
        ("Facebook", "https://www.facebook.com/sharer/sharer.php?u=%s" % u),
    ]
    items = "".join(
        '<li><a class="btn btn-ghost" href="%s" rel="noopener noreferrer nofollow" target="_blank">'
        "Partager sur %s<span class=\"sr\"> (nouvelle fenêtre)</span></a></li>" % (e(href), n)
        for n, href in links
    )
    return (
        '<section class="partage" aria-labelledby="partage-titre">'
        '<h2 id="partage-titre" class="h-small">Partager cette page</h2>'
        '<ul class="inline-list">%s'
        '<li><form class="mastodon" data-share-mastodon data-text="%s %s" action="#">'
        '<label for="masto">Mastodon, votre instance</label>'
        '<input id="masto" name="instance" placeholder="mastodon.social" autocomplete="off" size="14">'
        '<button class="btn btn-ghost" type="submit">Partager</button></form></li>'
        '<li><button class="btn btn-ghost" type="button" data-copy="%s">Copier le lien</button></li>'
        "</ul>"
        '<p class="note">Liens simples : aucun code de réseau social n\'est chargé sur ce site.</p>'
        "</section>"
    ) % (items, e(title), e(url), e(url))


def layout(ctx, title, body, current="/"):
    nav = "".join(
        '<li><a href="%s"%s>%s</a></li>'
        % (href, ' aria-current="page"' if href == current else "", label)
        for href, label in NAV
    )
    url = ctx["base"] + ctx["path"]
    return (
        "<!doctype html>\n"
        '<html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>%s · %s</title>"
        '<meta name="description" content="%s">'
        '<meta name="color-scheme" content="dark light">'
        '<link rel="stylesheet" href="/static/style.css">'
        '<link rel="icon" href="/static/pingu.svg" type="image/svg+xml">'
        "</head><body>"
        '<a class="skip" href="#contenu">Aller au contenu</a>'
        '<header class="site-header"><div class="wrap header-in">'
        '<a class="logo" href="/">%s<span>Musée <b>2046</b></span></a>'
        '<nav aria-label="Navigation principale"><ul>%s</ul></nav>'
        "</div></header>"
        '<main id="contenu" tabindex="-1" class="wrap">%s</main>'
        '<footer class="site-footer"><div class="wrap">%s'
        '<nav aria-label="Pied de page"><ul class="inline-list">'
        '<li><a href="/mentions-legales">Mentions légales</a></li>'
        '<li><a href="/confidentialite">Confidentialité</a></li>'
        '<li><a href="/accessibilite">Accessibilité</a></li>'
        '<li><a href="/statistiques">Statistiques publiques</a></li>'
        '<li><a href="/admin">Administration</a></li>'
        "</ul></nav>"
        '<p class="note">Aucun cookie, aucun traceur. Version terminal : '
        "<code>curl -sL %s</code></p>"
        "</div></footer>"
        '<script src="/static/app.js" defer></script>'
        "</body></html>"
    ) % (e(title), config.APP_NAME, e(config.APP_TAGLINE), PINGU_SVG, nav, body,
         share_block(url, title), e(ctx["base"]))


def badge(x):
    if x["type"] == "reel":
        return '<span class="badge reel">Réel</span>'
    return '<span class="badge futur">Souvenir du futur · fiction</span>'


def card(x, coeurs, heading="h3"):
    return (
        '<article class="card %s"><p class="annee">%d</p><%s><a href="/oeuvre/%s">%s</a></%s>'
        "<p>%s</p><p class=\"meta\">%s <span class=\"coeurs\">♥ %d</span></p></article>"
        % (x["type"], x["annee"], heading, x["id"], e(x["titre"]), heading, e(x["court"]),
           badge(x), coeurs.get(x["id"], 0))
    )


# ------------------------------------------------------------------ jeu
def game_section():
    souvenirs = [
        ("nuit-info", 2007, 140, 328), ("trou-noir", 2019, 500, 240),
        ("ignition-nif", 2022, 630, 188), ("station-hypatie", 2042, 395, 108),
    ]
    spans = "".join(
        '<span class="souvenir" data-souvenir="%s" data-titre="%s" style="left:%dpx;top:%dpx">%d</span>'
        % (sid, e(content.EXHIBITS_BY_ID[sid]["titre"]), x, y, an)
        for sid, an, x, y in souvenirs
    )
    return """
<section id="jeu" class="jeu" aria-labelledby="jeu-titre">
  <h2 id="jeu-titre">Jeu : Pingu et les souvenirs du futur</h2>
  <p>Vos souvenirs du futur s'effacent ! Aidez <strong>Pingu</strong> à en sauver au moins
  3 sur 5 avant qu'ils ne disparaissent, puis à franchir la <em>porte temporelle</em>.
  Ici, <strong>les éléments HTML sont le décor</strong> : Pingu marche sur un titre
  <code>&lt;h3&gt;</code>, grimpe une liste <code>&lt;ul&gt;</code>, rebondit sur un
  <code>&lt;button&gt;</code>, se cogne la tête contre un <code>&lt;summary&gt;</code> pour
  l'ouvrir et la porte est un <code>&lt;form&gt;</code> qu'il faut remplir.</p>
  <p class="note">Clavier : flèches ou Q/D pour bouger, Espace ou flèche haut pour sauter,
  Échap pour mettre en pause. Le jeu est facultatif : tous les souvenirs sont exposés dans les
  <a href="/salles">salles</a>.</p>
  <p id="jeu-statut" class="jeu-statut" role="status" aria-live="polite">Appuyez sur « Jouer » pour commencer.</p>
  <div class="jeu-cadre">
    <div class="stage" id="stage" tabindex="-1" aria-label="Zone de jeu. Pingu se déplace avec les flèches." aria-describedby="jeu-statut">
      <hr class="g-sol" data-solid style="left:0;top:440px;width:900px">
      <h3 class="g-plat" data-solid style="left:80px;top:370px;width:150px">Hall 2006</h3>
      <button type="button" class="g-ressort" data-solid data-spring style="left:276px;top:412px;width:76px">Ressort</button>
      <ul class="g-escalier" aria-label="Escalier du temps">
        <li data-solid style="left:360px;top:380px">2012</li>
        <li data-solid style="left:420px;top:330px">2015</li>
        <li data-solid style="left:480px;top:280px">2020</li>
      </ul>
      <p class="g-plat g-texte" data-solid style="left:560px;top:230px;width:170px">Paragraphe 2022&nbsp;: la fusion s'allume.</p>
      <blockquote class="g-passerelle" id="passerelle" data-solid hidden style="left:300px;top:150px;width:220px">Passerelle 2042</blockquote>
      <details class="g-archive" id="archive" style="left:40px;top:275px;width:170px">
        <summary data-solid>Archive 2033</summary>
        <span class="souvenir" data-souvenir="traducteur-lsf" data-titre="%s" style="left:60px;top:-48px">2033</span>
      </details>
      <form class="g-porte" id="porte" data-wall style="left:740px;top:0;height:440px;width:84px">
        <p>Porte temporelle</p>
        <label for="porte-code">Code (l'année du musée)</label>
        <input id="porte-code" inputmode="numeric" maxlength="4" autocomplete="off">
        <button type="submit">Ouvrir</button>
      </form>
      <a class="g-sortie" href="#jeu-statut" data-exit style="left:836px;top:372px">Sortie 2046</a>
      %s
      <div id="pingu" class="pingu" aria-hidden="true">%s</div>
    </div>
  </div>
  <div class="jeu-commandes">
    <button type="button" class="btn" id="jeu-start">Jouer</button>
    <button type="button" class="btn btn-ghost" data-key="left" aria-label="Gauche">◀</button>
    <button type="button" class="btn btn-ghost" data-key="jump" aria-label="Sauter">▲ Sauter</button>
    <button type="button" class="btn btn-ghost" data-key="right" aria-label="Droite">▶</button>
  </div>
</section>""" % (e(content.EXHIBITS_BY_ID["traducteur-lsf"]["titre"]), spans, PINGU_SVG)


# --------------------------------------------------------------- pages
def home(ctx):
    db = store.read()
    coeurs = db["coeurs"]
    pdj = content.piece_du_jour()
    rooms = "".join(
        '<li class="room"><h3><a href="/salle/%s">%s</a></h3><p>%s</p><p class="meta">%d pièces</p></li>'
        % (r["id"], e(r["nom"]), e(r["accroche"]), len(content.room_exhibits(r["id"])))
        for r in content.ROOMS
    )
    top = sorted(content.EXHIBITS, key=lambda x: -coeurs.get(x["id"], 0))[:3]
    body = """
<section class="hero">
  <p class="kicker">Nuit de l'Info 2026 · 20e édition</p>
  <h1>Le musée des réussites de l'Humanité</h1>
  <p class="lead">En tapant n'importe quoi dans le prompt d'une obscure IA, nous avons été projetés en 2046.
  Nous en avons rapporté des souvenirs, et ils s'effacent déjà. Alors nous les avons exposés ici,
  à côté des vraies réussites de 2006 à 2026, pour qu'ils vous donnent envie de construire cet avenir.</p>
  <p class="cta"><a class="btn" href="/visite">Commencer la visite guidée</a>
  <a class="btn btn-ghost" href="/salles">Explorer les salles</a>
  <a class="btn btn-ghost" href="#jeu">Jouer avec Pingu</a></p>
  <p class="note">Le musée existe aussi en version texte : <code>curl -sL %s</code></p>
</section>
<section aria-labelledby="ephemere">
  <h2 id="ephemere">Expo éphémère : la pièce du jour</h2>
  %s
</section>
<section aria-labelledby="salles-titre" id="salles">
  <h2 id="salles-titre">Les salles</h2>
  <ul class="grid rooms">%s</ul>
</section>
%s
<section aria-labelledby="coeurs-titre">
  <h2 id="coeurs-titre">Les coups de cœur du public</h2>
  <div class="grid">%s</div>
  <p><a href="/classement">Voir tout le classement</a></p>
</section>
<section class="encart" aria-labelledby="ami-titre">
  <h2 id="ami-titre">Devenez Ami·e du Musée</h2>
  <p>Un pseudonyme suffit : pas d'e-mail, pas de mot de passe. Votre demande est examinée par l'équipe,
  et vous suivez son avancement en temps réel.</p>
  <p><a class="btn" href="/compte">Faire une demande</a></p>
</section>""" % (
        e(ctx["base"]), card(pdj, coeurs), rooms, game_section(),
        "".join(card(x, coeurs) for x in top),
    )
    return layout(ctx, "Accueil", body, "/")


def salles(ctx):
    coeurs = store.read()["coeurs"]
    parts = []
    for r in content.ROOMS:
        parts.append(
            '<section aria-labelledby="s-%s"><h2 id="s-%s"><a href="/salle/%s">%s</a></h2><p>%s</p>'
            '<div class="grid">%s</div></section>'
            % (r["id"], r["id"], r["id"], e(r["nom"]), e(r["accroche"]),
               "".join(card(x, coeurs) for x in content.room_exhibits(r["id"])))
        )
    return layout(ctx, "Les salles", "<h1>Les salles du musée</h1>" + "".join(parts), "/salles")


def salle(ctx, room):
    coeurs = store.read()["coeurs"]
    body = '<p class="crumb"><a href="/salles">Salles</a> › %s</p><h1>%s</h1><p class="lead">%s</p><div class="grid">%s</div>' % (
        e(room["nom"]), e(room["nom"]), e(room["accroche"]),
        "".join(card(x, coeurs, "h2") for x in content.room_exhibits(room["id"])))
    return layout(ctx, room["nom"], body, "/salles")


def oeuvre(ctx, x, merci=False):
    room = content.ROOMS_BY_ID[x["salle"]]
    n = store.read()["coeurs"].get(x["id"], 0)
    msg = '<p class="ok" role="status">Merci pour votre coup de cœur !</p>' if merci else ""
    body = """
<p class="crumb"><a href="/salles">Salles</a> › <a href="/salle/%s">%s</a> › %s</p>
<article class="oeuvre %s">
  <p class="annee big">%d</p>
  <h1>%s</h1>
  <p>%s</p>
  <p class="lead">%s</p>
  <p>%s</p>
  <p class="meta">Qui : %s</p>
  %s
  <form method="post" action="/oeuvre/%s/coeur" class="coeur-form">
    <button class="btn" type="submit">♥ Coup de cœur <span class="sr">pour %s</span></button>
    <span class="coeurs" aria-live="polite">%d coup(s) de cœur</span>
  </form>
  <p class="note">Depuis un terminal : <code>curl -sL -d '' %s/oeuvre/%s/coeur</code></p>
</article>""" % (room["id"], e(room["nom"]), e(x["titre"]), x["type"], x["annee"], e(x["titre"]),
                 badge(x), e(x["court"]), e(x["texte"]), e(x["qui"]), msg, x["id"], e(x["titre"]),
                 n, e(ctx["base"]), x["id"])
    return layout(ctx, x["titre"], body, "/salles")


def visite(ctx, n):
    tl = content.TIMELINE
    x = tl[n - 1]
    nav = []
    if n > 1:
        nav.append('<a class="btn btn-ghost" href="/visite/%d" rel="prev">← Étape précédente</a>' % (n - 1))
    if n < len(tl):
        nav.append('<a class="btn" href="/visite/%d" rel="next">Étape suivante →</a>' % (n + 1))
    else:
        nav.append('<a class="btn" href="/quiz">Fin de la visite : testez-vous au quiz</a>')
    body = """
<h1>Visite guidée</h1>
<p><label for="prog">Progression : étape %d sur %d</label>
<progress id="prog" max="%d" value="%d">%d / %d</progress></p>
<article class="oeuvre %s" aria-labelledby="v-titre">
  <p class="annee big">%d</p>
  <h2 id="v-titre">%s</h2>%s
  <p>%s</p>
  <p><a href="/oeuvre/%s">Voir la fiche complète</a></p>
</article>
<p class="cta">%s</p>""" % (n, len(tl), len(tl), n, n, len(tl), x["type"], x["annee"], e(x["titre"]),
                            badge(x), e(x["texte"]), x["id"], " ".join(nav))
    return layout(ctx, "Visite guidée – étape %d" % n, body, "/visite")


def frise(ctx):
    items = "".join(
        '<li class="%s"><span class="annee">%d</span> <a href="/oeuvre/%s">%s</a> %s</li>'
        % (x["type"], x["annee"], x["id"], e(x["titre"]), badge(x))
        for x in content.TIMELINE
    )
    body = ('<h1>Frise 2006 → 2046</h1><p class="lead">Le passé réel, puis les souvenirs du futur. '
            "La ligne pointillée marque 2026, le présent.</p><ol class=\"frise\">%s</ol>" % items)
    return layout(ctx, "Frise chronologique", body, "/frise")


def quiz_index(ctx):
    items = "".join('<li><a href="/quiz/%d">%s</a></li>' % (i, e(q["q"])) for i, q in enumerate(content.QUIZ, 1))
    body = "<h1>Quiz du musée</h1><p>%d questions sur les pièces exposées. Les réponses sont comptées de façon anonyme." \
           "</p><ol>%s</ol><p><a class=\"btn\" href=\"/quiz/1\">Commencer</a></p>" % (len(content.QUIZ), items)
    return layout(ctx, "Quiz", body, "/quiz")


def quiz_stats_html(i):
    q = content.QUIZ[i - 1]
    counts = store.read()["quiz"].get(str(i), {})
    total = sum(counts.values()) or 1
    rows = "".join(
        '<tr%s><th scope="row">%s) %s</th><td><meter min="0" max="%d" value="%d"></meter></td><td>%d</td></tr>'
        % (' class="bonne"' if k == q["bonne"] else "", k, e(v), total, counts.get(k, 0), counts.get(k, 0))
        for k, v in q["choix"].items()
    )
    return ('<table class="stats"><caption>Réponses du public (même compteur que la version terminal)</caption>'
            "<thead><tr><th scope=\"col\">Réponse</th><th scope=\"col\">Part</th><th scope=\"col\">Nombre</th></tr></thead>"
            "<tbody>%s</tbody></table>" % rows)


def quiz_q(ctx, i, answered=None):
    q = content.QUIZ[i - 1]
    if answered:
        ok = answered == q["bonne"]
        res = ('<p class="%s" role="status">%s</p>' % (
            "ok" if ok else "ko",
            "Bonne réponse !" if ok else "Raté : la bonne réponse était %s) %s." % (q["bonne"], e(q["choix"][q["bonne"]]))))
        nxt = ('<a class="btn" href="/quiz/%d">Question suivante</a>' % (i + 1)) if i < len(content.QUIZ) \
            else '<a class="btn" href="/classement">Quiz terminé : voir les coups de cœur</a>'
        inner = res + quiz_stats_html(i) + '<p><a href="/oeuvre/%s">En savoir plus sur cette pièce</a></p><p>%s</p>' % (q["oeuvre"], nxt)
    else:
        radios = "".join(
            '<div class="choix"><input type="radio" name="reponse" id="r-%s" value="%s" required>'
            '<label for="r-%s">%s) %s</label></div>' % (k, k, k, k, e(v)) for k, v in q["choix"].items()
        )
        inner = ('<form method="post" action="/quiz/%d"><fieldset><legend>%s</legend>%s</fieldset>'
                 '<p><button class="btn" type="submit">Valider</button></p></form>' % (i, e(q["q"]), radios))
    body = "<h1>Quiz · question %d / %d</h1>%s" % (i, len(content.QUIZ), inner)
    return layout(ctx, "Quiz – question %d" % i, body, "/quiz")


def classement(ctx):
    coeurs = store.read()["coeurs"]
    ranked = sorted(content.EXHIBITS, key=lambda x: (-coeurs.get(x["id"], 0), x["annee"]))
    rows = "".join(
        '<tr><td>%d</td><th scope="row"><a href="/oeuvre/%s">%s</a></th><td>%d</td><td>%d</td></tr>'
        % (k, x["id"], e(x["titre"]), x["annee"], coeurs.get(x["id"], 0))
        for k, x in enumerate(ranked, 1)
    )
    body = ('<h1>Classement des coups de cœur</h1><table class="stats"><caption>Toutes les pièces, '
            "par nombre de coups de cœur (web et terminal confondus)</caption><thead><tr><th scope=\"col\">Rang</th>"
            "<th scope=\"col\">Pièce</th><th scope=\"col\">Année</th><th scope=\"col\">Coups de cœur</th></tr></thead>"
            "<tbody>%s</tbody></table>" % rows)
    return layout(ctx, "Classement", body, "/salles")


def statistiques(ctx):
    st = stats.summary()
    jours = "".join("<tr><th scope=\"row\">%s</th><td>%d</td></tr>" % (d, n) for d, n in st["jours"])
    top = "".join("<tr><th scope=\"row\">%s</th><td>%d</td></tr>" % (e(p), n) for p, n in st["top"])
    rec = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (t, e(p), c) for t, p, c in st["recentes"])
    body = """
<h1>Statistiques publiques</h1>
<p class="lead">Mesure d'audience maison, exécutée sur notre serveur : ni cookie, ni adresse IP, ni
identifiant. Elle est exemptée de consentement, et publique (<a href="/confidentialite">détails</a>).</p>
<p class="kpis"><span><b>%d</b> pages vues</span><span><b>%d</b> aujourd'hui</span>
<span><b>%d</b> via navigateur</span><span><b>%d</b> via terminal</span></p>
<h2>Dernières visites</h2>
<table class="stats"><caption>Effacées après 24 h. Heure, page, type de client : rien d'autre.</caption>
<thead><tr><th scope="col">Heure</th><th scope="col">Page</th><th scope="col">Client</th></tr></thead><tbody>%s</tbody></table>
<h2>Par jour</h2>
<table class="stats"><caption>14 derniers jours</caption><thead><tr><th scope="col">Jour</th><th scope="col">Pages vues</th></tr></thead><tbody>%s</tbody></table>
<h2>Pages les plus vues</h2>
<table class="stats"><caption>Tous jours confondus</caption><thead><tr><th scope="col">Page</th><th scope="col">Vues</th></tr></thead><tbody>%s</tbody></table>
""" % (st["total"], st["aujourdhui"], st["clients"].get("web", 0), st["clients"].get("terminal", 0), rec, jours, top)
    return layout(ctx, "Statistiques", body, "/statistiques")


def legal_page(ctx, title, sections, path):
    parts = "".join(
        "<section><h2>%s</h2>%s</section>" % (e(h), "".join("<p>%s</p>" % e(p) for p in ps))
        for h, ps in sections
    )
    return layout(ctx, title, "<h1>%s</h1>%s" % (e(title), parts), path)


def anim(ctx):
    body = ("<h1>Le voyage de Pingu</h1><p>Cette animation est faite pour le terminal. Essayez :</p>"
            "<pre><code>curl -sL %s/anim</code></pre><p>Sous Windows, tapez <code>curl.exe</code>.</p>" % e(ctx["base"]))
    return layout(ctx, "Animation terminal", body)


def not_found(ctx):
    return layout(ctx, "Page introuvable", "<h1>Salle introuvable</h1><p>Ce souvenir s'est peut-être déjà effacé. "
                  '<a href="/">Retour à l\'accueil</a>.</p>')


# ------------------------------------------------------------- comptes
def compte(ctx, erreur=""):
    err = '<p class="ko" role="alert">%s</p>' % e(erreur) if erreur else ""
    body = """
<h1>Devenir Ami·e du Musée</h1>
<p class="lead">Les Ami·es du Musée ont un espace personnel, une salle favorite et participent à la vie du musée.</p>
<ol class="steps" aria-label="Les étapes">
  <li><b>Demande</b> : vous choisissez un pseudonyme.</li>
  <li><b>Examen</b> : un·e administrateur·rice accepte, refuse ou met la demande en pause.</li>
  <li><b>Suivi en temps réel</b> sur votre lien personnel.</li>
  <li><b>Bienvenue</b> : récapitulatif et prise en main guidée.</li>
  <li><b>Départ</b> quand vous voulez : fermeture programmée, rappel, effacement.</li>
</ol>
%s
<form method="post" action="/compte/demande" class="panel">
  <h2>Votre demande</h2>
  <p><label for="pseudo">Pseudonyme <span aria-hidden="true">*</span></label>
  <input id="pseudo" name="pseudo" required maxlength="40" autocomplete="nickname" aria-describedby="pseudo-aide">
  <span id="pseudo-aide" class="note">Inutile de donner votre vrai nom. 40 caractères maximum.</span></p>
  <p><label for="motif">Pourquoi voulez-vous devenir Ami·e ? (facultatif)</label>
  <textarea id="motif" name="motif" maxlength="300" rows="3" aria-describedby="motif-aide"></textarea>
  <span id="motif-aide" class="note">300 caractères maximum. N'y mettez pas de données personnelles.</span></p>
  <p class="note">Nous ne demandons pas d'e-mail. Après envoi, vous obtiendrez un <strong>lien personnel</strong> :
  conservez-le, c'est votre seul accès. Données conservées selon notre
  <a href="/confidentialite">politique de confidentialité</a>.</p>
  <p><button class="btn" type="submit">Envoyer la demande</button></p>
</form>""" % err
    return layout(ctx, "Devenir Ami·e du Musée", body, "/compte")


def _timeline(d):
    order = ["envoyee", "en_cours", "validee"]
    if d["statut"] == "refusee":
        order = ["envoyee", "en_cours", "refusee"]
    if d["statut"] in ("fermeture_programmee", "fermee"):
        order = ["envoyee", "en_cours", "validee", "fermeture_programmee", "fermee"]
    seen = {h["statut"] for h in d["historique"]}
    cur = d["statut"]
    items = []
    for s_ in order:
        state = "fait" if s_ in seen else "afaire"
        if s_ == cur or (cur == "en_pause" and s_ == "en_cours"):
            state = "actuel"
        label = accounts.STATUTS[s_]
        if cur == "en_pause" and s_ == "en_cours":
            label = "En pause (examen suspendu)"
        items.append('<li class="%s"%s>%s</li>' % (state, ' aria-current="step"' if state == "actuel" else "", label))
    return '<ol class="timeline" id="timeline">%s</ol>' % "".join(items)


def _inbox(d, dest="demandeur"):
    msgs = [m for m in d["boite"] if m["dest"] == dest]
    if not msgs:
        return "<p>Aucun message.</p>"
    return '<ul class="inbox">%s</ul>' % "".join(
        "<li><p class=\"meta\">%s</p><p><b>%s</b></p><p>%s</p></li>" % (accounts.fmt(m["t"]), e(m["sujet"]), e(m["corps"]))
        for m in reversed(msgs)
    )


def suivi(ctx, d, flash=""):
    tok = d["token"]
    link = ctx["base"] + "/compte/suivi/" + tok
    flash_html = '<p class="ok" role="status">%s</p>' % e(flash) if flash else ""
    statut = d["statut"]
    parts = [flash_html, "<h1>Demande %s</h1>" % e(d["id"])]
    parts.append(
        '<section class="panel" aria-labelledby="statut-titre"><h2 id="statut-titre">Statut</h2>'
        '<p class="statut-courant">Statut actuel : <strong id="statut-libelle" data-poll="/api/demande/%s" '
        'data-statut="%s">%s</strong></p>%s'
        '<p id="statut-annonce" class="sr" role="status" aria-live="polite"></p>'
        '<p class="note">Cette page se met à jour toute seule (toutes les 5 secondes, seulement si elle est affichée). '
        '<a href="/compte/suivi/%s">Actualiser</a></p></section>'
        % (tok, statut, accounts.STATUTS[statut], _timeline(d), tok)
    )
    if statut in ("envoyee", "en_cours", "en_pause"):
        parts.append(
            '<section class="panel"><h2>Votre lien personnel</h2><p>Conservez-le (favori, gestionnaire de mots de passe) :</p>'
            '<p><input class="lien" readonly value="%s" aria-label="Lien personnel"> '
            '<button class="btn btn-ghost" type="button" data-copy="%s">Copier</button></p></section>' % (e(link), e(link)))
    if statut in ("validee", "fermeture_programmee"):
        c = d["compte"]
        done = d["onboarding"]
        steps = "".join(
            '<li class="%s"><a href="/compte/%s/bienvenue/%d">%s</a>%s</li>'
            % ("fait" if k in done else "afaire", tok, i, label, " <span class=\"badge reel\">fait</span>" if k in done else "")
            for i, (k, label) in enumerate(accounts.ONBOARDING, 1)
        )
        fav = content.ROOMS_BY_ID.get(d["salle_favorite"] or "", {}).get("nom", "pas encore choisie")
        parts.append(
            '<section class="panel recap" aria-labelledby="recap-titre"><h2 id="recap-titre">Récapitulatif de votre compte</h2>'
            "<dl><dt>Identifiant</dt><dd><code>%s</code></dd><dt>Accès</dt><dd>Votre lien personnel : "
            '<input class="lien" readonly value="%s" aria-label="Lien personnel"> <button class="btn btn-ghost" type="button" data-copy="%s">Copier</button></dd>'
            "<dt>Actif depuis</dt><dd>%s</dd><dt>Salle favorite</dt><dd>%s</dd></dl>"
            "<h3>Prochaines étapes (%d/%d)</h3><ol class=\"steps\">%s</ol>"
            '<p><a class="btn" href="/compte/%s/bienvenue/1">%s</a> '
            '<a class="btn btn-ghost" href="/compte/%s/export">Télécharger mes données (JSON)</a></p></section>'
            % (e(c["identifiant"]), e(link), e(link), accounts.fmt(c["active_le"]), e(fav), len(done), len(accounts.ONBOARDING),
               steps, tok, "Reprendre la prise en main" if done else "Commencer la prise en main", tok)
        )
    if statut == "validee":
        delais = "".join('<div class="choix"><input type="radio" name="delai" id="dl-%s" value="%s"%s><label for="dl-%s">%s</label></div>'
                         % (k, k, " checked" if k == "30j" else "", k, v[0]) for k, v in accounts.DELAIS_FERMETURE.items())
        cons = "".join('<div class="choix"><input type="radio" name="conservation" id="cs-%s" value="%s"%s><label for="cs-%s">%s</label></div>'
                       % (k, k, " checked" if k == "standard" else "", k, v[0]) for k, v in accounts.CONSERVATION.items())
        parts.append(
            '<section class="panel" aria-labelledby="depart-titre"><h2 id="depart-titre">Fermer mon compte</h2>'
            "<p>La fermeture est programmée : vous recevez un rappel avant l'échéance et pouvez annuler jusque-là.</p>"
            '<form method="post" action="/compte/%s/fermeture"><fieldset><legend>Quand ?</legend>%s</fieldset>'
            "<fieldset><legend>Combien de temps garder vos données après la fermeture ?</legend>%s</fieldset>"
            '<p><button class="btn btn-danger" type="submit">Programmer la fermeture</button></p></form></section>'
            % (tok, delais, cons)
        )
    if statut == "fermeture_programmee":
        f = d["fermeture"]
        parts.append(
            '<section class="panel alerte" aria-labelledby="depart-titre"><h2 id="depart-titre">Fermeture programmée</h2>'
            "<p>Votre compte fermera le <strong>%s</strong>. Rappel prévu le %s%s.</p>"
            "<p>Conservation après fermeture : %s.</p>"
            '<form method="post" action="/compte/%s/annuler-fermeture"><button class="btn" type="submit">Annuler la fermeture</button></form></section>'
            % (accounts.fmt(f["date"]), accounts.fmt(f["rappel"]), " (envoyé)" if f["rappel_envoye"] else "",
               e(accounts.CONSERVATION[f["conservation"]][0]), tok)
        )
    if statut == "fermee":
        parts.append('<section class="panel"><h2>Compte fermé</h2><p>Merci d\'avoir été Ami·e du Musée. '
                     "Vos données seront effacées le %s.</p></section>" % accounts.fmt(d["purge_apres"]))
    if statut == "refusee":
        parts.append('<section class="panel"><h2>Demande refusée</h2><p>Les informations de la demande seront effacées le %s. '
                     'Vous pouvez faire une <a href="/compte">nouvelle demande</a>.</p></section>' % accounts.fmt(d["purge_apres"]))
    parts.append('<section class="panel" aria-labelledby="boite-titre"><h2 id="boite-titre">Boîte de réception</h2>'
                 '<p class="note">Récapitulatifs et rappels arrivent ici (aucun e-mail n\'est envoyé).</p>%s</section>' % _inbox(d))
    return layout(ctx, "Suivi de la demande %s" % d["id"], "".join(parts), "/compte")


def bienvenue(ctx, d, n):
    tok = d["token"]
    key, label = accounts.ONBOARDING[n - 1]
    total = len(accounts.ONBOARDING)
    if key == "espace":
        inner = ("<p>Votre espace rassemble votre statut, le récapitulatif du compte et votre boîte de réception. "
                 "Il n'y a pas de mot de passe : <strong>votre lien personnel est votre clé</strong>. "
                 "Ne le partagez pas.</p>")
    elif key == "salle":
        opts = "".join('<div class="choix"><input type="radio" name="salle" id="sf-%s" value="%s"%s required><label for="sf-%s">%s</label></div>'
                       % (r["id"], r["id"], " checked" if d["salle_favorite"] == r["id"] else "", r["id"], e(r["nom"]))
                       for r in content.ROOMS)
        inner = "<fieldset><legend>Quelle salle préférez-vous ?</legend>%s</fieldset>" % opts
    else:
        inner = ("<p>Vous pouvez à tout moment télécharger vos données (bouton « Télécharger mes données ») et "
                 "programmer la fermeture de votre compte depuis votre espace. Vous choisirez alors le délai et la "
                 "durée de conservation ; un rappel vous sera envoyé avant la fermeture. "
                 'Tout est détaillé dans la <a href="/confidentialite">politique de confidentialité</a>.</p>')
    nxt = "Terminer" if n == total else "Étape suivante"
    body = """
<p class="crumb"><a href="/compte/suivi/%s">Mon espace</a> › Prise en main</p>
<h1>Bienvenue ! Étape %d sur %d</h1>
<p><label for="onb">Progression</label> <progress id="onb" max="%d" value="%d">%d/%d</progress></p>
<form method="post" action="/compte/%s/bienvenue/%d" class="panel">
<h2>%s</h2>%s
<p>%s<button class="btn" type="submit">%s</button></p>
</form>""" % (tok, n, total, total, n, n, total, tok, n, label, inner,
              ('<a class="btn btn-ghost" href="/compte/%s/bienvenue/%d">Étape précédente</a> ' % (tok, n - 1)) if n > 1 else "",
              nxt)
    return layout(ctx, "Prise en main – étape %d" % n, body, "/compte")


# --------------------------------------------------------------- admin
def admin_login(ctx, erreur=False):
    err = '<p class="ko" role="alert">Mot de passe incorrect.</p>' if erreur else ""
    body = """<h1>Administration</h1>%s
<form method="post" action="/admin/connexion" class="panel">
<p><label for="mdp">Mot de passe administrateur</label>
<input id="mdp" type="password" name="mdp" required autocomplete="current-password"></p>
<p class="note">La connexion dépose un cookie de session strictement nécessaire (admin_session).</p>
<p><button class="btn" type="submit">Se connecter</button></p></form>""" % err
    return layout(ctx, "Administration", body)


def admin_dashboard(ctx):
    db = store.read()
    demandes = sorted(db["demandes"].values(), key=lambda d: -d["cree"])
    rows = []
    for d in demandes:
        acts = []
        for act, label, cls in (("examiner", "Examiner", "btn-ghost"), ("pause", "Mettre en pause", "btn-ghost"),
                                ("valider", "Valider", ""), ("refuser", "Refuser", "btn-danger")):
            if d["statut"] in accounts.ACTIONS_ADMIN[act]:
                acts.append('<button class="btn %s" name="action" value="%s">%s</button>' % (cls, act, label))
        form = ""
        if acts:
            form = ('<form method="post" action="/admin/demande/%s"><label for="n-%s" class="sr">Note pour %s</label>'
                    '<input id="n-%s" name="note" placeholder="Note / motif (facultatif)" maxlength="200"> %s</form>'
                    % (d["id"], d["id"], d["id"], d["id"], " ".join(acts)))
        rows.append(
            "<tr><th scope=\"row\">%s</th><td>%s</td><td>%s</td><td>%s</td><td><span class=\"badge\">%s</span></td><td>%s</td></tr>"
            % (e(d["id"]), e(d["pseudo"]), e(d["motif"]) or "—", accounts.fmt(d["cree"]), accounts.STATUTS[d["statut"]], form)
        )
    admin_msgs = []
    for d in demandes:
        admin_msgs += [m for m in d["boite"] if m["dest"] == "admin"]
    admin_msgs.sort(key=lambda m: -m["t"])
    inbox = "".join("<li><p class=\"meta\">%s</p><p><b>%s</b> – %s</p></li>" % (accounts.fmt(m["t"]), e(m["sujet"]), e(m["corps"]))
                    for m in admin_msgs[:20]) or "<li>Aucun message.</li>"
    body = """<h1>Administration des demandes</h1>
<form method="post" action="/admin/deconnexion"><button class="btn btn-ghost">Se déconnecter</button></form>
<table class="stats admin"><caption>%d demande(s). Les actions disponibles dépendent du statut.</caption>
<thead><tr><th scope="col">N°</th><th scope="col">Pseudonyme</th><th scope="col">Motif</th><th scope="col">Reçue le</th>
<th scope="col">Statut</th><th scope="col">Décision</th></tr></thead><tbody>%s</tbody></table>
<section class="panel"><h2>Boîte de réception administrateur</h2><ul class="inbox">%s</ul></section>""" % (
        len(demandes), "".join(rows) or '<tr><td colspan="6">Aucune demande.</td></tr>', inbox)
    return layout(ctx, "Administration", body)
