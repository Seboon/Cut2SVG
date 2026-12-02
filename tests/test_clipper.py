# -*- coding: utf-8 -*-
"""Tests with a real QGIS (skipped without it):

    QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v
"""
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))   # parent of the plugin folder
sys.path.insert(0, HERE)

try:
    from qgis.core import (QgsApplication, QgsFeature, QgsFields, QgsGeometry, QgsLayoutItemShape,
                           QgsLayoutPoint, QgsLayoutSize, QgsLayoutExporter, QgsMapClippingRegion,
                           QgsMemoryProviderUtils, QgsWkbTypes, QgsFillSymbol, QgsVectorLayer,
                           QgsSingleSymbolRenderer)
    HAS_QGIS = True
except ImportError:
    HAS_QGIS = False

APP = None


def setUpModule():
    global APP
    if HAS_QGIS and APP is None:
        APP = QgsApplication([], False)
        APP.initQgis()


def svg_extent(path):
    """Bounding box (x0, y0, x1, y1) in mm of what is drawn in a Qt SVG file.

    Invisible shapes (no stroke and a transparent or white fill: page background...)
    are ignored.
    """
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    view = [float(v) for v in root.get('viewBox').split()]
    scale = float(root.get('width').replace('mm', '')) / view[2]
    xs, ys = [], []

    def compose(m, n):
        a, b, c, d, e, f = m
        a2, b2, c2, d2, e2, f2 = n
        return (a * a2 + c * b2, b * a2 + d * b2, a * c2 + c * d2, b * c2 + d * d2,
                a * e2 + c * f2 + e, b * e2 + d * f2 + f)

    def walk(node, matrix, style):
        style = dict(style)
        for key in ('stroke', 'fill', 'fill-opacity', 'stroke-opacity'):
            if node.get(key) is not None:
                style[key] = node.get(key)
        transform = node.get('transform')
        if transform and transform.startswith('matrix('):
            matrix = compose(matrix, [float(v) for v in transform[7:-1].split(',')])
        tag = node.tag.split('}')[-1]
        data = node.get('d') if tag == 'path' else node.get('points') if tag in ('polyline', 'polygon') else None
        if data:
            no_stroke = style.get('stroke') == 'none' or float(style.get('stroke-opacity', 1)) == 0
            no_fill = (style.get('fill') in (None, 'none', '#ffffff')
                       or float(style.get('fill-opacity', 1)) == 0)
            if not (no_stroke and no_fill):
                numbers = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?(?:e-?\d+)?', data)]
                a, b, c, d, e, f = matrix
                for x, y in zip(numbers[0::2], numbers[1::2]):
                    xs.append((a * x + c * y + e) * scale)
                    ys.append((b * x + d * y + f) * scale)
        for child in node:
            walk(child, matrix, style)

    walk(root, (1, 0, 0, 1, 0, 0), {})
    return min(xs), min(ys), max(xs), max(ys)


