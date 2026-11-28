#!/usr/bin/env python3
"""Baylight hub: Hebrew is complete (no mixed-language page) and is chosen for the Meta pilot campaign."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / 'baylight/index.html').read_text(encoding='utf-8')
I18N = (ROOT / 'assets/i18n.js').read_text(encoding='utf-8')


def table(lang):
    block = re.search(r'\n        %s: \{\n(.*?)\n        \}' % lang, PAGE, re.S).group(1)
    return dict(re.findall(r'^\s+(\w+): "((?:[^"\\]|\\.)*)"', block, re.M))


def global_he():
    he = re.search(r"'he': \{\n(.*?)\n    \},\n    'ar'", I18N, re.S).group(1)
    return set(re.findall(r"^\s+(\w+):", he, re.M))


class BaylightHebrewTests(unittest.TestCase):

    def test_every_data_i18n_key_has_english_and_hebrew(self):
        keys = set(re.findall(r'data-i18n="(\w+)"', PAGE))
        en, he, ghe = table('en'), table('he'), global_he()
        self.assertTrue(keys)
        for k in keys:
            self.assertTrue(k in he or k in ghe, f'no Hebrew for {k}')
            self.assertTrue(k in en or k in ghe, f'no English for {k}')
        # page-level Hebrew must cover every page-level English key
        self.assertEqual(set(en) - set(he), set())

    def test_hebrew_copy_rules(self):
        he = table('he')
        for k, v in he.items():
            self.assertNotIn('\u2014', v, k)
            self.assertNotIn('Aviisr', v, k)
        self.assertIn('חינם', he['b_note'])
        self.assertIn('iPhone', he['b_note'])
        self.assertIn('Android', he['b_note'])
        blob = ' '.join(he.values())
        self.assertNotIn('נמל', blob)  # no port-building
        self.assertNotIn('Port', blob)

    def test_campaign_utm_selects_hebrew_before_paint(self):
        head = PAGE[:PAGE.index('</head>')]
        self.assertIn("p.get('utm_source') === 'meta'", head)
        self.assertIn("p.get('utm_campaign') === 'baylight_meta_pilot_001_il'", head)
        self.assertIn("i18n-wait", head)
        self.assertIn("supported: ['en', 'he']", PAGE)
        self.assertIn("defaultLang: 'en'", PAGE)

    def test_store_buttons_untouched_by_i18n(self):
        self.assertNotRegex(PAGE, r'<a class="(play|appstore)-badge"[^>]*data-i18n')


if __name__ == '__main__':
    unittest.main()
