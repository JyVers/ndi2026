Votre mission

Intégrez à votre projet de la Nuit de l'Info une fonctionnalité originale inspirée de l'univers du casino. Roulette, jetons, cartes, jackpot, bluff, probabilités... À vous de détourner ces mécaniques pour enrichir l'expérience de vos utilisateurs.
Elements attendus
Votre réalisation devra :

    Être directement intégrée au projet principal.
    Apporter une réelle valeur ajoutée à l'utilisateur.
    Exploiter au moins une mécanique inspirée du casino.
    Intégrer intelligemment une composante d'intelligence artificielle.
    Ne faire intervenir aucun argent réel.

Attention : ajouter une machine à sous dans un coin de votre site ne suffira pas. Votre fonctionnalité doit avoir du sens dans votre application.

Quelques pistes pour vous inspirer (libre à vous d'en inventer d'autres)

    Une roue de la fortune qui personnalise l'expérience ou les recommandations de l'utilisateur.
    Un système de jetons qui récompense l'engagement ou l'apprentissage.
    Des cartes à retourner pour révéler du contenu, avec une lA qui adapte ce qu'elles contiennent.
    Une lA qui bluffe, conseille ou joue contre l'utilisateur.
    Un jeu de probabilités qui rend un concept clair et intuitif.
    Un sytème de TCG sur le thème du contenu du site

Comment on note

Nous jugeons sur ce que nous voyons et étudions dans votre rendu, et sur le respect des consignes :

    Pertinence : la fonctionnalité a du sens dans votre application et apporte quelque chose à l'utilisateur.
    Intégration : elle fait partie du projet principal, elle n'est pas posée à côté.
    Mécanique casino : elle est bien exploitée et détournée de façon originale.
    Composante IA : elle est utile et bien pensée, et pas seulement décorative.
    Qualité de l'expérience : le design, la fluidité et la clarté.
    Qualité technique : le code et les choix d'architecture.
    Bonus Casino : +1 point par référence supplémentaire au thème (easter eggs, page 404 thématisée, mode aléatoire, avatars thématisés, sons, etc.).
    Bonus démo : +1 point si nous pouvons exécuter votre projet ou accéder à un site en ligne.

Mode de restitution

    Votre projet en zip ou en lien Git.
    Un mail à defiCGI.nuitdelinfo@gmail.com, avec en pièce jointe un document (ou directement dans le corps du mail) qui sert de guide pour le jury :

    où se trouve votre fonctionnalité et comment l'utiliser ;
    quelle mécanique casino vous avez retenue et quelle valeur elle apporte ;
    comment l'IA intervient (modèle, API, ou algorithme utilisé) ;
    la liste de vos références Casino supplémentaires, pour que nous ne passions à côté d'aucune ;
    comment lancer le projet, ou le lien du site.

Le code peut aussi être lu, alors soignez-le.
---
Apporté par le hub : Niort Tech

Votre application a un site. Donnez-lui un terminal.

Pour ce défi, le jury n'ouvrira pas de navigateur. Il tapera une commande et lira ce qui s'affiche :

curl -sL --max-time 10 https://votre-site

À cette adresse, un navigateur doit toujours voir votre site normal. curl, lui, doit recevoir votre application en version terminal : du texte mis en page sur 80 colonnes, pas du HTML.

Ce n'est pas un second projet. C'est la même application, avec le même contenu et les mêmes données, servie à un autre client. Le défi se greffe sur votre réponse au sujet national, quel qu'il soit.

Une application qui sépare ses données de leur affichage reçoit une version terminal en quelques heures. Si la vôtre ne les sépare pas, vous le saurez avant le lever du soleil.

Quatre conseils techniques :

    Reconnaissez le client avec les en-têtes User-Agent et Accept : curl n'annonce pas text/html.
    Répondez en text/plain; charset=utf-8.
    Un hébergement purement statique ne répond pas différemment selon le client. Prévoyez une fonction côté serveur.
    Testez avec le vrai curl, depuis un autre réseau que le vôtre. Certains hébergeurs bloquent les clients en ligne de commande. Sous Windows, tapez curl.exe.

Elements attendus

Quatre paliers. Le premier est éliminatoire, les trois autres rapportent les points.

    L'accueil. La commande officielle sur la racine renvoie du texte : le nom de l'application, son propos en trois lignes et la liste des commandes disponibles. Aucune balise HTML.
    Le parcours. Au moins trois écrans accessibles par leur chemin, par exemple curl https://votre-site/quiz, avec le vrai contenu de votre application.
    L'interaction. Au moins une action qui modifie l'état, par exemple curl -d "reponse=b" https://votre-site/quiz/2. Son effet se voit ensuite côté terminal et côté web.
    Le panache. Couleurs, tableaux, ASCII, animation. Surprenez le jury.

Les règles :

    Chaque commande répond en moins de 10 secondes. Une animation sans fin sera coupée à 10 secondes.
    Affichage sur 80 colonnes, en UTF-8. Les couleurs ANSI sont autorisées.
    Aucune authentification pour les écrans présentés.
    Le site reste en ligne jusqu'au vendredi 11 décembre, date limite de publication des résultats.
    Pas de contenu choquant.

Barème sur 20 :

    L'accueil : éliminatoire. Du texte sur la racine, lisible, avec la liste des commandes.
    Le parcours : 6 points. Trois écrans ou plus, contenu réel, navigation claire.
    L'interaction : 6 points. Une action qui change l'état, visible des deux côtés.
    Le panache : 6 points. Mise en page, couleurs, inventivité.
    Le lien avec le sujet national : 2 points. La version terminal sert le propos de l'application.

