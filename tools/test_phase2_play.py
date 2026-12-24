#!/usr/bin/env python3
"""Phase 2: campaign forwarding, store text links, win-card focus and end-of-page store links."""

from pathlib import Path
import json
import os
import re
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
    '../strategy/': '/ninely/strategy/?' + TAGS,
    '/baylight/dock/': '/baylight/dock/?' + TAGS,
    '../../middle-east-2030/briefing/#path-AAA': '/middle-east-2030/briefing/?' + TAGS + '#path-AAA',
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

    def test_nothing_is_forwarded_to_a_page_with_ads(self):
        hrefs = ['/ninely/strategy/x-wing/', '../strategy/how-to-solve-sudoku/', '/ninely/strategy/glossary/index.html',
                 '/middle-east-2030/guide/#path-AAA', '/middle-east-2030/guide']
        out = self.case(hrefs, lateLinks=[{'href': '/middle-east-2030/guide/'}])
        self.assertEqual(out['hrefs'], hrefs)
        self.assertEqual(out['late'], ['/middle-east-2030/guide/'])

    def test_nothing_is_forwarded_from_a_page_with_ads(self):
        for pathname in ('/ninely/strategy/x-wing/', '/middle-east-2030/guide/'):
            out = self.run_case({'pathname': pathname, 'search': SEARCH, 'links': [{'href': '/notes/'}],
                                 'lateLinks': [{'href': '/baylight/'}], 'click': [0]})
            self.assertEqual((out['hrefs'], out['late']), (['/notes/'], ['/baylight/']), pathname)

    def test_the_ad_page_list_matches_the_pages_that_load_ads(self):
        source = read('assets/count.js')
        pattern = re.search(r'var AD_PAGE_RE = /(.*?)/;\n', source).group(1).replace('\\/', '/')
        for page in ROOT.rglob('*.html'):
            rel = page.relative_to(ROOT).as_posix()
            if rel.startswith('.'):
                continue
            path = '/' + rel[:-len('index.html')] if rel.endswith('index.html') else '/' + rel
            loads_ads = 'assets/ads.js' in page.read_text(encoding='utf-8')
            self.assertEqual(bool(re.match(pattern, path)), loads_ads, rel)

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
        out = self.case([], lateLinks=[{'href': '../duel/#path-ABA'}])
        self.assertEqual(out['late'], ['/ninely/duel/?' + TAGS + '#path-ABA'])

    def test_forwarding_runs_with_do_not_track_and_counts_nothing(self):
        out = self.case(['../'], dnt='1', click=[0])
        self.assertEqual(out['hrefs'], ['/ninely/?' + TAGS])
        self.assertEqual(out['events'], [])

    def test_store_text_and_guide_links_get_the_campaign(self):
        out = self.run_case({'pathname': '/baylight/tips/', 'search': SEARCH, 'links': [
            {'href': PLAY, 'attrs': {'class': 'store-link'}},
            {'href': APPLE, 'attrs': {'class': 'store-link'}},
            {'href': PLAY, 'guide': True},
            {'href': APPLE, 'guide': True}]})
        play = ('https://play.google.com/store/apps/details?id=com.aviisrgames.ninely&' + TAGS
                + '&referrer=utm_source%3Dmeta%26utm_medium%3Dpaid_social%26utm_campaign%3Dpilot_001')
        apple = APPLE.replace('ct=ninely-guide', 'ct=pilot_001')
        self.assertEqual(out['hrefs'], [play, apple, play, apple])

    def test_store_text_links_are_counted_once_under_the_same_names(self):
        for slot in ('mid', 'end', 'card'):
            out = self.run_case({'pathname': '/baylight/tips/', 'search': '', 'links': [
                {'href': PLAY, 'attrs': {'class': 'store-link', 'data-slot': slot}},
                {'href': APPLE, 'attrs': {'class': 'store-link', 'data-slot': slot}}], 'click': [0, 0, 1]})
            self.assertEqual(out['events'], [
                'store_click/com.aviisrgames.ninely/baylight/tips/',
                'store_pos/ninely/baylight-tips/' + slot,
                'store_click/id6824055538/baylight/tips/'], slot)


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


APPLE_IDS = {'ninely': 'id6824055538', 'baylight': 'id6826672657', 'me2030': 'middle-east-2030/id6820597256',
             'mpr': 'id6821652517', 'rayvane': 'id6834879632'}
PLAY_IDS = {'ninely': 'com.aviisrgames.ninely', 'baylight': 'com.aviisrgames.baylight',
            'me2030': 'com.aviisrgames.middleeast2030', 'mpr': 'com.aviisr.paperroute',
            'rayvane': 'com.aviisrgames.beamwise'}
# Pages that had no way to get their game: one plain text row near the end (I9).
END_ROWS = {
    'ninely/strategy/how-to-solve-sudoku/index.html': ('ninely', 'guide', 'ninely-guide'),
    'baylight/tips/index.html': ('baylight', 'tips', 'baylight-tips'),
    'notes/baylight-dock-solver/index.html': ('baylight', 'note', 'baylight-note'),
    'notes/middle-east-2030-design/index.html': ('me2030', 'note', 'middle-east-2030-note'),
    'notes/morning-paper-route-design/index.html': ('mpr', 'note', 'paper-route-note'),
    'notes/ninely-daily-puzzle/index.html': ('ninely', 'note', 'ninely-note'),
    'notes/ninely-technique-ladder/index.html': ('ninely', 'note', 'ninely-note'),
    'notes/rayvane-light-puzzles/index.html': ('rayvane', 'note', 'rayvane-note'),
}
# Page -> (slot of the one official pair, utm_campaign shared by both badges).
PAIRS = {
    'ninely/play/index.html': ('playable-win', 'ninely-playable-win'),
    'ninely/duel/index.html': ('hero', 'ninely-duel'),
    'baylight/dock/index.html': ('playable-win', 'baylight-playable-win'),
    'middle-east-2030/briefing/index.html': ('playable-win', 'middle-east-2030-playable-win'),
    'middle-east-2030/guide/index.html': ('end', 'middle-east-2030-guide'),
}


