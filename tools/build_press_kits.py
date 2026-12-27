#!/usr/bin/env python3
"""Build /press/ (page and per-game press kits) from site/games.json.

The kit images are stored in site/press-src/ (not published): the store icon at 1024px, the current App Store
screenshots and PNG renders of the logo. studio.zip holds the logo and its usage notes.

Deterministic: zip entries use a fixed timestamp, fixed order, stored (no compression),
so re-running gives identical bytes. tools/test_press_kits.py fails when output is stale.

Usage: python3 tools/build_press_kits.py
"""
from html import escape
from pathlib import Path
import io
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_site  # noqa: E402  (the purchases wording of the game pages)

SRC = ROOT / 'site/press-src'
GAMES = json.loads((ROOT / 'site/games.json').read_text(encoding='utf-8'))['games']
# Promotable games only. Mila (children's app) and PageTease (17+) never appear here.
PRESS_IDS = ['ninely', 'middle-east-2030', 'baylight', 'paper-route', 'rayvane']
ZIP_DATE = (2026, 12, 5, 0, 0, 0)
LOGOS = [
    ('wordmark-dark.svg', 'Wordmark, for dark backgrounds'),
    ('wordmark-light.svg', 'Wordmark, for light backgrounds'),
    ('wordmark-short-dark.svg', 'Short wordmark "aviisr", for dark backgrounds'),
    ('wordmark-short-light.svg', 'Short wordmark "aviisr", for light backgrounds'),
]
MAIL = 'aviisr@aviisrgames.com'
SITE = 'https://aviisrgames.com/'


def games():
    by_id = {g['id']: g for g in GAMES}
    return [by_id[i] for i in PRESS_IDS]


def play_url(g):
    return 'https://play.google.com/store/apps/details?id=' + g['googlePlay']['package']


def apple_url(g):
    a = g.get('appStore') or {}
    return a.get('url') if a.get('status') == 'live' else None


# Facts checked against the live App Store and Google Play listings on 2026-12-23. No prices.
_14 = ('English, Hebrew, Arabic, German, French, Spanish, Italian, Dutch, Portuguese (Brazil), Turkish, Russian, '
       'Japanese, Korean, Traditional Chinese')
LANGUAGES = {
    'ninely': (18, 'English, Hebrew, Arabic, German, French, Spanish, Italian, Dutch, Portuguese (Brazil), Russian, '
                   'Japanese, Korean, Traditional Chinese, Simplified Chinese, Swedish, Danish, Norwegian, Finnish'),
    'middle-east-2030': (14, _14),
    'baylight': (19, 'English, Hebrew, Arabic, German, French, Spanish, Italian, Dutch, Portuguese (Brazil), Turkish, '
                     'Russian, Japanese, Korean, Traditional Chinese, Simplified Chinese, Swedish, Danish, Norwegian, '
                     'Finnish'),
    'paper-route': (14, _14),
    'rayvane': (14, _14),
}
PURCHASES = {
    'ninely': (
        'Ads: a banner and occasional ads between puzzles. No full-screen ad interrupts a puzzle. Reward videos are '
        'optional.',
        'Purchases: Ninely Pro is a one-time purchase, not a subscription: no banners or ads between puzzles, past '
        'Daily Challenges without videos and 2 extra Smart Hints a day. Hint packs, Streak Shields and a Color Pack '
        'are optional.'),
    'middle-east-2030': build_site.ME_BUY['en'][1:],
    'baylight': (
        'Ads: a small banner on the result screen, never during play, and after Bay 15 an occasional full-screen ad '
        'after Next, never in the first session. Videos for bonuses are optional.',
        'Purchases: No Ads removes the banner and the full-screen ads. The Harbor Supporter and Captain\'s Bundle '
        'packs add coins, boosters, a truck and a depot look, and Captain\'s Bundle also removes those ads.'),
    'paper-route': build_site.MPR_BUY['en'][1:],
    'rayvane': build_site.RV_BUY['en'][1:],
}


# Where the hub copy no longer matches the live listings, the press text says it this way.
DESCRIPTIONS = {
    'paper-route': 'Deliver before sunrise. Ride the morning route through 10 towns with a new 2.5D look, as Sam or '
                   'Zoe: steer with one thumb and throw with the other. A bike arcade game with no forced ads during rides.',
}


def description(g):
    if g['id'] in DESCRIPTIONS:
        return DESCRIPTIONS[g['id']]
    c = g['copy']['en']
    return f"{c['headline']} {c['lead']}"


def facts(g):
    lines = [g['storeTitle'], '', f"By aviisr games, {SITE}", f"Press contact: {MAIL}", '',
             'Description', description(g), '',
             'Platforms: iOS (App Store), Android (Google Play)',
             'Price: free to play, with ads and optional purchases', *PURCHASES[g['id']], '',
             f"Languages ({LANGUAGES[g['id']][0]}): {LANGUAGES[g['id']][1]}", '',
             'Store links', f"Google Play: {play_url(g)}"]
    if apple_url(g):
        lines.append(f"App Store: {apple_url(g)}")
    lines += ['', f"Game page: {SITE}{g['hub']}", '',
              'Files: icon.png (1024x1024), screenshots/ (App Store, English), og-image.jpg (1200x630). '
              'Free to use for coverage of the game.']
    return ('\n'.join(lines) + '\n').encode('utf-8')


