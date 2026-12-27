#!/usr/bin/env python3
"""Game hub template (assets/hub.css): one h1, store title, store link, cross-promo, screenshots.

Add a hub to HUBS once it is rebuilt from the template, and its entry to EXPECTED_PLAY."""

from pathlib import Path
import html as htmllib
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
HUBS = ['ninely/index.html', 'baylight/index.html', 'paper-route/index.html', 'rayvane/index.html']
# Hubs with a browser version offer it as a separate .btn after the store badges.
BROWSER = {'ninely/index.html': 'play/', 'baylight/index.html': 'dock/'}
APPLE_ID = {'ninely/index.html': '6824055538', 'baylight/index.html': '6826672657',
            'paper-route/index.html': '6821652517', 'rayvane/index.html': '6834879632'}
# Languages each hub supports today.
LANGS = {'ninely/index.html': ('en', 'he', 'ar'), 'baylight/index.html': ('en', 'he'), 'paper-route/index.html': ('en', 'he', 'ar'), 'rayvane/index.html': ('en', 'he', 'ar')}
# Play link as written in the page source (byte-identical to the pre-redesign hub, utm_medium=hub).
EXPECTED_PLAY = {
    'ninely/index.html': 'https://play.google.com/store/apps/details?id=com.aviisrgames.ninely&amp;utm_source=aviisrgames&amp;utm_medium=hub&amp;utm_campaign=ninely-hub',
    'baylight/index.html': 'https://play.google.com/store/apps/details?id=com.aviisrgames.baylight&amp;utm_source=aviisrgames&amp;utm_medium=hub&amp;utm_campaign=baylight-hub',
    'paper-route/index.html': 'https://play.google.com/store/apps/details?id=com.aviisr.paperroute&amp;utm_source=aviisrgames&amp;utm_medium=hub&amp;utm_campaign=paper-route-hub',
    'rayvane/index.html': 'https://play.google.com/store/apps/details?id=com.aviisrgames.beamwise&amp;utm_source=aviisrgames&amp;utm_medium=hub&amp;utm_campaign=rayvane-hub',
}
SLUG = {'ninely/index.html': 'ninely', 'baylight/index.html': 'baylight', 'paper-route/index.html': 'paper-route', 'rayvane/index.html': 'rayvane'}
GAMES = {g['hub'].rstrip('/'): g for g in json.loads((ROOT / 'site/games.json').read_text(encoding='utf-8'))['games']}


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


