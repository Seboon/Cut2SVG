# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Cut 2 SVG - QGIS plugin
# Export dialog and export with progress.
#
# Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
import os

from qgis.PyQt import uic
from qgis.PyQt.QtCore import QCoreApplication, Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (QApplication, QDialog, QFileDialog, QListWidgetItem,
                                 QMessageBox, QProgressDialog)
from qgis.core import Qgis, QgsFeedback, QgsLayoutExporter, QgsLayoutRenderContext, QgsSettings

from .clipper import ExportCancelled, clip_sources, export_atlas_svg, export_svg, map_items
from .doc import doc_url

FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'export_dialog_base.ui'))
SETTINGS = 'Cut2SVG/'


def tr(message):
    return QCoreApplication.translate('Cut2SVG', message)


def _enum(holder_names, name):
    """First existing enum value among several locations (QGIS 3 / QGIS 4 names)."""
    for holder, attribute in holder_names:
        value = getattr(holder, attribute, None)
        if value is not None and hasattr(value, name):
            return getattr(value, name)
    return None


def _text_formats():
    outlines = _enum([(Qgis, 'TextRenderFormat')], 'AlwaysOutlines')
    text = _enum([(Qgis, 'TextRenderFormat')], 'AlwaysText')
    if outlines is None:      # QGIS < 3.28
        from qgis.core import QgsRenderContext
        outlines, text = QgsRenderContext.TextFormatAlwaysOutlines, QgsRenderContext.TextFormatAlwaysText
    return outlines, text


def _disable_tiles_flag():
    for holder, name in ((QgsLayoutRenderContext, 'FlagDisableTiledRasterLayerRenders'),
                         (getattr(Qgis, 'LayoutRenderFlag', None), 'DisableTiledRasterLayerRenders')):
        if holder is not None and hasattr(holder, name):
            return getattr(holder, name)
    return None


def _bool(value):
    return str(value).lower() in ('true', '1', 'yes')


