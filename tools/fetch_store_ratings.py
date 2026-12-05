#!/usr/bin/env python3
"""Write site/store-ratings.json: store rating and rating count per app (Google Play, App Store).

Network script for the weekly store-links workflow; unit tests use fixtures only. Ratings are
not shown on any page yet (owner decision D-03: data first). Mila is never included (kids app).

Play: the public listing's schema.org JSON-LD `aggregateRating`, which Google omits until the app
has ratings (then rating and count are null). App Store: iTunes lookup `averageUserRating` and
`userRatingCount` per storefront (null when the app has no ratings there).

`fetchedOn` is the date the stored values were first observed, so the file only changes (and the
weekly job only reports a diff) when a rating or count actually changes.

Usage: python3 tools/fetch_store_ratings.py [--out PATH]
"""

from datetime import date
from pathlib import Path
import html
import json
import re
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
UA = 'Mozilla/5.0 (compatible; aviisrgames-listing-check)'
OUT = ROOT / 'site/store-ratings.json'
EXCLUDED = {'mila'}  # never fetch or publish ratings for Mila


def parse_play_rating(page):
    """(rating, count) from the listing page's JSON-LD; (None, None) when the app has no ratings."""
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', page, re.S):
        try:
            doc = json.loads(html.unescape(m.group(1)), strict=False)
        except ValueError:
            continue
        agg = doc.get('aggregateRating') if isinstance(doc, dict) else None
        if agg:
            value, count = agg.get('ratingValue'), agg.get('ratingCount', agg.get('reviewCount'))
            return (float(value) if value is not None else None), (int(count) if count is not None else None)
    return None, None


def parse_apple_rating(result):
    """(rating, count) from an iTunes lookup result; (None, None) when it has no ratings."""
    count = int(result.get('userRatingCount') or 0)
    if not count:
        return None, None
    return round(float(result['averageUserRating']), 2), count


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
        return r.read().decode('utf-8', 'ignore')


def collect(games):
    apps = {}
    for g in games:
        if g['id'] in EXCLUDED:
            continue
        row = {}
        pkg = g.get('googlePlay', {}).get('package')
        if pkg and g['googlePlay'].get('status') == 'live':
            rating, count = parse_play_rating(fetch(f'https://play.google.com/store/apps/details?id={pkg}&hl=en&gl=US'))
            row['googlePlay'] = {'rating': rating, 'count': count}
        lookup = g.get('appleLookup')
        if lookup:
            stores = {}
            for country in lookup['countries']:
                body = json.loads(fetch(f'https://itunes.apple.com/lookup?bundleId={lookup["bundleId"]}&country={country}'),
                                  strict=False)
                if body.get('results'):
                    rating, count = parse_apple_rating(body['results'][0])
                    stores[country] = {'rating': rating, 'count': count}
            row['appStore'] = stores
        apps[g['id']] = row
    return apps


def merge(previous, apps, today):
    """Keep each entry's old fetchedOn when its values did not change."""
    merged = {}
    for app_id, row in apps.items():
        merged[app_id] = {}
        for store, values in row.items():
            if store == 'appStore':
                merged[app_id][store] = {}
                for country, v in values.items():
                    old = previous.get(app_id, {}).get(store, {}).get(country, {})
                    merged[app_id][store][country] = dict(v, fetchedOn=(old.get('fetchedOn') if _same(old, v) else today))
            else:
                old = previous.get(app_id, {}).get(store, {})
                merged[app_id][store] = dict(values, fetchedOn=(old.get('fetchedOn') if _same(old, values) else today))
    return merged


def _same(old, new):
    return bool(old) and old.get('rating') == new['rating'] and old.get('count') == new['count']


def main():
    out = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else OUT
    data = json.loads((ROOT / 'site/games.json').read_text(encoding='utf-8'))
    games = data['games'] + data.get('extraStoreApps', [])
    try:
        apps = collect(games)
    except (urllib.error.URLError, ValueError) as e:
        print(f'could not fetch ratings: {e}', file=sys.stderr)
        return 1
    previous = json.loads(out.read_text(encoding='utf-8')).get('apps', {}) if out.exists() else {}
    doc = {
        'note': 'Store ratings per app, fetched by tools/fetch_store_ratings.py in the weekly store-links workflow. '
                'Not shown on any page. fetchedOn is when the stored values were first observed; null rating and '
                'count mean the store shows no ratings yet. Mila is never listed.',
        'apps': merge(previous, apps, date.today().isoformat()),
    }
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    for app_id, row in doc['apps'].items():
        print(app_id, json.dumps(row, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
