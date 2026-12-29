#!/usr/bin/env python3
"""Build the GitHub Pages artifact from an explicit allowlist.

Only what the website serves is published. Repository tooling, agent notes and settings
stay in the (public) repository but are no longer served on aviisrgames.com.

Every top-level entry tracked by git must be listed in PUBLISHED or INTERNAL;
tools/test_pages_manifest.py fails on anything new, so nothing is published by accident
and no page is dropped silently.

Usage:
  python3 tools/pages_manifest.py --out _site     # copy the published files into _site/
  python3 tools/pages_manifest.py --list          # print the files that would be published
"""

from pathlib import Path
import argparse
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent

# Top-level entries served on aviisrgames.com.
PUBLISHED = {
    # pages and page folders
    'index.html', '404.html', 'about', 'accessibility', 'notes', 'privacy', 'support', 'terms',
    'ninely', 'middle-east-2030', 'baylight', 'paper-route', 'mila', 'rayvane',
    # static localized versions of the Tier-1 pages (tools/tier1_localize.py)
    'he', 'ar', 'de', 'fr', 'es', 'it', 'nl', 'pt-br', 'tr', 'ru', 'ja', 'ko', 'zh-tw', 'zh-cn', 'sv', 'da', 'nb', 'fi',
    # legacy and compatibility URLs (keep /beamwise/ live until store consoles move to /rayvane/)
    'beamwise', 'redline-2030', 'morning-route',
    'press',
    # PageTease privacy page and its app's remote config
    'pagetease',
    # Steam & Petals and its privacy page
    'teahouse',
    # Mispar (maths app): privacy and support pages the app links to
    'mispar',
    # campaign redirect pages, media hosted for social scheduling
    'go', 'media',
    # shared assets and root files
    'assets', 'style.css', 'favicon.ico', 'favicon.svg', 'apple-touch-icon.png',
    'robots.txt', 'sitemap.xml', 'ads.txt', 'app-ads.txt', 'CNAME', '.well-known',
}

# Top-level entries that stay in the repository only.
INTERNAL = {
    '.agent', '.claude', '.codex', '.github', '.gitignore', '.nojekyll',
    'AGENTS.md', 'CLAUDE.md', 'LICENSE', 'site', 'tools',
}

# Never published, even inside a published folder.
EXCLUDED_SUFFIXES = {'.md', '.py', '.pyc'}


def tracked_files():
    out = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, check=True, capture_output=True).stdout
    return [Path(p) for p in out.decode('utf-8').split('\0') if p]


def unclassified(files):
    tops = {f.parts[0] for f in files}
    return sorted(tops - PUBLISHED - INTERNAL)


def published_files(files):
    return [f for f in files
            if f.parts[0] in PUBLISHED and f.suffix.lower() not in EXCLUDED_SUFFIXES]


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--out')
    group.add_argument('--list', action='store_true')
    args = parser.parse_args()

    files = tracked_files()
    unknown = unclassified(files)
    if unknown:
        sys.exit('Unclassified top-level entries (add to PUBLISHED or INTERNAL in tools/pages_manifest.py): '
                 + ', '.join(unknown))
    selected = published_files(files)
    if args.list:
        print('\n'.join(str(f) for f in selected))
        return
    out = (ROOT / args.out).resolve() if not Path(args.out).is_absolute() else Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    for rel in selected:
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dest)
    print(f'Published {len(selected)} files to {out}')


if __name__ == '__main__':
    main()
