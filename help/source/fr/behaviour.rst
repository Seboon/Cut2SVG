Fonctionnement
==============

Pourquoi les vecteurs dépassent-ils ?
-------------------------------------

QGIS écrit les SVG avec le module SVG de Qt. Quand il dessine une carte, QGIS coupe
l'affichage au cadre de la carte, mais Qt n'écrit pas cette coupure dans le fichier : les
lignes et les polygones sont écrits en entier et réapparaissent hors du cadre dans un
logiciel de dessin. Les rasters, eux, sont déjà découpés en image et ne posent pas ce
problème. C'est ce que signale l'avertissement de QGIS lors d'un export SVG.

Ce que fait le plugin
---------------------

Pendant l'export uniquement :

#. pour chaque carte cochée, il calcule la géométrie de découpage (:doc:`clipping`) ;
#. il crée une **copie temporaire en mémoire** de chaque couche vecteur affichée, dont les
   entités sont coupées par cette géométrie (les entités entièrement à l'extérieur sont
   retirées) ; la copie garde les champs, les valeurs et le style complet (symbologie,
   étiquettes, diagrammes) ;
#. la carte affiche ces copies à la place des couches d'origine, avec les mêmes styles ;
#. QGIS exporte le SVG ;
#. tout est remis en place : couches de la carte, thème, styles verrouillés, propriétés
   définies par des données, et les copies sont supprimées.

Le projet et la mise en page ne sont pas modifiés, et aucun fichier de travail n'est
écrit (sauf le GeoPackage si vous le demandez).

Couches reprojetées
   La géométrie de découpage est transformée dans le SCR de chaque couche, après avoir été
   densifiée : un bord droit dans le SCR de la carte devient courbe dans un autre SCR (le
   cadre d'une carte en WGS 84 vu en UTM, par exemple), et la découpe suit cette courbe.
   Les couches dans un autre SCR que la carte sont donc coupées exactement au cadre.

Géométries invalides
   Le plugin essaie de les réparer pour les découper ; une entité impossible à découper
   est retirée de l'export.

Limites
-------

* Seules les **géométries** sont découpées : un gros symbole ponctuel ou un trait très
  épais placé juste au bord peut encore déborder de quelques dixièmes de millimètre.
* Les étiquettes sont placées sur les géométries découpées : une étiquette au centre d'un
  polygone coupé se place au centre de la partie visible.
* Une symbologie qui dépend de la géométrie (``$area``, ``$length``…) utilise les
  géométries découpées.
