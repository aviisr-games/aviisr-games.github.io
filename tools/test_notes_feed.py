#!/usr/bin/env python3
"""notes/feed.xml: valid RSS 2.0, matches the notes index and each note's own publication date."""
from datetime import date
from email.utils import parsedate_to_datetime
from pathlib import Path
import html
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_site  # noqa: E402
import pages_manifest  # noqa: E402
import tier1_localize  # noqa: E402

BASE = 'https://aviisrgames.com'
FEED = BASE + '/notes/feed.xml'


class NotesFeed(unittest.TestCase):
    def setUp(self):
        self.root = ET.parse(ROOT / 'notes/feed.xml').getroot()
        self.items = self.root.findall('./channel/item')

    def test_is_rss_2_and_current(self):
        self.assertEqual((self.root.tag, self.root.get('version')), ('rss', '2.0'))
        for tag in ('title', 'link', 'description'):
            self.assertTrue(self.root.findtext('channel/' + tag))
        self.assertEqual((ROOT / 'notes/feed.xml').read_text(encoding='utf-8'), build_site.render_feed())

    def test_items_match_the_index_in_order(self):
        index = (ROOT / 'notes/index.html').read_text(encoding='utf-8')
        listed = re.findall(r'<li><a href="\./([\w-]+)/"><b>(.*?)</b></a>', index)
        self.assertEqual([(i.findtext('link'), i.findtext('title')) for i in self.items],
                         [(f'{BASE}/notes/{slug}/', html.unescape(title)) for slug, title in listed])
        folders = {p.parent.name for p in (ROOT / 'notes').glob('*/index.html')}
        self.assertEqual({slug for slug, _ in listed}, folders)

    def test_dates_are_the_published_dates(self):
        for item in self.items:
            link = item.findtext('link')
            page = (ROOT / link[len(BASE) + 1:] / 'index.html').read_text(encoding='utf-8')
            published = re.search(r'<time datetime="([\d-]+)">', page).group(1)
            self.assertEqual(parsedate_to_datetime(item.findtext('pubDate')).date(), date.fromisoformat(published))
            self.assertEqual(item.findtext('guid'), link)

    def test_every_notes_page_links_the_feed(self):
        indexes = ['notes/index.html'] + [f'{lang}/notes/index.html' for lang in tier1_localize.LANGS]
        for rel in indexes:
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertEqual(text.count(f'type="application/rss+xml" title="aviisr games RSS" href="{FEED}"'), 1, rel)
            self.assertIn('>RSS</a>', text, rel)
        for page in (ROOT / 'notes').glob('*/index.html'):
            self.assertIn(f'href="{FEED}"', page.read_text(encoding='utf-8'), str(page))

    def test_feed_is_published(self):
        self.assertIn(Path('notes/feed.xml'), pages_manifest.published_files(pages_manifest.tracked_files()))


if __name__ == '__main__':
    unittest.main()
