#!/usr/bin/env python3
"""Every indexable page has a full share card: og:image/title/description/url/type, twitter:card, and a real
1200x630 image. Pages that are not checked are listed here, each with its reason."""
from html.parser import HTMLParser
from pathlib import Path
import struct
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://aviisrgames.com/'
EXCLUDED_DIRS = {
    'go': 'campaign redirect pages',
    'mila': "Mila pages may only use Mila's own files",
    'pagetease': '18+ section',
    'beamwise': 'compatibility URL for the old RayVane name',
    'morning-route': 'compatibility URL, redirects to paper-route',
    'redline-2030': 'compatibility URL for the old Middle East 2030 name',
}
EXCLUDED_PAGES = {
    '404.html': 'noindex error page',
    'ninely/duel/index.html': 'noindex app-link landing page',
    'privacy/index.html': 'privacy page',
    'middle-east-2030/privacy/index.html': 'privacy page',
    'paper-route/privacy/index.html': 'privacy page',
    'baylight/privacy.html': 'privacy page',
    'ninely/privacy.html': 'privacy page',
    'rayvane/privacy.html': 'privacy page',
    'teahouse/privacy.html': 'privacy page',
    'mispar/privacy/index.html': 'privacy page',
    'mispar/support/index.html': 'help page opened from the app and the stores, not for sharing',
}
REQUIRED = ('og:title', 'og:description', 'og:url', 'og:type', 'og:image', 'twitter:card')


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.canonical = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta':
            key = a.get('property') or a.get('name')
            if key:
                self.meta.setdefault(key, []).append(a.get('content') or '')
        elif tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')


def head(rel):
    parser = Head()
    parser.feed((ROOT / rel).read_text(encoding='utf-8'))
    return parser


def tracked_pages():
    out = subprocess.run(['git', 'ls-files', '-z', '*.html'], cwd=ROOT, check=True, capture_output=True).stdout
    return [p for p in out.decode().split('\0') if p]


def indexable():
    return [p for p in tracked_pages()
            if p.split('/')[0] not in EXCLUDED_DIRS and p not in EXCLUDED_PAGES]


def jpeg_or_png_size(path):
    data = path.read_bytes()
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', data[16:24])
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack('>HH', data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError(f'{path}: no image size')


class ShareTags(unittest.TestCase):
    def test_every_indexable_page_has_a_full_card(self):
        problems = []
        for rel in indexable():
            page = head(rel)
            for key in REQUIRED:
                values = page.meta.get(key, [])
                if len(values) != 1 or not values[0].strip():
                    problems.append(f'{rel}: {key} x{len(values)}')
            url = page.meta.get('og:url', [''])[0]
            if url and url != page.canonical:
                problems.append(f'{rel}: og:url {url} != canonical {page.canonical}')
            for image in page.meta.get('og:image', []):
                file = ROOT / image[len(BASE):]
                if not image.startswith(BASE) or not file.is_file():
                    problems.append(f'{rel}: og:image {image} missing')
                elif jpeg_or_png_size(file) != (1200, 630):
                    problems.append(f'{rel}: og:image {image} is {jpeg_or_png_size(file)}')
        self.assertEqual(problems, [])

    def test_no_indexable_page_is_noindex_and_exclusions_exist(self):
        for rel in indexable():
            self.assertNotIn('noindex', ' '.join(head(rel).meta.get('robots', [])), rel)
        pages = tracked_pages()
        for rel in EXCLUDED_PAGES:
            self.assertIn(rel, pages)
        for folder in EXCLUDED_DIRS:
            self.assertTrue(any(p.startswith(folder + '/') for p in pages), folder)

    def test_each_note_has_its_own_small_image(self):
        images = {}
        for page in sorted((ROOT / 'notes').glob('*/index.html')):
            slug = page.parent.name
            image = head(str(page.relative_to(ROOT))).meta.get('og:image', [''])[0]
            self.assertEqual(image, f'{BASE}assets/og/note-{slug}.jpg')
            file = ROOT / image[len(BASE):]
            self.assertLess(file.stat().st_size, 150 * 1024, slug)
            images[slug] = file.read_bytes()
        self.assertEqual(len(set(images.values())), 6)


if __name__ == '__main__':
    unittest.main()