def screenshots(g):
    return sorted((SRC / g['id']).glob('shot-*.jpg'))


def kit_entries(g):
    out = [('facts.txt', facts(g)), ('icon.png', (SRC / g['id'] / 'icon.png').read_bytes())]
    for i, shot in enumerate(screenshots(g), 1):
        out.append((f"screenshots/{g['id']}-{i}.jpg", shot.read_bytes()))
    out.append(('og-image.jpg', (ROOT / f"assets/og/{g['id']}.jpg").read_bytes()))
    return out


def usage_notes():
    """The Colours and Rules sections of assets/logo/README.md, plus the licence line of the typeface."""
    readme = (ROOT / 'assets/logo/README.md').read_text(encoding='utf-8')
    blocks = readme.split('\n\n')
    picked = [b for b in blocks if b.startswith(('Colours', 'Rules'))]
    picked.append(blocks[-1].strip())
    head = f'aviisr games studio logo\n\nWebsite: {SITE}\nPress contact: {MAIL}'
    files = ('Files: svg/ (vector) and png/ (large, transparent). "dark" and mark.svg are for dark backgrounds, '
             '"light" for light backgrounds.')
    return ('\n\n'.join([head, files, *picked]) + '\n').encode('utf-8')


STUDIO_SVG = ['mark.svg', 'mark-light.svg', 'app-icon.svg'] + [f for f, _ in LOGOS]


def studio_entries():
    out = [('usage.txt', usage_notes()), ('OFL-Inter.txt', (ROOT / 'assets/logo/OFL-Inter.txt').read_bytes())]
    out += [(f'svg/{f}', (ROOT / 'assets/logo' / f).read_bytes()) for f in STUDIO_SVG]
    out += [(f'png/{p.name}', p.read_bytes()) for p in sorted((SRC / 'studio').glob('*.png'))]
    return out


def kit_path(g):
    return ROOT / 'press/kits' / f"{g['id']}.zip"


STUDIO_KIT = ROOT / 'press/kits/studio.zip'


def zip_bytes(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED) as z:
        for name, data in entries:
            zi = zipfile.ZipInfo(name, ZIP_DATE)
            zi.compress_type = zipfile.ZIP_STORED
            zi.external_attr = 0o644 << 16
            zi.create_system = 3
            z.writestr(zi, data)
    return buf.getvalue()


def build_kit(g):
    return zip_bytes(kit_entries(g))


def build_studio_kit():
    return zip_bytes(studio_entries())


def size_label(data):
    return f'{len(data) / 1_000_000:.1f} MB' if len(data) >= 1_000_000 else f'{round(len(data) / 1000)} KB'


def section(g):
    a = g['assets']
    links = [f'<a class="btn" style="background:#101426;color:#FFF4E4" href="{escape(play_url(g))}" rel="noopener">Google Play</a>']
    if apple_url(g):
        links.append(f'<a class="btn" style="background:#101426;color:#FFF4E4" href="{escape(apple_url(g))}" rel="noopener">App Store</a>')
    shots = ''.join(
        f'<img src="../{escape(s["src"])}" width="{s["width"]}" height="{s["height"]}" loading="lazy" '
        f'alt="{escape(s["alt"]["en"])}" style="height:240px;width:auto;border-radius:12px">'
        for s in a['screenshots'][:2])
    return f'''  <section class="card" id="{g['id']}">
    <div style="display:flex;gap:16px;align-items:center;margin-bottom:8px">
      <img src="../{escape(a['icon'])}" width="72" height="72" alt="" style="border-radius:16px">
      <h2 style="margin:0">{escape(g['storeTitle'])}</h2>
    </div>
    <p>{escape(description(g))}</p>
    <p style="display:flex;flex-wrap:wrap;gap:12px;align-items:center">{''.join(links)}</p>
    <div style="display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 12px">{shots}</div>
    <p><a href="kits/{g['id']}.zip" download>Download press kit (zip, {size_label(build_kit(g))})</a><br>1024 px icon, {len(screenshots(g))} App Store screenshots, share image and a facts sheet.</p>
  </section>
'''


def page():
    sections = '\n'.join(section(g) for g in games())
    logos = ''.join(
        f'<li><a href="../assets/logo/{f}" download>{escape(label)}</a> (SVG)</li>' for f, label in LOGOS)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Press kit · aviisr games</title>
