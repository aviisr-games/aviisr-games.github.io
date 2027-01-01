#!/usr/bin/env python3
"""Duel honesty, accessibility statement parity, store badge position events, localized card clicks,
and the phone layout of the dock belt and the guide steppers."""

from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
HARNESS = Path(__file__).with_name('_count_events_harness.mjs')

PLAY = 'https://play.google.com/store/apps/details?id=com.aviisrgames.ninely&utm_source=aviisrgames'
APPLE = 'https://apps.apple.com/app/id6824055538'


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


class DuelHonestyTests(unittest.TestCase):

    def test_the_friend_is_compared_only_on_the_same_board(self):
        """A practice board, a link without a time, or a solve with hints never says who won."""
        duel = read('ninely/duel/index.html')
        self.assertIn('if (!isDuel || !hasFriendTime) return text;', duel)
        self.assertIn('if (hintsUsed) return', duel)

    def test_the_browser_builds_the_boards_of_the_app(self):
        """tools/duel_boards.json: boards made by the app's own C# generator for the same links."""
        script = """
const fs = require('fs'); global.self = global; require('./ninely/duel/engine.js');
const pool = fs.readFileSync('ninely/duel/master-pool.txt', 'utf8');
for (const c of JSON.parse(fs.readFileSync('tools/duel_boards.json'))) {
  const b = c.d < 4 ? ninelyBoard(c.s, c.d) : ninelyMasterBoard(pool, c.s, c.p);
  if (!b || b.givens !== c.givens || b.solution !== c.solution) { console.log('different board', c.s, c.d); process.exitCode = 1; }
}"""
        run = subprocess.run(['node', '-e', script], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual((run.returncode, run.stdout), (0, ''), run.stderr[-400:])

    def test_the_board_version_stays_in_every_link(self):
        duel = read('ninely/duel/index.html')
        self.assertEqual(duel.count("+ '&t=' + encodeURIComponent(t)"), duel.count("(p ? '&p=' + p : '')"))

    def test_every_language_has_the_script_built_lines(self):
        duel = read('ninely/duel/index.html')
        for lang in ('en', 'he', 'ar'):
            block = re.search(r'\n    ' + lang + r': \{(.*?)\n    \}', duel, re.S).group(1)
            for key in ('sub', 'duelNote', 'browserPractice', 'boardInfo', 'friendTime', 'diffs',
                        'winResult', 'winFaster', 'winSlower', 'winTie', 'winHints', 'practiceSub',
                        'practiceLabel', 'loading', 'newerLink', 'hintText'):
                self.assertRegex(block, r'\n      ' + key + ':', lang + ' ' + key)

    def test_static_english_matches_the_dictionary(self):
        duel = read('ninely/duel/index.html')
        block = re.search(r'\n    en: \{(.*?)\n    \}', duel, re.S).group(1)
        for key in ('sub', 'duelNote', 'browserPractice'):
            value = re.search(r'\n      ' + key + r': "([^"]*)"', block).group(1)
            self.assertIn('data-i18n="%s">%s<' % (key, value), duel, key)

    def test_app_and_store_links_come_before_the_practice_board(self):
        duel = read('ninely/duel/index.html')
        board = duel.index('id="board"')
        for marker in ('id="open"', 'play.google.com/store', 'class="appstore-badge"'):
            self.assertLess(duel.index(marker), board, marker)


class AccessibilityStatementTests(unittest.TestCase):

    def test_hebrew_has_the_same_sections_as_english(self):
        text = read('accessibility/index.html')
        en = re.search(r'<section id="en".*?</section>', text, re.S).group(0)
        he = re.search(r'<section id="he".*?</section>', text, re.S).group(0)
        for tag in ('<h2>', '<li>', 'class="card"'):
            self.assertEqual(en.count(tag), he.count(tag), tag)
        self.assertIn('December 23, 2026', en)
        self.assertIn('23 בדצמבר 2026', he)


class LayoutTests(unittest.TestCase):

    def test_dock_belt_does_not_scroll_its_front_parcel_away(self):
        css = re.search(r'\.belt-queue \{(.*?)\}', read('baylight/dock/index.html'), re.S).group(1)
        self.assertIn('flex-wrap: wrap', css)
        self.assertNotIn('overflow', css)

    def test_every_stepper_announces_its_step_and_keeps_labels_on_one_line(self):
        pages = [p for p in (ROOT / 'ninely/strategy').glob('*/index.html')
                 if 'id="step-text"' in p.read_text(encoding='utf-8')]
        self.assertEqual(len(pages), 10)
        for p in pages:
            text = p.read_text(encoding='utf-8')
            self.assertIn('id="step-text" class="step-indicator" aria-live="polite"', text, p)
            self.assertIn('href="../strategy.css"', text, p)
        css = re.search(r'\n\.step-btn \{(.*?)\n\}', read('ninely/strategy/strategy.css'), re.S).group(1)
        for rule in ('white-space: nowrap', 'min-height: 44px', 'min-width: 44px'):
            self.assertIn(rule, css)


@unittest.skipUnless(shutil.which('node'), 'node is required')
class CounterEventTests(unittest.TestCase):

    def run_clicks(self, pathname, clicks, **extra):
        env = dict(os.environ, COUNT_JS=str(ROOT / 'assets/count.js'),
                   COUNT_CASE=json.dumps(dict(extra, pathname=pathname, clicks=clicks)))
        out = subprocess.run(['node', str(HARNESS)], env=env, capture_output=True, text=True, check=True)
        return json.loads(out.stdout)

    def test_each_badge_position_is_counted_once_and_store_click_is_unchanged(self):
        events = self.run_clicks('/ninely/play/', [
            {'href': PLAY, 'ancestors': [{'id': 'win-box', 'class': 'win-card'}]},
            {'href': PLAY, 'ancestors': [{'class': 'store-links'}]},
            {'href': PLAY, 'ancestors': [{'class': 'store-links'}]},
        ])
        # store_click keeps its name and stays once per page; each position adds one store_pos.
        self.assertEqual(events, [
            'store_click/com.aviisrgames.ninely/ninely/play/',
            'store_pos/ninely/ninely-play/playable-win',
            'store_pos/ninely/ninely-play/end',
        ])

    def test_slot_rules(self):
        cases = [
            ([{'class': 'mast me'}, {'class': 'acts'}], {}, 'hero'),
            ([{'id': 'end-card', 'class': 'store-banner'}], {}, 'playable-win'),
            ([{'class': 'practice-cta'}], {}, 'end'),
            ([{'class': 'game-card'}, {'class': 'acts'}], {}, 'other'),
            ([{'class': 'store-links', 'data-slot': 'hero'}], {}, 'hero'),
            ([{'class': 'mast'}], {'data-slot': 'anything else'}, 'other'),
        ]
        for ancestors, attrs, slot in cases:
            events = self.run_clicks('/', [{'href': PLAY, 'ancestors': ancestors, 'attrs': attrs}])
            self.assertEqual(events[1], 'store_pos/ninely/home/' + slot, ancestors)

    def test_app_store_clicks_get_no_position_event(self):
        events = self.run_clicks('/ninely/', [{'href': APPLE, 'ancestors': [{'class': 'mast'}]}])
        self.assertEqual(events, ['store_click/id6824055538/ninely/'])

    def test_card_clicks_keep_english_names_and_add_the_language(self):
        self.assertEqual(self.run_clicks('/', [{'href': 'ninely/play/'}]), ['card_click/ninely/play'])
        self.assertEqual(self.run_clicks('/index.html', [{'href': '/baylight/'}]), ['card_click/baylight/hub'])
        self.assertEqual(
            self.run_clicks('/he/', [{'href': '/he/ninely/'}, {'href': '/middle-east-2030/he/'},
                                     {'href': '/baylight/dock/'}, {'href': '/mila/'}]),
            ['card_click/ninely/hub/he', 'card_click/me2030/hub/he', 'card_click/baylight/play/he'])
        self.assertEqual(self.run_clicks('/zh-cn/', [{'href': '/zh-cn/paper-route/'}]),
                         ['card_click/paper-route/hub/zh-cn'])
        self.assertEqual(self.run_clicks('/he/ninely/', [{'href': '/he/baylight/'}]), [])

    def test_every_homepage_language_folder_is_listed(self):
        js = read('assets/count.js')
        listed = set(re.search(r"var HOME_LANGS = '\(([^)]*)\)'", js).group(1).split('|'))
        folders = {p.parent.name for p in ROOT.glob('*/index.html')
                   if (p.parent / 'baylight/index.html').exists()}
        self.assertEqual(folders - listed, set())
        self.assertGreaterEqual(len(folders), 18)

    def test_privacy_signals_and_mila_send_nothing(self):
        click = [{'href': PLAY, 'ancestors': [{'class': 'mast'}]}]
        self.assertEqual(self.run_clicks('/ninely/', click, dnt='1'), [])
        self.assertEqual(self.run_clicks('/ninely/', click, gpc=True), [])
        self.assertEqual(self.run_clicks('/mila/', click), [])
        self.assertEqual(self.run_clicks('/', [{'href': PLAY.replace('com.aviisrgames.ninely', 'com.aviisr.mila')}]), [])


if __name__ == '__main__':
    unittest.main()
