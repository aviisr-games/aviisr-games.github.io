#!/usr/bin/env python3
"""Baylight hub: Hebrew is complete (no mixed-language page) and is shown only when the visitor asks for it."""

from pathlib import Path
import json
import re
import subprocess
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

    def test_hebrew_only_when_asked(self):
        """Runs the real pre-paint script: Hebrew for ?lang=he / #he, a stored choice or a Hebrew browser.
        The Meta pilot campaign alone no longer forces Hebrew, and campaign parameters survive the rewrite."""
        campaign = '?utm_source=meta&utm_campaign=baylight_meta_pilot_001_il'
        cases = [
            # name, search, hash, browser, stored, expected lang, expected search (None = unchanged)
            ('english browser + campaign', campaign, '', 'en-US', {}, 'en', None),
            ('hebrew browser + campaign', campaign, '', 'he-IL', {}, 'he', campaign + '&lang=he'),
            ('old hebrew code iw', campaign, '', 'iw', {}, 'he', campaign + '&lang=he'),
            ('explicit en beats hebrew browser', campaign + '&lang=en', '', 'he-IL', {}, 'en', None),
            ('explicit he beats english browser', campaign + '&lang=he', '', 'en-US', {}, 'he', None),
            ('#he', campaign, '#he', 'en-US', {}, 'he', None),
            ('stored he on english browser', campaign, '', 'en-US', {'aviisr_lang': 'he'}, 'he', campaign + '&lang=he'),
            ('stored en on hebrew browser', campaign, '', 'he-IL', {'aviisr_lang': 'en'}, 'en', None),
            ('page choice beats site choice', '', '', 'he-IL',
             {'aviisr_lang_en_page': 'en', 'aviisr_lang': 'he'}, 'en', None),
            ('unsupported stored choice, hebrew browser', '', '', 'he-IL', {'aviisr_lang': 'de'}, 'he', '?lang=he'),
        ]
        script = re.search(r'<script data-early-lang>\n(.*?)</script>', PAGE[:PAGE.index('</head>')], re.S).group(1)
        harness = r'''
const [script, cases] = JSON.parse(require('fs').readFileSync(0, 'utf8'));
console.log(JSON.stringify(cases.map(([name, search, hash, lang, stored]) => {
  const d = {lang: 'en', dir: '', classList: {add() {}, remove() {}}};
  const location = {search, hash, pathname: '/baylight/'};
  let url = null;
  new Function('document', 'location', 'navigator', 'localStorage', 'history', script)(
    {documentElement: d, addEventListener() {}}, location, {language: lang},
    {getItem: k => stored[k] || null}, {replaceState: (a, b, u) => { url = u; }});
  return [d.lang, url];
})));
'''
        run = subprocess.run(['node', '-e', harness], input=json.dumps([script, [c[:5] for c in cases]]),
                             capture_output=True, text=True, check=True)
        for case, (lang, url) in zip(cases, json.loads(run.stdout)):
            name, search, hash_, _, _, want_lang, want_search = case
            with self.subTest(name):
                self.assertEqual(lang, want_lang)
                self.assertEqual(url, None if want_search is None else '/baylight/' + want_search + hash_)

    def test_page_language_engine_and_localized_copies(self):
        self.assertIn("supported: ['en', 'he']", PAGE)
        self.assertIn("defaultLang: 'en'", PAGE)
        self.assertIn('i18n-wait', PAGE[:PAGE.index('</head>')])
        for copy in ('he', 'de', 'ar'):
            self.assertNotIn('data-early-lang', (ROOT / copy / 'baylight/index.html').read_text(encoding='utf-8'),
                             f'{copy}: the URL is the language')

    def test_store_buttons_untouched_by_i18n(self):
        self.assertNotRegex(PAGE, r'<a class="(play|appstore)-badge"[^>]*data-i18n')


if __name__ == '__main__':
    unittest.main()
