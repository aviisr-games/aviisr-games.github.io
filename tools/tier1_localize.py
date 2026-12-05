#!/usr/bin/env python3
"""Static Hebrew and Arabic versions of the Tier-1 pages (owner decision D-04).

The English page is rendered by tools/build_site.py as before. This module turns that rendered HTML into
/he/<path> and /ar/<path> without any hand-written copy:

  1. the per-language blocks the English page already carries (data-lang="he|ar") are unwrapped,
  2. every data-i18n element gets its string from the page's own table or from assets/i18n.js,
  3. strings that never had a key (long prose, meta data, aria labels) come from tools/tier1_strings.py,
  4. links, canonical, hreflang, og:locale and the language links are rebuilt for the localized URL,
  5. the i18n engine script is dropped: the page is complete without JavaScript.

Counter and ad behaviour are copied from the English source because only the text is replaced: the same
script tags stay (count.js where the English page has it) and nothing is added. The English support page
has no counter, so the localized support pages have none either.

Usage: python3 tools/tier1_localize.py --report PATH   # table of every new he/ar string for the owner
"""

import html as htmllib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit

import tier1_strings as S

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://aviisrgames.com'
LANGS = ('he', 'ar')
LOCALE = {'en': 'en_US', 'he': 'he_IL', 'ar': 'ar_AR'}
NATIVE = {'en': 'English', 'he': 'עברית', 'ar': 'العربية'}
LANG_LABEL = {'en': 'Language', 'he': 'שפה', 'ar': 'اللغة'}
# 44px touch targets (assets/site.css is size-capped, so the style travels with the markup)
LINK_STYLE = 'display:inline-flex;align-items:center;min-height:44px;padding-inline:6px;font-weight:600'
IDX = {'he': 1, 'ar': 2}

# English source file -> served path. Order is the order in the sitemap.
TIER1 = [
    'index.html', 'about/index.html', 'support/index.html', 'notes/index.html',
    'ninely/index.html', 'baylight/index.html', 'paper-route/index.html', 'rayvane/index.html',
]
# Tier-1 pages that wait for a decision (reason shown in tests and in the PR).
DEFERRED = {
    'middle-east-2030/index.html':
        'tools/test_me2030_hub.py pins the page to exactly one Hebrew twin at /middle-east-2030/he/ '
        '(hreflang set {en, he, x-default}, a single lang="he" attribute); an Arabic twin and a /he/ twin '
        'need that test updated first.',
}
# Links to pages outside Tier-1 that already have a better twin in the same language.
LINK_TWINS = {'he': {'/middle-east-2030/': '/middle-east-2030/he/'}, 'ar': {}}

# Latin names that stay Latin inside Hebrew and Arabic text; the build wraps them in <bdi>.
WRAPPED = [
    'Middle East 2030: Politics Sim', 'Morning Paper Route: Bike Game', 'Ninely: Sudoku & Logic Puzzle',
    'Baylight: Parcel Sort Puzzle', 'RayVane: Light Puzzle',
    'Middle East 2030', 'Morning Paper Route', 'Ninely', 'Baylight', 'RayVane', 'Beamwise', 'aviisr games',
    'aviisr@aviisrgames.com', 'X-Wing', 'Y-Wing', 'Swordfish', 'BFS', 'Daily Shot', 'Night Shift', 'Google AdSense', 'Global Privacy Control', 'Restore purchases', 'Do Not Track', 'Learn Sudoku Techniques',
]
PLAY_BADGE_FILE = {'he': 'iw', 'ar': 'ar'}


def url_path(rel):
    """/ninely/ for ninely/index.html, / for index.html."""
    rel = rel.replace('\\', '/')
    return '/' if rel == 'index.html' else '/' + rel[:-len('index.html')]


def localized_path(rel, lang):
    if lang == 'en':
        return url_path(rel)
    return '/' + lang + url_path(rel)


def tier1_paths():
    return {url_path(r): r for r in TIER1}


# ---------------------------------------------------------------------------------------------------------
# String sources
# ---------------------------------------------------------------------------------------------------------