class HubTemplateTests(unittest.TestCase):

    def test_hub_css_budget(self):
        self.assertLess((ROOT / 'assets/hub.css').stat().st_size, 6144)

    def test_each_hub_has_one_h1_equal_to_the_store_title(self):
        for rel in HUBS:
            h1s = re.findall(r'<h1[\s>].*?</h1>', read(rel), re.S)
            self.assertEqual(len(h1s), 1, rel)
            text = htmllib.unescape(re.sub(r'<[^>]+>', '', h1s[0])).strip()
            self.assertEqual(text, GAMES[SLUG[rel]]['storeTitle'], rel)

    def test_each_hub_loads_site_css_then_hub_css_and_site_js(self):
        for rel in HUBS:
            page = read(rel)
            self.assertLess(page.index('assets/site.css'), page.index('assets/hub.css'), rel)
            self.assertRegex(page, r'<script src="[./]*assets/site\.js" defer>', rel)
            self.assertEqual(page.count('data-world="%s"' % SLUG[rel]), 1, rel)

    def test_play_link_is_unchanged_and_app_store_link_is_the_live_one(self):
        for rel in HUBS:
            page = read(rel)
            apple = ('https://apps.apple.com/app/id%s?pt=129578315&amp;ct=%s-hub&amp;mt=8' % (APPLE_ID[rel], SLUG[rel]))
            # One badge each, then the same two addresses as text buttons mid-page and at the end.
            self.assertEqual(page.count('href="%s"' % EXPECTED_PLAY[rel]), 3, rel)
            self.assertEqual(page.count('href="%s"' % apple), 3, rel)
            self.assertEqual(len(re.findall(r'class="play-badge"', page)), 1, rel)
            self.assertEqual(page.count('class="appstore-badge" href="%s"' % apple), 1, rel)
            self.assertEqual(page.count('class="store-link" href="%s"' % apple), 2, rel)
            self.assertEqual(page.count('class="store-link" href="%s"' % EXPECTED_PLAY[rel]), 2, rel)
            self.assertEqual(re.findall(r'<p class="store-text" data-slot="(\w+)">', page), ['mid', 'end'], rel)
            self.assertNotIn('Not on iPhone yet', page, rel)
            self.assertNotIn('Android only', page, rel)

    def test_more_from_has_exactly_two_other_hubs_and_never_mila(self):
        for rel in HUBS:
            block = re.search(r'<section class="more".*?</section>', read(rel), re.S).group(0)
            links = re.findall(r'<a class="mini"[^>]*href="([^"]+)"', block)
            self.assertEqual(len(links), 2, rel)
            self.assertEqual(len(set(links)), 2, rel)
            for href in links:
                slug = href.strip('/')
                self.assertIn(slug, GAMES, href)
                self.assertNotEqual(slug, SLUG[rel], rel)
                self.assertNotIn('mila', href)
                self.assertIn(htmllib.escape(GAMES[slug]['storeTitle'], quote=False), block)
            self.assertNotIn('mila', block.lower())

    def test_first_screenshot_is_eager_and_the_rest_lazy(self):
        for rel in HUBS:
            imgs = re.findall(r'<img[^>]*src="/assets/screens/[^"]+"[^>]*>', read(rel))
            self.assertGreaterEqual(len(imgs), 3, rel)
            self.assertIn('fetchpriority="high"', imgs[0], rel)
            self.assertNotIn('loading="lazy"', imgs[0], rel)
            for tag in imgs[1:]:
                self.assertIn('loading="lazy"', tag, rel)
                self.assertNotIn('fetchpriority', tag, rel)
            for tag in imgs:
                self.assertIn('width=', tag)
                self.assertIn('height=', tag)
                self.assertTrue((ROOT / re.search(r'src="/([^"]+)"', tag).group(1)).is_file(), tag)

    def test_languages_share_one_masthead_and_keep_the_supported_copy(self):
        for rel in HUBS:
            page = read(rel)
            langs = LANGS[rel]
            self.assertIn('supported: %s' % repr(list(langs)), page, rel)
            if rel == 'ninely/index.html':
                for lang in langs:
                    self.assertIn('data-lang="%s"' % lang, page, rel)
            self.assertIn('html[lang=he] [data-lang=he]', read('assets/hub.css'))

    def test_every_hub_has_the_badge_pair_first_and_the_browser_button_after_it(self):
        for rel in HUBS:
            mast = re.search(r'<section class="mast".*?</section>', read(rel), re.S).group(0)
            self.assertEqual(mast.count('<div class="stores" data-slot="hero">'), 1, rel)
            self.assertLess(mast.index('class="appstore-badge"'), mast.index('class="play-badge"'), rel)
            self.assertNotIn('class="link"', mast, rel)
            if rel in BROWSER:
                acts = re.search(r'<div class="acts">(.*?)</div>', mast, re.S).group(1)
                self.assertEqual(re.findall(r'<a class="btn" href="([^"]+)"', acts), [BROWSER[rel]], rel)
                self.assertNotIn('badge', acts, rel)
                self.assertLess(mast.index('class="play-badge"'), mast.index('<div class="acts">'), rel)
            else:
                # Browser preview retired for these two.
                self.assertNotIn('class="btn', mast, rel)
                self.assertNotIn('morning-route/preview', read(rel), rel)


if __name__ == '__main__':
    unittest.main()
