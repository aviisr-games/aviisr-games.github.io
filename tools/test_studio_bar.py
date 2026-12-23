#!/usr/bin/env python3
"""The shared studio bar on the Ninely playables, strategy hub and guides."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
PAGES = ['ninely/play/index.html', 'ninely/duel/index.html', 'ninely/strategy/index.html'] + sorted(
    str(p.relative_to(ROOT)) for p in (ROOT / 'ninely/strategy').glob('*/index.html'))


class StudioBarTests(unittest.TestCase):

    def test_every_ninely_tool_page_has_one_bar(self):
        self.assertEqual(len(PAGES), 15)
        for rel in PAGES:
            html = (ROOT / rel).read_text(encoding='utf-8')
            self.assertEqual(html.count('<header class="studiobar">'), 1, rel)
            self.assertEqual(html.count('href="/assets/studiobar.css"'), 1, rel)
            self.assertEqual(html.count('<nav class="lang"'), 1, rel)
            bar = re.search(r'<header class="studiobar">(.*?)</header>\n<main id="main">', html, re.S)
            self.assertIsNotNone(bar, rel)
            self.assertLess(html.index('class="skip-link"'), bar.start(), rel)
            self.assertIn('<a class="sb-studio" href="/" aria-label="aviisr games">'
                          '<img src="/assets/logo/wordmark-dark.svg" alt="" width="128" height="36"></a>', bar[1], rel)
            self.assertIn('<a class="sb-game" href="/ninely/">'
                          '<img src="/assets/icons/ninely.webp" alt="" width="32" height="32"><span>Ninely</span></a>', bar[1], rel)

    def test_bar_targets_are_at_least_44px(self):
        css = (ROOT / 'assets/studiobar.css').read_text(encoding='utf-8')
        for rule in ('.studiobar .sb-studio,.studiobar .sb-game', '.studiobar nav.lang a', '.studiobar nav.lang .lang-switcher'):
            body = re.search(re.escape(rule) + r'\{([^}]*)\}', css)[1]
            self.assertIn('min-height:44px', body, rule)
            self.assertIn('min-width:44px', body, rule)

    def test_play_heading_and_date_label_are_localized(self):
        html = (ROOT / 'ninely/play/index.html').read_text(encoding='utf-8')
        self.assertIn('<h1 data-i18n="title">Ninely: Daily Web Sudoku</h1>', html)
        for title in ('Ninely: Daily Web Sudoku', 'Ninely: סודוקו יומי בדפדפן', 'Ninely: سودوكو يومي على الويب'):
            self.assertEqual(html.count(f'title: "{title}"'), 1, title)
        self.assertIn('refreshBoardA11y();\n      renderDateLabel();\n      renderResult();\n', html)
        for word in ('Daily Puzzle', 'החידה היומית', 'لغز اليوم'):
            self.assertIn(f"daily: '{word}'", html)


if __name__ == '__main__':
    unittest.main()