<meta name="description" content="Fact sheet, store links, icons, screenshots and downloadable press kits for the aviisr games mobile games.">
<meta property="og:title" content="Press kit · aviisr games">
<meta property="og:description" content="Fact sheet, store links, icons, screenshots and downloadable press kits for the aviisr games mobile games.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/press/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/studio.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
<link rel="canonical" href="https://aviisrgames.com/press/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
</head>
<body class="edition page-studio">
<a class="skip-link" href="#main">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="../" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="../">Games</a><a href="../ninely/strategy/">Guides</a><a href="../notes/">Notes</a><a href="../about/">About</a><a href="../support/">Support</a></nav>
</div>
</header>
<main id="main" class="col studio" style="max-width:920px;padding-block:32px 48px">
  <h1 style="font-size:clamp(2rem,4.5vw,3.1rem)">Press kit</h1>
  <p class="lead" style="margin-bottom:24px">Facts, store links and downloadable assets for the aviisr games mobile games.</p>

  <section class="card" id="facts">
    <h2>Fact sheet</h2>
    <ul>
      <li>Studio: aviisr games</li>
      <li>Founder: Avi Israeli</li>
      <li>Founded: 2026</li>
      <li>Based in: Israel</li>
      <li>One-person studio</li>
      <li>Website: <a href="{SITE}">{SITE}</a></li>
      <li>Press contact: <a href="mailto:{MAIL}">{MAIL}</a></li>
    </ul>
  </section>

  <section class="card" id="about-studio">
    <h2>About the studio</h2>
    <p>aviisr games is a one-person mobile game studio founded in 2026 and based in Israel. It publishes small games that start fast and respect the player's time, and it explains how they work in public <a href="../notes/">studio notes</a>. The studio name is always written in lower case.</p>
    <p>The games at a glance:</p>
    <ul>
      <li>Ninely is a sudoku game whose Smart Hints explain each move, with a new daily puzzle and a graded difficulty ladder.</li>
      <li>Middle East 2030 is a political strategy game set in an invented 2030. You govern one of eight capitals a month at a time, and all events are fiction.</li>
      <li>Baylight is a one-thumb sorting puzzle about matching colors and shipping the trucks.</li>
      <li>Morning Paper Route is a bike arcade game about steering with one thumb and throwing with the other, across ten towns with seven daily routes in each.</li>
      <li>RayVane is a bright, calm puzzle about turning weather vanes on roofs so a beam of light bounces off the vanes and the walls and lights every lamp. It has 100 puzzles checked by a solver in four districts, a new Daily puzzle every day and 14 languages.</li>
    </ul>
  </section>

  <section class="card" id="story-angles">
    <h2>What makes the games distinctive</h2>
    <p>The studio checks its puzzles with programs before players see them. Ninely boards are verified to have exactly one solution and graded by the hardest human technique they need. RayVane's 100 puzzles are each checked by a solver, and Baylight browser docks are solved by a search before they ship. These methods are described in plain language in the <a href="../notes/">notes</a>.</p>
    <p>Middle East 2030 deliberately uses an invented timeline, so it is about the shape of hard decisions rather than real events. The consequences arrive as a newspaper front page the morning after each choice. Several games support right-to-left languages: RayVane and Morning Paper Route are each available in 14 languages, both including Hebrew and Arabic.</p>
    <p>Each game has its own page on the <a href="../">home page</a> with store links, and press images and a facts sheet for each are in the kits below.</p>
  </section>

{sections}
  <section class="card" id="logo">
    <h2>Studio logo</h2>
    <p>The name is always written in lower case: aviisr games. Do not recolour or stretch the logo.</p>
    <p><a href="kits/studio.zip" download>Download the logo kit (zip, {size_label(build_studio_kit())})</a><br>SVG and large transparent PNG files for light and dark backgrounds, with usage notes.</p>
    <ul>{logos}</ul>
  </section>

  <section class="card" id="usage">
    <h2>Usage</h2>
    <p>These assets may be used for coverage of the games. For anything else, or if you need other sizes or a review build, write to <a href="mailto:{MAIL}">{MAIL}</a>.</p>
  </section>
</main>
<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="../">Games</a> · <a href="../about/">About</a> · <a href="../notes/">Notes</a> · <a href="../support/">Support</a> · <a href="../privacy/">Privacy Policy</a> · <a href="/terms/">Terms</a> · <a href="/accessibility/">Accessibility</a> · <a href="mailto:{MAIL}">{MAIL}</a></div>
  </div>
</footer>
</body>
</html>
'''


def build():
    (ROOT / 'press/kits').mkdir(parents=True, exist_ok=True)
    (ROOT / 'press/index.html').write_text(page(), encoding='utf-8')
    for g in games():
        kit_path(g).write_bytes(build_kit(g))
    STUDIO_KIT.write_bytes(build_studio_kit())


if __name__ == '__main__':
    build()
    for g in games():
        print(kit_path(g).relative_to(ROOT), kit_path(g).stat().st_size)
    print(STUDIO_KIT.relative_to(ROOT), STUDIO_KIT.stat().st_size)
