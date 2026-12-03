"""Cycle de vie d'un compte « Ami·e du Musée » (défi « Jour 1 -> Dernier jour »).

Demande ──> envoyée ──> en cours ──┬──> validée ──> compte actif ──> fermeture
                         │   ▲     └──> refusée          programmée ──> fermé ──> purgé
                         ▼   │
                       en pause

Minimisation : on ne collecte ni e-mail ni nom réel. Le demandeur reçoit un
lien personnel secret (jeton aléatoire) qui sert à la fois de suivi et
d'accès à son espace. Les « envois » (récapitulatifs, rappels) sont déposés
dans la boîte de réception du site : aucun e-mail n'est envoyé.
"""
import secrets
import threading
import time

from . import config, content, store

STATUTS = {
    "envoyee": "Demande envoyée",
    "en_cours": "En cours d'examen",
    "en_pause": "En pause",
    "validee": "Validée – compte actif",
    "refusee": "Refusée",
    "fermeture_programmee": "Fermeture programmée",
    "fermee": "Compte fermé",
}
ETAPES_SUIVI = ["envoyee", "en_cours", "validee"]

DELAIS_FERMETURE = {
    "demo": ("Démonstration : dans 3 minutes", 3 * 60),
    "7j": ("Dans 7 jours", 7 * 86400),
    "30j": ("Dans 30 jours", 30 * 86400),
}
CONSERVATION = {
    "standard": ("Standard : données effacées %d jours après la fermeture"
                 % config.RETENTION_STANDARD_DAYS, config.RETENTION_STANDARD_DAYS),
    "longue": ("Longue : conservées %d jours pour pouvoir réactiver le compte"
               % config.RETENTION_LONG_DAYS, config.RETENTION_LONG_DAYS),
}
ONBOARDING = [
    ("espace", "Découvrir votre espace"),
    ("salle", "Choisir votre salle favorite"),
    ("droits", "Connaître vos droits et la fermeture"),
]

ACTIONS_ADMIN = {
    "examiner": ("envoyee", "en_pause"),
    "pause": ("envoyee", "en_cours"),
    "valider": ("envoyee", "en_cours", "en_pause"),
    "refuser": ("envoyee", "en_cours", "en_pause"),
}


def now():
    return time.time()


def fmt(ts):
    return time.strftime("%d/%m/%Y à %H:%M", time.localtime(ts))


def _notify(d, dest, sujet, corps):
    d["boite"].append({"t": now(), "dest": dest, "sujet": sujet, "corps": corps})


def _set(d, statut, note=""):
    d["statut"] = statut
    d["historique"].append({"t": now(), "statut": statut, "note": note})


def create(pseudo, motif):
    pseudo = " ".join(pseudo.split())[:40]
    motif = " ".join(motif.split())[:300]
    if not pseudo:
        raise ValueError("Le pseudonyme est obligatoire.")
    token = secrets.token_urlsafe(18)
    with store.transaction() as db:
        num = "D-%04d" % (len(db["demandes"]) + 1 + secrets.randbelow(9000))
        while any(x["id"] == num for x in db["demandes"].values()):
            num = "D-%04d" % secrets.randbelow(10000)
        d = {
            "id": num, "token": token, "pseudo": pseudo, "motif": motif,
            "statut": "", "historique": [], "boite": [], "cree": now(),
            "compte": None, "onboarding": [], "salle_favorite": None,
            "fermeture": None, "purge_apres": None,
        }
        _set(d, "envoyee")
        _notify(d, "demandeur", "Demande %s bien reçue" % num,
                "Votre demande est envoyée. Conservez votre lien personnel : "
                "c'est votre seul moyen de suivre la demande (nous ne "
                "collectons pas d'e-mail).")
        _notify(d, "admin", "Nouvelle demande %s" % num,
                "%s demande un compte Ami·e du Musée." % pseudo)
        db["demandes"][token] = d
    return token


def get(token):
    with store.transaction() as db:
        d = db["demandes"].get(token)
        if d:
            _tick_one(db, d)
        return db["demandes"].get(token)


def by_id(num):
    db = store.read()
    for d in db["demandes"].values():
        if d["id"] == num:
            return d
    return None


