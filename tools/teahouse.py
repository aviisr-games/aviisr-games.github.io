"""Steam & Petals uses the store's language-specific screenshots and text."""
from html import escape

import tier1_localize as t

REL = 'teahouse/index.html'
VERSION = '1.5.0'


def targets(reg):
    game = next(g for g in reg['games'] if g['id'] == 'teahouse')
    for lang in t.langs_for(REL, reg):
        yield t.localized_path(REL, lang).strip('/') + '/index.html', render(reg, game, lang)


def render(reg, game, lang):
    c = game['copy'][lang]
    url = t.BASE + t.localized_path(REL, lang)
    home = t.localized_path('index.html', lang)
    labels = {'en': ('Privacy', 'Support'), 'he': ('פרטיות', 'תמיכה')}
    if lang in labels:
        privacy, support = labels[lang]
    else:
        keys = t.L10N[lang]['keys']
        privacy, support = keys['navPrivacy'], keys['navSupport']
    desc = escape(c['intro'])
    title = 'Steam &amp; Petals · ' + escape(c['tag'])
    actions, guests, free, house, packs, extra = c['sections']
    images = [s['src'] for s in game['assets']['screenshots'] if s['lang'] == lang]
    badge = t.APPLE_BADGE_WIDTH.get(lang, 132)
    bullets = ''.join('<li>' + escape(x.lstrip('• ')) + '</li>' for x in actions[1:])

    news = ''.join('<li>' + escape(x) + '</li>' for x in c['news'][1:])
    look = c['look']

    def section(pair, price=''):
        return (f'<section><h2>{escape(pair[0])} {price}</h2>'
                f'<p>{escape(pair[1])}</p></section>')

    def shot(index, alt):
        return f'<img class="shot" src="/{images[index]}" width="480" height="1044" alt="{escape(alt)}">'

    return f'''<!doctype html>
<html lang="{lang}" dir="{t.lang_dir(lang)}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · aviisr games</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{t.alternates_block(REL, reg)}
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{t.BASE}/assets/og/teahouse.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg">
<link rel="stylesheet" href="/teahouse/house.css">
</head>
<body>
<header><a href="{home}"><img src="/assets/logo/wordmark-light.svg" alt="aviisr games" width="128" height="36"></a>
{t.lang_links(REL, lang, reg)}</header>
<main id="main">
<div class="hero">
<div>
<img class="icon" src="/{game['assets']['icon']}" alt="" width="80" height="80">
<h1><bdi>Steam &amp; Petals</bdi></h1>
<strong>{escape(c['lead'])}</strong>
<p>{desc}</p>
<p><bdi>{VERSION}</bdi> · {escape(c['now'])}</p>
<a href="{game['appStore']['url']}" aria-label="App Store: Steam &amp; Petals"><img src="/assets/badges/app-store-{lang}.svg" width="{badge}" height="44" alt="App Store"></a>
</div>
{shot(0, guests[0])}
</div>
<div class="row">
{shot(1, actions[2].lstrip('• '))}
<div><h2>{escape(actions[0])}</h2><ul>{bullets}</ul>
{section(guests)}</div>
</div>
<div class="prices">
{section(free)}
{section(house, '<bdi>$3.99</bdi>')}
</div>
<section class="news"><h2>{escape(c['news'][0])} · <bdi>{VERSION}</bdi></h2><ul>{news}</ul></section>
<section class="preview">
<h2>{escape(c['preview'])}</h2>
<div class="row">
{shot(2, extra[1])}
<div>
<p>{escape(extra[1])}</p>
<p>{escape(c['languages'])}</p>
<h3>{escape(packs[0])} · {escape(c['each'])} <bdi>$2.99</bdi></h3>
<p>{escape(packs[1])}</p>
<h3>{escape(look['storm'][0])} · <bdi>$1.99</bdi></h3>
<p>{escape(look['storm'][1])}</p>
<h3>{escape(look['story'][0])} · <bdi>$1.99</bdi></h3>
<p>{escape(look['story'][1])}</p>
<p>{escape(look['note'])}</p>
</div>
</div>
</section>
</main>
<footer><a href="{home}">aviisr games</a><a href="{home}support/">{support}</a><a href="/teahouse/privacy.html{'#he' if lang == 'he' else ''}">{privacy}</a></footer>
</body>
</html>
'''
