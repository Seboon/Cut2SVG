Export options
==============

The options are those of the :guilabel:`SVG Export Options` dialog of QGIS. They are
stored in the layout and shared with the native export.

Export map layers as SVG groups
   Each layer becomes a group (layer) in the SVG, handy to rework it in Inkscape or
   Illustrator.

Always export as vectors
   Prevents QGIS from turning some layers into an image (effects, transparency…).

Export RDF metadata
   Adds the title, author, etc. of the project to the file.

Simplify geometries
   Removes vertices that are too close, to make the file lighter.

Disable tiled raster layer exports
   Exports each raster as a single image instead of tiles.

Crop to content
   Reduces the page to its content, with the margins set in the QGIS dialog.

Text export
   :guilabel:`Always Export Text as Paths` (recommended) renders the same everywhere;
   :guilabel:`Text Objects` keeps editable text.

GeoPackage of the cut layers
----------------------------

For a single export, :guilabel:`Also save the cut layers in a GeoPackage` writes
``<SVG name>_layers.gpkg`` next to the SVG, with one table per map and layer
(``Map 1 - Roads``…). Fields and values are kept.
