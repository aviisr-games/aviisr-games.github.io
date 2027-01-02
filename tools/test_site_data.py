#!/usr/bin/env python3
"""site/games.json is the single source for the five products; index.html must agree with it."""

from pathlib import Path
import html as htmllib
import json
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_sitemap as sm  # noqa: E402

GAMES = json.loads((ROOT / 'site/games.json').read_text(encoding='utf-8'))['games']
HOME = (ROOT / 'index.html').read_text(encoding='utf-8')
BANDS = re.findall(r'<section id="([\w-]+)" data-world="([\w-]+)"[^>]*>(.*?)</section>', HOME, re.S)


def band(game_id):
    for sid, world, body in BANDS:
        if sid == game_id:
            return body
    raise AssertionError(f'no band for {game_id}')


class SiteDataTests(unittest.TestCase):

    def test_band_order_matches_the_data_file_and_the_allowlist(self):
        ids = [g['id'] for g in GAMES]
        self.assertEqual([b[0] for b in BANDS], [i for i in ids if i != 'mila'] + ['mila'])
        self.assertTrue(all(sid == world for sid, world, _ in BANDS))
        self.assertEqual([g['storeTitle'] for g in GAMES], [name for name, _ in sm.ALLOWLIST])

    def test_each_band_shows_its_exact_store_title_and_links_its_hub(self):
        for g in GAMES:
            body = band(g['id'])
            title = htmllib.unescape(re.sub(r'</?bdi>', '', re.search(r'<h3>(.*?)</h3>', body, re.S).group(1)))
            self.assertEqual(title, g['storeTitle'])
            self.assertIn(f'<a class="app-more" href="{g["hub"]}">', body)
            self.assertTrue((ROOT / g['hub'] / 'index.html').is_file(), g['hub'])
            if g['browser']:
                self.assertIn(f'href="{g["browser"]}"', body)
            else:
                self.assertNotIn('class="link"', body, g['id'])

    def test_play_badges_exist_exactly_for_live_products_with_the_exact_link(self):
        for g in GAMES:
            body = band(g['id'])
            # Cards use text buttons; the only official badge pair on the home page is in the hero.
            badges = re.findall(r'<a class="store-link" href="(https://play\.[^"]+)"', body)
            self.assertNotIn('data-play-badge', body, g['id'])
            gp = g['googlePlay']
            if gp['status'] == 'live':
                self.assertEqual([htmllib.unescape(b) for b in badges], [g['playLink']], g['id'])
                self.assertIn(f'id={gp["package"]}&', g['playLink'])
                self.assertIn('aria-label="Google Play: ', body)
            else:
                self.assertEqual(badges, [], g['id'])
                self.assertNotIn('play.google.com', body, g['id'])
                self.assertNotIn('data-play-badge', body, g['id'])

    def test_live_packages_are_exactly_the_play_links_on_the_page(self):
        live = {g['googlePlay']['package'] for g in GAMES if g['googlePlay']['status'] == 'live'}
        on_page = set(re.findall(r'play\.google\.com/store/apps/details\?id=([\w.]+)', HOME))
        self.assertEqual(on_page, live)

    def test_no_app_store_link_anywhere_and_statuses_say_none(self):
        expected_ios = {
            'teahouse': ('6852227508', ['IL', 'US'], 'apps.apple.com/app/id6852227508'),
            'ninely': ('6824055538', ['IL', 'US'], 'apps.apple.com/app/id6824055538'),
            'baylight': ('6826672657', ['IL', 'US'], 'apps.apple.com/app/id6826672657'),
            'mila': ('6827490842', ['IL', 'US'], 'apps.apple.com/app/id6827490842'),
            'middle-east-2030': ('6820597256', ['IL', 'US'], 'apps.apple.com/app/middle-east-2030/id6820597256'),
            'paper-route': ('6821652517', ['IL', 'US'], 'apps.apple.com/app/id6821652517'),
            'rayvane': ('6834879632', ['IL', 'US'], 'apps.apple.com/app/id6834879632'),
        }
        for g in GAMES:
            self.assertEqual(g['googlePlay'].get('markets'), [] if g['id'] == 'teahouse' else ['IL', 'US'], g['id'])
            if g['id'] in expected_ios and g['appStore'].get('status') == 'live':
                aid, mkts, url_sub = expected_ios[g['id']]
                self.assertEqual(g['appStore']['id'], aid)
                self.assertEqual(g['appStore'].get('markets'), mkts)
                self.assertIn(url_sub, HOME)
            else:
                self.assertEqual(g['appStore']['status'], 'none', g['id'])
                self.assertEqual(g['appStore'].get('markets'), [], g['id'])

    def test_store_availability_claims_consistent_without_blanket_denial(self):
        self.assertNotIn('Our games are not on the App Store yet', HOME)
        self.assertNotIn('המשחקים שלנו עדיין לא ב-App Store', HOME)
        self.assertIn('6 apps on Google Play and the App Store and 1 on the App Store, with browser previews below.', HOME)
        self.assertNotIn('Israel only', HOME)
        self.assertNotIn('Android-only', HOME)
        self.assertNotIn('Not on the App Store yet.</p>', HOME)
        self.assertNotIn('(IL, US)', HOME)
        about = (ROOT / 'about/index.html').read_text(encoding='utf-8')
        self.assertNotIn('App Store in Israel', about)
        self.assertIn('RayVane (a light-reflection puzzle)', about)
        self.assertNotIn('(IL, US)', about)
        # The Play package id is still com.aviisrgames.beamwise; the former name must not appear in visible copy.
        self.assertNotIn('beamwise', HOME.lower().replace('com.aviisrgames.beamwise', ''))
        self.assertNotIn('beamwise', about.lower())
        self.assertTrue((ROOT / 'beamwise/index.html').is_file())
        self.assertTrue((ROOT / 'beamwise/privacy.html').is_file())

    def test_platform_lines_handles_single_store_titles(self):
        import build_site
        sample = [
            {'shortTitle': 'Both', 'storeTitle': 'Both',
             'googlePlay': {'status': 'live'}, 'appStore': {'status': 'live', 'markets': []}},
            {'shortTitle': 'IOSOnly', 'storeTitle': 'IOSOnly',
             'googlePlay': {'status': 'closed'}, 'appStore': {'status': 'live', 'markets': ['IL', 'US']}},
        ]
        lines = build_site.platform_lines(sample)
        self.assertIn('1 apps on Google Play and the App Store and 1 on the App Store', lines['en'])
        self.assertIn('1 אפליקציות ב-Google Play וב-App Store ו-1 ב-App Store', lines['he'])
        sample_android = sample + [
            {'shortTitle': 'AndroidOnly', 'storeTitle': 'AndroidOnly',
             'googlePlay': {'status': 'live'}, 'appStore': {'status': 'none', 'markets': []}},
        ]
        lines_a = build_site.platform_lines(sample_android)
        self.assertIn('Android-only', lines_a['en'])

    def test_mila_is_isolated(self):
        g = next(x for x in GAMES if x['id'] == 'mila')
        self.assertFalse(g['analytics'])
        self.assertFalse(g['crossPromo'])
        self.assertIsNotNone(g['playLink'])
        body = band('mila')
        self.assertIn('lang="he" dir="rtl"', re.search(r'<section id="mila"[^>]*>', HOME).group(0))

    def test_only_the_existing_scripts_run_on_the_page(self):
        srcs = re.findall(r'<script[^>]*\ssrc="([^"]+)"', HOME)
        self.assertEqual(srcs, ['assets/i18n.js', '/assets/play-badge.js', '/assets/count.js', 'assets/site.js'])
        self.assertEqual(len(re.findall(r'<script(?![^>]*(?:src=|ld\+json))[^>]*>', HOME)), 1)
        self.assertNotRegex(HOME, r'\son[a-z]+=')
        self.assertNotRegex(re.split(r'<body[^>]*>', HOME, maxsplit=1)[1], r'(?:href|src)="https?://(?!play\.google\.com/store/apps/|apps\.apple\.com/)')


if __name__ == '__main__':
    unittest.main()
