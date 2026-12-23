"""The Morning Paper Route "What's New 2.0.2" block is built only when its switch is on."""
import re
import unittest
from unittest import mock

import build_site
import tier1_localize

REL = 'paper-route/index.html'


def pages(on):
    reg = build_site.load_registry()
    with mock.patch.object(build_site, 'MPR_WHATS_NEW', on):
        out = tier1_localize.targets(dict(build_site.TARGETS), reg)
    return {path: html for path, html in out if path == REL or path.endswith('/' + REL)}


class WhatsNewSwitchTest(unittest.TestCase):
    def test_off_leaves_no_trace_on_any_language(self):
        built = pages(False)
        self.assertEqual(len(built), 14)
        headings = [re.search(r'class="about whats-new">\s*<h2[^>]*>(.*?)</h2>', p, re.S).group(1)
                    for p in pages(True).values()]
        for path, html in built.items():
            self.assertNotIn('whats-new', html, path)
            for heading in headings:
                self.assertNotIn(heading, html, path)

    def test_on_shows_a_localized_block_on_every_language(self):
        built = pages(True)
        self.assertEqual(len(built), 14)
        blocks = set()
        for path, html in built.items():
            self.assertEqual(html.count('class="about whats-new"'), 1, path)
            blocks.add(html.split('class="about whats-new">', 1)[1].split('</div>', 1)[0])
        self.assertEqual(len(blocks), 14)
        for block in blocks:
            self.assertIn('2.0.2', block)
            self.assertNotIn('2.0.1', block)


if __name__ == '__main__':
    unittest.main()
