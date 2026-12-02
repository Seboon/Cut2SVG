Cut 2 SVG
=========

*English version:* `documentation in English <../en/index.html>`_

**Cut 2 SVG** est un plugin QGIS pour exporter une mise en page en **SVG propre** :
les couches vecteur des cartes sont réellement découpées selon le cadre de chaque carte,
et plus rien ne dépasse quand on ouvre le fichier dans Inkscape ou Illustrator.

.. figure:: ../_static/img/before_after_fr.png
   :alt: Export SVG natif et export avec Cut 2 SVG
   :width: 100%

   À gauche, l'export SVG de QGIS : les lignes et les polygones dépassent du cadre de la
   carte. À droite, le même export avec Cut 2 SVG.

Le plugin permet de :

* exporter une mise en page en SVG avec les vecteurs découpés, depuis le composeur ;
* exporter un **atlas** en SVG, un fichier par entité, chacun découpé ;
* découper selon le **cadre** de la carte (rotation comprise), selon une **forme** de
  découpage ou selon l'**entité d'atlas** ;
* garder les styles, étiquettes, thèmes de carte et couches verrouillées, sans modifier
  le projet ni la mise en page ;
* utiliser les mêmes options que l'export SVG de QGIS.

Par où commencer ?
------------------

* Première utilisation : :doc:`installation` puis :doc:`quickstart`.
* Les commandes et la fenêtre d'export : :doc:`interface`.
* Ce qui découpe chaque carte : :doc:`clipping`.
* Exporter un atlas : :doc:`atlas`.
* Comprendre le problème et le fonctionnement du plugin : :doc:`behaviour`.

.. toctree::
   :caption: Prise en main
   :hidden:

   installation
   quickstart
   interface

.. toctree::
   :caption: Export
   :hidden:

   clipping
   atlas
   options

.. toctree::
   :caption: Pour aller plus loin
   :hidden:

   behaviour

.. toctree::
   :caption: Aide
   :hidden:

   faq
   changelog
