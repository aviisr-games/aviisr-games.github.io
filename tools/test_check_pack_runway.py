import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import check_pack_runway as check


class PackRunwayTests(unittest.TestCase):
    today = date(2026, 12, 12)

    def runway_for(self, offsets):
        days = {(self.today + timedelta(days=offset)).isoformat(): {} for offset in offsets}
        with tempfile.TemporaryDirectory() as directory:
            pack = Path(directory) / 'daily-pack.json'
            pack.write_text(json.dumps({'days': days}), encoding='utf-8')
            with patch.object(check, 'PACK', pack):
                return check.runway(self.today)

    def test_contiguous_runway_allows_historical_gaps(self):
        last = self.today + timedelta(days=40)
        self.assertEqual(self.runway_for([-7, -3, *range(41)]), (last, 40))

    def test_missing_today_fails_even_with_a_long_runway(self):
        with self.assertRaisesRegex(ValueError, '2026-12-12'):
            self.runway_for([-1, *range(1, 41)])

    def test_missing_future_day_fails_even_with_a_long_runway(self):
        with self.assertRaisesRegex(ValueError, '2026-12-14'):
            self.runway_for([0, 1, *range(3, 41)])

    def test_expired_pack_reports_negative_runway(self):
        self.assertEqual(self.runway_for([-2, -1]), (self.today - timedelta(days=1), -1))

    def test_empty_pack_fails(self):
        with self.assertRaisesRegex(ValueError, 'no dated puzzles'):
            self.runway_for([])
