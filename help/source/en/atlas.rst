Exporting an atlas
==================

#. Enable and set up the atlas in the designer (:guilabel:`Atlas Settings`).
#. Choose :menuselection:`Atlas --> Export Atlas as SVG with Cut Vectors…`.
#. Choose the destination **folder**, the maps and the options.
#. Click :guilabel:`OK`.

.. image:: ../_static/img/dialog_atlas_en.png
   :alt: Atlas export dialog
   :width: 520px

For each feature of the coverage layer, the plugin moves the atlas to the feature, cuts
the layers of the maps and writes one SVG file. The files are named with the
:guilabel:`Output filename expression` of the atlas, as with the export of QGIS.

A progress bar follows the export and lets you cancel it. The files already written are
kept.

.. tip::

   To cut each page by the outline of its feature (a structure, a parcel…), check
   :guilabel:`Clip to atlas feature` in the clipping settings of the map. Otherwise the
   vectors are cut by the frame of the map.
