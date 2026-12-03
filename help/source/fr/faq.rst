Questions fréquentes
====================

Les commandes n'apparaissent pas
--------------------------------

Elles sont dans le **composeur d'impression**, pas dans la fenêtre principale de QGIS :
menus :guilabel:`Mise en page` et :guilabel:`Atlas`. Les rapports ne sont pas gérés. Si le
composeur était ouvert avant l'installation, fermez-le et rouvrez-le.

La commande d'atlas est grisée
------------------------------

L'atlas n'est pas activé : cochez :guilabel:`Générer un atlas` dans les paramètres de
l'atlas.

Pourquoi ne pas utiliser les paramètres de découpage de QGIS ?
--------------------------------------------------------------

Le mode :guilabel:`Ne découper que pendant le rendu` (par défaut) ne coupe que
l'affichage : les vecteurs dépassent toujours dans le SVG. Le mode
:guilabel:`Découper l'entité avant le rendu` coupe les géométries, mais il faut dessiner une
forme pour chaque carte, et il n'est pas fiable (QGIS 3.34 à 4.4) :

* il est **ignoré pour une couche à symbologie par règles avec des étiquettes** : les
  entités sont dessinées en entier (`bug QGIS #68462 <https://github.com/qgis/QGIS/issues/68462>`_) ;
* pour une couche dans **un autre SCR que la carte** (une couche en UTM sur une carte en
  WGS 84, par exemple), la découpe ne suit pas le cadre : elle déborde d'un côté et s'en
  écarte de l'autre (`bug QGIS #68463 <https://github.com/qgis/QGIS/issues/68463>`_).

Cut 2 SVG coupe lui-même les géométries, quelles que soient la symbologie, les étiquettes
et le SCR des couches, et reprend ces réglages de découpage s'ils existent. Il sert à contourner ces bugs en
attendant une mise à jour de QGIS qui les corrige.

Quelque chose dépasse encore du cadre
-------------------------------------

* La carte est-elle bien **cochée** dans la fenêtre d'export ?
* Est-ce un symbole ou un trait épais au bord ? Voir les limites dans :doc:`behaviour`.
* Est-ce un élément de la mise en page (grille, aperçu, flèche) et non une couche ? Ils ne
  sont pas découpés.

L'export est long
-----------------

Les couches sont copiées et découpées à chaque export (et à chaque page d'un atlas). Pour
de très grosses couches, filtrez-les ou simplifiez-les avant.

Le plugin est en anglais
------------------------

L'interface et l'aide suivent la langue de QGIS : français si QGIS est en français, anglais
sinon. Après un changement de langue, redémarrez QGIS.