def admin_action(num, action, note=""):
    note = " ".join(note.split())[:200]
    with store.transaction() as db:
        d = next((x for x in db["demandes"].values() if x["id"] == num), None)
        if not d or action not in ACTIONS_ADMIN or d["statut"] not in ACTIONS_ADMIN[action]:
            return False
        if action == "examiner":
            _set(d, "en_cours", note)
            _notify(d, "demandeur", "Votre demande est en cours d'examen",
                    "Un·e administrateur·rice examine votre demande.")
        elif action == "pause":
            _set(d, "en_pause", note)
            _notify(d, "demandeur", "Votre demande est en pause",
                    "Elle reprendra bientôt." + (" Motif : " + note if note else ""))
        elif action == "refuser":
            _set(d, "refusee", note)
            d["purge_apres"] = now() + config.RETENTION_REFUSED_DAYS * 86400
            _notify(d, "demandeur", "Votre demande n'a pas été acceptée",
                    (("Motif : " + note + ". ") if note else "")
                    + "Les informations de la demande seront effacées le %s."
                    % fmt(d["purge_apres"]))
        elif action == "valider":
            ident = "ami-%s-%s" % (d["pseudo"].lower().replace(" ", "-")[:12],
                                   secrets.token_hex(2))
            d["compte"] = {"identifiant": ident, "active_le": now()}
            _set(d, "validee", note)
            recap = ("Identifiant : %s. Accès : votre lien personnel (aucun mot "
                     "de passe à retenir). Prochaines étapes : 1) découvrez votre "
                     "espace, 2) choisissez votre salle favorite, 3) lisez vos "
                     "droits et comment fermer le compte." % ident)
            _notify(d, "demandeur", "Bienvenue ! Récapitulatif de votre compte", recap)
            _notify(d, "admin", "Compte %s activé" % ident, recap)
        return True


def onboarding_done(token, step, salle=None):
    with store.transaction() as db:
        d = db["demandes"].get(token)
        if not d or d["statut"] not in ("validee", "fermeture_programmee"):
            return
        if step == "salle" and salle in content.ROOMS_BY_ID:
            d["salle_favorite"] = salle
        if step in dict(ONBOARDING) and step not in d["onboarding"]:
            d["onboarding"].append(step)


def schedule_closure(token, delai, conservation):
    if delai not in DELAIS_FERMETURE or conservation not in CONSERVATION:
        return False
    with store.transaction() as db:
        d = db["demandes"].get(token)
        if not d or d["statut"] != "validee":
            return False
        secs = DELAIS_FERMETURE[delai][1]
        date = now() + secs
        rappel = date - min(48 * 3600, secs // 3)
        d["fermeture"] = {"date": date, "rappel": rappel, "rappel_envoye": False,
                          "conservation": conservation, "delai": delai}
        _set(d, "fermeture_programmee", DELAIS_FERMETURE[delai][0])
        _notify(d, "demandeur", "Fermeture programmée le %s" % fmt(date),
                "Option de conservation : %s. Vous recevrez un rappel le %s. "
                "Vous pouvez annuler jusqu'à la date de fermeture."
                % (CONSERVATION[conservation][0], fmt(rappel)))
        _notify(d, "admin", "Fermeture programmée pour %s" % d["compte"]["identifiant"],
                "Date : %s." % fmt(date))
        return True


def cancel_closure(token):
    with store.transaction() as db:
        d = db["demandes"].get(token)
        if not d or d["statut"] != "fermeture_programmee":
            return False
        d["fermeture"] = None
        _set(d, "validee", "Fermeture annulée")
        _notify(d, "demandeur", "Fermeture annulée", "Votre compte reste actif.")
        return True


def _tick_one(db, d):
    t = now()
    f = d.get("fermeture")
    if d["statut"] == "fermeture_programmee" and f:
        if not f["rappel_envoye"] and t >= f["rappel"]:
            f["rappel_envoye"] = True
            _notify(d, "demandeur", "Rappel : votre compte ferme le %s" % fmt(f["date"]),
                    "Dernière occasion d'annuler. Après la fermeture, vos données "
                    "seront conservées selon l'option « %s », puis effacées."
                    % f["conservation"])
        if t >= f["date"]:
            jours = CONSERVATION[f["conservation"]][1]
            d["purge_apres"] = t + jours * 86400
            _set(d, "fermee", "Effacement prévu le %s" % fmt(d["purge_apres"]))
            _notify(d, "demandeur", "Votre compte est fermé",
                    "Vos données seront définitivement effacées le %s."
                    % fmt(d["purge_apres"]))
    if d.get("purge_apres") and t >= d["purge_apres"]:
        del db["demandes"][d["token"]]


def tick_all():
    with store.transaction() as db:
        for d in list(db["demandes"].values()):
            _tick_one(db, d)


def _scheduler():
    while True:
        time.sleep(30)
        try:
            tick_all()
        except Exception as exc:  # le planificateur ne doit jamais mourir
            print("planificateur :", exc)


def start_scheduler():
    threading.Thread(target=_scheduler, daemon=True).start()


def public_view(d):
    """Vue JSON du suivi en temps réel (pas de donnée inutile)."""
    return {
        "id": d["id"], "statut": d["statut"], "libelle": STATUTS[d["statut"]],
        "historique": [{"date": fmt(h["t"]), "libelle": STATUTS[h["statut"]],
                        "note": h["note"]} for h in d["historique"]],
        "messages": len([m for m in d["boite"] if m["dest"] == "demandeur"]),
    }
