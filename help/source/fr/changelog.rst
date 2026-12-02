Historique des versions
=======================

1.0
---

* Réécriture complète pour **QGIS 3 et QGIS 4** (Qt5 / Qt6).
* Commandes dans le composeur : exporter la mise en page ou l'atlas en SVG avec les
  vecteurs découpés.
* Découpage selon le cadre de la carte (rotation comprise), la forme de découpage et
  l'entité d'atlas.
* Export d'atlas, un fichier SVG par entité.
* Couches découpées temporaires : le projet et la mise en page ne sont plus modifiés,
  aucun shapefile n'est écrit.
* Styles, étiquettes, thèmes de carte et couches verrouillées conservés ; les couches dans
  un autre SCR que la carte sont coupées exactement au cadre.
* Contourne les bugs QGIS #68462 (couches par règles avec étiquettes) et #68463 (couches
  dans un autre SCR) du découpage natif.
* Mêmes options que l'export SVG de QGIS ; GeoPackage des couches découpées en option.
* Interface et documentation en français et en anglais.
* Nouvelles icônes SVG.

0.1
---

* Première version (QGIS 2).
