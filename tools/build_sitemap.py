#!/usr/bin/env python3
"""Generate sitemap.xml from the studio allowlist.

Only studio pages and pages of allowlisted apps are listed. A page whose canonical
points at another URL is skipped (the canonical target is listed instead).

Usage: python3 tools/build_sitemap.py          # rewrite sitemap.xml
       python3 tools/build_sitemap.py --check  # exit 1 if sitemap.xml is stale
"""

from pathlib import Path
import re
import sys

import tier1_localize

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://aviisrgames.com/'

# Allowlisted apps: (display name, folders). The order is the order on the homepage.
ALLOWLIST = [
    ('Ninely: Sudoku & Logic Puzzle', ['ninely']),
    ('Middle East 2030: Politics Sim', ['middle-east-2030', 'redline-2030']),
    ('Baylight: Parcel Sort Puzzle', ['baylight']),
    ('Morning Paper Route: Bike Game', ['paper-route', 'morning-route']),
    ('מילה · Mila', ['mila']),
    ('RayVane: Laser & Mirror Puzzle', ['rayvane']),
    ('Steam & Petals', ['teahouse']),
]
STUDIO_PAGES = ['index.html', 'about/index.html', 'support/index.html', 'privacy/index.html', 'terms/index.html', 'accessibility/index.html', 'press/index.html']
# Apps with a privacy page but not yet on the homepage (unreleased): allowed, not listed as cards.
UNRELEASED_DIRS = ['beamwise']  # compatibility URL for the former name; RayVane lives in /rayvane/
# Adult 18+ section: indexed per owner decision OD-06 (2026-12-29), kept off homepage game cards.
ADULT_SECTION_DIRS = ['pagetease']
# Static Hebrew and Arabic versions of the Tier-1 pages (tools/tier1_localize.py): /he/... and /ar/...
LOCALIZED_DIRS = list(tier1_localize.LANGS)
ALLOWED_PREFIXES = [d for _, dirs in ALLOWLIST for d in dirs] + UNRELEASED_DIRS + ADULT_SECTION_DIRS + LOCALIZED_DIRS


def url_for(rel):
    rel = rel.replace('\\', '/')
    if rel == 'index.html':
        return BASE
    if rel.endswith('/index.html'):
        return BASE + rel[:-len('index.html')]
    return BASE + rel


def canonical_of(path):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', path.read_text(encoding='utf-8'))
    return m.group(1) if m else None


def pages():
    rels = list(STUDIO_PAGES)
    # Studio notes (devlogs): /notes/ and every /notes/<slug>/.
    rels.extend(str(p.relative_to(ROOT)) for p in sorted((ROOT / 'notes').rglob('index.html'), key=lambda p: (p.parent != ROOT / 'notes', str(p))))
    for d in ALLOWED_PREFIXES:
        files = sorted((ROOT / d).rglob('*.html'), key=lambda p: (p.name != 'index.html' or p.parent != ROOT / d, str(p)))
        rels.extend(str(p.relative_to(ROOT)) for p in files)
    urls = []
    for rel in rels:
        path = ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding='utf-8')
        if 'name="robots" content="noindex' in text:
            continue
        url = url_for(rel)
        canon = canonical_of(path)
        if canon and canon != url:
            continue
        if url not in urls:
            urls.append(url)
    return urls


def alternates_for(url):
    """hreflang alternates (every existing language + x-default) for a Tier-1 URL."""
    import build_site
    reg = build_site.load_registry()
    path = url[len(BASE) - 1:]
    if path in ('/middle-east-2030/', '/middle-east-2030/he/', '/middle-east-2030/ar/'):
        en = BASE + 'middle-east-2030/'
        return [('en', en), ('he', BASE + 'middle-east-2030/he/'), ('ar', BASE + 'middle-east-2030/ar/'), ('x-default', en)]
    for lang in tier1_localize.LANGS:
        if path.startswith('/' + lang + '/'):
            path = path[len(lang) + 1:]
            break
    if path not in tier1_localize.tier1_paths():
        return []
    rel = tier1_localize.tier1_paths()[path]
    en = BASE.rstrip('/') + tier1_localize.localized_path(rel, 'en')
    alts = [(c, BASE.rstrip('/') + tier1_localize.localized_path(rel, c)) for c in tier1_localize.langs_for(rel, reg)]
    alts.append(('x-default', en))
    return alts


def render():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u in pages():
        alts = alternates_for(u)
        if not alts:
            lines.append(f'  <url><loc>{u}</loc></url>')
            continue
        lines.append('  <url>')
        lines.append(f'    <loc>{u}</loc>')
        lines += [f'    <xhtml:link rel="alternate" hreflang="{h}" href="{href}"/>' for h, href in alts]
        lines.append('  </url>')
    lines.append('</urlset>')
    return '\n'.join(lines) + '\n'


def main():
    out = render()
    target = ROOT / 'sitemap.xml'
    if '--check' in sys.argv:
        if target.read_text(encoding='utf-8') != out:
            print('sitemap.xml is stale: run python3 tools/build_sitemap.py')
            return 1
        print('sitemap.xml is up to date')
        return 0
    target.write_text(out, encoding='utf-8')
    print(f'Wrote {out.count("<loc>")} URLs to sitemap.xml')
    return 0


if __name__ == '__main__':
    sys.exit(main())
