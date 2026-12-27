"""Release requirements for the iOS-only public listing."""
import re
import unittest
from pathlib import Path

import build_site
import teahouse

ROOT = Path(__file__).resolve().parents[1]
APPLE = 'https://apps.apple.com/app/id6852227508'


class TeahouseTests(unittest.TestCase):
    def test_eight_localized_pages_and_cards(self):
        sitemap = (ROOT / 'sitemap.xml').read_text()
        pages = dict(teahouse.targets(build_site.load_registry()))
        self.assertEqual(set(pages), {prefix + 'teahouse/index.html' for prefix in
                                     ('', 'he/', 'es/', 'pt-br/', 'de/', 'fr/', 'ja/', 'ko/')})
        for path, expected in pages.items():
            with self.subTest(path=path):
                page = (ROOT / path).read_text()
                self.assertEqual(page, expected)
                folder = Path(path).parent
                home = (ROOT / folder.parent / 'index.html').read_text()
                card = re.search(r'<section id="teahouse".*?</section>', home, re.S).group()
                href = 'teahouse/' if str(folder) == 'teahouse' else f'/{folder}/'
                self.assertIn(f'href="{href}"', card)
                self.assertEqual(sitemap.count(f'<loc>https://aviisrgames.com/{folder}/</loc>'), 1)
                self.assertEqual(page.count('rel="alternate"'), 9)
                for html in (page, card):
                    self.assertIn('Steam &amp; Petals', html)
                    self.assertIn(f'href="{APPLE}"', html)
                    self.assertNotIn('play.google.com', html)
                for price in ('$3.99', '$2.99'):
                    self.assertIn(price, page)
                live, preview = page.split('<section class="preview">')
                self.assertIn('1.1.0', live)
                self.assertIn('$3.99', live)
                self.assertNotIn('$2.99', live)
                self.assertIn('1.2.0', preview)
                self.assertIn('$2.99', preview)
                self.assertIn('iCloud', preview)
                self.assertEqual(page.count('class="shot"'), 3)
                for src in re.findall(r'src="/([^"]+)"', page):
                    self.assertTrue((ROOT / src).is_file(), src)
                if path.startswith('he/'):
                    self.assertIn('<html lang="he" dir="rtl">', page)
