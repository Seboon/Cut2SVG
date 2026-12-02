# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Cut 2 SVG - QGIS plugin
# Plugin entry point: commands in the layout designer windows.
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

from qgis.PyQt.QtCore import QCoreApplication, QTranslator
from qgis.PyQt.QtGui import QDesktopServices, QIcon
try:
    from qgis.PyQt.QtGui import QAction        # Qt6
except ImportError:
    from qgis.PyQt.QtWidgets import QAction    # Qt5
from qgis.core import Qgis, QgsMessageLog, QgsPrintLayout, QgsProject

from .doc import doc_url, qgis_language


def tr(message):
    return QCoreApplication.translate('Cut2SVG', message)


# object names of the native SVG export actions of the layout designer
NATIVE_EXPORT = 'mActionExportAsSVG'
NATIVE_ATLAS_EXPORT = 'mActionExportAtlasAsSVG'


def print_layout(designer):
    """The print layout of a designer window, or None (reports).

    QGIS may hand the layout over as its base class (QgsLayout / QgsMasterLayoutInterface,
    seen with QGIS 4): it is then looked up among the print layouts of the project.
    """
    candidates = [designer.layout(), designer.masterLayout()]
    for candidate in candidates:
        if isinstance(candidate, QgsPrintLayout):
            return candidate
    master = candidates[1]
    name = master.name() if master is not None else None
    project = None
    if candidates[0] is not None and hasattr(candidates[0], 'project'):
        project = candidates[0].project()
    for layout in (project or QgsProject.instance()).layoutManager().printLayouts():
        if name is not None and layout.name() == name:
            return layout
    return None


def _insert_after(container, action, native_name, window):
    """Insert ``action`` in a menu or toolbar right after the native action, else at the end."""
    native = window.findChild(QAction, native_name)
    actions = container.actions()
    if native is not None and native in actions:
        index = actions.index(native)
        if index + 1 < len(actions):
            container.insertAction(actions[index + 1], action)
            return
    container.addAction(action)


class Cut2SVG:
    """QGIS plugin implementation."""

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.translator = None
        locale_path = os.path.join(self.plugin_dir, 'i18n',
                                   'Cut2SVG_{}.qm'.format(qgis_language()))
        if os.path.exists(locale_path):
            translator = QTranslator()
            if translator.load(locale_path):
                QCoreApplication.installTranslator(translator)
                self.translator = translator
        self.designers = {}         # designer interface -> its actions
        self.help_action = None

    def icon(self, name):
        return QIcon(os.path.join(self.plugin_dir, 'icons', name))

    # -- QGIS plugin interface ------------------------------------------------------
    def initGui(self):
        self.help_action = QAction(self.icon('icon.svg'), 'Cut2SVG',
                                   self.iface.mainWindow())
        self.help_action.triggered.connect(self.show_help)
        self.iface.pluginHelpMenu().addAction(self.help_action)

        self.iface.layoutDesignerOpened.connect(self.designer_opened)
        self.iface.layoutDesignerWillBeClosed.connect(self.designer_closed)
        for designer in self.iface.openLayoutDesigners():
            self.designer_opened(designer)

    def unload(self):
        for signal, slot in ((self.iface.layoutDesignerOpened, self.designer_opened),
                             (self.iface.layoutDesignerWillBeClosed, self.designer_closed)):
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):
                pass
        for designer in list(self.designers):
            self.designer_closed(designer)
        if self.help_action is not None:
            self.iface.pluginHelpMenu().removeAction(self.help_action)
            self.help_action.deleteLater()
            self.help_action = None
        if self.translator is not None:
            QCoreApplication.removeTranslator(self.translator)
            self.translator = None

    # -- layout designers -------------------------------------------------------------
    def designer_opened(self, designer):
        try:
            self._add_actions(designer)
        except Exception as error:  # noqa: BLE001 - reported in the log, never blocks the designer
            QgsMessageLog.logMessage(tr('Could not add the commands to the layout designer: ') + repr(error),
                                     'Cut 2 SVG', getattr(getattr(Qgis, 'MessageLevel', Qgis), 'Warning'))

    def _add_actions(self, designer):
        if designer in self.designers:
            return
        layout = print_layout(designer)
        if layout is None:
            return                                   # reports are not handled
        window = designer.window()
        export = QAction(self.icon('export_svg.svg'), tr('Export as SVG with Cut Vectors…'), window)
        export.setObjectName('mActionCut2SvgExport')
        export.setToolTip(tr('Export as SVG, the vector layers being cut by the frame of the maps'))
        export.triggered.connect(lambda checked=False, d=designer, lo=layout: self.export(d, lo, False))
        atlas = QAction(self.icon('export_atlas_svg.svg'),
                        tr('Export Atlas as SVG with Cut Vectors…'), window)
        atlas.setObjectName('mActionCut2SvgExportAtlas')
        atlas.setToolTip(tr('Export the atlas as SVG, the vector layers being cut by the frame '
                            'of the maps'))
        atlas.triggered.connect(lambda checked=False, d=designer, lo=layout: self.export(d, lo, True))
        atlas.setEnabled(layout.atlas().enabled())
        layout.atlas().toggled.connect(atlas.setEnabled)

        _insert_after(designer.layoutMenu(), export, NATIVE_EXPORT, window)
        _insert_after(designer.layoutToolbar(), export, NATIVE_EXPORT, window)
        _insert_after(designer.atlasMenu(), atlas, NATIVE_ATLAS_EXPORT, window)
        _insert_after(designer.atlasToolbar(), atlas, NATIVE_ATLAS_EXPORT, window)
        self.designers[designer] = (export, atlas, layout)

    def designer_closed(self, designer):
        export, atlas, layout = self.designers.pop(designer, (None, None, None))
        if export is None:
            return
        try:
            layout.atlas().toggled.disconnect(atlas.setEnabled)
        except (TypeError, RuntimeError):
            pass
        for container, action in ((designer.layoutMenu(), export), (designer.layoutToolbar(), export),
                                  (designer.atlasMenu(), atlas), (designer.atlasToolbar(), atlas)):
            try:
                container.removeAction(action)
            except RuntimeError:
                pass                                 # the window is already gone
        export.deleteLater()
        atlas.deleteLater()

    def export(self, designer, layout, atlas):
        from .export_dialog import run_export
        run_export(designer, layout, atlas)

    def show_help(self):
        url = doc_url()
        if url is not None:
            QDesktopServices.openUrl(url)
