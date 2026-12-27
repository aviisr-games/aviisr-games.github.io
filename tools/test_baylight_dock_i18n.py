"""The Baylight browser dock in every language of the Baylight page (baylight/dock/strings.js)."""
import json
import re
import unittest
from pathlib import Path

import build_site
import tier1_localize

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / 'baylight/dock/index.html').read_text(encoding='utf-8')
STRINGS_JS = (ROOT / 'baylight/dock/strings.js').read_text(encoding='utf-8')
STRINGS = json.loads(STRINGS_JS.split('window.BAYLIGHT_DOCK_STRINGS = ', 1)[1].rstrip().rstrip(';'))


def code(lang):
    """The code assets/i18n.js knows (pt-BR), for a site folder name (pt-br)."""
    return tier1_localize.I18N_KEY.get(lang, lang)


LANGS = [code(l) for l in tier1_localize.langs_for('baylight/index.html', build_site.load_registry())]
# Words that are the same in that language as in English. Nothing else may equal the English text.
SAME_AS_ENGLISH = {
    ('de', 'd_cO'), ('fr', 'd_cO'), ('sv', 'd_cO'), ('da', 'd_cO'),  # Orange
    ('de', 'd_support'), ('nl', 'd_support'), ('sv', 'd_support'), ('da', 'd_support'),
    ('fr', 'd_contact'), ('it', 'd_privacy'), ('it', 'd_palletMove'),
    ('nl', 'd_privacy'), ('nl', 'd_contact'), ('nl', 'd_palletMove'),
}
# Names that stay in Latin letters inside Hebrew, Arabic, Russian, Japanese, Korean and Chinese text.
LATIN_NAMES = ['Baylight: Parcel Sort Puzzle', 'Baylight', 'Google Play', 'App Store', 'Android', 'iPhone']


class DockTranslationTests(unittest.TestCase):

    def test_every_baylight_language_has_a_table(self):
        self.assertEqual(len(LANGS), 19)
        self.assertEqual(sorted(STRINGS), sorted(LANGS))

    def test_same_keys_and_placeholders_everywhere(self):
        english = STRINGS['en']
        for lang, table in STRINGS.items():
            self.assertEqual(sorted(table), sorted(english), lang)
            for key, value in table.items():
                self.assertTrue(value.strip(), (lang, key))
                self.assertEqual(sorted(re.findall(r'\{\w+\}', value)), sorted(re.findall(r'\{\w+\}', english[key])), (lang, key))

    def test_no_english_left_behind(self):
        for lang, table in STRINGS.items():
            if lang == 'en':
                continue
            for key, value in table.items():
                if (lang, key) not in SAME_AS_ENGLISH:
                    self.assertNotEqual(value, STRINGS['en'][key], (lang, key))

    def test_no_stray_latin_words_in_other_scripts(self):
        for lang in ('he', 'ar', 'ru', 'ja', 'ko', 'zh-TW', 'zh-CN'):
            for key, value in STRINGS[lang].items():
                rest = re.sub(r'\{\w+\}', '', value)
                for name in LATIN_NAMES:
                    rest = rest.replace(name, '')
                # Single letters are parcel colour codes and keyboard keys.
                self.assertEqual(re.findall(r'[A-Za-z]{2,}', rest), [], (lang, key))

    def test_every_key_the_page_uses_exists(self):
        used = set(re.findall(r'data-i18n="(\w+)"', PAGE))
        used |= {'d_' + k for k in re.findall(r"\bt\('(\w+)'[,)]", PAGE)}
        used |= {'d_tip5', 'd_tip6', 'd_sol5', 'd_sol6', 'd_ships', 'd_shipsUnlock', 'd_pulls', 'd_title', 'd_metaDesc',
                 'd_mainNav', 'd_lang', 'd_levelAria', 'd_beltAria', 'd_palletAria', 'd_appStoreAria', 'd_playAria',
                 'd_cB', 'd_cY', 'd_cR', 'd_cG', 'd_cP', 'd_cO', 'd_undo', 'd_reset'}
        self.assertEqual(used - set(STRINGS['en']), set())
        self.assertEqual(set(STRINGS['en']) - used, set(), 'unused strings')

    def test_static_page_is_the_english_table(self):
        for key, text in re.findall(r'data-i18n="(\w+)"[^>]*>([^<]*)<', PAGE):
            self.assertEqual(' '.join(text.split()), STRINGS['en'][key], key)

    def test_capacity_facts(self):
        self.assertIn('two to four parcels', STRINGS['en']['d_how2'])
        self.assertIn('every truck holds three', STRINGS['en']['d_how2'])

    def test_localized_pages_open_the_dock_in_their_language(self):
        for lang in tier1_localize.LANGS:
            for rel in ('index.html', 'baylight/index.html'):
                text = (ROOT / lang / rel).read_text(encoding='utf-8')
                links = set(re.findall(r'href="(/baylight/dock/[^"]*)"', text))
                self.assertEqual(links, {'/baylight/dock/?lang=' + code(lang)}, (lang, rel))

    def test_one_canonical_url(self):
        self.assertIn('<link rel="canonical" href="https://aviisrgames.com/baylight/dock/">', PAGE)
        sitemap = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
        self.assertIn('<loc>https://aviisrgames.com/baylight/dock/</loc>', sitemap)
        self.assertNotIn('baylight/dock/?', sitemap)


class StudioBarTests(unittest.TestCase):
    PAGES = {
        'baylight/dock/index.html': ('wordmark-dark', 'baylight'),
        'baylight/tips/index.html': ('wordmark-dark', 'baylight'),
        'middle-east-2030/briefing/index.html': ('wordmark-light', 'middle-east-2030'),
        'middle-east-2030/guide/index.html': ('wordmark-light', 'middle-east-2030'),
    }

    def test_bar_follows_the_skip_link(self):
        for rel, (mark, game) in self.PAGES.items():
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn('<link rel="stylesheet" href="/assets/studiobar.css">', text, rel)
            self.assertRegex(text, r'class="skip-link"[^\n]*\n<header class="studiobar">', rel)
            bar = re.search(r'<header class="studiobar">.*?</header>', text, re.S).group(0)
            self.assertIn('/assets/logo/%s.svg' % mark, bar, rel)
            self.assertIn('/assets/icons/%s.webp' % game, bar, rel)
            self.assertEqual(text.count('<nav class="lang"'), 1, rel)


if __name__ == '__main__':
    unittest.main()
