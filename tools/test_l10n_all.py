#!/usr/bin/env python3
"""Tests for all 16 newly localized languages (ag/all-languages)."""

import html as htmllib
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import build_site
import pages_manifest
import tier1_localize as T

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://aviisrgames.com'
AD_MARKERS = ['adsbygoogle', 'googlesyndication', 'pagead', 'doubleclick', 'assets/ads.js', 'google-adsense-account']
HUBS = {
    'ninely/index.html': 'Ninely: Sudoku & Logic Puzzle',
    'baylight/index.html': 'Baylight: Parcel Sort Puzzle',
    'paper-route/index.html': 'Morning Paper Route: Bike Game',
    'rayvane/index.html': 'RayVane: Laser & Mirror Puzzle',
}
# RayVane's store name per language (owner, 2026-12-24). Languages without a store listing keep the English one.
RAYVANE_NAMES = {
    'en': 'RayVane: Laser & Mirror Puzzle', 'he': 'RayVane: פאזל לייזר ומראות', 'ar': 'RayVane: لغز الليزر والمرايا',
    'de': 'RayVane: Laser-Spiegel-Puzzle', 'es': 'RayVane: Puzle láser y espejos', 'fr': 'RayVane: Puzzle Laser Miroirs',
    'it': 'RayVane: Laser e specchi', 'nl': 'RayVane: Laser & Spiegelpuzzel', 'pt-br': 'RayVane: Laser e Espelhos',
    'tr': 'RayVane: Lazer Ayna Bulmacası', 'ru': 'RayVane: Лазер и зеркала', 'ja': 'RayVane: レーザーと鏡のパズル',
    'ko': 'RayVane: 레이저와 거울 퍼즐', 'zh-tw': 'RayVane: 雷射鏡子解謎',
}
ENGLISH_BODY_SENTINELS = [
    'Small mobile games, made with care',
    'Why Ninely teaches instead of just checking',
    'What makes Baylight different',
    'What to include in a report',
    'Notes from aviisr games',
    'Devlogs and design notes from a small studio',
]


