# Huit directions Canvas locales

Huit directions adaptent des techniques et univers de Lemo-Opuscar au scénario paramétrable de Bobine. Elles complètent les quatre moteurs existants et utilisent la même narration, les mêmes sous-titres, la même file et les mêmes exports. Les cinq adaptations du deuxième lot sont écrites pour Bobine dans `studio/canvas/lot2.js`, avec les fonctions temporelles MIT déjà intégrées. Ce ne sont pas des copies intégrales des films de démonstration.

## Scènes isométriques

CSV : `isometrique`, `iso` ou `scènes isométriques`.

Un plateau en perspective accueille deux ou trois stations et des personnages cohérents. Les flux et échanges déplacent un personnage et un objet entre stations ; la marche s'arrête à l'arrivée. Les étapes font apparaître des repères successifs. Une comparaison place les éléments côte à côte, sans valeur numérique inventée. Ce rendu est une projection isométrique Canvas 2D (2,5D), pas un générateur de films 3D.

Palette : fond `#F1EEE5`, encre `#263631`, vert `#317C70`, brique `#BE603E`, sol `#C8D9D4`. Personnages de dos, sans doigts détaillés ; vêtements stables. La perspective, les primitives et le dessin des personnages réutilisent du code MIT audité de Lemo-Opuscar. Les stations et leur orchestration sont propres à Bobine.

## Tableau blanc

CSV : `tableau`, `tableau blanc` ou `whiteboard`.

Les traits se révèlent progressivement : tracé d'un schéma, apparition d'un label, puis transmission d'un objet ou fermeture d'une boucle. Les titres sont immédiatement lisibles. Les pictogrammes sont sélectionnés selon les labels (erreur, serveur, code, validation), avec symbole générique pour les autres notions. Aucun faux mouvement de main ne masque un texte.

Palette : blanc cassé `#FCFCF7`, encre `#293E48`, marqueur bleu `#236EAC`. Les scènes sont écrites pour Bobine ; elles utilisent les fonctions d'interpolation MIT de Lemo-Opuscar. Elles ne reproduisent pas l'histoire de la démo Whiteboard.

## Swiss Motion

CSV : `swiss` ou `Swiss Motion`.

Une grille éditoriale, une typographie sans empattements et des formes numérotées expliquent les relations. Les éléments entrent en translation et rotation, puis restent stables ; une réglette matérialise le flux, des lignes séparent les étapes. Pas de cartes à coins arrondis ni de dégradé décoratif.

Palette : papier gris `#EEEDE7`, noir `#181818`, rouge `#D53524`. Les compositions et la mise en page sont propres à Bobine, avec les fonctions d'interpolation MIT en commun. Les formes numérotées sont des étapes, jamais des statistiques.

## Blueprint

CSV : `blueprint`. Fond bleu technique `#153452`, traits blancs `#E8F4FF`, annotations cyan `#9AD8EE`. Une grille accueille des engrenages tracés progressivement, des liaisons, des repères d'étapes ou une cible. Les engrenages tournent sur une course finie puis s'arrêtent. C'est une métaphore mécanique : le cartouche « sans échelle » évite de présenter ces schémas comme des plans d'ingénierie mesurés.

## Pictogrammes animés

CSV : `pictogrammes` ou `pictogrammes animés`. Fond jaune `#F4C647`, signes bleus `#224D87` et corail `#C74D34`. De grands pictogrammes entrent en translation et en échelle, puis une liaison ou un point matérialise la transmission. Les labels guident le choix du symbole ; un signe générique reste utilisé pour les notions non reconnues.

## Chaîne de production

CSV : `chaine` ou `chaîne de production`. Fond ardoise `#172A32`, structures claires `#F2F0E8`, mécanismes ambre `#E5AF48`. Un convoyeur entraîne un seul objet ; les postes s'activent successivement et l'objet change d'état à la sortie. Les comparaisons affichent des objets indépendants. La cadence est illustrative, sans donnée inventée. Ce vocabulaire convient notamment aux pipelines, aux validations et aux transformations.

## Personnages dessinés

