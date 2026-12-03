"""Musée 2046 — serveur HTTP sans dépendance (bibliothèque standard Python).

Une seule application, deux clients (défi « curl-moi ça ») :
  - un navigateur reçoit du HTML ;
  - curl (ou tout client qui ne demande pas text/html) reçoit du texte brut
    sur 80 colonnes.

Lancer :  python app.py            (port 8000, ou variable PORT)
"""
import hmac
import json
import mimetypes
import os
import re
import secrets
import sys
import time
import urllib.parse
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from musee import accounts, config, content, legal, pages, stats, store, term

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
TERMINAL_UA = re.compile(r"^(curl|wget|httpie|xh|lynx|links|w3m|fetch|powershell)", re.I)
ADMIN_SESSIONS = {}  # jeton -> expiration (en mémoire uniquement)
SESSION_TTL = 8 * 3600
_static_cache = {}


class Handler(BaseHTTPRequestHandler):
    server_version = "Musee2046"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # Pas d'adresse IP dans les journaux (cohérent avec la politique de confidentialité).
    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    # ----------------------------------------------------------- utilitaires
    @property
    def base(self):
        if config.BASE_URL:
            return config.BASE_URL
        host = self.headers.get("Host", "localhost:%d" % config.PORT)
        proto = self.headers.get("X-Forwarded-Proto", "http").split(",")[0].strip()
        return "%s://%s" % (proto, host)

    def is_terminal(self, path):
        if path.startswith(("/static/", "/api/")):
            return False
        q = self.query
        if "format" in q:
            return q["format"][0] in ("txt", "text", "terminal")
        ua = self.headers.get("User-Agent", "")
        accept = self.headers.get("Accept", "")
        if TERMINAL_UA.match(ua):
            return True
        return "text/html" not in accept

    def use_color(self):
        return "nocolor" not in self.query and not self.headers.get("NO_COLOR")

    def send(self, status, body, ctype="text/html; charset=utf-8", headers=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Vary", "User-Agent, Accept")
        if ctype.startswith("text/html"):
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
                "form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def redirect(self, location, headers=None):
        h = {"Location": location}
        h.update(headers or {})
        self.send(303, "", headers=h)
        return 303

    def read_form(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(min(n, 10_000)).decode("utf-8", "replace") if n else ""
        return {k: v[0] for k, v in urllib.parse.parse_qs(raw, keep_blank_values=True).items()}

    def ctx(self):
        return {"base": self.base, "path": self.path_only}

    def is_admin(self):
        c = cookies.SimpleCookie(self.headers.get("Cookie", ""))
        tok = c.get("admin_session")
        if not tok:
            return False
        exp = ADMIN_SESSIONS.get(tok.value)
        return bool(exp and exp > time.time())

    # ------------------------------------------------------------- dispatch
    def parse(self):
        u = urllib.parse.urlsplit(self.path)
        self.path_only = u.path.rstrip("/") or "/"
        self.query = urllib.parse.parse_qs(u.query, keep_blank_values=True)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        self.parse()
        try:
            self.route("GET")
        except BrokenPipeError:
            pass

    def do_POST(self):
        self.parse()
        self.route("POST")

    def route(self, method):
        p = self.path_only
        if p.startswith("/static/"):
            return self.static(p[len("/static/"):])
        if p == "/favicon.ico":
            return self.static("pingu.svg")
        if p == "/robots.txt":
            return self.send(200, "User-agent: *\nDisallow: /compte/\nDisallow: /admin\n", "text/plain; charset=utf-8")
        term_mode = self.is_terminal(p)
        for pattern, methods, fn in ROUTES:
            m = pattern.fullmatch(p)
            if m and method in methods:
                status = fn(self, method, term_mode, *m.groups())
                if method == "GET" and status in (None, 200):
                    stats.record(p, "terminal" if term_mode else "web")
                return
        self.out(404, term_mode, lambda s: term.not_found(s), lambda: pages.not_found(self.ctx()))

    def out(self, status, term_mode, term_fn, html_fn):
        if term_mode:
            s = term.Screen(self.base, self.use_color())
            term_fn(s)
            self.send(status, s.render(), "text/plain; charset=utf-8")
        else:
            self.send(status, html_fn())
        return status

    def static(self, name):
        name = os.path.basename(name)
        path = os.path.join(STATIC_DIR, name)
        if not os.path.isfile(path):
            return self.send(404, "introuvable", "text/plain; charset=utf-8")
        mtime = os.path.getmtime(path)
        cached = _static_cache.get(name)
        if not cached or cached[0] != mtime:  # GreenSkill : lecture disque une seule fois
            with open(path, "rb") as f:
                cached = (mtime, f.read())
            _static_cache[name] = cached
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith(("javascript", "svg+xml")):
            ctype += "; charset=utf-8"
        etag = '"%x"' % int(mtime)
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send(200, cached[1], ctype, {"Cache-Control": "public, max-age=3600", "ETag": etag})


# ------------------------------------------------------------------ routes
def r_home(h, m, t):
    return h.out(200, t, term.home, lambda: pages.home(h.ctx()))


def r_aide(h, m, t):
    if not t:
        return h.redirect("/")
    return h.out(200, t, term.aide, None)


def r_salles(h, m, t):
    return h.out(200, t, term.salles, lambda: pages.salles(h.ctx()))


def r_salle(h, m, t, rid):
    room = content.ROOMS_BY_ID.get(rid)
    if not room:
        return h.out(404, t, term.not_found, lambda: pages.not_found(h.ctx()))
    return h.out(200, t, lambda s: term.salle(s, room), lambda: pages.salle(h.ctx(), room))


def r_oeuvre(h, m, t, oid):
    x = content.EXHIBITS_BY_ID.get(oid)
    if not x:
        return h.out(404, t, term.not_found, lambda: pages.not_found(h.ctx()))
    merci = "merci" in h.query
    return h.out(200, t, lambda s: term.oeuvre(s, x), lambda: pages.oeuvre(h.ctx(), x, merci))


def r_coeur(h, m, t, oid):
    x = content.EXHIBITS_BY_ID.get(oid)
    if not x:
        return h.out(404, t, term.not_found, lambda: pages.not_found(h.ctx()))
    if m == "GET":
        if t:
            return h.out(200, t, lambda s: term.oeuvre(s, x), None)
        return h.redirect("/oeuvre/" + oid)
    h.read_form()
    with store.transaction() as db:
        db["coeurs"][oid] = db["coeurs"].get(oid, 0) + 1
    if t:
        return h.out(200, t, lambda s: term.coeur(s, x), None)
    return h.redirect("/oeuvre/%s?merci" % oid)


def r_visite(h, m, t, n=None):
    n = int(n or 1)
    if not 1 <= n <= len(content.TIMELINE):
        return h.out(404, t, term.not_found, lambda: pages.not_found(h.ctx()))
    return h.out(200, t, lambda s: term.visite(s, n), lambda: pages.visite(h.ctx(), n))


def r_frise(h, m, t):
    return h.out(200, t, term.frise, lambda: pages.frise(h.ctx()))


def r_quiz(h, m, t):
    return h.out(200, t, term.quiz_index, lambda: pages.quiz_index(h.ctx()))


def r_quiz_q(h, m, t, n):
    i = int(n)
    if not 1 <= i <= len(content.QUIZ):
        return h.out(404, t, term.not_found, lambda: pages.not_found(h.ctx()))
    answered = None
    if m == "POST":
        rep = h.read_form().get("reponse", "").strip().lower()[:1]
        if rep in content.QUIZ[i - 1]["choix"]:
            answered = rep
            with store.transaction() as db:
                qd = db["quiz"].setdefault(str(i), {})
                qd[rep] = qd.get(rep, 0) + 1
    return h.out(200, t, lambda s: term.quiz_q(s, i, answered), lambda: pages.quiz_q(h.ctx(), i, answered))


def r_classement(h, m, t):
    return h.out(200, t, term.classement, lambda: pages.classement(h.ctx()))


def r_stats(h, m, t):
    return h.out(200, t, term.statistiques, lambda: pages.statistiques(h.ctx()))


def r_mentions(h, m, t):
    return h.out(200, t, lambda s: term.legal_page(s, "Mentions légales", legal.mentions()),
                 lambda: pages.legal_page(h.ctx(), "Mentions légales", legal.mentions(), "/mentions-legales"))


def r_confid(h, m, t):
    return h.out(200, t, lambda s: term.legal_page(s, "Politique de confidentialité", legal.confidentialite()),
                 lambda: pages.legal_page(h.ctx(), "Politique de confidentialité", legal.confidentialite(), "/confidentialite"))


def r_access(h, m, t):
    return h.out(200, t, lambda s: term.legal_page(s, "Déclaration d'accessibilité", legal.accessibilite()),
                 lambda: pages.legal_page(h.ctx(), "Déclaration d'accessibilité", legal.accessibilite(), "/accessibilite"))


def r_jeu(h, m, t):
    if not t:
        return h.redirect("/#jeu")
    return h.out(200, t, term.jeu, None)


def r_anim(h, m, t):
    if not t:
        return h.out(200, t, None, lambda: pages.anim(h.ctx()))
    # Réponse en flux : pas de Content-Length, connexion fermée à la fin.
    h.send_response(200)
    h.send_header("Content-Type", "text/plain; charset=utf-8")
    h.send_header("Cache-Control", "no-store")
    h.send_header("Connection", "close")
    h.end_headers()
    h.close_connection = True
    if h.command == "HEAD":
        return 200

    def write(txt):
        h.wfile.write(txt.encode("utf-8"))
        h.wfile.flush()

    try:
        term.stream_animation(write, h.base, h.use_color())
    except (BrokenPipeError, ConnectionResetError):
        pass
    return 200


# ------------------------------------------------------------ comptes
def web_only(what):
    def deco(fn):
        def wrapper(h, m, t, *args):
            if t:
                h.send(200, term.web_only_screen(h.base, h.use_color(), what), "text/plain; charset=utf-8")
                return 200
            return fn(h, m, t, *args)
        return wrapper
    return deco


@web_only("Devenir Ami·e du Musée")
def r_compte(h, m, t):
    return h.out(200, t, None, lambda: pages.compte(h.ctx()))


@web_only("Devenir Ami·e du Musée")
def r_demande(h, m, t):
    f = h.read_form()
    try:
        token = accounts.create(f.get("pseudo", ""), f.get("motif", ""))
    except ValueError as exc:
        return h.out(400, t, None, lambda: pages.compte(h.ctx(), str(exc)))
    return h.redirect("/compte/suivi/%s?nouveau" % token)


def _get_demande(h, t, token):
    d = accounts.get(token)
    if not d:
        h.out(404, t, term.not_found, lambda: pages.layout(
            h.ctx(), "Lien inconnu", "<h1>Lien inconnu ou expiré</h1><p>Cette demande n'existe pas ou ses données "
            "ont été effacées. <a href=\"/compte\">Faire une demande</a>.</p>"))
    return d


@web_only("Suivi de demande")
def r_suivi(h, m, t, token):
    d = _get_demande(h, t, token)
    if not d:
        return 404
    flash = ""
    if "nouveau" in h.query:
        flash = "Demande envoyée ! Gardez précieusement le lien de cette page."
    elif "fermeture" in h.query:
        flash = "Fermeture programmée. Vous pouvez encore l'annuler."
    elif "annulee" in h.query:
        flash = "Fermeture annulée : votre compte reste actif."
    elif "bienvenue" in h.query:
        flash = "Prise en main terminée. Bonne visite !"
    return h.out(200, t, None, lambda: pages.suivi(h.ctx(), d, flash))


def r_api_demande(h, m, t, token):
    d = accounts.get(token)
    if not d:
        return h.send(404, json.dumps({"erreur": "inconnue"}), "application/json; charset=utf-8")
    h.send(200, json.dumps(accounts.public_view(d), ensure_ascii=False), "application/json; charset=utf-8",
           {"Cache-Control": "no-store"})
    return 200


@web_only("Prise en main")
def r_bienvenue(h, m, t, token, n):
    d = _get_demande(h, t, token)
    if not d:
        return 404
    n = int(n)
    if d["statut"] not in ("validee", "fermeture_programmee") or not 1 <= n <= len(accounts.ONBOARDING):
        return h.redirect("/compte/suivi/" + token)
    if m == "POST":
        f = h.read_form()
        accounts.onboarding_done(token, accounts.ONBOARDING[n - 1][0], f.get("salle"))
        if n < len(accounts.ONBOARDING):
            return h.redirect("/compte/%s/bienvenue/%d" % (token, n + 1))
        return h.redirect("/compte/suivi/%s?bienvenue" % token)
    return h.out(200, t, None, lambda: pages.bienvenue(h.ctx(), d, n))


@web_only("Fermeture de compte")
def r_fermeture(h, m, t, token):
    f = h.read_form()
    accounts.schedule_closure(token, f.get("delai", ""), f.get("conservation", ""))
    return h.redirect("/compte/suivi/%s?fermeture" % token)


@web_only("Fermeture de compte")
def r_annuler(h, m, t, token):
    accounts.cancel_closure(token)
    return h.redirect("/compte/suivi/%s?annulee" % token)


@web_only("Export de données")
def r_export(h, m, t, token):
    d = _get_demande(h, t, token)
    if not d:
        return 404
    data = {k: v for k, v in d.items() if k != "token"}
    h.send(200, json.dumps(data, ensure_ascii=False, indent=2), "application/json; charset=utf-8",
           {"Content-Disposition": 'attachment; filename="mes-donnees-musee2046.json"', "Cache-Control": "no-store"})
    return 200


# --------------------------------------------------------------- admin
@web_only("Administration")
def r_admin(h, m, t):
    if not h.is_admin():
        return h.out(200, t, None, lambda: pages.admin_login(h.ctx()))
    accounts.tick_all()
    return h.out(200, t, None, lambda: pages.admin_dashboard(h.ctx()))


@web_only("Administration")
def r_admin_login(h, m, t):
    f = h.read_form()
    if not hmac.compare_digest(f.get("mdp", "").encode(), config.ADMIN_PASSWORD.encode()):
        time.sleep(0.5)
        return h.out(401, t, None, lambda: pages.admin_login(h.ctx(), True))
    tok = secrets.token_urlsafe(24)
    ADMIN_SESSIONS[tok] = time.time() + SESSION_TTL
    secure = "; Secure" if h.base.startswith("https") else ""
    return h.redirect("/admin", {"Set-Cookie": "admin_session=%s; HttpOnly; SameSite=Strict; Path=/%s" % (tok, secure)})


@web_only("Administration")
def r_admin_logout(h, m, t):
    c = cookies.SimpleCookie(h.headers.get("Cookie", ""))
    if c.get("admin_session"):
        ADMIN_SESSIONS.pop(c["admin_session"].value, None)
    return h.redirect("/", {"Set-Cookie": "admin_session=; Max-Age=0; Path=/"})


@web_only("Administration")
def r_admin_action(h, m, t, num):
    if not h.is_admin():
        return h.redirect("/admin")
    f = h.read_form()
    accounts.admin_action(num, f.get("action", ""), f.get("note", ""))
    return h.redirect("/admin")


R = re.compile
ROUTES = [
    (R(r"/"), ("GET",), r_home),
    (R(r"/aide"), ("GET",), r_aide),
    (R(r"/salles"), ("GET",), r_salles),
    (R(r"/salle/([a-z-]+)"), ("GET",), r_salle),
    (R(r"/oeuvre/([a-z0-9-]+)"), ("GET",), r_oeuvre),
    (R(r"/oeuvre/([a-z0-9-]+)/coeur"), ("GET", "POST"), r_coeur),
    (R(r"/visite"), ("GET",), r_visite),
    (R(r"/visite/(\d{1,3})"), ("GET",), r_visite),
    (R(r"/frise"), ("GET",), r_frise),
    (R(r"/quiz"), ("GET",), r_quiz),
    (R(r"/quiz/(\d{1,2})"), ("GET", "POST"), r_quiz_q),
    (R(r"/classement"), ("GET",), r_classement),
    (R(r"/(?:statistiques|stats)"), ("GET",), r_stats),
    (R(r"/mentions-legales"), ("GET",), r_mentions),
    (R(r"/confidentialite"), ("GET",), r_confid),
    (R(r"/accessibilite"), ("GET",), r_access),
    (R(r"/jeu"), ("GET",), r_jeu),
    (R(r"/anim"), ("GET",), r_anim),
    (R(r"/compte"), ("GET",), r_compte),
    (R(r"/compte/demande"), ("POST",), r_demande),
    (R(r"/compte/suivi/([A-Za-z0-9_-]{16,})"), ("GET",), r_suivi),
    (R(r"/api/demande/([A-Za-z0-9_-]{16,})"), ("GET",), r_api_demande),
    (R(r"/compte/([A-Za-z0-9_-]{16,})/bienvenue/(\d)"), ("GET", "POST"), r_bienvenue),
    (R(r"/compte/([A-Za-z0-9_-]{16,})/fermeture"), ("POST",), r_fermeture),
    (R(r"/compte/([A-Za-z0-9_-]{16,})/annuler-fermeture"), ("POST",), r_annuler),
    (R(r"/compte/([A-Za-z0-9_-]{16,})/export"), ("GET",), r_export),
    (R(r"/admin"), ("GET",), r_admin),
    (R(r"/admin/connexion"), ("POST",), r_admin_login),
    (R(r"/admin/deconnexion"), ("POST",), r_admin_logout),
    (R(r"/admin/demande/(D-\d+)"), ("POST",), r_admin_action),
]


def main():
    store.load()
    stats.purge_old_days()
    accounts.tick_all()
    store.start_background_flush()
    accounts.start_scheduler()
    srv = ThreadingHTTPServer((config.HOST, config.PORT), Handler)
    srv.daemon_threads = True
    print("Musée 2046 : http://localhost:%d  (curl -sL http://localhost:%d)" % (config.PORT, config.PORT))
    if config.ADMIN_PASSWORD == "nuit2046":
        print("Attention : mot de passe admin par défaut. Définissez ADMIN_PASSWORD en production.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        store.flush()


if __name__ == "__main__":
    main()
