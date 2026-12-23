#!/usr/bin/env python3
"""Phase 2: campaign forwarding, store text links, win-card focus and end-of-page store links."""

from pathlib import Path
import json
import os
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
HARNESS = Path(__file__).with_name('_forward_harness.mjs')

SEARCH = '?utm_source=meta&utm_medium=paid_social&utm_campaign=pilot_001'
TAGS = 'utm_source=meta&utm_medium=paid_social&utm_campaign=pilot_001'
PLAY = ('https://play.google.com/store/apps/details?id=com.aviisrgames.ninely'
        '&utm_source=aviisrgames&utm_medium=guide&utm_campaign=ninely-guide')
APPLE = 'https://apps.apple.com/app/id6824055538?pt=129578315&ct=ninely-guide&mt=8'

# href on /ninely/play/ -> href after forwarding
FORWARDED = {
    '../': '/ninely/?' + TAGS,
    '../strategy/x-wing/': '/ninely/strategy/x-wing/?' + TAGS,
    '/baylight/dock/': '/baylight/dock/?' + TAGS,
    '../../middle-east-2030/guide/#path-AAA': '/middle-east-2030/guide/?' + TAGS + '#path-AAA',
    '/ninely/duel/?s=1': '/ninely/duel/?s=1&' + TAGS,
    'https://aviisrgames.com/notes/': '/notes/?' + TAGS,
    '/about/index.html': '/about/index.html?' + TAGS,
}
UNTOUCHED = [
    '#main', '/mila/', '../../mila/worksheets/', '/pagetease/about/', '/privacy/', '/he/privacy/',
    '../privacy.html', '/support/', '/support.html', 'mailto:aviisr@aviisrgames.com', 'ninely://duel?s=1',
    '/app-ads.txt', '/press/kit.zip', '/assets/screens/a.webp', '/ninely/?utm_campaign=own',
    'https://www.facebook.com/groups/learnsudokutechniques', 'https://example.com/ninely/',
]


@unittest.skipUnless(shutil.which('node'), 'node is required for the DOM harness')
class CampaignForwardingTests(unittest.TestCase):

    def run_case(self, case):
        env = dict(os.environ, FORWARD_CASE=json.dumps(case), COUNT_JS=str(ROOT / 'assets/count.js'))
        proc = subprocess.run(['node', str(HARNESS)], capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def case(self, hrefs, search=SEARCH, **extra):
        return self.run_case(dict({'pathname': '/ninely/play/', 'search': search,
                                  'links': [{'href': h} for h in hrefs]}, **extra))

    def test_same_origin_page_links_carry_the_campaign(self):
        self.assertEqual(self.case(list(FORWARDED))['hrefs'], list(FORWARDED.values()))

    def test_excluded_links_are_untouched(self):
        self.assertEqual(self.case(UNTOUCHED)['hrefs'], UNTOUCHED)

    def test_downloads_and_no_count_links_are_untouched(self):
        out = self.run_case({'pathname': '/', 'search': SEARCH, 'links': [
            {'href': '/press/', 'attrs': {'download': ''}}, {'href': '/notes/', 'attrs': {'data-no-count': ''}}]})
        self.assertEqual(out['hrefs'], ['/press/', '/notes/'])

    def test_without_a_valid_campaign_nothing_changes(self):
        for search in ('', '?utm_source=meta', '?utm_campaign=../../evil'):
            out = self.case(list(FORWARDED), search=search, lateLinks=[{'href': '/notes/'}])
            self.assertEqual(out['hrefs'], list(FORWARDED), search)
            self.assertEqual(out['late'], ['/notes/'], search)

    def test_links_added_by_a_page_script_are_forwarded_on_click(self):
        out = self.case([], lateLinks=[{'href': '../guide/#path-ABA'}])
        self.assertEqual(out['late'], ['/ninely/guide/?' + TAGS + '#path-ABA'])

    def test_forwarding_runs_with_do_not_track_and_counts_nothing(self):
        out = self.case(['../'], dnt='1', click=[0])
        self.assertEqual(out['hrefs'], ['/ninely/?' + TAGS])
        self.assertEqual(out['events'], [])

    def test_store_text_and_guide_links_get_the_campaign(self):
        out = self.run_case({'pathname': '/baylight/tips/', 'search': SEARCH, 'links': [
            {'href': PLAY, 'attrs': {'class': 'store-link'}},
            {'href': APPLE, 'attrs': {'class': 'store-link'}},
            {'href': PLAY, 'guide': True}]})
        play = ('https://play.google.com/store/apps/details?id=com.aviisrgames.ninely&' + TAGS
                + '&referrer=utm_source%3Dmeta%26utm_medium%3Dpaid_social%26utm_campaign%3Dpilot_001')
        self.assertEqual(out['hrefs'], [play, APPLE.replace('ct=ninely-guide', 'ct=pilot_001'), play])

    def test_store_text_links_are_counted_once_under_the_same_names(self):
        for slot in ('mid', 'end', 'card'):
            out = self.run_case({'pathname': '/baylight/tips/', 'search': '', 'links': [
                {'href': PLAY, 'attrs': {'class': 'store-link', 'data-slot': slot}},
                {'href': APPLE, 'attrs': {'class': 'store-link', 'data-slot': slot}}], 'click': [0, 0, 1]})
            self.assertEqual(out['events'], [
                'store_click/com.aviisrgames.ninely/baylight/tips/',
                'store_pos/ninely/baylight-tips/' + slot,
                'store_click/id6824055538/baylight/tips/'], slot)


if __name__ == '__main__':
    unittest.main()