def _js_unescape(s):
    return (s.replace("\\'", "'").replace('\\"', '"').replace('\\n', '\n').replace('\\\\', '\\'))


def i18n_js_strings(lang):
    """The studio-wide strings of assets/i18n.js for one language (flat key -> text)."""
    js = (ROOT / 'assets/i18n.js').read_text(encoding='utf-8')
    js = js[js.index('var AVIISR_STRINGS'):]
    m = re.search(r"\n    '%s': \{\n(.*?)\n    \}" % re.escape(lang), js, re.S)
    out = {}
    for k, v in re.findall(r"^\s*([\w-]+):\s*('(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\")\s*,?\s*$", m.group(1), re.M):
        out[k] = _js_unescape(v[1:-1])
    return out


def _balanced(text, start):
    depth = 0
    in_str = None
    i = start
    while i < len(text):
        c = text[i]
        if in_str:
            if c == '\\':
                i += 1
            elif c == in_str:
                in_str = None
        elif c in '"\'':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError('unbalanced braces')


def _loose_json(src):
    """Parse a JS object literal with double-quoted values (bare or quoted keys, trailing commas)."""
    src = re.sub(r'(?m)^(\s*)([A-Za-z_][\w-]*)\s*:', r'\1"\2":', src)
    src = re.sub(r',(\s*[}\]])', r'\1', src)
    return json.loads(src)


def page_translations(html):
    """The page's own translations table (lang -> key -> text), or {} if it has none."""
    m = re.search(r'\btranslations(?:\s*=|\s*:)\s*\{', html)
    if not m:
        return {}
    start = m.end() - 1
    return _loose_json(html[start:_balanced(html, start)])


def page_labels(html):
    """Baylight keeps a second table (title, description, aria labels) in `var A = {...}`."""
    m = re.search(r'\bvar A = \{', html)
    if not m:
        return {}
    start = m.end() - 1
    return json.loads(html[start:_balanced(html, start)])


# ---------------------------------------------------------------------------------------------------------
# HTML helpers (stdlib only)
# ---------------------------------------------------------------------------------------------------------

def esc(text):
    return htmllib.escape(text, quote=True)


