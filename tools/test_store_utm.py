#!/usr/bin/env python3
"""Baylight Meta pilot: forward incoming UTMs onto store badges; count App Store clicks."""

from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
COUNT = (ROOT / 'assets/count.js').read_text(encoding='utf-8')
HARNESS = Path(__file__).with_name('_store_utm_harness.mjs')

PLAY_BASE = (
    'https://play.google.com/store/apps/details?id=com.aviisrgames.baylight'
    '&utm_source=aviisrgames&utm_medium=hub&utm_campaign=baylight-hub'
)
APPLE_BASE = 'https://apps.apple.com/app/id6826672657'
UTM = 'utm_source=meta&utm_medium=paid_social&utm_campaign=baylight_meta_pilot_001_il'


class StoreUtmStaticTests(unittest.TestCase):

    def test_count_js_no_longer_drops_app_store_clicks(self):
        self.assertNotIn(
            "if (a.href.indexOf('play.google.com/store/apps/details') === -1) return;",
            COUNT,
        )
        self.assertIn("id' + apple[1]", COUNT)
        self.assertIn('applyIncomingUtm', COUNT)
        self.assertIn("APPLE_PT = '129578315'", COUNT)
        self.assertIn("searchParams.set('ct', camp)", COUNT)
        self.assertIn("searchParams.set('mt', '8')", COUNT)
        self.assertIn("searchParams.set('referrer', refParts.join('&'))", COUNT)
        # Forwarding must run even when the counter is off or DNT/GPC is set.
        apply_at = COUNT.index('applyIncomingUtm();')
        dnt_at = COUNT.index("navigator.doNotTrack === '1'")
        self.assertLess(apply_at, dnt_at)
        self.assertIn(r"/^\/(mila|mispar)(\/|$)/.test(location.pathname)", COUNT)
        self.assertIn("'6827490842'", COUNT)
        # Existing Play no-campaign event shape is preserved.
        self.assertIn("store_click/' + id + location.pathname", COUNT)

    def test_baylight_hub_offers_hebrew_and_keeps_tracking_hooks(self):
        text = (ROOT / 'baylight/index.html').read_text(encoding='utf-8')
        self.assertIn("supported: ['en', 'he']", text)
        self.assertEqual(len(re.findall(r'class="play-badge"', text)), 1)
        self.assertEqual(len(re.findall(r'class="appstore-badge"', text)), 1)
        self.assertIn('/assets/count.js', text)


@unittest.skipUnless(shutil.which('node'), 'node is required for the DOM harness')
class StoreUtmBehaviorTests(unittest.TestCase):

    def _run(self, case):
        env = os.environ.copy()
        env['STORE_UTM_CASE'] = json.dumps(case)
        env['STORE_UTM_COUNT_JS'] = str(ROOT / 'assets/count.js')
        proc = subprocess.run(
            ['node', str(HARNESS)],
            capture_output=True, text=True, env=env, check=False,
        )
        if proc.returncode != 0:
            self.fail(proc.stderr or proc.stdout or f'harness exit {proc.returncode}')
        return json.loads(proc.stdout)

    def test_no_utm_leaves_badge_hrefs_unchanged_and_counts_both_stores(self):
        out = self._run({
            'search': '',
            'pathname': '/baylight/',
            'playHref': PLAY_BASE,
            'appleHref': APPLE_BASE,
        })
        self.assertEqual(out['playHref'], PLAY_BASE)
        self.assertEqual(out['appleHref'], APPLE_BASE)
        self.assertEqual(out['playEvent'], 'store_click/com.aviisrgames.baylight/baylight/')
        self.assertEqual(out['appleEvent'], 'store_click/id6826672657/baylight/')

    def test_incoming_utm_rewrites_play_referrer_and_app_store_ct(self):
        out = self._run({
            'search': '?' + UTM,
            'pathname': '/baylight/',
            'playHref': PLAY_BASE,
            'appleHref': APPLE_BASE,
        })
        play = out['playHref']
        self.assertIn('id=com.aviisrgames.baylight', play)
        self.assertIn('utm_source=meta', play)
        self.assertIn('utm_medium=paid_social', play)
        self.assertIn('utm_campaign=baylight_meta_pilot_001_il', play)
        self.assertNotIn('utm_source=aviisrgames', play)
        self.assertNotIn('utm_campaign=baylight-hub', play)
        self.assertIn('referrer=utm_source%3Dmeta%26utm_medium%3Dpaid_social%26utm_campaign%3Dbaylight_meta_pilot_001_il', play)
        apple = out['appleHref']
        self.assertTrue(apple.startswith('https://apps.apple.com/app/id6826672657?'))
        self.assertIn('pt=129578315', apple)
        self.assertIn('ct=baylight_meta_pilot_001_il', apple)
        self.assertIn('mt=8', apple)
        self.assertEqual(
            out['playEvent'],
            'store_click/com.aviisrgames.baylight/baylight/baylight_meta_pilot_001_il',
        )
        self.assertEqual(
            out['appleEvent'],
            'store_click/id6826672657/baylight/baylight_meta_pilot_001_il',
        )

    def test_unsafe_utm_does_not_rewrite_or_append(self):
        out = self._run({
            'search': '?utm_source=meta&utm_medium=paid_social&utm_campaign=../../evil',
            'pathname': '/baylight/',
            'playHref': PLAY_BASE,
            'appleHref': APPLE_BASE,
        })
        self.assertEqual(out['playHref'], PLAY_BASE)
        self.assertEqual(out['appleHref'], APPLE_BASE)
        self.assertEqual(out['playEvent'], 'store_click/com.aviisrgames.baylight/baylight/')
        self.assertEqual(out['appleEvent'], 'store_click/id6826672657/baylight/')

    def test_mila_badges_are_not_rewritten_or_counted(self):
        out = self._run({
            'search': '?' + UTM,
            'pathname': '/baylight/',
            'playHref': 'https://play.google.com/store/apps/details?id=com.aviisr.mila',
            'appleHref': 'https://apps.apple.com/app/id6827490842',
        })
        self.assertEqual(out['playHref'], 'https://play.google.com/store/apps/details?id=com.aviisr.mila')
        self.assertEqual(out['appleHref'], 'https://apps.apple.com/app/id6827490842')
        self.assertIsNone(out['playEvent'])
        self.assertIsNone(out['appleEvent'])

    def test_dnt_still_forwards_utm_but_sends_no_events(self):
        out = self._run({
            'search': '?' + UTM,
            'pathname': '/baylight/',
            'playHref': PLAY_BASE,
            'appleHref': APPLE_BASE,
            'dnt': '1',
        })
        self.assertIn('utm_campaign=baylight_meta_pilot_001_il', out['playHref'])
        self.assertIn('pt=129578315', out['appleHref'])
        self.assertIsNone(out['playEvent'])
        self.assertIsNone(out['appleEvent'])
        self.assertEqual(out['pixelCount'], 0)


if __name__ == '__main__':
    unittest.main()
