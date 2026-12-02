Options d'export
================

Les options sont celles de la fenêtre :guilabel:`Options pour l'export en SVG` de QGIS.
Elles sont enregistrées dans la mise en page et partagées avec l'export natif.

Exporter les couches de la carte comme des groupes SVG
   Chaque couche devient un groupe (calque) dans le SVG, pratique pour le retravailler dans
   Inkscape ou Illustrator.

Toujours exporter comme vecteurs
   Évite que QGIS transforme certaines couches en image (effets, transparences…).

Exporter les métadonnées RDF
   Ajoute le titre, l'auteur, etc. du projet dans le fichier.

Simplifier les géométries
   Supprime les sommets trop proches pour alléger le fichier.

Désactiver l'exportation des couches raster tuilées
   Exporte chaque raster en une seule image au lieu de tuiles.

Rogner au contenu
   Réduit la page à son contenu, avec les marges réglées dans la fenêtre de QGIS.

Export de texte
   :guilabel:`Toujours exporter le texte comme des chemins` (recommandé) donne un rendu
   identique partout ; :guilabel:`objets texte` garde du texte modifiable.

GeoPackage des couches découpées
--------------------------------

En export simple, :guilabel:`Enregistrer aussi les couches découpées dans un GeoPackage`
écrit ``<nom du SVG>_layers.gpkg`` à côté du SVG, avec une table par carte et par couche
(``Carte 1 - Routes``…). Les champs et leurs valeurs sont conservés.
