#!/usr/bin/env python3
"""Press page and kits are current, deterministic and exclude Mila and PageTease."""
from pathlib import Path
import re
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_press_kits as bp  # noqa: E402


class PressKits(unittest.TestCase):
    def test_zips_match_sources(self):
        for g in bp.games():
            self.assertEqual(bp.kit_path(g).read_bytes(), bp.build_kit(g), f"{g['id']}.zip is stale: run tools/build_press_kits.py")

    def test_build_is_deterministic(self):
        for g in bp.games():
            self.assertEqual(bp.build_kit(g), bp.build_kit(g))

    def test_page_is_current(self):
        self.assertEqual((ROOT / 'press/index.html').read_text(encoding='utf-8'), bp.page())

    def test_kit_contents(self):
        for g in bp.games():
            with zipfile.ZipFile(bp.kit_path(g)) as z:
                names = z.namelist()
                self.assertIn('icon.webp', names)
                self.assertIn('og-image.jpg', names)
                self.assertGreaterEqual(len([n for n in names if n.startswith('screenshots/')]), 2)
                facts = z.read('facts.txt').decode()
                self.assertIn(g['storeTitle'], facts)
                self.assertIn('play.google.com', facts)
                self.assertEqual({i.date_time for i in z.infolist()}, {bp.ZIP_DATE})

    def test_page_links_exist_and_excludes_mila_pagetease(self):
        html = (ROOT / 'press/index.html').read_text(encoding='utf-8')
        # The RayVane Play package id still contains the old name; only visible text is checked.
        low = re.sub(r'(?:href|src)="[^"]*"', '', html).lower()
        for bad in ('mila', 'pagetease', 'amorush', 'beamwise', 'adult', '—'):
            self.assertNotIn(bad, low)
        for g in bp.games():
            self.assertIn(g['storeTitle'].replace('&', '&amp;'), html)
        for href in re.findall(r'(?:href|src)="(\.\./[^"]+|kits/[^"]+)"', html):
            self.assertTrue((ROOT / 'press' / href).resolve().exists(), href)
        for f, _ in bp.LOGOS:
            self.assertIn(f, html)


if __name__ == '__main__':
    unittest.main()
