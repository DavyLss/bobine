# Directions Canvas locales

Trois directions adaptent des techniques de Lemo-Opuscar au scénario paramétrable de Bobine. Elles complètent les quatre moteurs existants et utilisent la même narration, les mêmes sous-titres, la même file et les mêmes exports.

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

## Production et limites

- Formats natifs Reel 1080 × 1920 et standard 1920 × 1080, 30 images/s. Toutes les voix, y compris le Duo, sont conservées sans noms affichés.
- Polices système Arial/sans-serif : aucune police tierce supplémentaire à télécharger. Les rendus peuvent légèrement varier entre plateformes.
- Installer lance `python -m playwright install chromium` dans l'environnement du studio. Ce Chromium sert uniquement au rendu et est indépendant du navigateur de l'utilisateur et de la fenêtre WebView2. Il ajoute plusieurs centaines de Mo de téléchargement. Sous Linux, utiliser `python -m playwright install --with-deps chromium`.
- Une fois installé, aucun accès distant n'est nécessaire au rendu. Le serveur temporaire expose uniquement les ressources du dossier `studio/canvas` sur la boucle locale. Les requêtes du navigateur vers d'autres origines sont bloquées. Le scénario est transmis comme données, jamais exécuté comme du JavaScript généré.
- Les huit compositions de Bobine sont prises en charge. Cette première adaptation propose un vocabulaire de scènes déterministe ; elle ne réécrit pas librement les décors ou les gestes pour chaque sujet. Les mouvements sont calés sur le début et la durée du plan, pas sur une analyse sémantique de chaque mot.
- Les contrôles `scripts/check_canvas.py` lancent réellement Chromium, vérifient les limites des textes à deux instants par plan, les différences de trames, les miniatures et de courts exports avec décodage audio. Ce n'est pas une vérification continue de fluidité, de collisions ou du naturel vocal. Relire et visionner chaque vidéo avant publication.

## Provenance

Source figée : [Lemo-Opuscar, révision 439b98af](https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532), par Lemomo / LemoLab. Le moteur isométrique, le kit et les fonctions d'interpolation sont conservés dans `studio/canvas/vendor/lemo/`, avec licence MIT et manifeste des fichiers. Les en-têtes de copyright sont ajoutés ; le code de ces trois fichiers est autrement inchangé.

Aucun guide Markdown, prompt STYLE.md, film, personnage Clawd, musique, police ou piste de voix du projet source n'est redistribué. Les présentes règles sont rédigées pour Bobine. Consulter [les notices tierces](../../THIRD_PARTY_NOTICES.md).
