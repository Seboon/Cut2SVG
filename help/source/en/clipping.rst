What cuts each map
==================

For each checked map, the plugin cuts the vector layers by a geometry built from the
settings of the map:

.. figure:: ../_static/img/clip_sources_en.png
   :alt: Frame, shape and atlas feature
   :width: 100%

Map frame
   Always: the visible extent of the map, **rotation included**. A rotated map is cut by
   its real frame, not by an axis-aligned rectangle.

Shape (:guilabel:`Clip to item`)
   If the map is clipped by a shape or polygon of the layout (map properties,
   :guilabel:`Clipping Settings`), the vectors are cut by this shape: circle, polygon,
   etc.

Atlas feature (:guilabel:`Clip to atlas feature`)
   If the map is clipped to the atlas feature, each page is cut by its feature. If
   :guilabel:`Clip selected layers` is used, only these layers are; the others are cut by
   the frame.

The cuts add up: a map clipped by a shape is also cut by its frame.

.. note::

   The :guilabel:`Render Intersecting Features Unchanged` mode of the clipping settings
   asks QGIS not to cut the features: the plugin follows it and then only cuts by the
   frame.

Which layers?
-------------

The layers **really shown** by the map: locked layers, map theme or visible layers of
the project, and layers set by an expression. Only vector layers are cut; raster layers
are already cut by QGIS.

A layer entirely inside the frame is not copied: it is exported as is.
