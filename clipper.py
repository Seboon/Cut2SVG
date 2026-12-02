# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Cut 2 SVG - QGIS plugin
# Cutting of the vector layers of layout maps, and SVG export with the cut layers.
#
# Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
"""Clean SVG export of a print layout.

The SVG writer of Qt does not keep the clipping that QGIS applies while drawing the
vector layers of a map: the features are written whole and go beyond the frame of the
map. Here, for the time of the export, each map item displays temporary copies of its
vector layers whose geometries are really cut:

* by the visible extent of the map (rotation included),
* by the shape chosen in its clipping settings ("Clip to item"),
* by the current atlas feature if the map is clipped to it.

Everything is put back afterwards: the project and the layout are left unchanged.
"""

import os

from qgis.PyQt.QtCore import QCoreApplication
from qgis.core import (QgsCoordinateTransform, QgsFeature, QgsFeatureRequest, QgsGeometry,
                       QgsLayoutExporter, QgsLayoutItemMap, QgsMapLayerStyle,
                       QgsMemoryProviderUtils, QgsProject, QgsVectorFileWriter,
                       QgsVectorLayer, QgsWkbTypes)


def tr(message):
    return QCoreApplication.translate('Cut2SVG', message)


class ExportCancelled(Exception):
    pass


# -- helpers that differ between QGIS 3 and QGIS 4 ------------------------------
def _enum_name(value):
    """Name of an enum value whatever the binding (e.g. "NoClipping")."""
    name = getattr(value, 'name', None)
    if isinstance(name, str):
        return name
    return str(value).split('.')[-1]


def _no_check_flag():
    """QgsFeatureRequest.GeometryNoCheck / Qgis.InvalidGeometryCheck.NoCheck."""
    enum = getattr(QgsFeatureRequest, 'InvalidGeometryCheck', None)
    for holder in (enum, QgsFeatureRequest):
        if holder is not None and hasattr(holder, 'GeometryNoCheck'):
            return holder.GeometryNoCheck
    from qgis.core import Qgis
    return Qgis.InvalidGeometryCheck.NoCheck


def _scoped(cls, enum, member):
    """``cls.Enum.Member`` (QGIS 4 / PyQt6), falling back to ``cls.Member`` (QGIS 3)."""
    holder = getattr(cls, enum, None)
    if holder is not None and hasattr(holder, member):
        return getattr(holder, member)
    return getattr(cls, member)


def _same_geometry_type(geometry, layer):
    return QgsWkbTypes.geometryType(geometry.wkbType()) == layer.geometryType()


def _layout_object_property(name):
    from qgis.core import QgsLayoutObject
    holder = getattr(QgsLayoutObject, 'DataDefinedProperty', QgsLayoutObject)
    return getattr(holder, name, None)


# -- clipping geometry -------------------------------------------------------
def map_items(layout):
    """Map items of a layout, in the order of the layout."""
    return [item for item in layout.items() if isinstance(item, QgsLayoutItemMap)]


def clip_sources(map_item):
    """Human readable description of what cuts the map (for the dialog)."""
    sources = []
    item_clip = map_item.itemClippingSettings()
    if item_clip.isActive() and _enum_name(item_clip.featureClippingType()) != 'NoClipping':
        source = item_clip.sourceItem()
        sources.append(tr('shape "{}"').format(source.displayName() if source else '?'))
    atlas_clip = map_item.atlasClippingSettings()
    if (atlas_clip.enabled() and map_item.layout().atlas().enabled()
            and _enum_name(atlas_clip.featureClippingType()) != 'NoClipping'):
        sources.append(tr('atlas feature'))
    return sources or [tr('map frame')]


def clip_geometry(map_item, layer=None):
    """Geometry (map CRS) that cuts the features of ``layer`` in ``map_item``."""
    geometry = QgsGeometry.fromQPolygonF(map_item.visibleExtentPolygon())

    item_clip = map_item.itemClippingSettings()
    if item_clip.isActive() and _enum_name(item_clip.featureClippingType()) != 'NoClipping':
        shape = item_clip.clippedMapExtent()
        if shape and not shape.isEmpty():
            geometry = geometry.intersection(shape)

    atlas_clip = map_item.atlasClippingSettings()
    layout = map_item.layout()
    if (atlas_clip.enabled() and layout.atlas().enabled()
            and _enum_name(atlas_clip.featureClippingType()) != 'NoClipping'
            and (layer is None or not atlas_clip.restrictToLayers()
                 or layer.id() in [lyr.id() for lyr in atlas_clip.layersToClip() if lyr])):
        context = layout.reportContext()
        if context.feature().isValid():
            atlas_geometry = context.currentGeometry(map_item.crs())
            if atlas_geometry and not atlas_geometry.isEmpty():
                geometry = geometry.intersection(atlas_geometry)
    return geometry


