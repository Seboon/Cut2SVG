# -*- coding: utf-8 -*-
"""The French translation covers every string, and the documentation has the same pages in both languages."""
import os
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TranslationTests(unittest.TestCase):
    def test_french_translation_is_complete_and_compiled(self):
        ts = os.path.join(ROOT, 'i18n', 'Cut2SVG_fr.ts')
        for message in ET.parse(ts).getroot().iter('message'):
            translation = message.find('translation')
            self.assertTrue(translation.text and translation.get('type') is None,
                            'not translated: %s' % message.findtext('source'))
        self.assertTrue(os.path.exists(ts[:-3] + '.qm'))
        self.assertGreaterEqual(os.path.getmtime(ts[:-3] + '.qm'), os.path.getmtime(ts) - 1)

    def test_every_python_string_is_in_the_ts_file(self):
        ts = os.path.join(ROOT, 'i18n', 'Cut2SVG_fr.ts')
        sources = {(c.findtext('name'), m.findtext('source'))
                   for c in ET.parse(ts).getroot().iter('context') for m in c.iter('message')}
        pattern = re.compile(r"\btr\(\s*'((?:[^'\\]|\\.)*)'(?:\s*'((?:[^'\\]|\\.)*)')?", re.S)
        for name in ('cut2svg.py', 'clipper.py', 'export_dialog.py'):
            with open(os.path.join(ROOT, name), encoding='utf-8') as stream:
                for match in pattern.finditer(stream.read()):
                    text = match.group(1) + (match.group(2) or '')
                    self.assertIn(('Cut2SVG', text), sources, '%s: %s' % (name, text))

    def test_documentation_has_the_same_pages_in_both_languages(self):
        pages = {lang: sorted(f for f in os.listdir(os.path.join(ROOT, 'help', 'source', lang))
                              if f.endswith('.rst'))
                 for lang in ('fr', 'en')}
        self.assertEqual(pages['fr'], pages['en'])


if __name__ == '__main__':
    unittest.main()
