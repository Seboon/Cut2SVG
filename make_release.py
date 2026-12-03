#!/usr/bin/env python3
# Cut 2 SVG - Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D - GPL v2 or later
"""
Build the package for the official QGIS plugin repository (plugins.qgis.org):
dist/Cut2SVG_<version>.zip, containing only the files the plugin needs.

    python make_release.py              # build the documentation, then the zip
    python make_release.py --no-doc     # reuse the documentation already built in help/build/html
    python make_release.py --doc-only   # build the documentation only (used by GitHub Pages)

The documentation needs Sphinx: pip install -r help/requirements.txt
"""
import configparser
import glob
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
# Folder name inside the zip = plugin id on plugins.qgis.org ("Cut2SVG" since version 0.1)
PACKAGE = "Cut2SVG"
# Files and folders shipped in the zip (everything else stays in the code repository only)
FILES = ["__init__.py", "cut2svg.py", "clipper.py", "export_dialog.py", "export_dialog_base.ui",
         "doc.py", "metadata.txt", "LICENSE", "README.md"]
FOLDERS = ["icons", "i18n", os.path.join("help", "build", "html")]
SKIP_NAMES = {"__pycache__", ".buildinfo", ".doctrees", ".DS_Store"}
SKIP_EXT = {".pyc", ".pyo"}


def build_doc():
    """Build the French and English documentation in help/build/html (strict: warnings are errors)."""
    help_dir = os.path.join(ROOT, "help")
    build = os.path.join(help_dir, "build")
    shutil.rmtree(build, ignore_errors=True)
    for lang in ("fr", "en"):
        subprocess.run([sys.executable, "-m", "sphinx", "-b", "html", "-W", "--keep-going", "-q",
                        "-d", os.path.join(build, "doctrees", lang),
                        os.path.join(help_dir, "source", lang), os.path.join(build, "html", lang)], check=True)
        # the theme ships its fonts several times and in 5 formats: keep the woff2 files it uses
        shutil.rmtree(os.path.join(build, "html", lang, "_static", "fonts"), ignore_errors=True)
        for font in glob.glob(os.path.join(build, "html", lang, "_static", "css", "fonts", "*")):
            if not font.endswith(".woff2"):
                os.remove(font)
    shutil.copy(os.path.join(help_dir, "source", "landing", "index.html"), os.path.join(build, "html", "index.html"))
    shutil.rmtree(os.path.join(build, "doctrees"), ignore_errors=True)
    print("Documentation built in help/build/html")


def metadata():
    parser = configparser.ConfigParser(interpolation=None)
    parser.read(os.path.join(ROOT, "metadata.txt"), encoding="utf-8")
    return parser["general"]


def check(meta):
    errors = []
    for key in ("homepage", "tracker", "repository"):
        value = meta.get(key, "")
        if not value.startswith("https://") or "TODO" in value:
            errors.append("metadata.txt: '%s' must be a real public https link (now: %s)" % (key, value))
    for name in FILES:
        if not os.path.exists(os.path.join(ROOT, name)):
            errors.append("missing file: " + name)
    if not os.path.isdir(os.path.join(ROOT, "help", "build", "html")):
        errors.append("documentation not built (help/build/html)")
    return errors


def main():
    if "--no-doc" not in sys.argv:
        build_doc()
    if "--doc-only" in sys.argv:
        return 0
    meta = metadata()
    errors = check(meta)
    if errors:
        print("Release NOT built:\n  - " + "\n  - ".join(errors))
        return 1
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    target = os.path.join(ROOT, "dist", "%s_%s.zip" % (PACKAGE, meta["version"]))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in FILES:
            zf.write(os.path.join(ROOT, name), os.path.join(PACKAGE, name))
        for folder in FOLDERS:
            for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
                dirs[:] = [d for d in dirs if d not in SKIP_NAMES and not d.startswith(".")]
                for f in files:
                    if f in SKIP_NAMES or f.startswith(".") or os.path.splitext(f)[1] in SKIP_EXT:
                        continue
                    path = os.path.join(base, f)
                    zf.write(path, os.path.join(PACKAGE, os.path.relpath(path, ROOT)))
    size = os.path.getsize(target) / 1e6
    print("Built %s (%.1f MB)" % (target, size))
    if size > 25:
        print("WARNING: the official repository refuses packages over 25 MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
