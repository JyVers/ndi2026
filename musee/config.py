"""Configuration du site. Tout se règle par variables d'environnement.

Les champs marqués [À COMPLÉTER] apparaissent tels quels dans les mentions
légales : remplissez-les avant la mise en ligne (défi « Conforme by design »).
"""
import os

APP_NAME = "Musée 2046"
APP_TAGLINE = "Le musée des réussites de l'Humanité, 2006 → 2046"

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))

# URL publique (utilisée pour les liens de partage et la version terminal).
# Si vide, elle est déduite de l'en-tête Host de chaque requête.
BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")

# Mot de passe de l'espace administrateur (validation des demandes de compte).
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "nuit2046")

DATA_FILE = os.environ.get(
    "DATA_FILE", os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "db.json")
)

# --- Mentions légales (LCEN art. 6) -------------------------------------
EDITEUR_NOM = os.environ.get("EDITEUR_NOM", "[À COMPLÉTER : nom de l'équipe et de ses membres]")
EDITEUR_STATUT = os.environ.get(
    "EDITEUR_STATUT", "Site non professionnel édité par des étudiant·es dans le cadre de la Nuit de l'Info 2026"
)
EDITEUR_CONTACT = os.environ.get("EDITEUR_CONTACT", "[À COMPLÉTER : adresse e-mail de contact]")
DIRECTEUR_PUBLICATION = os.environ.get("DIRECTEUR_PUBLICATION", "[À COMPLÉTER : nom du ou de la responsable]")
HEBERGEUR_NOM = os.environ.get("HEBERGEUR_NOM", "[À COMPLÉTER : nom de l'hébergeur]")
HEBERGEUR_ADRESSE = os.environ.get("HEBERGEUR_ADRESSE", "[À COMPLÉTER : adresse postale de l'hébergeur]")
HEBERGEUR_CONTACT = os.environ.get("HEBERGEUR_CONTACT", "[À COMPLÉTER : téléphone ou site de l'hébergeur]")
HEBERGEUR_PAYS = os.environ.get("HEBERGEUR_PAYS", "[À COMPLÉTER : pays des serveurs, ex. Union européenne]")

# --- Durées de conservation (registre des traitements) -------------------
RETENTION_REFUSED_DAYS = 30        # demandes refusées
RETENTION_STANDARD_DAYS = 30       # après fermeture du compte, option « standard »
RETENTION_LONG_DAYS = 365          # après fermeture du compte, option « longue »
RETENTION_RECENT_VISITS_HOURS = 24 # journal des dernières visites (sans donnée perso)
STATS_DAYS_KEPT = 395              # compteurs agrégés (13 mois, recommandation CNIL)
