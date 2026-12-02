Cut 2 SVG
=========

*Version française :* `documentation en français <../fr/index.html>`_

**Cut 2 SVG** is a QGIS plugin to export a print layout as a **clean SVG**: the vector
layers of the maps are really cut by the frame of each map, and nothing goes beyond it
any more when the file is opened in Inkscape or Illustrator.

.. figure:: ../_static/img/before_after_en.png
   :alt: Native SVG export and export with Cut 2 SVG
   :width: 100%

   Left, the SVG export of QGIS: lines and polygons go beyond the frame of the map.
   Right, the same export with Cut 2 SVG.

The plugin lets you:

* export a layout as SVG with cut vectors, from the layout designer;
* export an **atlas** as SVG, one file per feature, each one cut;
* cut by the **frame** of the map (rotation included), by a clipping **shape** or by the
  **atlas feature**;
* keep styles, labels, map themes and locked layers, without changing the project or the
  layout;
* use the same options as the SVG export of QGIS.

Where to start?
---------------

* First use: :doc:`installation` then :doc:`quickstart`.
* The commands and the export dialog: :doc:`interface`.
* What cuts each map: :doc:`clipping`.
* Exporting an atlas: :doc:`atlas`.
* Understanding the problem and how the plugin works: :doc:`behaviour`.

.. toctree::
   :caption: Getting started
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
   :caption: Going further
   :hidden:

   behaviour

.. toctree::
   :caption: Help
   :hidden:

   faq
   changelog
