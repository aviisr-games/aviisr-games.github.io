#!/usr/bin/env python3
"""Practice puzzles in the Ninely pair guides: one solution, the pair is needed, the text matches the board."""

from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
UNITS = ([[r * 9 + c for c in range(9)] for r in range(9)]
         + [[r * 9 + c for r in range(9)] for c in range(9)]
         + [[(b // 3 * 3 + i // 3) * 9 + b % 3 * 3 + i % 3 for i in range(9)] for b in range(9)])
PEERS = [{j for u in UNITS if i in u for j in u} - {i} for i in range(81)]
PLAY = ('https://play.google.com/store/apps/details?id=com.aviisrgames.ninely&amp;utm_source=aviisrgames'
        '&amp;utm_medium=guide&amp;utm_campaign=ninely-guide')
# page -> (pair kind, unit index, pair cells, pair digits)
GUIDES = {
    'naked-pairs': ('naked', 9 + 4, (13, 58), {6, 9}),     # Column 5: R2C5, R7C5
    'hidden-pairs': ('hidden', 18 + 2, (7, 25), {5, 7}),   # Box 3: R1C8, R3C8
}


class BoardParser(HTMLParser):
    """Cells of the board inside the section with id="practice"."""

    def __init__(self):
        super().__init__()
        self.inside = False
        self.cells = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id') == 'practice':
            self.inside = True
        elif 'practice-cta' in attrs.get('class', ''):
            self.inside = False
        elif self.inside and 'diagram-cell' in attrs.get('class', '').split():
            self.cells.append(0)

    def handle_data(self, data):
        if self.inside and len(self.cells) <= 81 and self.cells and data.strip().isdigit() and not self.done:
            self.cells[-1] = int(data.strip())

    @property
    def done(self):
        return self.lasttag != 'div'


def candidates(grid, i):
    return set(range(1, 10)) - {grid[j] for j in PEERS[i]}


def solutions(grid, limit=2):
    empty = [(len(candidates(grid, i)), i) for i in range(81) if not grid[i]]
    if not empty:
        return [grid[:]]
    _, i = min(empty)
    found = []
    for d in candidates(grid, i):
        grid[i] = d
        found += solutions(grid, limit - len(found))
        grid[i] = 0
        if len(found) >= limit:
            break
    return found


def next_single(cands):
    for i, c in cands.items():
        if len(c) == 1:
            return i, next(iter(c))
    for u in UNITS:
        for d in range(1, 10):
            spots = [i for i in u if d in cands.get(i, ())]
            if len(spots) == 1:
                return spots[0], d
    return None


class PracticeBoardTests(unittest.TestCase):
    def load(self, slug):
        page = (ROOT / 'ninely/strategy' / slug / 'index.html').read_text(encoding='utf-8')
        parser = BoardParser()
        parser.feed(page)
        section = page.split('id="practice"', 1)[1].split('class="practice-cta"', 1)[0]
        texts = [[int(x) if x != '.' else 0 for x in re.findall(r'[\d.]', t)]
                 for t in re.findall(r'<pre>(.*?)</pre>', section, re.S)]
        return page, parser.cells, texts

    def test_boards(self):
        for slug, (kind, unit, pair, digits) in GUIDES.items():
            with self.subTest(slug):
                _, board, texts = self.load(slug)
                self.assertEqual(len(board), 81)
                self.assertEqual(len(texts), 2, 'board text and finished grid')
                self.assertEqual(texts[0], board)
                self.assertEqual(solutions(board[:]), [texts[1]], 'exactly one solution, and it is the printed one')
                cands = {i: candidates(board, i) for i in range(81) if not board[i]}
                self.assertIsNone(next_single(cands), 'no single before the pair')
                cells = [i for i in UNITS[unit] if i in cands]
                if kind == 'naked':
                    self.assertTrue(all(cands[i] == digits for i in pair))
                    for i in cells:
                        if i not in pair:
                            cands[i] -= digits
                else:
                    for d in digits:
                        self.assertEqual(tuple(i for i in cells if d in cands[i]), pair)
                    for i in pair:
                        cands[i] &= digits
                while cands:
                    step = next_single(cands)
                    self.assertIsNotNone(step, 'singles finish the grid after the pair')
                    i, d = step
                    self.assertEqual(texts[1][i], d)
                    del cands[i]
                    for j in PEERS[i] & set(cands):
                        cands[j] -= {d}

    def test_hidden_board_has_no_naked_pair(self):
        _, board, _ = self.load('hidden-pairs')
        cands = {i: candidates(board, i) for i in range(81) if not board[i]}
        for u in UNITS:
            for a, b in combinations([i for i in u if i in cands], 2):
                if cands[a] == cands[b] and len(cands[a]) == 2:
                    self.assertFalse(any(cands[i] & cands[a] for i in u if i in cands and i not in (a, b)))

    def test_links_kept(self):
        for slug in GUIDES:
            page, _, _ = self.load(slug)
            self.assertEqual(page.count(PLAY), 1)
            self.assertIn('href="/go/nfb-en-site/"', page)
            self.assertIn('class="cta-btn" href="../../play/"', page)


if __name__ == '__main__':
    unittest.main()
