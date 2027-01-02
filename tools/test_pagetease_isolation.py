#!/usr/bin/env python3
"""PageTease (18+, App Store rating 17+) adult section isolation.

The adult section lives only under /pagetease/, behind an age gate, carries no ads,
counter or cross-promotion, and is never linked to or from Mila, Mispar, or any game page.
Per owner decision OD-06 (2026-12-29, superseding D-02 noindex), /pagetease/ and
/pagetease/about/ are indexed and listed in sitemap.xml. Its single studio entry point
is a footer link labelled "18+" on the homepage.
"""

from pathlib import Path
import re
import unittest

import tier1_localize

ROOT = Path(__file__).resolve().parent.parent
SECTION = ROOT / 'pagetease'
GATE = 'pagetease/index.html'
PRIVACY = 'pagetease/privacy.html'  # reachable without the gate: stores and reviewers need it
GATE_SCRIPT = '/pagetease/assets/age-gate.js'
ALLOWED_ENTRY_PAGES = {'index.html'} | {f'{lang}/index.html' for lang in tier1_localize.LANGS}  # homepage footers only
EXCLUDED = {'.git', 'tools', '.agent', '.claude', '.codex', '.github'}
AD_AND_TRACKING = ['adsbygoogle', 'googlesyndication', 'pagead', 'doubleclick', 'assets/ads.js',
                   'count.js', 'goatcounter', 'google-adsense-account']


def site_html():
    for p in ROOT.rglob('*.html'):
        rel = p.relative_to(ROOT)
        if rel.parts[0] not in EXCLUDED:
            yield str(rel), p.read_text(encoding='utf-8')


def section_pages():
    return {rel: text for rel, text in site_html() if rel.startswith('pagetease/')}


def links_to_section(text):
    """Links to the adult section, not counting its privacy policy."""
    hrefs = re.findall(r'href="([^"]+)"', text)
    return [h for h in hrefs if re.search(r'(^|/)pagetease(/|$)', h) and 'privacy.html' not in h]


class PageTeaseIsolationTests(unittest.TestCase):

    def test_gate_exists_and_every_content_page_loads_it_first(self):
        pages = section_pages()
        self.assertIn(GATE, pages)
        for rel, text in pages.items():
            if rel == PRIVACY:
                continue
            head = text.split('</head>')[0]
            self.assertIn(f'<script src="{GATE_SCRIPT}"></script>', head, rel)
            first_script = re.search(r'<script[^>]*src="([^"]+)"', head)
            self.assertEqual(first_script.group(1), GATE_SCRIPT, f'{rel}: age gate must be the first script')

    def test_section_is_indexed_and_in_sitemap(self):
        # Owner decision OD-06 (2026-12-29) superseded D-02 noindex so /pagetease/ and
        # /pagetease/about/ are discoverable by search engines while keeping age-gate,
        # zero-tracking, self-only CSP, and Mila-isolation invariants intact.
        for rel, text in section_pages().items():
            if rel == PRIVACY:
                continue
            self.assertNotRegex(text, r'<meta name="robots" content="noindex', rel)
        sitemap = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
        self.assertIn('https://aviisrgames.com/pagetease/', sitemap)
        self.assertIn('https://aviisrgames.com/pagetease/about/', sitemap)

    def test_section_has_no_ads_counter_or_third_party_requests(self):
        for rel, text in section_pages().items():
            for marker in AD_AND_TRACKING:
                self.assertNotIn(marker, text, f'{rel} must not contain {marker}')
            for src in re.findall(r'<(?:script|img|iframe|link)[^>]*(?:src|href)="(https?://[^"]+)"', text):
                if not src.startswith('https://aviisrgames.com/'):
                    self.fail(f'{rel} loads third-party {src}')
            csp = re.search(r'Content-Security-Policy" content="([^"]*)"', text)
            self.assertIsNotNone(csp, rel)
            self.assertNotRegex(csp.group(1), r'https?://', f'{rel} CSP must stay self-only')

    def test_section_never_links_to_games_or_mila(self):
        for rel, text in section_pages().items():
            for href in re.findall(r'href="([^"]+)"', text):
                self.assertNotRegex(href, r'(^|/)(mila|ninely|baylight|paper-route|rayvane|middle-east-2030|'
                                          r'morning-route|redline-2030|beamwise|go)(/|$)', f'{rel} -> {href}')

    def test_only_the_homepage_footer_links_into_the_section_with_18_plus_label(self):
        for rel, text in site_html():
            if rel.startswith('pagetease/'):
                continue
            links = links_to_section(text)
            if not links:
                continue
            self.assertIn(rel, ALLOWED_ENTRY_PAGES, f'{rel} links to the adult section')
            footer = text.split('<footer', 1)[-1] if '<footer' in text else ''
            for match in re.finditer(r'<a [^>]*href="[^"]*pagetease/?"[^>]*>(.*?)</a>', text, re.S):
                self.assertIn(match.group(0), footer, f'{rel}: entry link must be in the footer')
                self.assertIn('18+', match.group(1), f'{rel}: entry link must say 18+')

    def test_mila_never_mentions_the_section(self):
        for kids_dir in ('mila', 'mispar'):
            for p in (ROOT / kids_dir).rglob('*'):
                if p.is_file() and p.suffix in ('.html', '.js', '.json', '.css'):
                    self.assertNotIn('pagetease', p.read_text(encoding='utf-8', errors='ignore').lower(),
                                     str(p.relative_to(ROOT)))

    def test_gate_script_stores_nothing_but_the_local_answer(self):
        js = (SECTION / 'assets/age-gate.js').read_text(encoding='utf-8')
        self.assertIn("localStorage.setItem(KEY, '1')", js)
        for forbidden in ('document.cookie', 'fetch(', 'XMLHttpRequest', 'sendBeacon', 'http://', 'https://'):
            self.assertNotIn(forbidden, js)
        # open-redirect guard: only same-section targets
        self.assertIn("next.indexOf('/pagetease/') === 0", js)


if __name__ == '__main__':
    unittest.main()