class ExportDialog(QDialog, FORM_CLASS):
    """Options of the export; ``atlas`` = one file per atlas feature."""

    def __init__(self, layout, atlas=False, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.layout = layout
        self.atlas = atlas
        self.settings = QgsSettings()
        self.outlines, self.text = _text_formats()
        self.textCombo.addItem(tr('Always Export Text as Paths (Recommended)'), 'outlines')
        self.textCombo.addItem(tr('Always Export Text as Text Objects'), 'text')

        if atlas:
            self.setWindowTitle(tr('Export Atlas as SVG with Cut Vectors'))
            self.destinationLabel.setText(tr('Folder:'))
            self.saveLayersBox.hide()
            self.openBox.setText(tr('Open the folder after export'))
        else:
            self.atlasLabel.hide()

        for map_item in map_items(layout):
            text = '{} — {}'.format(map_item.displayName(), ', '.join(clip_sources(map_item)))
            item = QListWidgetItem(text, self.mapsList)
            item.setData(Qt.ItemDataRole.UserRole if hasattr(Qt, 'ItemDataRole') else Qt.UserRole,
                         map_item.uuid())
            item.setCheckState(Qt.CheckState.Checked if hasattr(Qt, 'CheckState') else Qt.Checked)

        self._load()
        self.destinationButton.clicked.connect(self.choose_destination)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.helpRequested.connect(self.show_help)

    # -- settings: the SVG options are shared with the native export dialog of QGIS --
    def _load(self):
        layout = self.layout
        self.groupLayersBox.setChecked(_bool(layout.customProperty('svgGroupLayers', False)))
        self.forceVectorBox.setChecked(_bool(layout.customProperty('forceVector', False)))
        self.metadataBox.setChecked(_bool(layout.customProperty('svgIncludeMetadata', True)))
        self.simplifyBox.setChecked(_bool(layout.customProperty('svgSimplify', True)))
        self.disableTilesBox.setChecked(_bool(layout.customProperty('svgDisableRasterTiles', False)))
        self.cropBox.setChecked(_bool(layout.customProperty('svgCropToContents', False)))
        # 0 = always outlines, 1 = always text, as in the native dialog
        self.textCombo.setCurrentIndex(1 if str(layout.customProperty('textFormat', 0)) == '1' else 0)
        self.saveLayersBox.setChecked(_bool(self.settings.value(SETTINGS + 'saveLayers', False)))
        self.openBox.setChecked(_bool(self.settings.value(SETTINGS + 'open', True)))
        folder = self.settings.value(SETTINGS + 'lastFolder', '') or os.path.expanduser('~')
        if self.atlas:
            self.destinationEdit.setText(folder)
        else:
            self.destinationEdit.setText(os.path.join(folder, (self.layout.name() or 'layout') + '.svg'))

    def _save(self):
        layout = self.layout
        layout.setCustomProperty('svgGroupLayers', self.groupLayersBox.isChecked())
        layout.setCustomProperty('forceVector', self.forceVectorBox.isChecked())
        layout.setCustomProperty('svgIncludeMetadata', self.metadataBox.isChecked())
        layout.setCustomProperty('svgSimplify', self.simplifyBox.isChecked())
        layout.setCustomProperty('svgDisableRasterTiles', self.disableTilesBox.isChecked())
        layout.setCustomProperty('svgCropToContents', self.cropBox.isChecked())
        layout.setCustomProperty('textFormat', 1 if self.textCombo.currentData() == 'text' else 0)
        self.settings.setValue(SETTINGS + 'saveLayers', self.saveLayersBox.isChecked())
        self.settings.setValue(SETTINGS + 'open', self.openBox.isChecked())
        destination = self.destination()
        folder = destination if self.atlas else os.path.dirname(destination)
        self.settings.setValue(SETTINGS + 'lastFolder', folder)

    # -- values ------------------------------------------------------------------
    def destination(self):
        path = self.destinationEdit.text().strip()
        if not self.atlas and path and not path.lower().endswith('.svg'):
            path += '.svg'
        return path

    def selected_maps(self):
        role = Qt.ItemDataRole.UserRole if hasattr(Qt, 'ItemDataRole') else Qt.UserRole
        checked = Qt.CheckState.Checked if hasattr(Qt, 'CheckState') else Qt.Checked
        uuids = [self.mapsList.item(row).data(role) for row in range(self.mapsList.count())
                 if self.mapsList.item(row).checkState() == checked]
        return [map_item for map_item in map_items(self.layout) if map_item.uuid() in uuids]

    def export_settings(self):
        settings = QgsLayoutExporter.SvgExportSettings()
        context = self.layout.renderContext()
        settings.dpi = context.dpi()
        settings.flags = context.flags()
        tiles = _disable_tiles_flag()
        if self.disableTilesBox.isChecked() and tiles is not None:
            settings.flags = settings.flags | tiles
        settings.forceVectorOutput = self.forceVectorBox.isChecked()
        settings.exportAsLayers = self.groupLayersBox.isChecked()
        settings.exportMetadata = self.metadataBox.isChecked()
        settings.simplifyGeometries = self.simplifyBox.isChecked()
        settings.cropToContents = self.cropBox.isChecked()
        if settings.cropToContents:
            from qgis.core import QgsMargins
            margin = lambda side: float(self.layout.customProperty('svgCropMargin' + side, 0) or 0)  # noqa: E731
            settings.cropMargins = QgsMargins(margin('Left'), margin('Top'), margin('Right'), margin('Bottom'))
        settings.textRenderFormat = self.text if self.textCombo.currentData() == 'text' else self.outlines
        return settings

    # -- actions -----------------------------------------------------------------
    def choose_destination(self):
        if self.atlas:
            path = QFileDialog.getExistingDirectory(self, tr('Export Atlas as SVG with Cut Vectors'),
                                                    self.destinationEdit.text())
        else:
            path, _ = QFileDialog.getSaveFileName(self, tr('Export as SVG with Cut Vectors'),
                                                  self.destinationEdit.text(), tr('SVG files (*.svg)'))
        if path:
            self.destinationEdit.setText(path)

    def accept(self):
        destination = self.destination()
        folder = destination if self.atlas else os.path.dirname(destination)
        if not destination or not os.path.isdir(folder):
            QMessageBox.warning(self, self.windowTitle(), tr('Please choose an existing folder.'))
            return
        if not self.selected_maps():
            QMessageBox.warning(self, self.windowTitle(), tr('Please check at least one map.'))
            return
        self._save()
        super().accept()

    def show_help(self):
        url = doc_url()
        if url is not None:
            QDesktopServices.openUrl(url)


def run_export(designer, layout, atlas=False):
    """Open the dialog, then export with a progress dialog. Returns the written files."""
    parent = designer.window()
    dialog = ExportDialog(layout, atlas, parent)
    execute = getattr(dialog, 'exec', None) or dialog.exec_
    if not execute():
        return []

    feedback = QgsFeedback()
    progress = QProgressDialog(tr('Cutting the vector layers and exporting…'), tr('Cancel'), 0, 100, parent)
    progress.setWindowTitle(dialog.windowTitle())
    progress.setWindowModality(Qt.WindowModality.WindowModal if hasattr(Qt, 'WindowModality')
                               else Qt.WindowModal)
    progress.setMinimumDuration(0)
    if not atlas:
        progress.setRange(0, 0)          # a single page: busy indicator
    progress.canceled.connect(feedback.cancel)

    def on_progress(value):
        progress.setValue(int(value))
        QApplication.processEvents()

    feedback.progressChanged.connect(on_progress)
    progress.show()
    QApplication.processEvents()
    title = tr('Cut 2 SVG')
    files = []
    try:
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor if hasattr(Qt, 'CursorShape')
                                       else Qt.WaitCursor)
        if atlas:
            files = export_atlas_svg(layout, dialog.selected_maps(), dialog.destination(),
                                     dialog.export_settings(), feedback)
        else:
            destination = dialog.destination()
            layers_path = (os.path.splitext(destination)[0] + '_layers.gpkg'
                           if dialog.saveLayersBox.isChecked() else None)
            files = export_svg(layout, dialog.selected_maps(), destination,
                               dialog.export_settings(), feedback, layers_path)
    except ExportCancelled:
        level = Qgis.MessageLevel.Info if hasattr(Qgis, 'MessageLevel') else Qgis.Info
        designer.messageBar().pushMessage(title, tr('Export cancelled.'), level, 5)
        return []
    except Exception as error:  # noqa: BLE001 - shown to the user
        QApplication.restoreOverrideCursor()
        progress.close()
        QMessageBox.critical(parent, title, tr('The export failed:') + '\n' + str(error))
        return []
    finally:
        if QApplication.overrideCursor() is not None:
            QApplication.restoreOverrideCursor()
        progress.close()

    target = dialog.destination()
    if atlas:
        message = tr('{} SVG files exported to {}').format(len(files), target)
    else:
        message = tr('Exported to {}').format(target)
    designer.messageBar().pushSuccess(title, message)
    if dialog.openBox.isChecked() and files:
        QDesktopServices.openUrl(QUrl.fromLocalFile(target if atlas else files[0]))
    return files
