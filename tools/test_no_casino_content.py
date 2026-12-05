#!/usr/bin/env python3
"""The public site never mentions casino games, in any language or any served file.

Covers every web file the site serves (HTML, JS, CSS, JSON, TXT, XML, SVG), not only rendered
pages: a dictionary entry in a script is public too. Repository tooling (tools/, .agent/, .claude/,
.codex/, .github/) is excluded because it is not part of the site; the allowlisted Pages deploy
keeps it off the domain.
"""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED_DIRS = {'.git', 'tools', '.agent', '.claude', '.codex', '.github', 'node_modules'}
SERVED_SUFFIXES = {'.html', '.js', '.css', '.json', '.txt', '.xml', '.svg', '.webmanifest'}

# English plus the transliterations that were found in the retired studio dictionary.
TERMS = re.compile(
    r'casino|blackjack|black jack|roulette|ruleta|rulet\b|poker|hold.?em|slot machine'
    r"|בלאק ג'ק|רולטה|קזינו|بلاك جاك|روليت|كازينو|блэкджек|рулетк|казино"
    r'|ブラックジャック|ルーレット|カジノ|블랙잭|룰렛|카지노|21 點|21 点|輪盤|轮盘|賭場|赌场',
    re.IGNORECASE)


def served_files():
    for path in ROOT.rglob('*'):
        rel = path.relative_to(ROOT)
        if not path.is_file() or rel.parts[0] in EXCLUDED_DIRS or path.suffix.lower() not in SERVED_SUFFIXES:
            continue
        yield rel, path


class NoCasinoContentTests(unittest.TestCase):

    def test_no_served_file_mentions_casino_games(self):
        hits = []
        for rel, path in served_files():
            text = path.read_text(encoding='utf-8', errors='ignore')
            for match in TERMS.finditer(text):
                hits.append(f'{rel}: {match.group(0)!r}')
        self.assertEqual(hits, [], 'casino terms in served files:\n' + '\n'.join(hits[:40]))

    def test_scan_covers_the_shared_dictionary(self):
        self.assertIn(Path('assets/i18n.js'), {rel for rel, _ in served_files()})


if __name__ == '__main__':
    unittest.main()
