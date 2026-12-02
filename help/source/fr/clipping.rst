Ce qui découpe chaque carte
===========================

Pour chaque carte cochée, le plugin découpe les couches vecteur selon une géométrie
construite à partir des réglages de la carte :

.. figure:: ../_static/img/clip_sources_fr.png
   :alt: Cadre, forme et entité d'atlas
   :width: 100%

Cadre de la carte
   Toujours : l'emprise visible de la carte, **rotation comprise**. Une carte tournée est
   découpée selon son vrai cadre, pas selon un rectangle aligné sur les axes.

Forme (:guilabel:`Découper aux limites de l'élément`)
   Si la carte est découpée par une forme ou un polygone de la mise en page (propriétés de
   la carte, :guilabel:`Paramètres de découpage`), les vecteurs sont coupés selon cette
   forme : cercle, polygone, etc.

Entité d'atlas (:guilabel:`Découper au limites de l'entité atlas`)
   Si la carte est découpée selon l'entité d'atlas, chaque page est coupée selon son
   entité. Si l'option :guilabel:`Découper les couches sélectionnées` est utilisée, seules
   ces couches le sont ; les autres sont coupées selon le cadre.

Les découpages se cumulent : une carte découpée par une forme l'est aussi par son cadre.

.. note::

   Le mode :guilabel:`Rendre les entités intersectées inchangées` des paramètres de
   découpage demande à QGIS de ne pas couper les entités : le plugin le respecte et ne
   découpe alors que selon le cadre.

Quelles couches ?
-----------------

Les couches **réellement affichées** par la carte : couches verrouillées, thème de carte
ou couches visibles du projet, et couches définies par une expression. Seules les couches
vecteur sont découpées ; les rasters, eux, sont déjà découpés par QGIS.

Une couche entièrement à l'intérieur du cadre n'est pas copiée : elle est exportée telle
quelle.