CSV : `personnages` ou `personnages dessinés`. Papier clair `#F5F3F9`, encre `#302C40`, accent violet mat `#6451A0`. Des silhouettes au trait ont un torse, une tête et des membres articulés sans doigts détaillés. Le geste du bras suit la progression du plan et une enveloppe relie les intervenants. Les étapes font apparaître un repère de réalisation ; les comparaisons séparent les situations sans attribuer automatiquement un succès à chacune.

## Plan de métro

CSV : `metro` ou `plan de métro`. Fond bleu nuit `#14213B`, ligne turquoise `#46B4A3`, bifurcation rouge `#BD4937`. Les labels deviennent des stations ; une ligne se trace puis une navette avance et s'arrête. Les cycles ferment le parcours, les comparaisons ajoutent une branche. La géométrie est propre au scénario, sans carte officielle, nom de station réel, logo d'opérateur ou données géographiques importées.

## Production et limites

- Formats natifs Reel 1080 × 1920 et standard 1920 × 1080, 30 images/s. Toutes les voix, y compris le Duo, sont conservées sans noms affichés.
- Polices système Arial/sans-serif : aucune police tierce supplémentaire à télécharger. Les rendus peuvent légèrement varier entre plateformes.
- Installer lance `python -m playwright install chromium` dans l'environnement du studio. Ce Chromium est partagé par les huit directions : ajouter le deuxième lot ne requiert ni nouveau moteur ni nouveau modèle. Il sert uniquement au rendu et est indépendant du navigateur de l'utilisateur et de la fenêtre WebView2. Il ajoute plusieurs centaines de Mo de téléchargement à la première installation. Sous Linux, utiliser `python -m playwright install --with-deps chromium`.
- Une fois installé, aucun accès distant n'est nécessaire au rendu. Le serveur temporaire expose uniquement les ressources du dossier `studio/canvas` sur la boucle locale. Les requêtes du navigateur vers d'autres origines sont bloquées. Le scénario est transmis comme données, jamais exécuté comme du JavaScript généré.
- Les huit compositions de Bobine sont prises en charge. Cette première adaptation propose un vocabulaire de scènes déterministe ; elle ne réécrit pas librement les décors ou les gestes pour chaque sujet. Les mouvements sont calés sur le début et la durée du plan, pas sur une analyse sémantique de chaque mot.
- Les contrôles `scripts/check_canvas.py` lancent réellement Chromium, vérifient les limites des textes à deux instants par plan, les différences de trames, les miniatures et de courts exports avec décodage audio. Ce n'est pas une vérification continue de fluidité, de collisions ou du naturel vocal. Relire et visionner chaque vidéo avant publication.

## Provenance

Source figée : [Lemo-Opuscar, révision 439b98af](https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532), par Lemomo / LemoLab. Le moteur isométrique, le kit et les fonctions d'interpolation sont conservés dans `studio/canvas/vendor/lemo/`, avec licence MIT et manifeste des fichiers. Les en-têtes de copyright sont ajoutés ; le code de ces trois fichiers est autrement inchangé.

Aucun guide Markdown, prompt STYLE.md, film, personnage Clawd, musique, police ou piste de voix du projet source n'est redistribué. Les présentes règles sont rédigées pour Bobine. Consulter [les notices tierces](../../THIRD_PARTY_NOTICES.md).


## Dix-neuf scènes d’action communes

Les douze directions acceptent vingt-sept compositions au total. Les dix-neuf compositions d’action ne sont pas des directions supplémentaires : elles utilisent les couleurs et la typographie de la charte choisie.

- `handoff` : deux personnages se transmettent un objet.
- `branch` : un objet parcourt un embranchement illustratif, sans prétendre calculer une décision.
- `repair` : une liaison rompue est réparée, puis laisse passer un objet.
- `reveal` : une loupe se déplace et agrandit un détail.
- `balance` : une balance oscille puis se stabilise pour illustrer un arbitrage, sans mesure chiffrée.

- `bridge` : un pont se construit entre deux rives, puis un objet traverse.
- `domino` : des pièces basculent successivement pour illustrer une réaction en chaîne.
- `orbit` : des satellites tournent autour d’un centre relié.
- `stack` : des couches arrivent et s’empilent pour construire un ensemble.
- `spotlight` : un élément central grossit et reçoit une mise en évidence.

