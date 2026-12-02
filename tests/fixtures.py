# -*- coding: utf-8 -*-
"""Test project: vector layers that go far beyond the frame of a layout map."""
from qgis.core import (QgsFeature, QgsField, QgsFields, QgsGeometry, QgsLayoutItemMap,
                       QgsLayoutItemPage, QgsLayoutPoint, QgsLayoutSize, QgsMemoryProviderUtils,
                       QgsPointXY, QgsPrintLayout, QgsProject, QgsRectangle,
                       QgsCoordinateReferenceSystem, QgsSingleSymbolRenderer, QgsLineSymbol,
                       QgsFillSymbol, QgsMarkerSymbol, QgsWkbTypes, QgsUnitTypes)
from qgis.PyQt.QtCore import QVariant

CRS = QgsCoordinateReferenceSystem('EPSG:2154')
# map extent (map units): 1000 m x 1000 m
EXTENT = QgsRectangle(500000, 6500000, 501000, 6501000)
MAP_POS = (50, 50)     # mm on the page
MAP_SIZE = (100, 100)  # mm


def _layer(name, wkb, wkts, symbol):
    fields = QgsFields()
    fields.append(QgsField('name', QVariant.String))
    fields.append(QgsField('a_very_long_field_name', QVariant.Int))
    layer = QgsMemoryProviderUtils.createMemoryLayer(name, fields, wkb, CRS)
    feats = []
    for i, wkt in enumerate(wkts):
        f = QgsFeature(fields)
        f.setGeometry(QgsGeometry.fromWkt(wkt))
        f.setAttributes(['f%d' % i, i])
        feats.append(f)
    layer.dataProvider().addFeatures(feats)
    layer.updateExtents()
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    return layer


def build_project(rotation=0.0):
    project = QgsProject.instance()
    project.clear()
    project.setCrs(CRS)
    red = QgsLineSymbol.createSimple({'color': '255,0,0', 'width': '0.6'})
    lines = _layer('Roads', QgsWkbTypes.LineString, [
        'LineString (499000 6500500, 502000 6500500)',       # crosses the whole frame
        'LineString (500500 6499000, 500500 6502000)',
        'LineString (503000 6503000, 504000 6504000)',       # completely outside
        'LineString (500200 6500200, 500800 6500800)',       # completely inside
    ], red)
    blue = QgsFillSymbol.createSimple({'color': '0,0,255,255', 'outline_color': '0,0,255'})
    polys = _layer('Parcels', QgsWkbTypes.Polygon, [
        'Polygon ((500800 6500800, 501500 6500800, 501500 6501500, 500800 6501500, 500800 6500800))',
        'Polygon ((499000 6499000, 499100 6499000, 499100 6499100, 499000 6499000))',  # outside
    ], blue)
    green = QgsMarkerSymbol.createSimple({'color': '0,255,0', 'size': '1'})
    points = _layer('Finds', QgsWkbTypes.Point, [
        'Point (500100 6500100)', 'Point (502500 6500500)'], green)
    project.addMapLayers([points, polys, lines])

    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName('Plan')
    map_item = QgsLayoutItemMap(layout)
    map_item.setId('Main map')
    map_item.attemptMove(QgsLayoutPoint(*MAP_POS, QgsUnitTypes.LayoutMillimeters))
    map_item.attemptResize(QgsLayoutSize(*MAP_SIZE, QgsUnitTypes.LayoutMillimeters))
    map_item.setFrameEnabled(False)
    map_item.setBackgroundEnabled(False)
    map_item.setCrs(CRS)
    map_item.setExtent(EXTENT)
    map_item.setMapRotation(rotation)
    map_item.setLayers([points, polys, lines])
    map_item.setKeepLayerSet(True)
    layout.addLayoutItem(map_item)
    project.layoutManager().addLayout(layout)
    return project, layout, map_item, {'lines': lines, 'polys': polys, 'points': points}