# -- cutting -----------------------------------------------------------------------
def cut_layer(layer, clip_map_crs, map_crs, feedback=None):
    """Memory copy of ``layer`` cut by ``clip_map_crs``, or None if nothing needs cutting.

    Fields, attributes and style are kept. Features entirely outside are dropped,
    features entirely inside are copied unchanged.
    """
    project = QgsProject.instance()
    clip = QgsGeometry(clip_map_crs)
    if layer.crs() != map_crs:
        # straight edges in the map CRS are curves in another CRS (e.g. the frame of a
        # WGS84 map in UTM): add vertices before transforming, so that the cut follows them
        box = clip.boundingBox()
        step = max(box.width(), box.height()) / 1000.0
        if step > 0:
            clip = clip.densifyByDistance(step)
        clip.transform(QgsCoordinateTransform(map_crs, layer.crs(), project))
    if not clip.isGeosValid():
        clip = clip.makeValid()

    extent = layer.extent()
    if not extent.isEmpty() and clip.contains(QgsGeometry.fromRect(extent)):
        return None                                   # nothing goes beyond the frame

    engine = QgsGeometry.createGeometryEngine(clip.constGet())
    engine.prepareGeometry()
    request = QgsFeatureRequest().setFilterRect(clip.boundingBox())
    request.setInvalidGeometryCheck(_no_check_flag())

    copy = QgsMemoryProviderUtils.createMemoryLayer(layer.name(), layer.fields(),
                                                    layer.wkbType(), layer.crs())
    features = []
    for feature in layer.getFeatures(request):
        if feedback is not None and feedback.isCanceled():
            raise ExportCancelled()
        geometry = feature.geometry()
        if geometry.isNull() or geometry.isEmpty():
            continue
        if engine.contains(geometry.constGet()):
            features.append(_copy_feature(feature, geometry, copy))
            continue
        if not engine.intersects(geometry.constGet()):
            continue
        for part in _cut(geometry, clip, layer):
            features.append(_copy_feature(feature, part, copy))
    copy.dataProvider().addFeatures(features)
    copy.updateExtents()

    style = QgsMapLayerStyle()
    style.readFromLayer(layer)
    style.writeToLayer(copy)
    copy.setName(layer.name())
    return copy


def _cut(geometry, clip, layer):
    """Parts of ``geometry`` inside ``clip``, converted to the geometry type of the layer."""
    result = geometry.intersection(clip)
    if result.isNull() and not geometry.isGeosValid():
        result = geometry.makeValid().intersection(clip)
    if result.isNull() or result.isEmpty():
        return []
    # an intersection may contain lower dimension parts (a line touching the frame...)
    parts = [part for part in result.asGeometryCollection() if _same_geometry_type(part, layer)]
    if not parts:
        return []
    collected = parts[0] if len(parts) == 1 else QgsGeometry.collectGeometry(parts)
    return [part for part in collected.coerceToType(layer.wkbType())
            if not part.isEmpty() and _same_geometry_type(part, layer)]


def _copy_feature(feature, geometry, layer):
    copy = QgsFeature(layer.fields())
    copy.setAttributes(feature.attributes())
    copy.setGeometry(geometry)
    return copy


