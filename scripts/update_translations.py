#!/usr/bin/env python3
# Cut 2 SVG - Copyright (C) 2018-2026 Sébastien Poudroux / Kheper 3D - GPL v2 or later
"""
Update i18n/Cut2SVG_fr.ts from the sources, then compile the .qm file.

    python scripts/update_translations.py

Needs lupdate and lrelease from Qt 6 (pip install PySide6-Essentials gives
pyside6-lupdate and pyside6-lrelease). Translate the new strings with Qt Linguist
(or directly in the .ts file), then run the script again to rebuild the .qm.

The Python code translates with a small tr() helper in the "AutomaticBackup"
context; lupdate does not see that context, so the script sets it.
"""
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = ["cut2svg.py", "clipper.py", "export_dialog.py",
           "export_dialog_base.ui"]
CONTEXT = "Cut2SVG"
LANGUAGES = ["fr"]


def tool(*names):
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    sys.exit("Not found: %s (pip install PySide6-Essentials)" % " / ".join(names))


def existing_translations(path):
    """{(context, source): translation} of the current .ts file."""
    result = {}
    if os.path.exists(path):
        for context in ET.parse(path).getroot().iter("context"):
            name = context.findtext("name") or ""
            for message in context.iter("message"):
                translation = message.find("translation")
                if translation is not None and translation.text and translation.get("type") != "obsolete":
                    result[(name, message.findtext("source"))] = translation.text
    return result


def update(lang):
    ts_path = os.path.join(ROOT, "i18n", "Cut2SVG_%s.ts" % lang)
    known = existing_translations(ts_path)
    # written next to the final file so that the <location> paths stay relative ("../x.py")
    fresh = os.path.join(ROOT, "i18n", "_update_%s.ts" % lang)
    try:
        subprocess.run([tool("pyside6-lupdate", "lupdate"), *SOURCES, "-no-obsolete",
                        "-source-language", "en", "-target-language", lang, "-ts", fresh],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        tree = ET.parse(fresh)
    finally:
        if os.path.exists(fresh):
            os.remove(fresh)
    untranslated = []
    for context in tree.getroot().iter("context"):
        name_node = context.find("name")
        if not (name_node.text or "").strip():
            name_node.text = CONTEXT
        for message in context.iter("message"):
            source = message.findtext("source")
            translation = message.find("translation")
            text = known.get((name_node.text, source))
            if text:
                translation.text = text
                translation.attrib.pop("type", None)
            else:
                translation.set("type", "unfinished")
                untranslated.append(source)
    with open(ts_path, "wb") as stream:
        stream.write(b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE TS>\n')
        tree.write(stream, encoding="utf-8", xml_declaration=False)
    subprocess.run([tool("pyside6-lrelease", "lrelease"), ts_path, "-qm", ts_path[:-3] + ".qm"],
                   check=True, stdout=subprocess.DEVNULL)
    print("%s: %s" % (os.path.basename(ts_path),
                      "complete" if not untranslated else "%d string(s) to translate:" % len(untranslated)))
    for source in untranslated:
        print("   ", source)


if __name__ == "__main__":
    for language in LANGUAGES:
        update(language)
