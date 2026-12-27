#!/usr/bin/env python3
"""Store buttons on the generated pages: one official badge pair (Apple first), text buttons elsewhere."""

from pathlib import Path
import html as htmllib
import json
import re
import sys
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_site  # noqa: E402
import tier1_localize as T  # noqa: E402

REG = build_site.load_registry()
HOMES = ['index.html'] + [lang + '/index.html' for lang in T.LANGS]
HUBS = ['ninely/index.html', 'baylight/index.html', 'paper-route/index.html', 'rayvane/index.html']
GENERATED = [rel for rel, _ in build_site.TARGETS]
GENERATED += [lang + '/' + rel for rel in T.TIER1 for lang in T.langs_for(rel, REG) if lang != 'en']
WITH_PAIR = HOMES + HUBS + [lang + '/' + rel for rel in HUBS for lang in T.langs_for(rel, REG) if lang != 'en'] + [
    'mila/index.html', 'middle-east-2030/index.html', 'middle-east-2030/he/index.html', 'middle-east-2030/ar/index.html']


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


class StoreButtonTests(unittest.TestCase):

    def test_exactly_one_official_pair_apple_first(self):
        for rel in GENERATED:
            html = read(rel)
            want = 1 if rel in WITH_PAIR else 0
            self.assertEqual(html.count('class="appstore-badge"'), want, rel)
            self.assertEqual(html.count('class="play-badge"'), want, rel)
            if want:
                pair = re.search(r'<div class="stores" data-slot="hero">(.*?)</div>', html, re.S).group(1)
                self.assertEqual(re.findall(r'<a class="([\w-]+)"', pair), ['appstore-badge', 'play-badge'], rel)

    def test_apple_artwork_is_in_the_page_language(self):
        for rel in WITH_PAIR:
            html = read(rel)
            lang = re.search(r'<html lang="([\w-]+)"', html).group(1)
            code = lang if lang in T.APPLE_BADGE_WIDTH else 'en'   # no Arabic artwork
            if rel == 'mila/index.html':
                code = 'he'
            self.assertIn('src="/assets/badges/app-store-%s.svg" alt="" width="%d"' % (
                code, T.APPLE_BADGE_WIDTH.get(code, 132)), html, rel)

    def test_badge_files_exist_and_are_self_contained(self):
        for code in ['en'] + [c for c in T.APPLE_BADGE_WIDTH]:
            svg = read('assets/badges/app-store-%s.svg' % code)
            self.assertNotRegex(svg, r'<script|<image|<foreignObject|\son\w+=|href="(?!#)|url\((?!#)', code)
        script = read('assets/play-badge.js')
        table = re.search(r'APPLE_WIDTH = \{(.*?)\};', script, re.S).group(1)
        widths = {k.strip("'"): int(v) for k, v in re.findall(r"('?[\w-]+'?): (\d+)", table)}
        self.assertEqual(widths, dict(T.APPLE_BADGE_WIDTH, en=132))

    def test_no_home_made_apple_button_is_left(self):
        for rel in GENERATED:
            html = read(rel)
            self.assertNotIn('M150.37 130.25', html, rel)
            self.assertNotRegex(html, r'class="appstore-badge"[^>]*>(?!<img data-appstore-badge)', rel)

    def test_app_store_campaign_matches_the_google_play_link_next_to_it(self):
        blocks = r'<div class="stores"[^>]*>(.*?)</div>|<p class="store-text"[^>]*>(.*?)</p>'
        seen = 0
        for rel in GENERATED:
            for pair in re.findall(blocks, read(rel), re.S):
                urls = [htmllib.unescape(u) for u in re.findall(r'href="([^"]+)"', ''.join(pair))]
                apple = [u for u in urls if 'apps.apple.com' in u]
                play = [u for u in urls if 'play.google.com' in u]
                if apple == ['https://apps.apple.com/app/id6852227508']:
                    self.assertEqual(urls, apple, rel)
                    continue
                self.assertEqual((len(apple), len(play)), (1, 1), rel)
                if 'com.aviisr.mila' in play[0]:
                    self.assertEqual(apple[0], 'https://apps.apple.com/il/app/id6827490842', rel)
                    continue
                query = parse_qs(urlsplit(apple[0]).query)
                self.assertEqual(query, {'pt': ['129578315'], 'mt': ['8'],
                                         'ct': parse_qs(urlsplit(play[0]).query)['utm_campaign']}, rel)
                seen += 1
        self.assertGreater(seen, 100)

    def test_redline_stub_app_store_link_carries_the_same_campaign(self):
        self.assertEqual(
            re.findall(r'href="(https://apps\.apple\.com/[^"]+)"', read('redline-2030/index.html')),
            ['https://apps.apple.com/app/middle-east-2030/id6820597256'
             '?pt=129578315&amp;ct=middle-east-2030-hub&amp;mt=8'])

    def test_no_campaign_tags_on_any_mila_link(self):
        for rel in GENERATED:
            for url in re.findall(r'href="(https://apps\.apple\.com/[^"]*id6827490842[^"]*)"', read(rel)):
                self.assertEqual(url, 'https://apps.apple.com/il/app/id6827490842', rel)

    def test_mila_is_last_on_every_home_page_under_learning_apps(self):
        for rel in HOMES:
            html = read(rel)
            games = re.search(r'<section class="col block" id="games".*?\n</section>\n\n<section', html, re.S).group(0)
            ids = re.findall(r'<section id="([\w-]+)" data-world=', games)
            self.assertEqual(ids[-1], 'mila', rel)
            self.assertEqual(len(ids), len(REG['games']), rel)
            self.assertRegex(games, r'<h2 class="learning"[^>]*>[^<]+</h2>\s*<div class="collection">\s*<section id="mila"', rel)

    def test_root_stylesheet_carries_the_same_component_rules(self):
        shared = read('assets/stores.css')
        shared = shared[:shared.index('.mast .stores')]
        self.assertIn(shared, read('style.css'))
        self.assertTrue(read('assets/site.css').startswith('@import "stores.css";\n'))


if __name__ == '__main__':
    unittest.main()
