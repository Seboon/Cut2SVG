Frequently asked questions
==========================

The commands do not appear
--------------------------

They are in the **layout designer**, not in the main QGIS window: :guilabel:`Layout` and
:guilabel:`Atlas` menus. Reports are not handled. If the designer was open before the
installation, close it and open it again.

The atlas command is greyed out
-------------------------------

The atlas is not enabled: check :guilabel:`Generate an atlas` in the atlas settings.

Why not use the clipping settings of QGIS?
------------------------------------------

The :guilabel:`Clip During Render Only` mode (the default) only clips the drawing: the
vectors still go beyond the frame in the SVG. The :guilabel:`Clip Feature Before Render`
mode cuts the geometries, but a shape has to be drawn for each map, and it is not reliable
(QGIS 3.34 to 4.4):

* it is **ignored for a rule-based layer with labels**: features are drawn whole
  (`QGIS issue #68462 <https://github.com/qgis/QGIS/issues/68462>`_);
* for a layer in **another CRS than the map** (a UTM layer on a WGS 84 map, for example),
  the cut does not follow the frame: it goes beyond it on one side and falls short on the
  other (`QGIS issue #68463 <https://github.com/qgis/QGIS/issues/68463>`_).

Cut 2 SVG cuts the geometries itself, whatever the symbology, labels or CRS of the layers,
and follows these clipping settings when they exist. It is a workaround for these bugs
until a QGIS update fixes them.

Something still goes beyond the frame
-------------------------------------

* Is the map **checked** in the export dialog?
* Is it a symbol or a thick line on the edge? See the limits in :doc:`behaviour`.
* Is it a layout item (grid, overview, arrow) and not a layer? They are not cut.

The export is slow
------------------

The layers are copied and cut at each export (and at each atlas page). For very large
layers, filter or simplify them first.

The plugin is in French (or English)
------------------------------------

The interface and the guide follow the QGIS language: French if QGIS is in French,
English otherwise. After changing the language, restart QGIS.
