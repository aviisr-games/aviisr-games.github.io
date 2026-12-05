#!/usr/bin/env python3
"""WEB-028: site/games.json lists every site icon, share image and hub screenshot with its source and sha256."""

from pathlib import Path
import hashlib
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'site/games.json').read_text(encoding='utf-8'))
SCANNED_DIRS = ('assets/icons', 'assets/og', 'assets/screens')
KINDS = {'icon', 'og', 'screenshot'}
SOURCE_TYPES = {'store', 'repo', 'site'}


def manifest():
    entries = []
    for g in DATA['games']:
        entries += [(g['id'], e) for e in g['assetManifest']]
    entries += [('studio', e) for e in DATA['studioAssets']]
    return entries


class AssetManifestTests(unittest.TestCase):

    def test_every_entry_is_well_formed(self):
        for owner, e in manifest():
            with self.subTest(owner=owner, path=e.get('path')):
                self.assertEqual(set(e), {'path', 'kind', 'sourceType', 'source', 'sha256'})
                self.assertIn(e['kind'], KINDS)
                self.assertIn(e['sourceType'], SOURCE_TYPES)
                self.assertTrue(e['source'].strip())
                self.assertRegex(e['sha256'], r'^[0-9a-f]{64}$')

    def test_every_listed_file_exists_and_its_hash_matches(self):
        for owner, e in manifest():
            with self.subTest(path=e['path']):
                f = ROOT / e['path']
                self.assertTrue(f.is_file(), f'{e["path"]} is listed but missing')
                self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), e['sha256'],
                                 f'{e["path"]} changed: update its hash and source in site/games.json')

    def test_every_file_in_the_asset_folders_is_listed(self):
        listed = [e['path'] for _, e in manifest()]
        self.assertEqual(len(listed), len(set(listed)), 'a path is listed twice')
        for d in SCANNED_DIRS:
            for f in sorted((ROOT / d).rglob('*')):
                if f.is_file():
                    self.assertIn(str(f.relative_to(ROOT)), listed, f'{f.relative_to(ROOT)} is not in the manifest')

    def test_each_games_existing_icon_and_screens_are_in_its_manifest(self):
        for g in DATA['games']:
            paths = {e['path'] for e in g['assetManifest']}
            self.assertIn(g['assets']['icon'], paths, g['id'])
            for s in g['assets']['screenshots']:
                self.assertIn(s['src'], paths, g['id'])

    def test_manifest_paths_are_relative_and_inside_the_repo(self):
        for _, e in manifest():
            self.assertFalse(e['path'].startswith('/') or '..' in e['path'], e['path'])
            self.assertIsNone(re.search(r'\s', e['path']))


if __name__ == '__main__':
    unittest.main()
