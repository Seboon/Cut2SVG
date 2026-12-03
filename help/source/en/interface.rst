Commands and export dialog
==========================

The commands
------------

The plugin adds two commands to every layout designer window, right after the SVG
exports of QGIS:

* :menuselection:`Layout --> Export as SVG with Cut Vectors…`, also in the layout toolbar;

  .. image:: ../_static/img/menu_en.png
     :alt: Layout menu
     :width: 380px

* :menuselection:`Atlas --> Export Atlas as SVG with Cut Vectors…`, also in the atlas
  toolbar. It is only enabled when the atlas is enabled in the layout.

  .. image:: ../_static/img/atlas_menu_en.png
     :alt: Atlas menu
     :width: 380px

.. image:: ../_static/img/toolbar_en.png
   :alt: Layout toolbar
   :width: 430px

The export dialog
-----------------

.. image:: ../_static/img/dialog_en.png
   :alt: Export dialog
   :width: 520px

SVG file (or Folder for an atlas)
   The file to write. For an atlas, the folder where one file per feature is written.

Maps to cut
   Every map of the layout, with what cuts it: map frame, shape or atlas feature (see
   :doc:`clipping`). Unchecked maps are exported as QGIS does, without cutting.

SVG options
   The same options as the SVG export of QGIS, and shared with it: a setting made in one
   of the two dialogs is found in the other. See :doc:`options`.

Also save the cut layers in a GeoPackage
   Writes the cut layers next to the SVG, to check or reuse them (single export only).

Open the file after export
   Opens the SVG (or the atlas folder) in the default application.

:guilabel:`Help`
   Opens this documentation.
