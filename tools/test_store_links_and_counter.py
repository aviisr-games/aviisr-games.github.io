#!/usr/bin/env python3
"""T1 + T6: no dead store links on allowlisted pages; the aggregate counter stays off Mila
and off privacy/support pages, and is off by default."""

from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_store_links as links  # noqa: E402

COUNTER_TAG = '<script src="/assets/count.js" defer></script>'


class StoreLinksAndCounterTests(unittest.TestCase):

    def test_no_app_store_links_while_no_app_is_live(self):
        """Only verified live App Store IDs may appear across allowlisted pages."""
        live_app_store_ids = {'6826672657', '6827490842', '6820597256', '6821652517', '6834879632', '6839730838', '6824055538', '6852227508'}
        _, apple = links.collect()
        self.assertEqual(set(apple) - live_app_store_ids, set(),
                         f"App Store links to apps that are not live: {apple}")

    def test_link_regexes_match_both_app_store_url_forms(self):
        self.assertEqual(links.APPLE_RE.findall('https://apps.apple.com/app/id6820597256'), ['6820597256'])
        self.assertEqual(links.APPLE_RE.findall('https://apps.apple.com/app/id6827490842'),
                         ['6827490842'])
        self.assertEqual(links.APPLE_RE.findall('https://apps.apple.com/il/app/x/id1'), ['1'])
        self.assertEqual(links.PLAY_RE.findall(
            'https://play.google.com/store/apps/details?id=com.aviisrgames.ninely&utm_source=web'),
            ['com.aviisrgames.ninely'])

    def test_mila_app_store_links_name_no_country(self):
        want = 'https://apps.apple.com/app/id6827490842'
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        mila_section = re.search(r'<section id="mila"[^>]*>.*?</section>', home, re.S).group(0)
        self.assertEqual(re.findall(r'https://apps\.apple\.com/[^"\s]+', mila_section), [want], 'index.html#mila')
        self.assertNotIn('(ישראל', mila_section, 'index.html#mila')
        for rel in ('mila/index.html', 'mila/worksheets/index.html'):
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertEqual(re.findall(r'https://apps\.apple\.com/[^"\s]+', text), [want], rel)
            self.assertNotIn('App Store (ישראל', text, rel)
            self.assertNotIn('App Store (Israel', text, rel)

    def test_app_store_links_replace_the_iphone_fallback(self):
        for rel, campaign in (('ninely/play/index.html', 'ninely-playable-win'), ('ninely/duel/index.html', 'ninely-duel')):
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn('class="appstore-badge" href="https://apps.apple.com/app/id6824055538'
                          '?pt=129578315&amp;ct=%s&amp;mt=8"' % campaign, text, rel)
            self.assertNotIn('Not on iPhone yet', text, rel)
        self.assertIn('appstore-badge', (ROOT / 'mila/index.html').read_text(encoding='utf-8'))
        for rel in ('middle-east-2030/index.html', 'middle-east-2030/he/index.html',
                    'middle-east-2030/briefing/index.html', 'middle-east-2030/guide/index.html',
                    'redline-2030/index.html'):
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn('https://apps.apple.com/app/middle-east-2030/id6820597256', text, rel)
            self.assertNotIn('Not on iPhone yet', text, rel)
        for rel in ('baylight/index.html', 'baylight/dock/index.html'):
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn('https://apps.apple.com/app/id6826672657', text, rel)
            self.assertIn('appstore-badge', text, rel)

    def test_counter_never_on_mila_privacy_or_support_pages(self):
        excluded = (
            list((ROOT / 'mila').rglob('*.html'))
            + list((ROOT / 'mispar').rglob('*.html'))
            + list((ROOT / 'privacy').rglob('*.html'))
            + list((ROOT / 'support').rglob('*.html'))
        )
        excluded += [p for d in links.ALLOWLIST_DIRS for p in (ROOT / d).rglob('*.html')
                     if 'privacy' in str(p.relative_to(ROOT)) or '/support' in str(p.relative_to(ROOT))]
        self.assertTrue(excluded)
        for p in excluded:
            text = p.read_text(encoding='utf-8')
            self.assertNotIn('count.js', text, f"counter must not load on {p.relative_to(ROOT)}")
            self.assertNotIn('goatcounter', text, f"CSP must stay self-only on {p.relative_to(ROOT)}")

    def test_counter_pages_include_tag_and_allow_only_goatcounter_images(self):
        pages = [p for p in [ROOT / 'index.html'] + [q for d in links.ALLOWLIST_DIRS for q in (ROOT / d).rglob('*.html')]
                 if COUNTER_TAG in p.read_text(encoding='utf-8')]
        self.assertGreaterEqual(len(pages), 20)
        for p in pages:
            text = p.read_text(encoding='utf-8')
            csp = re.search(r'Content-Security-Policy" content="([^"]+)"', text).group(1)
            self.assertIn("script-src 'self'", csp, p)
            self.assertRegex(csp, r"img-src 'self' data: https://\*\.goatcounter\.com", p)
            self.assertNotRegex(csp, r'connect-src[^;]*goatcounter', p)  # pixel only, no XHR/beacon

    def test_every_html_file_has_no_app_store_link_and_only_known_play_ids(self):
        """Scans EVERY *.html in the repo, not only allowlisted folders (legacy casino ids bit us)."""
        known = {'com.aviisrgames.ninely', 'com.aviisrgames.middleeast2030',
                 'com.aviisrgames.baylight', 'com.aviisr.paperroute', 'com.aviisr.mila',
                 'com.aviisrgames.beamwise', 'com.aviisrgames.pagetease'}
        allowed_apple = {'6826672657', '6827490842', '6820597256', '6821652517', '6834879632', '6839730838', '6824055538', '6852227508'}
        problems = []
        for path in ROOT.rglob('*.html'):
            if '.git' in path.relative_to(ROOT).parts:
                continue
            text = path.read_text(encoding='utf-8', errors='replace')
            rel = path.relative_to(ROOT).as_posix()
            for aid in re.findall(r'apps\.apple\.com/(?:[a-z]{2}/)?app/(?:[\w-]+/)?id(\d+)', text):
                if aid not in allowed_apple:
                    problems.append(f'{rel}: unexpected apps.apple.com link id{aid}')
            for pid in re.findall(r'play\.google\.com/store/apps/details\?id=([A-Za-z0-9_.]+)', text):
                if pid not in known:
                    problems.append(f'{rel}: unknown Play id {pid}')
        self.assertEqual(problems, [])

    def test_counter_endpoint_is_owner_approved_and_guarded(self):
        js = (ROOT / 'assets/count.js').read_text(encoding='utf-8')
        # Enabled by the founder on 2026-11-09. Only this GoatCounter site (or off) is allowed.
        endpoint = re.search(r"var ENDPOINT = '([^']*)';", js).group(1)
        self.assertIn(endpoint, ('', 'https://aviisrgames.goatcounter.com/count'))
        self.assertIn(r"/^\/(mila|mispar)(\/|$)/.test(location.pathname)", js)
        self.assertIn("navigator.doNotTrack === '1'", js)
        self.assertIn('navigator.globalPrivacyControl === true', js)
        self.assertNotIn('document.cookie', js)
        self.assertNotIn('localStorage', js)


if __name__ == '__main__':
    unittest.main()
