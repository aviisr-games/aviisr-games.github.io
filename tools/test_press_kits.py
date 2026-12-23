#!/usr/bin/env python3
"""Press page and kits are current, deterministic and exclude Mila and PageTease."""
from pathlib import Path
import re
import struct
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_press_kits as bp  # noqa: E402


def jpeg_size(data):
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack('>HH', data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError('no JPEG size')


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
                icon = z.read('icon.png')
                self.assertEqual((icon[:8], struct.unpack('>II', icon[16:24])), (b'\x89PNG\r\n\x1a\n', (1024, 1024)))
                self.assertIn('og-image.jpg', names)
                shots = [n for n in names if n.startswith('screenshots/')]
                self.assertEqual(len(shots), 5 if g['id'] == 'baylight' else 6)
                for name in shots:
                    width, height = jpeg_size(z.read(name))
                    self.assertGreaterEqual(width, 1290, name)
                    self.assertGreaterEqual(height, 2796, name)
                facts = z.read('facts.txt').decode()
                for text in (g['storeTitle'], 'play.google.com', 'apps.apple.com', bp.MAIL, 'free to play', 'Purchases:'):
                    self.assertIn(text, facts)
                count = len({c for c in g['inAppLanguages'] if c != 'en-GB'})
                self.assertIn(f'Languages ({count}): ', facts)
                self.assertEqual(len(facts.split(f'Languages ({count}): ')[1].split('\n')[0].split(', ')), count)
                self.assertIsNone(re.search(r'[$\u20aa\u20ac\u00a3]\s?\d', facts.replace('Oil at $20', '')), 'no prices')
                self.assertEqual({i.date_time for i in z.infolist()}, {bp.ZIP_DATE})
            self.assertLess(bp.kit_path(g).stat().st_size, 6_000_000)

    def test_studio_kit(self):
        self.assertEqual(bp.STUDIO_KIT.read_bytes(), bp.build_studio_kit(), 'studio.zip is stale')
        with zipfile.ZipFile(bp.STUDIO_KIT) as z:
            names = set(z.namelist())
            for name in ('usage.txt', 'svg/wordmark-dark.svg', 'svg/wordmark-light.svg', 'svg/mark.svg'):
                self.assertIn(name, names)
            for name, width in (('png/wordmark-dark.png', 2400), ('png/wordmark-light.png', 2400),
                                ('png/mark.png', 1024), ('png/mark-light.png', 1024)):
                data = z.read(name)
                self.assertEqual(struct.unpack('>I', data[16:20])[0], width, name)
                self.assertEqual(data[25], 6, f'{name} is not RGBA')
            usage = z.read('usage.txt').decode()
            self.assertIn('Never recolour or stretch', usage)
            self.assertIn('#101426', usage)

    def test_page_shows_each_kit_size(self):
        html = (ROOT / 'press/index.html').read_text(encoding='utf-8')
        for g in bp.games():
            self.assertIn(f"Download press kit (zip, {bp.size_label(bp.kit_path(g).read_bytes())})", html)
        self.assertIn(f"Download the logo kit (zip, {bp.size_label(bp.STUDIO_KIT.read_bytes())})", html)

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