def block_end(html, start, tag):
    """Index just after the closing tag that matches the opening tag at `start`."""
    depth = 0
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, html[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    raise ValueError('unclosed <%s> at %d' % (tag, start))


def keep_language_blocks(html, lang):
    """Unwrap data-lang blocks of `lang`, drop the others."""
    pat = re.compile(r'(?P<ws>[ \t]*)<(?P<tag>\w+)(?P<a>[^>]*?)\sdata-lang="(?P<l>[a-z]{2})"(?P<b>[^>]*)>')
    out = []
    pos = 0
    while True:
        m = pat.search(html, pos)
        if not m:
            out.append(html[pos:])
            break
        out.append(html[pos:m.start()])
        end = block_end(html, m.start() + len(m.group('ws')), m.group('tag'))
        if m.group('l') == lang:
            tag = '<%s%s%s>' % (m.group('tag'), m.group('a'), m.group('b'))
            out.append(m.group('ws') + tag + html[m.end():end])
        else:
            if html[end:end + 1] == '\n':   # swallow the line break that followed the removed block
                end += 1
        pos = end
    return ''.join(out)


def apply_i18n(html, table, rel, lang, missing):
    """Replace the text of every data-i18n element and drop the attribute."""
    pat = re.compile(r'<(?P<tag>\w+)(?P<a>[^>]*?)\sdata-i18n="(?P<k>[^"]+)"(?P<b>[^>]*)>(?P<inner>.*?)</(?P=tag)>', re.S)

    def sub(m):
        key = m.group('k')
        if key not in table:
            missing.append((rel, lang, key))
            return m.group(0)
        return '<%s%s%s>%s</%s>' % (m.group('tag'), m.group('a'), m.group('b'), esc(table[key]), m.group('tag'))
    return pat.sub(sub, html)


def fragment_pattern(en_start, open_tag=None):
    if open_tag:
        tag = re.match(r'<(\w+)', open_tag).group(1)
        return re.compile(r'(?P<open>' + re.escape(open_tag) + r')' + re.escape(en_start) + r'.*?</' + tag + '>', re.S), tag
    return re.compile(r'(?P<open><(?P<tag>\w+)(?:\s[^>]*)?>)' + re.escape(en_start) + r'.*?</(?P=tag)>', re.S), None


def apply_fragments(html, rel, lang):
    """Prose without keys. The body is searched; the element whose text starts with the English start gets
    its inner HTML replaced. Each start must match exactly one element, so a changed English source fails
    the build instead of leaving English text on a Hebrew page."""
    cut = html.index('<body')
    head, body = html[:cut], html[cut:]
    for item in S.FRAGMENTS.get(rel, []):
        key, en_start, he, ar = item[:4]
        open_tag = item[4] if len(item) > 4 else None
        text = he if lang == 'he' else ar
        pat, fixed_tag = fragment_pattern(en_start, open_tag)
        found = list(pat.finditer(body))
        if len(found) != 1:
            raise ValueError('%s: fragment %s matches %d elements in the English source' % (rel, key, len(found)))
        m = found[0]
        tag = fixed_tag or m.group('tag')
        body = body[:m.start()] + m.group('open') + text + '</' + tag + '>' + body[m.end():]
    return head + body


def drop_english_wrappers(html):
    """The English-only prose wrappers (lang="en" dir="ltr") held the text now translated."""
    return html.replace(' lang="en" dir="ltr"', '')


def rewrite_urls(html, rel, lang):
    """Make relative URLs root-absolute, and point Tier-1 pages at their localized twin."""
    page_url = BASE + url_path(rel)
    tier1 = tier1_paths()
    twins = LINK_TWINS[lang]

    def fix(m):
        attr, value = m.group('attr'), m.group('v')
        if not value or re.match(r'^(#|mailto:|tel:|data:|javascript:|https?:)', value):
            return m.group(0)   # absolute URLs (canonical, alternates, stores) are already final
        full = urlsplit(urljoin(page_url, htmllib.unescape(value)))
        path = full.path or '/'
        if path.endswith('/index.html'):
            path = path[:-len('index.html')]
        if path in tier1 and attr == 'href':
            path = '/' + lang + path
        elif path in twins and attr == 'href':
            path = twins[path]
        new = path + ('?' + full.query if full.query else '') + ('#' + full.fragment if full.fragment else '')
        return '%s="%s"' % (attr, esc(new))
    return re.sub(r'(?<![\w-])(?P<attr>href|src)="(?P<v>[^"]*)"', fix, html)


def wrap_names(html):
    """Latin names inside Hebrew/Arabic text go in <bdi> so punctuation stays on the right side."""
    names = sorted(WRAPPED, key=len, reverse=True)
    pat = re.compile('|'.join(re.escape(esc(n)) + '|' + re.escape(n) for n in names))
    out = []
    skip = []
    for part in re.split(r'(<[^>]+>)', html):
        if part.startswith('<'):
            m = re.match(r'<(/?)(\w+)', part)
            if m and m.group(2).lower() in ('script', 'style', 'title', 'bdi', 'textarea'):
                if m.group(1):
                    if skip:
                        skip.pop()
                elif not part.endswith('/>'):
                    skip.append(m.group(2).lower())
            out.append(part)
        elif skip:
            out.append(part)
        else:
            out.append(pat.sub(lambda mm: '<bdi>%s</bdi>' % mm.group(0), part))
    return ''.join(out)


# ---------------------------------------------------------------------------------------------------------
# Head and chrome
# ---------------------------------------------------------------------------------------------------------

def alternates_block(rel):
    en = BASE + url_path(rel)
    return '\n'.join([
        '<link rel="alternate" hreflang="en" href="%s">' % en,
        '<link rel="alternate" hreflang="he" href="%s">' % (BASE + localized_path(rel, 'he')),
        '<link rel="alternate" hreflang="ar" href="%s">' % (BASE + localized_path(rel, 'ar')),
        '<link rel="alternate" hreflang="x-default" href="%s">' % en,
    ])


def lang_links(rel, current):
    parts = []
    for code in ('en', 'he', 'ar'):
        cur = ' aria-current="page"' if code == current else ''
        parts.append('<a href="%s" hreflang="%s" lang="%s"%s style="%s">%s</a>'
                     % (localized_path(rel, code), code, code, cur, LINK_STYLE, NATIVE[code]))
    return '<nav class="langbox" aria-label="%s">%s</nav>' % (LANG_LABEL[current], ''.join(parts))


LANGBOX_RE = re.compile(r'<div class="langbox"><label for="lang-switcher"[^>]*>[^<]*</label><nav class="lang"></nav></div>')
BARE_HEADER_RE = re.compile(r'(<nav class="links"[^>]*>.*?</nav>)\s*</div>\n</header>', re.S)


def put_lang_links(html, rel, current):
    links = lang_links(rel, current)
    if LANGBOX_RE.search(html):
        return LANGBOX_RE.sub(lambda m: links, html, count=1)
    return BARE_HEADER_RE.sub(lambda m: m.group(1) + '\n  ' + links + '\n</div>\n</header>', html, count=1)


def english_meta(html):
    def g(p):
        m = re.search(p, html, re.S)
        return htmllib.unescape(m.group(1)) if m else ''
    return {'title': g(r'<title>(.*?)</title>'), 'desc': g(r'<meta name="description" content="([^"]*)">'),
            'og_title': g(r'<meta property="og:title" content="([^"]*)">'),
            'og_desc': g(r'<meta property="og:description" content="([^"]*)">')}


def ensure_og(html, rel):
    """Pages that had no Open Graph block get a small one (title, description, type, url)."""
    if 'property="og:title"' in html:
        return html
    m = english_meta(html)
    block = ('<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
             '<meta property="og:type" content="website">\n<meta property="og:url" content="%s">'
             % (esc(m['title']), esc(m['desc']), BASE + url_path(rel)))
    return re.sub(r'(<meta name="description" content="[^"]*">)', lambda mm: mm.group(1) + '\n' + block, html, count=1)


def english_page(rel, html):
    """The English page with its language links, hreflang set, og:locale and a pinned (non-switching) engine."""
    html = ensure_og(html, rel)
    canon = '<link rel="canonical" href="%s">' % (BASE + url_path(rel))
    html = html.replace(canon, canon + '\n' + alternates_block(rel), 1)
    html = html.replace('<meta property="og:url" content="%s">' % (BASE + url_path(rel)),
                        '<meta property="og:url" content="%s">\n<meta property="og:locale" content="en_US">' % (BASE + url_path(rel)), 1)
    html = put_lang_links(html, rel, 'en')
    # The URL decides the language now: keep the engine from swapping text on a stored or browser choice.
    html = html.replace("defaultLang: 'en',", "defaultLang: 'en',\n    storageKey: 'aviisr_lang_en_page',\n    useBrowserLanguage: false,", 1)
    return html


def derived_meta(reg, rel, lang, en_html):
    """Fill the None entries: og fields from site/games.json, the rest from the English page."""
    meta = dict(S.META[rel][lang])
    en = english_meta(en_html)
    hub = rel[:-len('index.html')] if rel != 'index.html' else None
    game = next((g for g in reg['games'] if g['hub'] == hub), None) if hub else None
    if meta.get('og_title') is None:
        meta['og_title'] = en['og_title']                    # the store title stays Latin
    if meta.get('og_desc') is None:
        for key, val in game['copy']['en'].items():
            if val == en['og_desc'] and game['copy'][lang].get(key):
                meta['og_desc'] = game['copy'][lang][key]
                break
        else:
            raise ValueError('%s: no games.json copy matches the og:description' % rel)
    if meta.get('desc') is None:
        meta['desc'] = page_labels(en_html)[lang]['desc']
    return meta


def set_meta(html, lang, meta, rel):
    url = BASE + localized_path(rel, lang)
    html = html.replace('<html lang="en">', '<html lang="%s" dir="rtl">' % lang, 1)
    for pattern, repl in (
        (r'<title>.*?</title>', '<title>%s</title>' % esc(meta['title'])),
        (r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(meta['desc'])),
        (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(meta['og_title'])),
        (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(meta['og_desc'])),
        (r'<meta property="og:url" content="[^"]*">(?:\n<meta property="og:locale"[^>]*>)?',
         '<meta property="og:url" content="%s">\n<meta property="og:locale" content="%s">' % (url, LOCALE[lang])),
        (r'<link rel="canonical" href="[^"]*">\n(?:<link rel="alternate"[^\n]*\n?)*',
         '<link rel="canonical" href="%s">\n%s\n' % (url, alternates_block(rel))),
    ):
        html, n = re.subn(pattern, lambda m: repl, html, count=1, flags=re.S)
        if n != 1:
            raise ValueError('%s: head pattern not found: %s' % (rel, pattern))
    if '"@type": "VideoGame"' in html:
        html = html.replace('"url": "%s"' % (BASE + url_path(rel)), '"url": "%s"' % url)
        html = re.sub(r'("description": )"[^"]*"', lambda m: m.group(1) + json.dumps(meta['og_desc'], ensure_ascii=False), html, count=1)
    return html


def localize_badges(html, lang):
    """The official badge artwork in the page language. The alt text stays "Get it on Google Play: <app>"
    because tools/test_allowlist.py requires it; assets/play-badge.js sets the localized alt at runtime."""
    return html.replace('/assets/badges/google-play-en.png', '/assets/badges/google-play-%s.png' % PLAY_BADGE_FILE[lang])


def generic_attributes(html, lang, reg):
    """Attribute strings that repeat across pages (aria labels, QR alt, footer words, screenshot alts)."""
    i = IDX[lang]
    g = S.GENERIC
    html = html.replace('aria-label="%s"' % g['nav_main'][0], 'aria-label="%s"' % esc(g['nav_main'][i]))
    html = html.replace('>%s</a>' % g['foot_terms'][0], '>%s</a>' % g['foot_terms'][i])
    html = html.replace('>%s</a>' % g['foot_accessibility'][0], '>%s</a>' % g['foot_accessibility'][i])
    html = html.replace('alt="%s"' % g['qr_alt'][0], 'alt="%s"' % esc(g['qr_alt'][i]))
    for game in reg['games']:
        name = game['shortTitle']
        html = html.replace('aria-label="%s"' % esc(g['appstore_aria'][0].format(name=name)),
                            'aria-label="%s"' % esc(g['appstore_aria'][i].format(name=name)))
        html = html.replace('aria-label="%s"' % esc(g['screens_aria'][0].format(name=name)),
                            'aria-label="%s"' % esc(g['screens_aria'][i].format(name=name)))
        for shot in game['assets']['screenshots']:
            if shot['alt'].get(lang):
                html = html.replace('alt="%s"' % esc(shot['alt']['en']), 'alt="%s"' % esc(shot['alt'][lang]))
    return html


def shared_table(en_tables, lang):
    """Keys that several pages share (w_skip, w_games, ...): the first page that has one defines it."""
    out = {}
    for tbl in en_tables:
        for k, v in tbl.get(lang, {}).items():
            out.setdefault(k, v)
    return out


def localize(rel, en_html, lang, missing, reg, common=None):
    """The static page for `lang`, from the rendered English source."""
    own = page_translations(en_html)
    table = {}
    table.update(common or {})
    table.update(i18n_js_strings(lang))
    table.update(own.get(lang, {}))
    fill = {'verified': next(g for g in reg['games'] if g['id'] == 'baylight')['verifiedOn']}
    for k, v in S.PAGE_STRINGS.get(rel, {}).get(lang, {}).items():
        table[k] = v.format(**fill)
    html = keep_language_blocks(en_html, lang)
    html = apply_i18n(html, table, rel, lang, missing)
    html = apply_fragments(html, rel, lang)
    html = drop_english_wrappers(html)
    # drop the language engine: the URL is the language
    html = re.sub(r'<script src="[^"]*assets/i18n\.js"></script>\n', '', html)
    html = re.sub(r'<script>\n(?:(?!</script>).)*?AviisrI18n\.init\((?:(?!</script>).)*?</script>\n', '', html, flags=re.S)
    # Domain verification and the AdSense account tag belong to the root page only (never on he/ar pages).
    html = re.sub(r'<meta name="(?:google-site-verification|facebook-domain-verification|google-adsense-account)"[^>]*>\n', '', html)
    html = rewrite_urls(html, rel, lang)      # before the head and language links, which are final already
    html = put_lang_links(html, rel, lang)
    html = localize_badges(html, lang)
    html = generic_attributes(html, lang, reg)
    html = ensure_og(html, rel)
    html = set_meta(html, lang, derived_meta(reg, rel, lang, en_html), rel)
    html = wrap_names(html)
    return html.replace('\u2013', '-').replace('\u2014', '-')   # plain hyphens only


def output_rel(rel, lang):
    return lang + '/' + rel


def targets(renderers, reg):
    """[(output path, html)] for the English Tier-1 pages (with alternates) and their he/ar twins."""
    raw = {rel: renderers[rel](reg) for rel in TIER1}
    tables = [page_translations(h) for h in raw.values()]
    out = []
    missing = []
    for rel in TIER1:
        out.append((rel, english_page(rel, raw[rel])))
        for lang in LANGS:
            out.append((output_rel(rel, lang), localize(rel, raw[rel], lang, missing, reg, shared_table(tables, lang))))
    if missing:
        raise SystemExit('Missing he/ar strings: ' + ', '.join('%s[%s]:%s' % m for m in missing))
    return out


# ---------------------------------------------------------------------------------------------------------
# Report of new strings for the owner's language review
# ---------------------------------------------------------------------------------------------------------

def report(renderers, reg):
    raw = {rel: renderers[rel](reg) for rel in TIER1}
    rows = []
    for rel in TIER1:
        en = english_meta(raw[rel])
        for field in ('title', 'desc', 'og_title', 'og_desc'):
            if all(S.META[rel][l].get(field) for l in LANGS):
                rows.append(('%s meta.%s' % (rel, field), en[field], S.META[rel]['he'][field], S.META[rel]['ar'][field]))
        body = raw[rel][raw[rel].index('<body'):]
        for item in S.FRAGMENTS.get(rel, []):
            key, en_start, he, ar = item[:4]
            pat, _tag = fragment_pattern(en_start, item[4] if len(item) > 4 else None)
            m = pat.search(body)
            en_text = re.sub(r'^<[^>]*>', '', m.group(0))
            en_text = re.sub(r'</\w+>$', '', en_text)
            rows.append((key, en_text, he, ar))
        ar_strings = S.PAGE_STRINGS.get(rel, {}).get('ar', {})
        if ar_strings:
            own = page_translations(raw[rel])
            for k, v in ar_strings.items():
                rows.append(('%s %s' % (rel, k), own['en'].get(k, ''), own.get('he', {}).get(k, '(existing)'), v))
    for key, (en, he, ar) in S.GENERIC.items():
        rows.append(('generic.' + key, en, he, ar))
    lines = ['# New Hebrew and Arabic strings (Tier-1 static pages, D-04)', '',
             'For the owner language review (D-10). Everything else on the he/ar pages reuses strings that already '
             'existed in assets/i18n.js, in a page table or in site/games.json. HTML tags are shown as written; '
             'product names are wrapped in bdi by the build.', '',
             '| Key | English | Hebrew | Arabic |', '|---|---|---|---|']
    cell = lambda s: htmllib.unescape(s).replace('|', '\\|').replace('\n', ' ')
    for key, en, he, ar in rows:
        lines.append('| %s | %s | %s | %s |' % (cell(key), cell(en), cell(he), cell(ar)))
    return '\n'.join(lines) + '\n', len(rows)


def main():
    import build_site
    reg = build_site.load_registry()
    renderers = dict(build_site.TARGETS)
    if '--report' in sys.argv:
        path = Path(sys.argv[sys.argv.index('--report') + 1])
        text, n = report(renderers, reg)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        print('Wrote %d rows to %s' % (n, path))
        return 0
    print('usage: tier1_localize.py --report PATH')
    return 2


if __name__ == '__main__':
    sys.exit(main())
