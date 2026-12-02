# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Cut 2 SVG - QGIS plugin
# Interface language and location of the user documentation (local or online).
#
# Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
"""Where to find the user documentation (built with Sphinx in help/)."""
import os

from qgis.PyQt.QtCore import QUrl, QLocale
from qgis.core import QgsApplication, QgsSettings

# Address of the online documentation, "{lang}" being replaced by "fr" or "en".
# Leave empty while the documentation is not online: the local copy is used.
ONLINE_DOC_URL = "https://seboon.github.io/Cut2SVG/{lang}/index.html"

LANGUAGES = ("fr", "en")
_HELP_DIR = os.path.join(os.path.dirname(__file__), "help", "build", "html")


def qgis_language():
    """Two-letter code of the QGIS interface language (e.g. "fr")."""
    locale = ""
    try:
        # language of the QGIS interface (also set by the --lang command line option)
        app = QgsApplication.instance()
        translation = app.translation() if app is not None and hasattr(app, "translation") else ""
        locale = translation or QgsApplication.locale() or ""
    except (AttributeError, RuntimeError, TypeError):
        locale = ""
    if len(locale) < 2 or locale.upper() == "C":
        settings = QgsSettings()
        if settings.value("locale/overrideFlag", False, type=bool):
            locale = settings.value("locale/userLocale", "", type=str) or ""
        if len(locale) < 2:
            locale = QLocale().name()
    return locale[:2].lower()


def doc_language():
    """Documentation language following the QGIS language (French or English)."""
    return "fr" if qgis_language() == "fr" else "en"


def local_doc_path(lang=None):
    path = os.path.join(_HELP_DIR, lang or doc_language(), "index.html")
    return path if os.path.exists(path) else None


def doc_url(lang=None):
    """QUrl of the documentation: the local copy if it is installed, otherwise the online one."""
    lang = lang or doc_language()
    path = local_doc_path(lang)
    if path:
        return QUrl.fromLocalFile(path)
    if ONLINE_DOC_URL:
        return QUrl(ONLINE_DOC_URL.format(lang=lang))
    return None
