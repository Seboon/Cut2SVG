# Cut 2 SVG

QGIS plugin to export a print layout as a **clean SVG**. When QGIS exports a layout to SVG,
vector features are written whole: lines and polygons go beyond the frame of the maps and
reappear in Inkscape or Illustrator. Cut 2 SVG adds *Export as SVG with Cut Vectors*
commands to the layout designer: for the time of the export, the vector layers of the maps
are really cut, then everything is put back.

![Native SVG export and Cut 2 SVG](help/source/_static/img/before_after_en.png)

## Why not the clipping settings of QGIS?

- *Clip During Render Only* (the default) only clips the drawing: Qt's SVG writer does not keep
  it, so features are still written whole.
- *Clip Feature Before Render* cuts the geometries, but it is ignored for rule-based layers with
  labels ([qgis/QGIS#68462](https://github.com/qgis/QGIS/issues/68462)) and does not follow the
  map frame for layers in another CRS than the map
  ([qgis/QGIS#68463](https://github.com/qgis/QGIS/issues/68463)).

Cut 2 SVG cuts the geometries itself, whatever the symbology, labels or CRS of the layers.
It is a workaround for these QGIS bugs, until a QGIS update fixes them.

## Features

- commands in the *Layout* and *Atlas* menus and toolbars of the layout designer
- cut by the visible extent of each map (rotation included), by its *Clip to item* shape
  and by the atlas feature
- atlas export: one cut SVG file per feature
- styles, labels, map themes and locked layers kept; the project and the layout are not changed
- same SVG options as the native export; optional GeoPackage of the cut layers
- French and English interface and user guide

Compatible with **QGIS 3.22+ and QGIS 4** (Qt5 and Qt6). No external dependency.

## Installation

From QGIS: *Plugins ‣ Manage and Install Plugins…*, search for **Cut 2 SVG**.

## Documentation

User guide in French and English: <https://seboon.github.io/Cut2SVG/>
(sources in `help/source`, Sphinx). It is also included in the plugin package and opens
from the *Help* button of the export dialog.

## Development

```bash
QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v   # needs QGIS (PyQGIS)
python scripts/update_translations.py     # update i18n/*.ts, compile the .qm files
pip install -r help/requirements.txt      # Sphinx, for the documentation
python make_release.py                    # -> dist/Cut2SVG_<version>.zip
```

`python make_release.py --doc-only` builds the documentation only (`help/build/html`).
The documentation is published on GitHub Pages by `.github/workflows/docs.yml`.

## Publishing a version

1. Update `version` and `changelog` in `metadata.txt` (and `help/source/*/changelog.rst`).
2. Publish a GitHub release whose tag is that version (e.g. `1.0`).
3. `.github/workflows/release.yml` builds the zip, checks it with Bandit and detect-secrets
   (the blocking checks of plugins.qgis.org), attaches it to the release and uploads it to
   plugins.qgis.org, using the `QGIS_PLUGIN_TOKEN` repository secret. Without the secret,
   upload the zip attached to the release by hand.

## License

Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D.
Released under the GNU General Public License v2 or later, see [LICENSE](LICENSE).
