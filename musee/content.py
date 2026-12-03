"""Collections du Musée 2046.

Les pièces « reel » sont des réussites historiques (2006-2026).
Les pièces « futur » sont des souvenirs du futur (2027-2046) : de la fiction,
signalée comme telle partout sur le site.
"""
import datetime

ROOMS = [
    {
        "id": "energie",
        "nom": "Énergie & Climat",
        "accroche": "Comment l'Humanité a appris à vivre avec une seule planète.",
    },
    {
        "id": "sante",
        "nom": "Santé & Vivant",
        "accroche": "Lire, comprendre et réparer le vivant.",
    },
    {
        "id": "cosmos",
        "nom": "Espace & Matière",
        "accroche": "Écouter l'Univers, puis aller y voir de plus près.",
    },
    {
        "id": "societe",
        "nom": "Savoirs & Société",
        "accroche": "Les réussites qui ne tiennent pas dans un laboratoire.",
    },
]

EXHIBITS = [
    # --- Énergie & Climat ---
    {"id": "accord-paris", "annee": 2015, "salle": "energie", "type": "reel",
     "titre": "L'Accord de Paris",
     "court": "195 délégations s'accordent pour limiter le réchauffement.",
     "texte": "En décembre 2015, à la COP21, les pays du monde adoptent un accord "
              "commun : contenir le réchauffement bien en dessous de 2 °C et "
              "poursuivre les efforts pour le limiter à 1,5 °C. Pour la première "
              "fois, presque toute l'Humanité signe la même feuille de route.",
     "qui": "Les délégations de la COP21"},
    {"id": "ignition-nif", "annee": 2022, "salle": "energie", "type": "reel",
     "titre": "Première ignition de fusion",
     "court": "Une réaction de fusion produit plus d'énergie qu'elle n'en reçoit.",
     "texte": "Le 5 décembre 2022, au National Ignition Facility (États-Unis), "
              "192 lasers compriment une capsule d'hydrogène : la fusion libère "
              "plus d'énergie que les lasers n'en ont déposé. Un seuil attendu "
              "depuis soixante ans.",
     "qui": "Équipes du Lawrence Livermore National Laboratory"},
    {"id": "beton-respire", "annee": 2029, "salle": "energie", "type": "futur",
     "titre": "Le béton qui respire",
     "court": "Un béton qui capte plus de CO2 qu'il n'en a coûté.",
     "texte": "Souvenir du futur : un collectif de maçons et de chimistes met au "
              "point un béton à base d'argiles calcinées qui fixe le CO2 de l'air "
              "en séchant. Les chantiers deviennent des puits de carbone.",
     "qui": "Un collectif de maçons et de chimistes (fiction)"},
    {"id": "dessalement-solaire", "annee": 2031, "salle": "energie", "type": "futur",
     "titre": "Le dessalement solaire low-tech",
     "court": "De l'eau douce avec du soleil, du verre et zéro pièce mobile.",
     "texte": "Souvenir du futur : des distillateurs solaires en verre recyclé, "
              "réparables avec des outils de base, fournissent de l'eau potable à "
              "des villages côtiers entiers. Les plans sont libres de droits.",
     "qui": "Des lycées techniques de trois continents (fiction)"},
    {"id": "fusion-reseau", "annee": 2036, "salle": "energie", "type": "futur",
     "titre": "La fusion branchée au réseau",
     "court": "Le premier réacteur de fusion alimente des foyers.",
     "texte": "Souvenir du futur : quatorze ans après l'ignition de 2022, un "
              "réacteur de démonstration injecte pour la première fois de "
              "l'électricité de fusion dans un réseau public.",
     "qui": "Un consortium international (fiction)"},
    {"id": "forets-eponges", "annee": 2040, "salle": "energie", "type": "futur",
     "titre": "Les forêts-éponges urbaines",
     "court": "Des villes qui boivent la pluie au lieu de la rejeter.",
     "texte": "Souvenir du futur : les parkings deviennent des forêts plantées "
              "sur des sols poreux. Les canicules baissent de 4 °C en ville et "
              "les inondations reculent.",
     "qui": "Des habitant·es et des urbanistes (fiction)"},
    # --- Santé & Vivant ---
    {"id": "crispr", "annee": 2012, "salle": "sante", "type": "reel",
     "titre": "Les ciseaux génétiques CRISPR-Cas9",
     "court": "Un outil simple pour modifier précisément l'ADN.",
     "texte": "En 2012, Emmanuelle Charpentier et Jennifer Doudna montrent que le "
              "système CRISPR-Cas9 peut couper l'ADN à un endroit choisi. Prix "
              "Nobel de chimie 2020.",
     "qui": "Emmanuelle Charpentier, Jennifer Doudna"},
    {"id": "vaccins-arnm", "annee": 2020, "salle": "sante", "type": "reel",
     "titre": "Les vaccins à ARN messager",
     "court": "Des décennies de recherche, un vaccin en moins d'un an.",
     "texte": "Les travaux de Katalin Karikó et Drew Weissman sur l'ARN messager "
              "permettent de concevoir en un temps record des vaccins contre la "
              "COVID-19. Prix Nobel de médecine 2023.",
     "qui": "Katalin Karikó, Drew Weissman"},
    {"id": "alphafold", "annee": 2020, "salle": "sante", "type": "reel",
     "titre": "AlphaFold et le repliement des protéines",
     "court": "Prédire la forme 3D d'une protéine à partir de sa séquence.",
     "texte": "En 2020, AlphaFold 2 prédit la structure des protéines avec une "
              "précision proche de l'expérience. Prix Nobel de chimie 2024, "
              "partagé avec David Baker pour la conception de protéines.",
     "qui": "Demis Hassabis, John Jumper, David Baker"},
    {"id": "plastique-enzymes", "annee": 2034, "salle": "sante", "type": "futur",
     "titre": "Le recyclage enzymatique total",
     "court": "Des enzymes qui défont le plastique brique par brique.",
     "texte": "Souvenir du futur : des enzymes dépolymérisent tous les plastiques "
              "courants à température ambiante. Le plastique redevient une "
              "matière première, pas un déchet.",
     "qui": "Une équipe de biochimistes et d'agriculteurs (fiction)"},
    {"id": "exosquelettes", "annee": 2038, "salle": "sante", "type": "futur",
     "titre": "Les exosquelettes open source",
     "court": "Remarcher avec un appareil réparable et remboursé.",
     "texte": "Souvenir du futur : des exosquelettes aux plans ouverts, imprimés "
              "et réparés dans des ateliers de quartier, sont pris en charge par "
              "l'assurance maladie.",
     "qui": "Un réseau de fablabs (fiction)"},
    # --- Espace & Matière ---
    {"id": "philae", "annee": 2014, "salle": "cosmos", "type": "reel",
     "titre": "Philae se pose sur une comète",
     "court": "Un robot européen atterrit sur une comète à 500 M de km.",
     "texte": "Le 12 novembre 2014, l'atterrisseur Philae, largué par la sonde "
              "Rosetta de l'Agence spatiale européenne, se pose sur la comète "
              "67P/Tchourioumov-Guérassimenko. Une première.",
     "qui": "Agence spatiale européenne (ESA)"},
    {"id": "ondes-gravitationnelles", "annee": 2015, "salle": "cosmos", "type": "reel",
     "titre": "Les ondes gravitationnelles",
     "court": "On entend deux trous noirs fusionner.",
     "texte": "Le 14 septembre 2015, les détecteurs LIGO captent une onde "
              "gravitationnelle venue de la fusion de deux trous noirs, "
              "confirmant une prédiction d'Einstein vieille d'un siècle.",
     "qui": "Collaborations LIGO et Virgo"},
    {"id": "trou-noir", "annee": 2019, "salle": "cosmos", "type": "reel",
     "titre": "La première image d'un trou noir",
     "court": "Un anneau de lumière autour de l'ombre de M87*.",
     "texte": "En avril 2019, le réseau de radiotélescopes Event Horizon "
              "Telescope publie la première image de l'ombre d'un trou noir, au "
              "cœur de la galaxie M87.",
     "qui": "Collaboration Event Horizon Telescope"},
    {"id": "ingenuity", "annee": 2021, "salle": "cosmos", "type": "reel",
     "titre": "Ingenuity vole sur Mars",
     "court": "Premier vol motorisé sur une autre planète.",
     "texte": "Le 19 avril 2021, le petit hélicoptère Ingenuity décolle dans "
              "l'atmosphère ténue de Mars. Prévu pour 5 vols, il en réalisera 72.",
     "qui": "NASA / JPL"},
    {"id": "station-hypatie", "annee": 2042, "salle": "cosmos", "type": "futur",
     "titre": "La station lunaire Hypatie",
     "court": "Un laboratoire partagé par toutes les nations au pôle Sud lunaire.",
     "texte": "Souvenir du futur : baptisée en hommage à la mathématicienne "
              "d'Alexandrie, la station Hypatie accueille des équipes de vingt "
              "pays. Sa règle : toutes les données sont publiques.",
     "qui": "Agences spatiales du monde entier (fiction)"},
    # --- Savoirs & Société ---
    {"id": "nuit-info", "annee": 2007, "salle": "societe", "type": "reel",
     "titre": "La première Nuit de l'Info",
     "court": "Des étudiant·es codent une nuit entière pour la bonne cause.",
     "texte": "En 2007 se tient la première Nuit de l'Info : une nuit, un sujet, "
              "des équipes d'étudiant·es dans toute la France. En 2026, la "
              "vingtième édition vous a peut-être conduit jusqu'ici.",
     "qui": "Les Nuitudiant·es"},
    {"id": "traducteur-lsf", "annee": 2033, "salle": "societe", "type": "futur",
     "titre": "Le traducteur universel en langue des signes",
     "court": "Parler, signer, être compris : dans les deux sens.",
     "texte": "Souvenir du futur : des lunettes traduisent en temps réel la "
              "parole en langue des signes et inversement. Conçues avec et par "
              "des personnes sourdes, elles fonctionnent hors ligne.",
     "qui": "Des associations de personnes sourdes (fiction)"},
    {"id": "web-leger", "annee": 2044, "salle": "societe", "type": "futur",
     "titre": "Le Web léger",
     "court": "Un Internet qui consomme dix fois moins, sans rien perdre.",
     "texte": "Souvenir du futur : les sites pèsent quelques kilo-octets, se "
              "lisent aussi bien dans un navigateur que dans un terminal, et ne "
              "pistent plus personne. Ce musée en est un ancêtre.",
     "qui": "Des développeuses et développeurs sobres (fiction)"},
    {"id": "musee-2046", "annee": 2046, "salle": "societe", "type": "futur",
     "titre": "Le musée des réussites",
     "court": "Un musée ouvert à toutes et tous, pour donner envie d'avenir.",
     "texte": "Souvenir du futur : en 2046, on se souvient que tout a commencé "
              "par une nuit de 2026, quand des Nuitudiant·es ont décidé de "
              "partager ce qu'ils avaient aperçu de l'avenir.",
     "qui": "Vous (fiction... pour l'instant)"},
]

