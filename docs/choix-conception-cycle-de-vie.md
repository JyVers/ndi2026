# Jour 1 → Dernier jour : nos choix de conception

Le compte « Ami·e du Musée » suit tout son cycle de vie, avec deux rôles :
le **demandeur** et l'**administrateur**.

1. **Arrivée en plusieurs étapes.** La demande (`/compte`) ne crée pas le
   compte : elle part chez un administrateur (`/admin`) qui peut l'**examiner**,
   la **mettre en pause** (puis la reprendre), la **valider** ou la **refuser**,
   avec une note facultative. Les boutons proposés dépendent du statut : on ne
   peut pas valider une demande déjà refusée.
2. **Suivi en temps réel.** La page de suivi affiche une frise des étapes
   (envoyée → en cours → validée/refusée, avec l'état « en pause »). Elle
   interroge le serveur toutes les 5 s, uniquement si l'onglet est visible, et
   s'arrête sur un statut final. Un changement est annoncé aux lecteurs d'écran
   (`aria-live`) avant le rechargement. Sans JavaScript, un lien « Actualiser »
   suffit.
3. **Récapitulatif d'activation.** À la validation, un récapitulatif
   (identifiant, accès, prochaines étapes) est déposé dans la boîte de
   réception du demandeur **et** dans celle de l'administrateur. Puis une prise
   en main guidée en 3 étapes (barre de progression, retour possible) fait
   découvrir l'espace, choisir une salle favorite et explique les droits.
4. **Départ maîtrisé.** La fermeture est **programmée** (7 jours, 30 jours, ou
   3 minutes pour la démonstration), avec un **choix de conservation** (standard
   30 jours ou longue 365 jours). Un **rappel** est envoyé avant l'échéance
   (48 h avant, ou au tiers du délai s'il est court) ; la fermeture reste
   annulable jusque-là. Ensuite le compte est fermé, puis **effacé
   automatiquement** au terme de la conservation choisie. L'export JSON des
   données est disponible à tout moment.
5. **Accessibilité.** Tout fonctionne au clavier, sans souris : formulaires
   natifs, `fieldset/legend` pour les choix, `label` sur chaque champ, lien
   d'évitement, focus très visible, frise en `<ol>` avec `aria-current="step"`,
   messages `role="status"` / `role="alert"`, contrastes AA en thème sombre et
   clair, animations coupées si `prefers-reduced-motion`.

**Pourquoi pas d'e-mail ?** Pour la minimisation RGPD : le lien personnel
secret sert à la fois de suivi et d'accès, et la boîte de réception du site
remplace l'envoi de messages. Brancher un vrai envoi d'e-mails reviendrait à
remplacer la fonction `_notify` de `musee/accounts.py`.