Chaque composition est autorisée une seule fois par vidéo. La question finale est réservée dès le départ ; une proposition déjà utilisée est remplacée par une composition encore disponible. Le catalogue couvre les 16 plans maximum actuels ; au-delà de sa capacité, le contrôle refuse explicitement le scénario. La règle est indépendante pour chaque vidéo d’un lot et conserve les paroles ainsi que les labels.

Le modèle local peut les choisir dès le scénario. Un second passage repère les actions exprimées dans les paroles et privilégie une composition compatible encore inutilisée. Il conserve la question finale et utilise les compositions génériques disponibles lorsque les actions les plus pertinentes ont déjà été utilisées. Le fichier `Mise-en-scene.json` trace les choix. Les scènes restent des animations paramétrées : les décors et personnages ne sont pas générés librement.


### Adaptations de mécanismes Lemo

- `mechanism` : deux engrenages sont couplés par leur nombre de dents et tournent à des vitesses liées. Géométrie `gearPts` et calcul `meshAngle` extraits du code Blueprint de Lemo.
- `exploded` : trois composants se séparent, offrent une pause de lecture, puis se réassemblent. Progression différée par pièce via `explodeOf` ; les pièces et labels sont propres à Bobine.
- `workshop` : un personnage marche avec un objet, le soulève puis le pose sur un support. Les huit directions Canvas exécutent le rig Lemo `drawPerson` et `caseBox` ; les quatre directions Pillow utilisent une adaptation 2D du geste.

Ces animations restent dans le catalogue commun et respectent l’unicité par vidéo. Elles sont adaptées en palette, échelle, labels et durée ; elles ne sont pas les films de démonstration complets de Lemo. Aucun nouveau modèle ni service distant n’est requis. Les sources MIT, leurs fonctions et les modifications sont tracées dans `studio/canvas/vendor/lemo/PROVENANCE.json` et `THIRD_PARTY_NOTICES.md`.


### Deuxième lot Lemo : tracé, trajet et transformation

- `marker` : un marqueur suit un trait qui se construit avec un rythme de dessin et une épaisseur variable. Les directions Canvas réutilisent `Stroke`, `resample`, `chaikin` et `ribbon` du moteur Whiteboard ; le tracé Bobine est original et illustratif.
- `reroute` : un objet s’approche d’un obstacle puis suit un chemin de contournement aux angles arrondis. `rounded`, `pointAt`, `dirAt` et `subPath` viennent du code Transit Map ; aucun nom, tracé ou fond du réseau de métro original n’est repris.
- `conveyor` : des rouleaux tournent, un objet traverse une station et change de forme à la sortie. Les rouleaux et leurs rayons sont portés de `belt2` (Assembly Line Diagram), du SVG vers Canvas/Pillow. Le reste de la scène est propre à Bobine.

Les quatre directions Pillow ont une adaptation des mêmes actions avec un tracé simplifié. Les sources MIT et leurs modifications sont consignées dans le manifeste de provenance. Les tests couvrent les 24 compositions, les 12 directions et les 2 formats ; ils vérifient aussi que revenir au même instant donne la même image pour ces trois actions Canvas.


### Troisième lot Lemo : déplier, saisir et amortir

- `unfold` : une feuille s’ouvre autour d’un pli puis révèle un symbole. La projection du volet (`flapM`) et son évolution (`foldS`) sont extraites de Papercut Red ; aucun motif ou personnage original n’est repris.
- `grasp` : un bras articulé prend un objet sur un support, le transporte puis le pose sur un second support. Le calcul de coude `ik` vient d’Instruction Manual, avec ses opérations vectorielles. Les longueurs des segments et la trajectoire de la pince sont définies pour Bobine.
- `elastic` : une liaison courbe reçoit une charge, se déforme puis revient au repos. La géométrie `noodle`, avec ses auxiliaires `quad` et `arc`, est extraite de Rubber Hose. Le mouvement est une illustration amortie, pas une simulation mécanique.

Les quatre directions Pillow utilisent les calculs de pliage et d’articulation portés en Python, et un trait quadratique simplifié pour la liaison élastique. Les tests comparent les calculs Python/JavaScript, vérifient les 27 compositions dans les 12 directions et les deux formats et contrôlent le retour au même instant des scènes Canvas. L’unicité par vidéo est conservée ; la limite actuelle reste 16 plans, même si le catalogue est plus large.