QUIZ = [
    {"q": "En quelle année s'est tenue la première Nuit de l'Info ?",
     "choix": {"a": "2001", "b": "2007", "c": "2012", "d": "2026"}, "bonne": "b",
     "oeuvre": "nuit-info"},
    {"q": "Quel outil permet de couper l'ADN à un endroit choisi ?",
     "choix": {"a": "AlphaFold", "b": "ARN messager", "c": "CRISPR-Cas9", "d": "LIGO"},
     "bonne": "c", "oeuvre": "crispr"},
    {"q": "Sur quel astre Philae s'est-il posé en 2014 ?",
     "choix": {"a": "La Lune", "b": "Mars", "c": "Une comète", "d": "Un astéroïde"},
     "bonne": "c", "oeuvre": "philae"},
    {"q": "Combien de vols Ingenuity a-t-il réalisés sur Mars ?",
     "choix": {"a": "5", "b": "19", "c": "42", "d": "72"}, "bonne": "d",
     "oeuvre": "ingenuity"},
    {"q": "Quel objectif fixe l'Accord de Paris (2015) ?",
     "choix": {"a": "Zéro voiture en 2030", "b": "Rester bien sous +2 °C",
               "c": "Interdire le charbon", "d": "Planter 1000 milliards d'arbres"},
     "bonne": "b", "oeuvre": "accord-paris"},
]

ROOMS_BY_ID = {r["id"]: r for r in ROOMS}
EXHIBITS_BY_ID = {e["id"]: e for e in EXHIBITS}
TIMELINE = sorted(EXHIBITS, key=lambda e: (e["annee"], e["titre"]))


def room_exhibits(room_id):
    return [e for e in TIMELINE if e["salle"] == room_id]


def piece_du_jour(today=None):
    """Exposition éphémère : une pièce différente chaque jour."""
    today = today or datetime.date.today()
    return TIMELINE[today.toordinal() % len(TIMELINE)]
