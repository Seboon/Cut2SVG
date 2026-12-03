# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Cut 2 SVG - QGIS plugin
# Clean SVG export of print layouts: vector layers cut by the frame of the maps.
#
# Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------


def classFactory(iface):  # pylint: disable=invalid-name
    """Load the Cut2SVG class (called by QGIS)."""
    from .cut2svg import Cut2SVG
    return Cut2SVG(iface)
