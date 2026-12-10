#!/usr/bin/env python3
"""Baylight flags.json: guard the legacy update keys (council 2026-12-09).

Shipped Baylight binaries up to 1.4.x read their own version code as the last part of the version name
(1.4.4 -> 4, AppVersion.Code), while store builds are numbered 170+. If min_version_code or latest_version_code
ever becomes non-zero, every 1.4.x player gets a hard update block they cannot dismiss. These two keys stay 0
forever. Builds from 1.5.0 read the new string keys instead (latest_version_ios / _android, min_version_ios /
_android): each must be empty or a dotted version such as 1.5.1.
"""

from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
FLAGS = json.loads((ROOT / 'baylight/flags.json').read_text(encoding='utf-8'))
VERSION = re.compile(r'^\d+(\.\d+){1,3}$')
KILL_KEYS = ('rush_enabled', 'specials_enabled', 'delight_enabled', 'gifts_enabled',
             'bay_goals_enabled', 'cat_cues_enabled', 'starter_pack_enabled')
NEW_KEYS = ('latest_version_ios', 'latest_version_android', 'min_version_ios', 'min_version_android')


class BaylightFlagsTests(unittest.TestCase):

    def test_legacy_update_keys_stay_zero(self):
        self.assertEqual(FLAGS.get('min_version_code', 0), 0, 'min_version_code > 0 hard-blocks every 1.4.x player')
        self.assertEqual(FLAGS.get('latest_version_code', 0), 0, 'latest_version_code > 7 hard-blocks every 1.4.x player')

    def test_legacy_force_if_behind_unchanged(self):
        # 1.4.x treats a missing or 0 value as 3; anything else changes when old builds hard-block.
        self.assertIn(FLAGS.get('force_if_behind', 3), (0, 3))

    def test_new_version_keys_are_empty_or_versions(self):
        for key in NEW_KEYS:
            value = FLAGS.get(key, '')
            self.assertIsInstance(value, str, key)
            self.assertTrue(value == '' or VERSION.match(value), f'{key}={value!r} is not a version')

    def test_update_note_is_a_built_in_id(self):
        # The app shows only lines baked into the binary; the server picks one by id and never sends text.
        self.assertIn(FLAGS.get('update_note', ''), ('', 'new_bays', 'new_features', 'daily', 'smoother'))

    def test_leaderboard_switch_can_only_hide(self):
        # Hide-only kill switch (App Review 2.5.19): missing means on; only false is meaningful.
        self.assertIn(FLAGS.get('leaderboard_enabled', True), (True, False))

    def test_kill_switches_default_on(self):
        # Hide-only kill switches: they ship on, and only false would hide a feature.
        for key in KILL_KEYS:
            self.assertIs(FLAGS.get(key, True), True, f'{key} must ship on; it can only hide a feature')

    def test_backoff_days_in_range(self):
        days = FLAGS.get('update_prompt_backoff_days', 3)
        self.assertIsInstance(days, int)
        self.assertTrue(0 <= days <= 30)


if __name__ == '__main__':
    unittest.main()
