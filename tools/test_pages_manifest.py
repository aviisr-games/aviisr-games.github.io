#!/usr/bin/env python3
"""The Pages artifact publishes the website and nothing else."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pages_manifest as pm  # noqa: E402

FILES = pm.tracked_files()
PUBLISHED = {str(p) for p in pm.published_files(FILES)}


class PagesManifestTests(unittest.TestCase):

    def test_every_top_level_entry_is_classified(self):
        self.assertEqual(pm.unclassified(FILES), [])
        self.assertEqual(pm.PUBLISHED & pm.INTERNAL, set())

    def test_internal_files_are_not_published(self):
        for path in PUBLISHED:
            top = Path(path).parts[0]
            self.assertNotIn(top, pm.INTERNAL, path)
            self.assertFalse(path.endswith(('.md', '.py')), path)
        for secret_ish in ('CLAUDE.md', 'AGENTS.md', '.agent/HANDOFF.md', '.claude/settings.json',
                           'tools/build_site.py', 'site/games.json'):
            self.assertNotIn(secret_ish, PUBLISHED)

    def test_every_page_and_root_file_is_published(self):
        tracked_pages = {str(f) for f in FILES if f.suffix == '.html' and f.parts[0] not in pm.INTERNAL}
        self.assertEqual(tracked_pages - PUBLISHED, set())
        for must in ('index.html', '404.html', 'CNAME', 'robots.txt', 'sitemap.xml', 'ads.txt', 'app-ads.txt',
                     'favicon.ico', 'favicon.svg', 'apple-touch-icon.png', 'style.css',
                     '.well-known/apple-app-site-association', '.well-known/assetlinks.json',
                     '.well-known/security.txt', 'beamwise/index.html', 'beamwise/privacy.html',
                     'pagetease/privacy.html', 'pagetease/config/v1/config.json',
                     'pagetease/config/v1/config.json.sig', 'assets/i18n.js', 'assets/logo/OFL-Inter.txt'):
            self.assertIn(must, PUBLISHED)

    def test_every_sitemap_url_maps_to_a_published_file(self):
        import re
        sitemap = (pm.ROOT / 'sitemap.xml').read_text(encoding='utf-8')
        for url in re.findall(r'<loc>https://aviisrgames\.com/([^<]*)</loc>', sitemap):
            target = url + 'index.html' if (url == '' or url.endswith('/')) else url
            self.assertIn(target, PUBLISHED, url)

    def test_workflow_publishes_hidden_well_known_folder(self):
        wf = (pm.ROOT / '.github/workflows/pages.yml').read_text(encoding='utf-8')
        self.assertIn('python3 tools/pages_manifest.py --out _site', wf)
        self.assertIn('include-hidden-files: true', wf)


if __name__ == '__main__':
    unittest.main()
