#!/usr/bin/env python3
"""Saved daily progress and streak (ninely/play/daily-state.js) and its wiring on the play page."""

from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
HARNESS = Path(__file__).with_name('_daily_state_harness.mjs')
ZONES = ('UTC', 'Asia/Jerusalem', 'America/Santiago', 'Pacific/Kiritimati', 'America/Los_Angeles')
PAGE = (ROOT / 'ninely/play/index.html').read_text(encoding='utf-8')


def run(zone):
    env = dict(os.environ, TZ=zone, STATE_JS=str(ROOT / 'ninely/play/daily-state.js'))
    proc = subprocess.run(['node', str(HARNESS)], capture_output=True, text=True, env=env)
    if proc.returncode:
        raise AssertionError(proc.stderr)
    return json.loads(proc.stdout)


@unittest.skipUnless(shutil.which('node'), 'node is required for the storage harness')
class StreakLogicTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.results = {zone: run(zone) for zone in ZONES}

    def check(self, key, expected):
        for zone, out in self.results.items():
            self.assertEqual(out[key], expected, f'{key} in {zone}')

    def test_streak_grows_across_day_month_and_year_changes(self):
        self.check('consecutive', [[1, 1], [2, 2], [3, 3]])
        self.check('leap', [[1, 1], [2, 2], [3, 3]])

    def test_streak_across_dst_changes(self):
        self.check('dst', [[1, 1], [2, 2], [3, 3], [4, 4], [1, 4], [2, 4], [3, 4]])

    def test_skipped_day_restarts_and_keeps_best(self):
        self.check('skipped', [[1, 1], [2, 2], [1, 2], [2, 2]])
        self.check('shown', [4, 4, 0, 4])

    def test_same_day_counts_once(self):
        self.check('repeated', [[1, 1], [1, 1], [2, 2], [2, 2]])

    def test_clock_moved_back_does_not_inflate(self):
        self.check('back', [[1, 1], [1, 1], [1, 1], [1, 1], [1, 1], [2, 2]])

    def test_countdown_to_local_midnight(self):
        self.assertEqual(self.results['UTC']['countdown'], ['00:01:00', 0, 24, 24])
        # The day the clocks jump forward is 23 hours long (Israel 2027-03-26, US 2027-03-14).
        self.assertEqual(self.results['Asia/Jerusalem']['countdown'][2:], [23, 24])
        self.assertEqual(self.results['America/Los_Angeles']['countdown'][2:], [24, 23])

    def test_corrupted_or_blocked_storage_never_breaks(self):
        self.check('badDates', [None, None, None, None])
        self.check('corrupted', [True] * 6)
        self.check('blocked', [None, 1, True])
        self.check('quota', 1)

    def test_old_days_are_dropped_and_the_streak_kept(self):
        self.check('pruned', [[], '2026-12-04', None, 1, '2026-12-04'])

    def test_resume_keeps_only_todays_daily(self):
        out = self.results['UTC']
        saved, other_day, other_puzzle = out['resume']
        self.assertEqual((saved['secs'], saved['hints'], saved['solved'], saved['hinted']), (42, 1, False, [0]))
        self.assertIsNone(other_day)
        self.assertIsNone(other_puzzle)
        self.assertIsNone(out['givensChanged'])
        self.assertFalse(out['falseSolved'])
        self.assertEqual(out['kept'], ['2026-12-02', 100, True])
        self.assertEqual(out['keys'], ['ninely_daily'])
        self.assertEqual(out['cleared'], [])


class PlayPageWiringTests(unittest.TestCase):

    def test_old_day_is_pruned_on_load_and_at_midnight(self):
        self.assertIn('currentDateKey = getTodayKey();\n  store.prune(currentDateKey);', PAGE)
        self.assertIn('store.prune(nowKey);', PAGE)

    def test_page_loads_the_store_and_sends_nothing_new(self):
        self.assertIn('<script src="daily-state.js"></script>', PAGE)
        state = (ROOT / 'ninely/play/daily-state.js').read_text(encoding='utf-8')
        for word in ('fetch(', 'XMLHttpRequest', 'sendBeacon', 'aviisrCount', 'document.cookie'):
            self.assertNotIn(word, state, word)
        self.assertEqual(sorted(set(re.findall(r"aviisrCount\('([^']+)'", PAGE))),
                         ['play_complete/ninely', 'play_start/ninely'])

    def test_practice_boards_are_never_saved(self):
        self.assertIn('if (!dirty || !activeIsDaily) return null;', PAGE)

    def test_new_strings_exist_in_three_languages(self):
        for key in ('streakLine', 'nextIn', 'nextReady', 'share', 'copied', 'copyManual', 'clearData', 'clearConfirm', 'cleared'):
            self.assertEqual(len(re.findall(rf'\n      {key}: "', PAGE)), 3, key)

    def test_store_badges_stay_above_the_daily_result(self):
        card = PAGE[PAGE.index('id="win-box"'):PAGE.index('class="group-line"')]
        self.assertLess(card.index('class="stores"'), card.index('id="daily-result"'))


if __name__ == '__main__':
    unittest.main()
