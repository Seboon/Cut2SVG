# -*- coding: utf-8 -*-
"""Sphinx configuration shared by the French (fr/) and English (en/) documentation."""
import configparser
import os

_here = os.path.dirname(os.path.abspath(__file__))
_metadata = configparser.ConfigParser(interpolation=None)
_metadata.read(os.path.join(_here, "..", "..", "metadata.txt"), encoding="utf-8")

project = "Cut 2 SVG"
author = "Sébastien Poudroux / Kheper 3D"
copyright = "2018-2026, Sébastien Poudroux / Kheper 3D"
release = _metadata.get("general", "version", fallback="1.0")
version = release

extensions = []
master_doc = "index"
source_suffix = ".rst"
exclude_patterns = ["_build"]
pygments_style = "sphinx"

html_theme = "sphinx_rtd_theme"
html_logo = os.path.join(_here, "_static", "img", "plugin_icon.svg")
html_favicon = None
html_show_sourcelink = False
html_copy_source = False
html_static_path = [os.path.join(_here, "_static", "css")]
html_css_files = ["custom.css"]
html_theme_options = {
    "navigation_depth": 3,
    "collapse_navigation": False,
    "style_external_links": True,
}