En cas d'égalité, la lisibilité à 80 colonnes départage.

Le jury travaille en deux temps. Il lit d'abord une copie enregistrée de vos réponses, où seules les couleurs sont rendues. Les animations sont regardées en direct pour les dix meilleures équipes. Soignez donc l'écran fixe avant l'animation.
Mode de restitution

Dans le dépôt du défi sur la plateforme, avant la fin de la Nuit :

    L'adresse de la racine de votre application.
    Trois commandes curl à essayer, dans l'ordre où vous voulez que le jury les lance.
    Le nom de l'équipe et une adresse de contact pour la remise du lot.

Pas de vidéo, pas de dossier. Si la commande officielle ne renvoie pas de texte sur la racine, le rendu n'est pas évalué.

Une question sur l'énoncé : contact@othila-academy.com, avec une réponse assurée jusqu'au jeudi 3 décembre à 23h. Passé cette heure, l'énoncé fait foi.
---
Apporté par le hub : Université Claude Bernard Lyon 1 - la Doua

Et si, cette nuit, votre application n'avait besoin de personne pour tourner ? Ni d'un serveur, ni d'une base de données, ni d'une carte bancaire ?
Qui sommes-nous ?

AXOPEN est une entreprise spécialisée dans le développement web et l'expertise des systèmes d'information. Chaque jour, nous concevons, hébergeons et faisons vivre des architectures client-serveur. Nous savons donc ce qu'elles coûtent : du temps de développement, de l'exploitation, des factures d'hébergement et une dépendance à quelques acteurs.

Cette nuit, nous vous proposons de faire l'inverse : débrancher le serveur, et voir jusqu'où on peut aller sans lui.
Le défi

Répondez au sujet national de la Nuit de l'Info avec une application dont l'échange d'informations entre utilisateurs se fait en pair-à-pair (P2P).

Vous avez le droit d'avoir un back-end, mais gardez-le au minimum possible (authentification, persistance, données de référence…). En revanche, votre application doit intégrer une vraie partie collaborative : les informations que les utilisateurs s'échangent circulent directement entre leurs navigateurs, sans transiter par votre serveur.

Le P2P n'est pas réservé au partage de fichiers des années 2000. Collaboration en temps réel, messagerie, jeux multijoueurs, applications local-first : une grande partie de ce qu'on fait passer par un serveur peut s'en passer. Et c'est votre mission de le prouver 👍
Pourquoi déconnecter le serveur ?

Trois raisons, qui vous permettront de mieux comprendre les enjeux de la collaboration.
1. Pour un POC, vous n'avez plus de back à penser

Quand on veut faire un POC, on cherche à limiter le temps passé, et rendez vous compte du temps passé à faire un backend (avec les duplications qu'il sous entends et les difficultés à se coordonner entre devs front et back). Avec une bibliothèque P2P, l'état partagé se synchronise entre navigateurs : vous codez le front, et le « back » est déjà là.

Montrez-nous combien de temps et de code vous avez économisé par rapport à une architecture classique.
2. Pas un centime d'infra au-delà d'un site statique

Un site statique s'héberge gratuitement ou presque, sur une multitude de plateformes. Un serveur applicatif, lui, se paie, se surveille et se met à jour, même quand personne ne l'utilise. En P2P, ce sont les utilisateurs qui apportent la puissance de calcul, le stockage et la bande passante : plus il y a d'utilisateurs, plus le réseau est robuste, et la facture ne bouge pas.

Montrez-nous ce que la partie P2P retire de votre facture d'infrastructure, et visez un coût d'hébergement nul ou quasi nul.
3. Rendre le web à ses utilisateurs

Le web est né décentralisé. Aujourd'hui, nos données, nos conversations et nos communautés vivent chez une poignée de plateformes qui peuvent les monnayer, les censurer ou les faire disparaître. Une application P2P n'a pas de propriétaire central : pas de point unique de contrôle, pas de point unique de panne, et des données qui restent chez ceux qui les produisent.

Montrez-nous en quoi votre application redonne du pouvoir à ses utilisateurs, et montrez-en les limites (modération, persistance des données, confiance entre pairs).

# Outils

Pensez au stockage local du navigateur (IndexedDB, OPFS) : dans une application local-first, chaque membre garde sa copie des données.
Elements attendus
Règles du jeu

Autorisé

    Un hébergement statique pour servir HTML, CSS, JS et assets.
    Un back-end, réduit au minimum et justifié dans votre README.
    Les services d'infrastructure nécessaires à l'établissement des connexions P2P : serveurs de signalisation, STUN/TURN, relais ou nœuds publics et gratuits fournis par l'écosystème de la bibliothèque choisie.
    Toute bibliothèque, tout framework et tout langage.

Obligatoire

    Une partie collaborative en P2P : les informations échangées entre utilisateurs (messages, modifications, positions, fichiers…) passent de pair à pair.
    Le back-end, s'il existe, ne sert pas d'intermédiaire à ces échanges. Il peut aider les pairs à se trouver, pas relayer leurs données.

En cas de doute, décrivez le composant dans votre README et justifiez son rôle. Le jury tranchera : l'esprit du défi compte plus que la lettre.
Mode de restitution

Un lien vers un dépôt de code qui comprendra un README qui nous expliquera les choix que vous avez fait pour mettre en place du P2P dans votre application.

Un lien vers une version hébergée du site (vous pourrez utiliser Gitlab/Github pages).
