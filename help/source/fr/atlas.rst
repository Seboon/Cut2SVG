Exporter un atlas
=================

#. Activez et configurez l'atlas dans le composeur (:guilabel:`Paramètres de l'atlas`).
#. Choisissez :menuselection:`Atlas --> Exporter l'atlas en SVG (vecteurs découpés)…`.
#. Choisissez le **dossier** de destination, les cartes et les options.
#. Cliquez sur :guilabel:`OK`.

.. image:: ../_static/img/dialog_atlas_fr.png
   :alt: Fenêtre d'export d'atlas
   :width: 520px

Pour chaque entité de la couche de couverture, le plugin place l'atlas sur l'entité,
découpe les couches des cartes puis écrit un fichier SVG. Les fichiers sont nommés selon
l':guilabel:`Expression du fichier de sortie` de l'atlas, comme pour l'export de QGIS.

Une barre de progression permet de suivre l'export et de l'annuler. Les fichiers déjà
écrits sont conservés.

.. tip::

   Pour que chaque page soit découpée selon le contour de son entité (une structure, une
   parcelle…), cochez :guilabel:`Découper au limites de l'entité atlas` dans les paramètres de
   découpage de la carte. Sinon, les vecteurs sont découpés selon le cadre de la carte.
