"""Mentions légales, politique de confidentialité et déclaration
d'accessibilité. Une seule source de texte, rendue en HTML et en terminal :
ce qui est écrit ici décrit exactement ce que fait le code de ce dépôt.
"""
from . import config as c


def mentions():
    return [
        ("Éditeur du site", [
            c.EDITEUR_NOM + ".",
            c.EDITEUR_STATUT + ".",
            "Contact : " + c.EDITEUR_CONTACT + ".",
            "Directeur·rice de la publication : " + c.DIRECTEUR_PUBLICATION + ".",
        ]),
        ("Hébergeur", [
            c.HEBERGEUR_NOM + ", " + c.HEBERGEUR_ADRESSE + ", " + c.HEBERGEUR_CONTACT + ".",
            "Localisation des serveurs : " + c.HEBERGEUR_PAYS + ".",
        ]),
        ("Contenus", [
            "Les pièces datées de 2006 à 2026 décrivent des faits réels. Les "
            "pièces datées de 2027 à 2046 sont des œuvres de fiction "
            "(« souvenirs du futur ») et sont signalées comme telles.",
            "Textes, code et illustrations (dont la mascotte Pingu dessinée "
            "pour ce site) sont créés par l'équipe éditrice.",
        ]),
        ("Données personnelles", [
            "Voir la politique de confidentialité (/confidentialite).",
        ]),
    ]


def confidentialite():
    return [
        ("En bref", [
            "Ce site ne dépose aucun cookie chez les visiteurs, ne charge aucune "
            "ressource tierce (ni police, ni vidéo, ni script, ni bouton de "
            "réseau social) et ne collecte aucune adresse e-mail.",
            "Le seul cookie existant est un cookie de session réservé à "
            "l'administration du site (voir plus bas).",
        ]),
        ("Responsable du traitement", [
            c.EDITEUR_NOM + ". Contact : " + c.EDITEUR_CONTACT + ".",
        ]),
        ("1. Comptes « Ami·e du Musée »", [
            "Données : pseudonyme (pas besoin de votre vrai nom), motif de la "
            "demande (facultatif), salle favorite, dates et historique de la "
            "demande, messages de la boîte de réception du site, identifiant "
            "de compte et lien personnel secret.",
            "Finalité : examiner la demande, gérer le compte, sa fermeture.",
            "Base légale : exécution de la demande que vous faites (RGPD, "
            "art. 6.1.b).",
            "Destinataires : l'équipe éditrice (rôle administrateur) ; "
            "l'hébergeur, en tant que sous-traitant, stocke le fichier de "
            "données (" + c.HEBERGEUR_NOM + ", " + c.HEBERGEUR_PAYS + ").",
            "Durées : demande refusée : %d jours puis effacement. Compte : "
            "jusqu'à sa fermeture, puis %d jours (option standard) ou %d jours "
            "(option longue, choisie par vous) avant effacement définitif."
            % (c.RETENTION_REFUSED_DAYS, c.RETENTION_STANDARD_DAYS, c.RETENTION_LONG_DAYS),
            "Aucun e-mail n'est envoyé : récapitulatifs et rappels s'affichent "
            "dans la boîte de réception de votre espace.",
        ]),
        ("2. Mesure d'audience", [
            "Outil : compteur développé par l'équipe, exécuté sur notre serveur. "
            "Aucun service tiers.",
            "Enregistré pour chaque page vue : le jour, l'heure, la page "
            "(les liens personnels sont masqués) et le type de client (navigateur "
            "ou terminal). Jamais d'adresse IP, de User-Agent, de cookie ni "
            "d'identifiant. Le journal des dernières visites est effacé après "
            "%d h ; les compteurs par jour sont gardés %d jours."
            % (c.RETENTION_RECENT_VISITS_HOURS, c.STATS_DAYS_KEPT),
            "Ces données sont anonymes et rien n'est lu ni écrit sur votre "
            "appareil : aucun consentement n'est requis (article 82 de la loi "
            "Informatique et Libertés non applicable, et conditions "
            "d'exemption de la CNIL respectées). Les statistiques sont "
            "publiques : /statistiques.",
        ]),
        ("3. Quiz et coups de cœur", [
            "Vos réponses au quiz et vos coups de cœur ne font qu'incrémenter "
            "des compteurs anonymes. Rien ne permet de savoir qui a répondu.",
        ]),
        ("4. Boutons de partage", [
            "Ce sont de simples liens : aucun code ni image des réseaux "
            "sociaux n'est chargé tant que vous ne cliquez pas. Si vous "
            "cliquez, vous quittez le site et la politique du réseau choisi "
            "s'applique. Le bouton « Copier le lien » utilise le presse-papiers "
            "de votre navigateur, sans rien transmettre.",
        ]),
        ("5. Cookie d'administration", [
            "Nom : admin_session. Déposé uniquement après connexion d'un "
            "administrateur, il est strictement nécessaire à ce service et "
            "dispensé de consentement. Il expire à la fermeture du navigateur "
            "ou après 8 h.",
        ]),
        ("6. Journaux techniques", [
            "Notre application n'écrit pas les adresses IP dans ses journaux. "
            "L'hébergeur peut conserver des journaux de connexion pour la "
            "sécurité et ses obligations légales, selon sa propre politique.",
        ]),
        ("Vos droits", [
            "Accès, rectification, effacement, limitation, opposition et "
            "portabilité (RGPD, art. 15 à 21). Depuis votre espace, vous pouvez "
            "télécharger vos données (export JSON) et programmer la fermeture "
            "de votre compte. Pour toute autre demande : " + c.EDITEUR_CONTACT + ".",
            "Vous pouvez saisir la CNIL (www.cnil.fr).",
            "Aucun transfert hors de l'Union européenne n'est réalisé par "
            "l'application ; voir la localisation de l'hébergeur ci-dessus.",
        ]),
    ]


def accessibilite():
    return [
        ("Engagement", [
            "Le Musée 2046 se veut ouvert à toutes et tous. Il vise la "
            "conformité au RGAA 4.1 / WCAG 2.1 niveau AA.",
        ]),
        ("Ce que nous avons fait", [
            "Navigation complète au clavier, lien d'évitement, focus visible.",
            "Structure de titres et repères (en-tête, navigation, contenu, pied).",
            "Contrastes de texte supérieurs à 4,5:1, en thème sombre comme clair.",
            "Mises à jour en direct (suivi de demande, jeu) annoncées aux "
            "lecteurs d'écran via des zones aria-live.",
            "Animations réduites si votre système le demande.",
            "Une version texte intégrale, lisible dans un terminal : curl -sL "
            "sur l'adresse du site.",
            "Le mini-jeu est facultatif : tout son contenu figure dans les salles.",
        ]),
        ("Limites connues", [
            "Le mini-jeu demande des réflexes ; il n'est pas indispensable pour "
            "visiter le musée.",
        ]),
        ("Contact", ["Signalez tout problème : " + c.EDITEUR_CONTACT + "."]),
    ]
