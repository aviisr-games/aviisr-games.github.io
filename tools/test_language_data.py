#!/usr/bin/env python3
"""WEB-029: per-game language data in site/games.json is well formed, and the Apple/ratings helpers work on fixtures."""

from pathlib import Path
import json
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_store_listings as csl  # noqa: E402
import fetch_store_ratings as fsr  # noqa: E402

DATA = json.loads((ROOT / 'site/games.json').read_text(encoding='utf-8'))
PRODUCTS = DATA['games'] + DATA['extraStoreApps']
REVIEW = {'machine-draft', 'ai-reviewed', 'native-reviewed', 'not-documented'}
LOCALE = re.compile(r'^[a-z]{2,3}(-[A-Z][a-zA-Z]{1,3})?$')
APPLE_CODE = re.compile(r'^[a-z]{2,3}$')
SHA = re.compile(r'^[0-9a-f]{40}$')


class LanguageDataTests(unittest.TestCase):

    def test_every_product_has_well_formed_language_data(self):
        for g in PRODUCTS:
            with self.subTest(g['id']):
                for key in ('inAppLanguages', 'storeLanguages', 'reviewStatus', 'languageSource'):
                    self.assertIn(key, g)
                inapp = g['inAppLanguages']
                self.assertTrue(inapp)
                self.assertEqual(len(inapp), len(set(inapp)))
                for c in inapp:
                    self.assertRegex(c, LOCALE)
                self.assertIn(g['reviewStatus'], REVIEW)
                sl = g['storeLanguages']
                self.assertTrue(set(sl) <= {'play', 'appStore'} and sl)
                for c in sl.get('play', []):
                    self.assertRegex(c, LOCALE)
                self.assertEqual(len(sl.get('play', [])), len(set(sl.get('play', []))))
                for c in sl.get('appStore', []):
                    self.assertRegex(c, APPLE_CODE)
                self.assertEqual(len(sl.get('appStore', [])), len(set(sl.get('appStore', []))))
                src = g['languageSource']
                self.assertRegex(src['repo'], r'^aviisr-games/[\w.-]+$')
                self.assertRegex(src['repoSha'], SHA)
                self.assertRegex(src['checkedOn'], r'^\d{4}-\d{2}-\d{2}$')
                self.assertTrue(src['matrix'] and src['note'])

    def test_play_languages_are_a_subset_of_in_app_languages_and_include_en_when_live(self):
        for g in DATA['games']:
            play = set(g['storeLanguages'].get('play', []))
            self.assertTrue(play <= set(g['inAppLanguages']), g['id'])
            if g['googlePlay']['status'] == 'live':
                self.assertTrue(play, g['id'])

    def test_app_store_languages_are_recorded_for_every_live_app_store_product(self):
        for g in DATA['games']:
            if g['appStore'].get('status') == 'live' and g.get('appleLookup'):
                self.assertTrue(g['storeLanguages'].get('appStore'), g['id'])
            if g['appStore']['status'] == 'none':
                self.assertEqual(g['storeLanguages'].get('appStore', []), [], g['id'])

    def test_apple_lookup_blocks_are_well_formed(self):
        for g in PRODUCTS:
            cfg = g.get('appleLookup')
            if not cfg:
                continue
            self.assertRegex(cfg['bundleId'], r'^[\w.]+$')
            self.assertTrue(cfg['countries'] and all(len(c) == 2 and c.isalpha() and c.islower() for c in cfg['countries']), g['id'])
            self.assertTrue(cfg['expectedTitle'])
            for a in cfg['acceptedTitles']:
                self.assertTrue(a['title'] and a['reason'], g['id'])
        ids = {g['id'] for g in PRODUCTS if g.get('appleLookup')}
        self.assertEqual(ids, {'ninely', 'middle-east-2030', 'baylight', 'paper-route', 'mila', 'pagetease', 'rayvane', 'teahouse'})

    def test_apple_lookup_bundle_ids_match_the_known_apps(self):
        by_id = {g['id']: g for g in PRODUCTS}
        self.assertEqual(by_id['rayvane']['googlePlay']['package'], 'com.aviisrgames.beamwise')
        self.assertEqual(by_id['mila']['appleLookup']['countries'], ['il', 'us'])


FIXTURE = {'trackName': 'Baylight: Parcel Sort Puzzle', 'languageCodesISO2A': ['EN', 'HE', 'ZH', 'ZH']}


def entry(**kw):
    e = {'appleLookup': {'bundleId': 'x', 'countries': ['us'], 'expectedTitle': 'Baylight: Parcel Sort Puzzle',
                         'acceptedTitles': [{'title': 'Baylight', 'reason': 'short store name'}]},
         'storeLanguages': {'appStore': ['en', 'he', 'zh']}}
    e.update(kw)
    return e


