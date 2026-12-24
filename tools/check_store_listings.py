#!/usr/bin/env python3
"""Weekly check that each app's store name matches what the website says.

The site promises one name per app (hub H1 = homepage card = store name). If a store
listing is renamed in Play Console, this check fails so the site can be updated with it.

Also checks Apple titles and languages through the public iTunes lookup API against
site/games.json (`appleLookup`, `storeLanguages.appStore`). All network checks run only here
(weekly store-links workflow), never in the unit tests, which use fixtures.

Usage: python3 tools/check_store_listings.py                  # site + live Google Play + Apple
       python3 tools/check_store_listings.py --offline        # site only (no network)
       python3 tools/check_store_listings.py --compare-repos  # also compare inAppLanguages with
                                                              # the game repos' locale lists (needs gh)
"""

from pathlib import Path
import html
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
UA = 'Mozilla/5.0 (compatible; aviisrgames-listing-check)'
GAMES_PATH = ROOT / 'site/games.json'

# package -> (store name the site uses, hub page)
APPS = {
    'com.aviisrgames.ninely': ('Ninely: Sudoku & Logic Puzzle', 'ninely/index.html'),
    'com.aviisrgames.middleeast2030': ('Middle East 2030: Politics Sim', 'middle-east-2030/index.html'),
    'com.aviisrgames.baylight': ('Baylight: Parcel Sort Puzzle', 'baylight/index.html'),
    'com.aviisr.paperroute': ('Morning Paper Route: Bike Game', 'paper-route/index.html'),
    'com.aviisrgames.beamwise': ('RayVane: Light Puzzle', 'rayvane/index.html'),
}

# package -> {exact live Google Play title: why the site still uses another name}. Any other title still fails.
ACCEPTED_PLAY_TITLES = {
    'com.aviisrgames.beamwise': {
        'RayVane: Laser & Mirror Puzzle': 'The owner chose the App Store name, Light Puzzle (2026-12-24); the Google '
                                          'Play page may show the old one until the rename is live. Remove this then.',
    },
}


def play_problem(pkg, title, name):
    """A drift message, or None when the live title is the site's name or an accepted one."""
    if title == name or title in ACCEPTED_PLAY_TITLES.get(pkg, {}):
        return None
    return f'Google Play {pkg} is now "{title}"; the site says "{name}"'


def site_problems():
    problems = []
    home = html.unescape((ROOT / 'index.html').read_text(encoding='utf-8'))
    for pkg, (name, hub) in APPS.items():
        text = html.unescape((ROOT / hub).read_text(encoding='utf-8'))
        h1s = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<h1[^>]*>(.*?)</h1>', text, re.S)]
        if name not in h1s:
            problems.append(f'{hub}: H1 {h1s[:1]} is not the store name "{name}"')
        if f'<h3>{name}</h3>' not in home:
            problems.append(f'index.html: no app card titled "{name}"')
    return problems


def play_title(pkg):
    url = f'https://play.google.com/store/apps/details?id={pkg}&hl=en&gl=US'
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
            page = r.read().decode('utf-8', 'ignore')
    except urllib.error.URLError as e:
        return None, f'could not load ({e})'
    m = re.search(r'<title[^>]*>(.*?)</title>', page, re.S)
    if not m:
        return None, 'no <title> on the listing page'
    return html.unescape(m.group(1)).replace(' - Apps on Google Play', '').strip(), None


def apple_entries():
    """(id, entry) for every product with an `appleLookup` block, games first, then extraStoreApps."""
    data = json.loads(GAMES_PATH.read_text(encoding='utf-8'))
    return [(g['id'], g) for g in data['games'] + data.get('extraStoreApps', []) if g.get('appleLookup')]


def apple_lookup(bundle_id, country):
    """First result of the public iTunes lookup, or None. Returns (result, error)."""
    url = f'https://itunes.apple.com/lookup?bundleId={bundle_id}&country={country}'
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
            body = json.loads(r.read().decode('utf-8', 'ignore'), strict=False)
    except (urllib.error.URLError, ValueError) as e:
        return None, f'could not load ({e})'
    results = body.get('results') or []
    return (results[0] if results else None), None