@unittest.skipUnless(HAS_QGIS, 'QGIS is not available')
class ClipperTests(unittest.TestCase):

    def setUp(self):
        from fixtures import build_project, MAP_POS, MAP_SIZE
        self.temp = tempfile.TemporaryDirectory()
        self.project, self.layout, self.map, self.layers = build_project()
        self.frame = (MAP_POS[0], MAP_POS[1], MAP_POS[0] + MAP_SIZE[0], MAP_POS[1] + MAP_SIZE[1])

    def tearDown(self):
        self.temp.cleanup()

    def path(self, name):
        return os.path.join(self.temp.name, name)

    def assertInsideFrame(self, svg, frame=None, tolerance=1.0):
        x0, y0, x1, y1 = frame or self.frame
        ex0, ey0, ex1, ey1 = svg_extent(svg)
        self.assertGreaterEqual(ex0, x0 - tolerance)
        self.assertGreaterEqual(ey0, y0 - tolerance)
        self.assertLessEqual(ex1, x1 + tolerance)
        self.assertLessEqual(ey1, y1 + tolerance)

    def test_native_export_goes_beyond_the_frame(self):
        path = self.path('native.svg')
        QgsLayoutExporter(self.layout).exportToSvg(path, QgsLayoutExporter.SvgExportSettings())
        x0, y0, x1, y1 = svg_extent(path)
        self.assertTrue(x0 < self.frame[0] - 5 or x1 > self.frame[2] + 5)

    def test_cut_export_stays_in_the_frame_and_restores_the_layout(self):
        from Cut2SVG.clipper import export_svg
        layers_before = [layer.id() for layer in self.map.layers()]
        project_layers = set(self.project.mapLayers())
        path = self.path('cut.svg')
        export_svg(self.layout, [self.map], path, QgsLayoutExporter.SvgExportSettings())
        self.assertInsideFrame(path)
        self.assertEqual([layer.id() for layer in self.map.layers()], layers_before)
        self.assertEqual(set(self.project.mapLayers()), project_layers)
        self.assertTrue(self.map.keepLayerSet())

    def test_cut_layer_keeps_attributes_and_type(self):
        from Cut2SVG.clipper import cut_layer, clip_geometry
        copy = cut_layer(self.layers['lines'], clip_geometry(self.map), self.map.crs())
        self.assertEqual(copy.featureCount(), 3)          # the line outside is dropped
        self.assertEqual(copy.wkbType(), self.layers['lines'].wkbType())
        self.assertEqual(copy.fields().names(), self.layers['lines'].fields().names())
        values = sorted(f['a_very_long_field_name'] for f in copy.getFeatures())
        self.assertEqual(values, [0, 1, 3])
        for feature in copy.getFeatures():
            box = feature.geometry().boundingBox()
            self.assertGreaterEqual(box.xMinimum(), 500000 - 0.01)
            self.assertLessEqual(box.xMaximum(), 501000 + 0.01)

    def test_layer_inside_the_frame_is_not_copied(self):
        from Cut2SVG.clipper import cut_layer, clip_geometry
        self.map.setExtent(self.map.extent().buffered(10000))
        self.assertIsNone(cut_layer(self.layers['lines'], clip_geometry(self.map), self.map.crs()))

    def test_rotated_map(self):
        from Cut2SVG.clipper import export_svg, clip_geometry
        self.map.setMapRotation(30)
        clip = clip_geometry(self.map)
        self.assertGreater(len(clip.asPolygon()[0]), 4)
        self.assertNotEqual(clip.area(), clip.boundingBox().area())
        path = self.path('rotated.svg')
        export_svg(self.layout, [self.map], path, QgsLayoutExporter.SvgExportSettings())
        self.assertInsideFrame(path)

    def test_clip_to_shape_item(self):
        from Cut2SVG.clipper import clip_geometry, export_svg
        shape = QgsLayoutItemShape(self.layout)
        shape.setShapeType(QgsLayoutItemShape.Ellipse)
        shape.attemptMove(QgsLayoutPoint(75, 75))
        shape.attemptResize(QgsLayoutSize(50, 50))
        shape.setSymbol(QgsFillSymbol.createSimple({'color': '0,0,0,0', 'outline_style': 'no'}))
        self.layout.addLayoutItem(shape)
        settings = self.map.itemClippingSettings()
        settings.setEnabled(True)
        settings.setSourceItem(shape)
        clip = clip_geometry(self.map)
        self.assertLess(clip.area(), 0.25 * 1000 * 1000)       # the circle, not the frame
        path = self.path('shape.svg')
        export_svg(self.layout, [self.map], path, QgsLayoutExporter.SvgExportSettings())
        self.assertInsideFrame(path, (75, 75, 125, 125))

    def test_atlas_pages_are_cut_by_their_feature(self):
        from Cut2SVG.clipper import export_atlas_svg
        coverage = QgsMemoryProviderUtils.createMemoryLayer(
            'Zones', QgsFields(), QgsWkbTypes.Polygon, self.map.crs())
        features = []
        for wkt in ('Polygon ((500100 6500100, 500400 6500100, 500400 6500400, 500100 6500400, 500100 6500100))',
                    'Polygon ((500500 6500500, 500900 6500500, 500900 6500900, 500500 6500900, 500500 6500500))'):
            feature = QgsFeature()
            feature.setGeometry(QgsGeometry.fromWkt(wkt))
            features.append(feature)
        coverage.dataProvider().addFeatures(features)
        coverage.setRenderer(QgsSingleSymbolRenderer(
            QgsFillSymbol.createSimple({'color': '0,0,0,0', 'outline_style': 'no'})))
        self.project.addMapLayer(coverage, False)
        atlas = self.layout.atlas()
        atlas.setCoverageLayer(coverage)
        atlas.setEnabled(True)
        atlas.setFilenameExpression("'page_' || @atlas_featurenumber")
        self.map.setAtlasDriven(True)
        self.map.setAtlasScalingMode(self.map.Fixed)
        clipping = self.map.atlasClippingSettings()
        clipping.setEnabled(True)
        clipping.setFeatureClippingType(QgsMapClippingRegion.FeatureClippingType.ClipPainterOnly)
        files = export_atlas_svg(self.layout, [self.map], self.temp.name,
                                 QgsLayoutExporter.SvgExportSettings())
        self.assertEqual([os.path.basename(f) for f in files], ['page_1.svg', 'page_2.svg'])
        # 300 m and 400 m squares in a fixed 1000 m map of 100 mm: 30 mm and 40 mm
        for path, size in zip(files, (30, 40)):
            x0, y0, x1, y1 = svg_extent(path)
            self.assertLessEqual(x1 - x0, size + 1.5)
            self.assertLessEqual(y1 - y0, size + 1.5)

    def test_style_labels_and_theme_are_kept(self):
        from qgis.core import (QgsPalLayerSettings, QgsVectorLayerSimpleLabeling,
                               QgsMapThemeCollection)
        from Cut2SVG.clipper import CutSession
        lines = self.layers['lines']
        settings = QgsPalLayerSettings()
        settings.fieldName = 'a_very_long_field_name'
        lines.setLabeling(QgsVectorLayerSimpleLabeling(settings))
        lines.setLabelsEnabled(True)
        theme = QgsMapThemeCollection.MapThemeRecord()
        theme.setLayerRecords([QgsMapThemeCollection.MapThemeLayerRecord(lines)])
        self.project.mapThemeCollection().insert('Only roads', theme)
        self.map.setFollowVisibilityPreset(True)
        self.map.setFollowVisibilityPresetName('Only roads')
        with CutSession(self.layout, [self.map]) as session:
            session.cut()
            shown = self.map.layers()
            self.assertEqual(len(shown), 1)
            copy = shown[0]
            copy_id = copy.id()
            self.assertNotEqual(copy_id, lines.id())
            self.assertTrue(copy.labelsEnabled())
            self.assertEqual(copy.labeling().settings().fieldName, 'a_very_long_field_name')
            self.assertEqual(copy.renderer().symbol().color().name(), '#ff0000')
            self.assertFalse(self.map.followVisibilityPreset())
        self.assertTrue(self.map.followVisibilityPreset())
        self.assertEqual(self.map.followVisibilityPresetName(), 'Only roads')
        self.assertNotIn(copy_id, self.project.mapLayers())

    def test_reprojected_layer_follows_the_curved_frame(self):
        from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsRectangle
        from Cut2SVG.clipper import cut_layer, clip_geometry
        wgs = QgsCoordinateReferenceSystem('EPSG:4326')
        utm = QgsCoordinateReferenceSystem('EPSG:32636')
        layer = QgsMemoryProviderUtils.createMemoryLayer('big', QgsFields(), QgsWkbTypes.Polygon, utm)
        big = QgsGeometry.fromRect(QgsRectangle(10, 0, 50, 32))
        big = big.densifyByDistance(0.1)
        big.transform(QgsCoordinateTransform(wgs, utm, self.project))
        feature = QgsFeature()
        feature.setGeometry(big)
        layer.dataProvider().addFeatures([feature])
        self.map.setCrs(wgs)
        self.map.setExtent(QgsRectangle(20.5, 7.8, 39.8, 24.0))
        frame = clip_geometry(self.map)
        copy = cut_layer(layer, frame, wgs)
        back = next(copy.getFeatures()).geometry()
        back.transform(QgsCoordinateTransform(utm, wgs, self.project))
        # the cut polygon, seen in the map CRS, fills the frame without going beyond it
        self.assertAlmostEqual(back.area() / frame.area(), 1.0, places=3)
        self.assertLess(back.difference(frame).area() / frame.area(), 1e-4)

    def test_cut_layers_saved_to_geopackage(self):
        from Cut2SVG.clipper import export_svg
        gpkg = self.path('cut.gpkg')
        export_svg(self.layout, [self.map], self.path('cut.svg'),
                   QgsLayoutExporter.SvgExportSettings(), layers_path=gpkg)
        container = QgsVectorLayer(gpkg, 'gpkg', 'ogr')
        names = container.dataProvider().subLayers()
        self.assertEqual(len(names), 3)
        layer = QgsVectorLayer(gpkg + '|layername=Main map - Roads', 'roads', 'ogr')
        self.assertTrue(layer.isValid())
        self.assertEqual(layer.featureCount(), 3)
        self.assertIn('a_very_long_field_name', layer.fields().names())


if __name__ == '__main__':
    unittest.main()