class StoreSpotTests(unittest.TestCase):

    def test_every_page_without_a_way_to_get_its_game_has_one_end_row(self):
        for rel, (game, medium, campaign) in END_ROWS.items():
            html = read(rel)
            rows = re.findall(r'<p class="store-text" data-slot="end"[^>]*>(.*?)</p>', html, re.S)
            self.assertEqual(len(rows), 1, rel)
            self.assertEqual(re.findall(r'href="([^"]+)"', rows[0]), [
                'https://apps.apple.com/app/%s?pt=129578315&amp;ct=%s&amp;mt=8' % (APPLE_IDS[game], campaign),
                'https://play.google.com/store/apps/details?id=%s&amp;utm_source=aviisrgames&amp;utm_medium=%s'
                '&amp;utm_campaign=%s' % (PLAY_IDS[game], medium, campaign)], rel)
            self.assertIn('<script src="/assets/play-badge.js"></script>', html, rel)
            self.assertNotIn('class="appstore-badge"', html, rel)

    def test_one_official_pair_apple_first_and_no_home_made_apple_button(self):
        for rel, (slot, campaign) in PAIRS.items():
            html = read(rel)
            pairs = re.findall(r'<div class="stores" data-slot="([a-z-]+)"[^>]*>(.*?)</div>', html, re.S)
            self.assertEqual([p[0] for p in pairs], [slot], rel)
            body = pairs[0][1]
            self.assertEqual(re.findall(r'<a class="([a-z-]+)"', body), ['appstore-badge', 'play-badge'], rel)
            apple, play = re.findall(r'href="([^"]+)"', body)
            self.assertTrue(apple.endswith('?pt=129578315&amp;ct=%s&amp;mt=8' % campaign), rel)
            self.assertTrue(play.endswith('&amp;utm_campaign=' + campaign), rel)
            self.assertEqual(html.count('class="appstore-badge"'), 1, rel)
            self.assertIn('src="/assets/badges/app-store-en.svg" alt="" width="132" height="44"', body, rel)
            self.assertIn('width="170" height="66"', body, rel)
            self.assertNotIn('<svg viewBox="0 0 170 170"', html, rel)
            # Without it Android would still show Apple's badge.
            self.assertIn('<script src="/assets/play-badge.js"></script>', html, rel)

    def test_about_and_worksheets_use_the_official_artwork(self):
        about = read('pagetease/about/index.html')
        self.assertIn('https://apps.apple.com/app/id6839730838?pt=129578315&amp;ct=pagetease-about&amp;mt=8', about)
        self.assertIn('src="/assets/badges/app-store-en.svg"', about)
        sheets = read('mila/worksheets/index.html')
        self.assertIn('href="https://apps.apple.com/il/app/id6827490842"', sheets)
        self.assertIn('src="/assets/badges/app-store-he.svg" alt="" width="127" height="44"', sheets)
        for html in (about, sheets):
            self.assertNotIn('<svg viewBox="0 0 170 170"', html)


class AppStoreCampaignTagTests(unittest.TestCase):

    def test_every_app_store_link_on_these_pages_matches_its_google_campaign(self):
        pages = [p for folder in ('ninely/strategy', 'ninely/play', 'ninely/duel', 'baylight/dock', 'baylight/tips',
                                  'middle-east-2030/briefing', 'middle-east-2030/guide', 'pagetease/about', 'notes')
                 for p in (ROOT / folder).rglob('*.html')]
        seen = 0
        for page in pages:
            html = page.read_text(encoding='utf-8')
            campaigns = set(re.findall(r'href="https://play\.google\.com/[^"]*utm_campaign=([a-z0-9-]+)', html))
            for href in re.findall(r'href="(https://apps\.apple\.com/[^"]*)"', html):
                m = re.search(r'\?pt=129578315&amp;ct=([a-z0-9-]+)&amp;mt=8$', href)
                self.assertIsNotNone(m, '%s: %s' % (page, href))
                self.assertIn(m.group(1), campaigns, page)
                seen += 1
        self.assertEqual(seen, 28)

    def test_guide_play_in_browser_comes_after_the_badges(self):
        guide = read('middle-east-2030/guide/index.html')
        self.assertLess(guide.index('<div class="stores"'), guide.index('Play 3-Month Web Briefing'))


class WinCardTests(unittest.TestCase):

    def test_win_cards_take_focus_once_and_respect_reduced_motion(self):
        for rel, card_id in (('ninely/play/index.html', 'win-box'), ('baylight/dock/index.html', 'end-card')):
            html = read(rel)
            tag = re.search(r'<div id="%s"[^>]*>' % card_id, html).group(0)
            self.assertIn('tabindex="-1"', tag, rel)
            self.assertIn('role="region"', tag, rel)
            self.assertNotIn('aria-live', tag, rel)
            self.assertIn('.focus({ preventScroll: true });', html, rel)
            self.assertIn("matchMedia('(prefers-reduced-motion: reduce)')", html, rel)
            self.assertIn("behavior: still ? 'instant' : 'smooth'", html, rel)


if __name__ == '__main__':
    unittest.main()