class StoreCheckFixtureTests(unittest.TestCase):

    def test_matching_title_and_languages_pass(self):
        self.assertEqual(csl.apple_problems('g', entry(), {'us': FIXTURE}), [])

    def test_accepted_title_passes_and_other_title_fails(self):
        self.assertEqual(csl.apple_problems('g', entry(), {'us': dict(FIXTURE, trackName='Baylight')}), [])
        probs = csl.apple_problems('g', entry(), {'us': dict(FIXTURE, trackName='Truck Sort')})
        self.assertEqual(len(probs), 1)
        self.assertIn('Truck Sort', probs[0])

    def test_language_drift_and_missing_app_fail(self):
        probs = csl.apple_problems('g', entry(), {'us': dict(FIXTURE, languageCodesISO2A=['EN', 'HE', 'ZH', 'FR'])})
        self.assertEqual(len(probs), 1)
        self.assertIn("store only ['fr']", probs[0])
        self.assertIn('not found', csl.apple_problems('g', entry(), {'us': None})[0])

    def test_locale_comparison_normalises_pt(self):
        e = {'inAppLanguages': ['en', 'pt-BR', 'zh-TW']}
        self.assertEqual(csl.locale_problems('g', e, {'en', 'pt', 'zh-TW'}), [])
        self.assertEqual(len(csl.locale_problems('g', e, {'en', 'pt', 'zh-TW', 'fr'})), 1)

    def test_apple_entries_come_from_games_json(self):
        self.assertIn('pagetease', [i for i, _ in csl.apple_entries()])


class RatingsFixtureTests(unittest.TestCase):

    def test_play_page_without_ratings_gives_none(self):
        page = '<script type="application/ld+json">{"@type":"SoftwareApplication","name":"x"}</script>'
        self.assertEqual(fsr.parse_play_rating(page), (None, None))

    def test_play_page_with_aggregate_rating(self):
        page = ('<script type="application/ld+json">{"@type":"SoftwareApplication","aggregateRating":'
                '{"@type":"AggregateRating","ratingValue":"4.6","ratingCount":"123"}}</script>')
        self.assertEqual(fsr.parse_play_rating(page), (4.6, 123))

    def test_apple_rating_parsing(self):
        self.assertEqual(fsr.parse_apple_rating({'averageUserRating': 4.5, 'userRatingCount': 7}), (4.5, 7))
        self.assertEqual(fsr.parse_apple_rating({'averageUserRating': 0, 'userRatingCount': 0}), (None, None))

    def test_mila_is_excluded_and_dates_only_change_with_values(self):
        self.assertIn('mila', fsr.EXCLUDED)
        stored = json.loads((ROOT / 'site/store-ratings.json').read_text(encoding='utf-8'))['apps']
        self.assertNotIn('mila', stored)
        prev = {'a': {'googlePlay': {'rating': 4.0, 'count': 2, 'fetchedOn': '2026-01-01'}}}
        same = fsr.merge(prev, {'a': {'googlePlay': {'rating': 4.0, 'count': 2}}}, '2026-02-02')
        self.assertEqual(same['a']['googlePlay']['fetchedOn'], '2026-01-01')
        changed = fsr.merge(prev, {'a': {'googlePlay': {'rating': 4.1, 'count': 3}}}, '2026-02-02')
        self.assertEqual(changed['a']['googlePlay']['fetchedOn'], '2026-02-02')

    def test_stored_ratings_file_shape(self):
        doc = json.loads((ROOT / 'site/store-ratings.json').read_text(encoding='utf-8'))
        for app_id, row in doc['apps'].items():
            for store, v in row.items():
                vals = list(v.values()) if store == 'appStore' else [v]
                for x in vals:
                    self.assertEqual(set(x), {'rating', 'count', 'fetchedOn'}, app_id)
                    self.assertRegex(x['fetchedOn'], r'^\d{4}-\d{2}-\d{2}$')
                    self.assertEqual(x['rating'] is None, x['count'] is None)


class PlayTitleTest(unittest.TestCase):
    def test_only_the_exact_accepted_title_passes(self):
        pkg = 'com.aviisrgames.beamwise'
        name = csl.APPS[pkg][0]
        other = 'RayVane: Former Name'
        with mock.patch.dict(csl.ACCEPTED_PLAY_TITLES, {pkg: {other: 'why'}}):
            self.assertIsNone(csl.play_problem(pkg, name, name))
            self.assertIsNone(csl.play_problem(pkg, other, name))
            self.assertIn('is now "RayVane: Other"', csl.play_problem(pkg, 'RayVane: Other', name))
            self.assertIsNotNone(csl.play_problem('com.aviisrgames.ninely', other, 'Ninely'))

    def test_accepted_titles_have_a_reason_and_a_known_app(self):
        for pkg, titles in csl.ACCEPTED_PLAY_TITLES.items():
            self.assertIn(pkg, csl.APPS)
            for title, reason in titles.items():
                self.assertNotEqual(title, csl.APPS[pkg][0])
                self.assertTrue(reason)


if __name__ == '__main__':
    unittest.main()