class AllLanguagesTests(unittest.TestCase):

    def test_japanese_pages_never_say_sudoku(self):
        """Sudoku is a registered trademark in Japan (owner): Japanese pages say nanpure. URLs are not text."""
        pages = sorted((ROOT / 'ja').rglob('*.html'))
        self.assertGreater(len(pages), 5)
        for page in pages:
            text = htmllib.unescape(re.sub(r'(?:href|src)="[^"]*"|https?://[^\s"<]+', '', page.read_text(encoding='utf-8')))
            found = re.search(r'sudoku|数独|數獨|スドク|スードク', text, re.I)
            self.assertIsNone(found, f'{page.relative_to(ROOT)}: {found and text[max(0, found.start() - 40):found.end() + 40]}')

    def test_rayvane_is_named_as_in_the_store_of_each_language(self):
        reg = build_site.load_registry()
        for lang in ('en',) + T.LANGS:
            prefix = '' if lang == 'en' else lang + '/'
            name = RAYVANE_NAMES.get(lang, RAYVANE_NAMES['en'])
            pages = [prefix + 'index.html', prefix + 'support/index.html']
            if lang in T.langs_for('rayvane/index.html', reg):
                pages.append(prefix + 'rayvane/index.html')
            for rel in pages:
                raw = (ROOT / rel).read_text(encoding='utf-8')
                text = htmllib.unescape(re.sub(r'</?bdi>', '', raw))
                self.assertIn(name, text, rel)
                self.assertNotIn('RayVane: Light Puzzle', text, rel)
                if name != RAYVANE_NAMES['en']:
                    self.assertNotIn(RAYVANE_NAMES['en'], text, rel)
                if rel.endswith('rayvane/index.html'):
                    self.assertIn(f'<meta property="og:title" content="{htmllib.escape(name)}">', raw, rel)
                    self.assertIn(f'"name": "{name}"', raw, rel)
                    self.assertTrue(T.english_meta(raw)['title'].startswith(name), rel)

    def test_expected_pages_exist_and_unsupported_hubs_do_not(self):
        reg = build_site.load_registry()
        for rel in T.TIER1:
            allowed = set(T.langs_for(rel, reg))
            for lang in T.NEW_LANGS:
                p = ROOT / lang / rel
                if lang in allowed:
                    self.assertTrue(p.exists(), f'Missing {lang}/{rel}')
                else:
                    self.assertFalse(p.exists(), f'Unsupported hub should not exist: {lang}/{rel}')

    def test_hub_store_line_matches_the_game(self):
        """Each localized hub states that game's own platforms, never another game's. The verification date
        (games.json) stays as a data attribute and is not shown."""
        reg = build_site.load_registry()
        games = {g['id']: g for g in reg['games']}
        for rel in HUBS:
            game = games[rel.split('/', 1)[0]]
            on_app_store = 'App Store' in game['copy']['en']['storeStatus']
            for lang in T.langs_for(rel, reg):
                if lang in ('en', 'he', 'ar'):
                    continue
                page = (ROOT / lang / rel).read_text(encoding='utf-8')
                m = re.search(r'<p class="note" data-verified="([^"]*)">([^<]*Google Play[^<]*)</p>', page)
                self.assertIsNotNone(m, f'{lang}/{rel}: store line')
                line = htmllib.unescape(m.group(2))
                self.assertEqual(m.group(1), game['verifiedOn'], f'{lang}/{rel}')
                self.assertNotRegex(line, r'\d{4}', f'{lang}/{rel}: visible date: {line}')
                self.assertEqual('App Store' in line, on_app_store, f'{lang}/{rel}: {line}')

    def test_translated_text_is_not_marked_english(self):
        """Only the English language-switcher link may carry lang="en"; translated prose must not,
        or screen readers read it with an English voice."""
        reg = build_site.load_registry()
        for rel in T.TIER1:
            for lang in T.langs_for(rel, reg):
                if lang in ('en', 'he', 'ar'):
                    continue
                page = (ROOT / lang / rel).read_text(encoding='utf-8')
                for tag in re.findall(r'<[a-z]+\s[^>]*\blang="en"[^>]*>', page):
                    self.assertIn('hreflang="en"', tag, f'{lang}/{rel}: {tag[:80]}')

    def test_lang_dir_and_meta(self):
        reg = build_site.load_registry()
        for rel in T.TIER1:
            en_meta = T.english_meta((ROOT / rel).read_text(encoding='utf-8'))
            for lang in T.langs_for(rel, reg):
                if lang in ('en', 'he', 'ar'):
                    continue
                html = (ROOT / lang / rel).read_text(encoding='utf-8')
                self.assertTrue(html.startswith(f'<!doctype html>\n<html lang="{lang}" dir="ltr">'), f'{lang}/{rel}')
                meta = T.english_meta(html)
                self.assertNotEqual(meta['title'], en_meta['title'], f'{lang}/{rel} title')
                self.assertNotEqual(meta['desc'], en_meta['desc'], f'{lang}/{rel} desc')
                self.assertIn(f'<meta property="og:locale" content="{T.LOCALE[lang]}">', html, f'{lang}/{rel}')

    def test_hreflang_reciprocity_and_sitemap_and_manifest(self):
        reg = build_site.load_registry()
        sm_xml = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9', 'x': 'http://www.w3.org/1999/xhtml'}
        root = ET.fromstring(sm_xml)
        locs = {el.text for el in root.findall('.//s:loc', ns)}

        for lang in T.NEW_LANGS:
            self.assertIn(lang, pages_manifest.PUBLISHED, f'{lang} missing from PUBLISHED')

        for rel in T.TIER1:
            codes = T.langs_for(rel, reg)
            expected = {c: BASE + T.localized_path(rel, c) for c in codes}
            expected['x-default'] = BASE + T.localized_path(rel, 'en')
            for lang in codes:
                path = rel if lang == 'en' else f'{lang}/{rel}'
                html = (ROOT / path).read_text(encoding='utf-8')
                alts = dict(re.findall(r'<link rel="alternate" hreflang="([\w-]+)" href="([^"]+)"', html))
                self.assertEqual(alts, expected, path)
                self.assertIn(BASE + T.localized_path(rel, lang), locs, f'{path} missing from sitemap.xml')

    def test_no_ads_and_no_counter_on_support(self):
        reg = build_site.load_registry()
        for rel in T.TIER1:
            for lang in T.langs_for(rel, reg):
                if lang == 'en':
                    continue
                html = (ROOT / lang / rel).read_text(encoding='utf-8')
                for marker in AD_MARKERS:
                    self.assertNotIn(marker, html, f'{lang}/{rel}: {marker}')
                if rel == 'support/index.html':
                    self.assertNotIn('count.js', html, f'{lang}/{rel}: count.js')

    def test_no_untranslated_english_body_copy_or_placeholders(self):
        reg = build_site.load_registry()
        for rel in T.TIER1:
            for lang in T.langs_for(rel, reg):
                if lang == 'en':
                    continue
                html = (ROOT / lang / rel).read_text(encoding='utf-8')
                for marker in ('data-i18n', 'data-lang=', 'i18n.js'):
                    self.assertNotIn(marker, html, f'{lang}/{rel}: {marker}')
                for sentinel in ENGLISH_BODY_SENTINELS:
                    self.assertNotIn(sentinel, html, f'{lang}/{rel}: untranslated "{sentinel}"')


if __name__ == '__main__':
    unittest.main()