def apple_problems(game_id, entry, lookups):
    """Compare lookup results to games.json. `lookups` maps country -> result dict or None."""
    cfg = entry['appleLookup']
    accepted = {a['title'] for a in cfg.get('acceptedTitles', [])}
    recorded = {c.lower() for c in entry.get('storeLanguages', {}).get('appStore', [])}
    problems = []
    for country, result in lookups.items():
        if result is None:
            problems.append(f'App Store {game_id} ({cfg["bundleId"]}, {country}): not found by the lookup API')
            continue
        title = result.get('trackName')
        if title != cfg['expectedTitle'] and title not in accepted:
            problems.append(f'App Store {game_id} ({country}) is now "{title}"; games.json expects '
                            f'"{cfg["expectedTitle"]}" or an accepted title')
        found = {c.lower() for c in result.get('languageCodesISO2A', [])}
        if found != recorded:
            problems.append(f'App Store {game_id} ({country}) languages differ from storeLanguages.appStore: '
                            f'store only {sorted(found - recorded)}, games.json only {sorted(recorded - found)}')
    return problems


def normalize_locale(code):
    code = code.lower().replace('_', '-')
    return 'pt-br' if code == 'pt' else code


def locale_problems(game_id, entry, repo_locales):
    """repo_locales: set of locale codes found in the repo's locale directory."""
    declared = {normalize_locale(c) for c in entry['inAppLanguages']}
    found = {normalize_locale(c) for c in repo_locales}
    if declared == found:
        return []
    return [f'{game_id}: inAppLanguages differ from the repo locale files: repo only {sorted(found - declared)}, '
            f'games.json only {sorted(declared - found)}']


def repo_locales(src):
    """Locale file stems in the repo directory at HEAD, via the gh CLI (None if not applicable)."""
    if 'localePath' not in src or 'localeExt' not in src:
        return None
    out = subprocess.run(['gh', 'api', f'repos/{src["repo"]}/contents/{src["localePath"]}', '--jq', '.[].name'],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or 'gh api failed')
    ext = src['localeExt']
    return {n[:-len(ext)] for n in out.stdout.split() if n.endswith(ext)}


def main():
    problems = site_problems()
    if '--offline' not in sys.argv:
        for pkg, (name, _) in APPS.items():
            title, err = play_title(pkg)
            if err:
                problems.append(f'Google Play {pkg}: {err}')
            elif play_problem(pkg, title, name):
                problems.append(play_problem(pkg, title, name))
            else:
                print(f'play  {pkg}: "{title}" ' + ('matches' if title == name else f'accepted; the site says "{name}"'))
    if '--offline' not in sys.argv:
        for game_id, entry in apple_entries():
            lookups = {}
            for country in entry['appleLookup']['countries']:
                result, err = apple_lookup(entry['appleLookup']['bundleId'], country)
                if err:
                    problems.append(f'App Store {game_id} ({country}): {err}')
                    continue
                lookups[country] = result
                if result:
                    print(f'apple {game_id} ({country}): "{result.get("trackName")}", '
                          f'{len(result.get("languageCodesISO2A", []))} language codes')
            problems += apple_problems(game_id, entry, lookups)
    if '--compare-repos' in sys.argv:
        data = json.loads(GAMES_PATH.read_text(encoding='utf-8'))
        for g in data['games']:
            try:
                found = repo_locales(g['languageSource'])
            except (RuntimeError, subprocess.SubprocessError) as e:
                problems.append(f'{g["id"]}: could not read the repo locale list ({e})')
                continue
            if found is None:
                print(f'repo  {g["id"]}: no locale directory recorded, skipped')
                continue
            probs = locale_problems(g['id'], g, found)
            problems += probs
            print(f'repo  {g["id"]}: {len(found)} locale files' + (' (differs)' if probs else ' match'))
    if problems:
        print('\nStore name drift:')
        for p in problems:
            print(f'  - {p}')
        return 1
    print('\nSite and store names agree.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