# -- temporary replacement of the layers of the maps ---------------------------
class CutSession:
    """Shows cut copies of the vector layers in some map items, then restores them.

        with CutSession(layout, maps) as session:
            session.cut()          # once per atlas page
            exporter.exportToSvg(...)
    """

    def __init__(self, layout, maps, feedback=None):
        self.layout = layout
        self.maps = list(maps)
        self.feedback = feedback
        self.project = layout.project() or QgsProject.instance()
        self._saved = {}
        self._copies = []
        self._was_dirty = self.project.isDirty()
        self.cut_layers = []                        # (map item, copy) of the last cut()

    def __enter__(self):
        for map_item in self.maps:
            self._saved[map_item] = self._save_state(map_item)
        return self

    def __exit__(self, *exc):
        self.restore()
        return False

    @staticmethod
    def _save_state(map_item):
        atlas_clip = map_item.atlasClippingSettings()
        return {
            'layers': map_item.layers(),
            'keep_layers': map_item.keepLayerSet(),
            'follow_theme': map_item.followVisibilityPreset(),
            'theme': map_item.followVisibilityPresetName(),
            'keep_styles': map_item.keepLayerStyles(),
            'styles': dict(map_item.layerStyleOverrides()),
            'properties': type(map_item.dataDefinedProperties())(map_item.dataDefinedProperties()),
            'atlas_layers': list(atlas_clip.layersToClip()),
        }

    def cut(self):
        """Cut the layers of every map for the current state (current atlas feature)."""
        self._remove_copies()
        self.cut_layers = []
        for map_item in self.maps:
            state = self._saved[map_item]
            self._restore_map(map_item, state)
            context = map_item.createExpressionContext()
            layers = map_item.layersToRender(context)
            styles = self._effective_styles(map_item, state)
            replaced, new_styles, mapping = [], {}, {}
            for layer in layers:
                copy = None
                if isinstance(layer, QgsVectorLayer) and layer.isSpatial():
                    copy = cut_layer(layer, clip_geometry(map_item, layer), map_item.crs(),
                                     self.feedback)
                if copy is None:
                    replaced.append(layer)
                    if layer.id() in styles:
                        new_styles[layer.id()] = styles[layer.id()]
                    continue
                self.project.addMapLayer(copy, False)
                self._copies.append(copy)
                self.cut_layers.append((map_item, copy))
                mapping[layer.id()] = copy
                replaced.append(copy)
                if layer.id() in styles:
                    new_styles[copy.id()] = styles[layer.id()]
            if not mapping:
                continue
            # the map shows exactly these layers, with these styles
            properties = map_item.dataDefinedProperties()
            for name in ('MapLayers', 'MapStylePreset'):
                key = _layout_object_property(name)
                if key is not None and properties.isActive(key):
                    properties.property(key).setActive(False)
            map_item.setFollowVisibilityPreset(False)
            map_item.setLayers(replaced)
            map_item.setKeepLayerSet(True)
            map_item.setKeepLayerStyles(bool(new_styles))
            map_item.setLayerStyleOverrides(new_styles)
            atlas_clip = map_item.atlasClippingSettings()
            if atlas_clip.restrictToLayers():
                atlas_clip.setLayersToClip([mapping.get(lyr.id(), lyr)
                                            for lyr in state['atlas_layers'] if lyr])
            map_item.invalidateCache()
        return self.cut_layers

    def _effective_styles(self, map_item, state):
        """Style overrides the map uses: locked styles or the styles of its map theme."""
        if state['follow_theme'] and state['theme']:
            return dict(self.project.mapThemeCollection().mapThemeStyleOverrides(state['theme']))
        if state['keep_styles']:
            return dict(state['styles'])
        return {}

    def restore(self):
        for map_item, state in self._saved.items():
            self._restore_map(map_item, state)
            map_item.invalidateCache()
        self._remove_copies()
        self.project.setDirty(self._was_dirty)

    @staticmethod
    def _restore_map(map_item, state):
        map_item.setDataDefinedProperties(state['properties'])
        map_item.setLayers(state['layers'])
        map_item.setKeepLayerSet(state['keep_layers'])
        map_item.setFollowVisibilityPresetName(state['theme'])
        map_item.setFollowVisibilityPreset(state['follow_theme'])
        map_item.setLayerStyleOverrides(state['styles'])
        map_item.setKeepLayerStyles(state['keep_styles'])
        map_item.atlasClippingSettings().setLayersToClip(state['atlas_layers'])

    def _remove_copies(self):
        if self._copies:
            self.project.removeMapLayers([copy.id() for copy in self._copies])
        self._copies = []


# -- export ------------------------------------------------------------------------
def save_cut_layers(cut_layers, path):
    """Write the cut layers to a GeoPackage, one table per map and layer."""
    project = QgsProject.instance()
    first = True
    names = set()
    for map_item, layer in cut_layers:
        base = '{} - {}'.format(map_item.displayName(), layer.name())
        name, index = base, 2
        while name in names:
            name, index = '{} ({})'.format(base, index), index + 1
        names.add(name)
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = 'GPKG'
        options.layerName = name
        options.actionOnExistingFile = _scoped(
            QgsVectorFileWriter, 'ActionOnExistingFile',
            'CreateOrOverwriteFile' if first else 'CreateOrOverwriteLayer')
        error = QgsVectorFileWriter.writeAsVectorFormatV3(
            layer, path, project.transformContext(), options)
        if error[0] != _scoped(QgsVectorFileWriter, 'WriterError', 'NoError'):
            raise IOError(error[1])
        first = False


def _check(result, exporter):
    if result != _scoped(QgsLayoutExporter, 'ExportResult', 'Success'):
        message = exporter.errorMessage() if hasattr(exporter, 'errorMessage') else ''
        raise IOError(message or tr('The SVG file could not be written (error {}).').format(int(result)))


def export_svg(layout, maps, path, settings, feedback=None, layers_path=None):
    """Export the layout (current state, current atlas feature) to ``path``."""
    with CutSession(layout, maps, feedback) as session:
        session.cut()
        if layers_path:
            save_cut_layers(session.cut_layers, layers_path)
        exporter = QgsLayoutExporter(layout)
        _check(exporter.exportToSvg(path, settings), exporter)
    return [path]


def export_atlas_svg(layout, maps, folder, settings, feedback=None):
    """Export every atlas feature, the file names following the atlas file name expression."""
    atlas = layout.atlas()
    if not atlas.beginRender():
        raise IOError(tr('The atlas could not be prepared (no coverage layer or no feature).'))
    written = []
    try:
        count = atlas.count()
        with CutSession(layout, maps, feedback) as session:
            for index in range(count):
                if feedback is not None:
                    if feedback.isCanceled():
                        raise ExportCancelled()
                    feedback.setProgress(100.0 * index / max(1, count))
                if not atlas.seekTo(index):
                    continue
                session.cut()
                name = atlas.currentFilename() or 'atlas_{}'.format(index + 1)
                path = os.path.join(folder, name + '.svg')
                exporter = QgsLayoutExporter(layout)
                _check(exporter.exportToSvg(path, settings), exporter)
                written.append(path)
    finally:
        atlas.endRender()
    return written
