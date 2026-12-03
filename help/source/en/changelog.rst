Changelog
=========

1.0
---

* Complete rewrite for **QGIS 3 and QGIS 4** (Qt5 / Qt6).
* Commands in the layout designer: export the layout or the atlas as SVG with cut
  vectors.
* Cut by the frame of the map (rotation included), the clipping shape and the atlas
  feature.
* Atlas export, one SVG file per feature.
* Temporary cut layers: the project and the layout are no longer changed, no shapefile is
  written.
* Styles, labels, map themes and locked layers kept; layers in another CRS than the map
  are cut exactly at the frame.
* Works around QGIS issues #68462 (rule-based layers with labels) and #68463 (layers in
  another CRS) of the native clipping.
* Same options as the SVG export of QGIS; optional GeoPackage of the cut layers.
* French and English interface and documentation.
* New SVG icons.

0.1
---

* Initial release (QGIS 2).
