Commandes et fenêtre d'export
=============================

Les commandes
-------------

Le plugin ajoute deux commandes dans chaque fenêtre du composeur d'impression, juste
après les exports SVG de QGIS :

* :menuselection:`Mise en page --> Exporter au format SVG (vecteurs découpés)…`, aussi dans
  la barre d'outils de la mise en page ;

  .. image:: ../_static/img/menu_fr.png
     :alt: Menu Mise en page
     :width: 420px

* :menuselection:`Atlas --> Exporter l'atlas en SVG (vecteurs découpés)…`, aussi dans la
  barre d'outils de l'atlas. Elle n'est active que si l'atlas est activé dans la mise en page.

  .. image:: ../_static/img/atlas_menu_fr.png
     :alt: Menu Atlas
     :width: 420px

.. image:: ../_static/img/toolbar_fr.png
   :alt: Barre d'outils de la mise en page
   :width: 430px

La fenêtre d'export
-------------------

.. image:: ../_static/img/dialog_fr.png
   :alt: Fenêtre d'export
   :width: 520px

Fichier SVG (ou Dossier pour un atlas)
   Le fichier à écrire. Pour un atlas, le dossier où écrire un fichier par entité.

Cartes à découper
   Toutes les cartes de la mise en page, avec ce qui les découpe : cadre de la carte,
   forme ou entité d'atlas (voir :doc:`clipping`). Les cartes décochées sont exportées
   comme le fait QGIS, sans découpage.

Options d'export SVG
   Les mêmes options que l'export SVG de QGIS, et partagées avec lui : un réglage fait dans
   l'une des deux fenêtres se retrouve dans l'autre. Voir :doc:`options`.

Enregistrer aussi les couches découpées dans un GeoPackage
   Écrit les couches découpées à côté du SVG, pour les vérifier ou les réutiliser
   (export simple uniquement).

Ouvrir le fichier après export
   Ouvre le SVG (ou le dossier de l'atlas) dans l'application par défaut.

:guilabel:`Aide`
   Ouvre cette documentation.
