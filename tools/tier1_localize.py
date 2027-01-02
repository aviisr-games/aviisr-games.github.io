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

import csv
import html as htmllib
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit

import tier1_strings as S

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://aviisrgames.com'
NEW_LANGS = ('de', 'fr', 'es', 'it', 'nl', 'pt-br', 'tr', 'ru', 'ja', 'ko', 'zh-tw', 'zh-cn', 'sv', 'da', 'nb', 'fi')
LANGS = ('he', 'ar') + NEW_LANGS
RTL_LANGS = {'he', 'ar'}
I18N_KEY = {'pt-br': 'pt-BR', 'zh-tw': 'zh-TW', 'zh-cn': 'zh-CN'}
LOCALE = {
    'en': 'en_US', 'he': 'he_IL', 'ar': 'ar_AR',
    'de': 'de_DE', 'fr': 'fr_FR', 'es': 'es_ES', 'it': 'it_IT',
    'nl': 'nl_NL', 'pt-br': 'pt_BR', 'tr': 'tr_TR', 'ru': 'ru_RU',
    'ja': 'ja_JP', 'ko': 'ko_KR', 'zh-tw': 'zh_TW', 'zh-cn': 'zh_CN',
    'sv': 'sv_SE', 'da': 'da_DK', 'nb': 'nb_NO', 'fi': 'fi_FI',
}
NATIVE = {
    'en': 'English', 'he': 'עברית', 'ar': 'العربية',
    'de': 'Deutsch', 'fr': 'Français', 'es': 'Español', 'it': 'Italiano',
    'nl': 'Nederlands', 'pt-br': 'Português (Brasil)', 'tr': 'Türkçe', 'ru': 'Русский',
    'ja': '日本語', 'ko': '한국어', 'zh-tw': '繁體中文', 'zh-cn': '简体中文',
    'sv': 'Svenska', 'da': 'Dansk', 'nb': 'Norsk', 'fi': 'Suomi',
}
LANG_LABEL = {
    'en': 'Language', 'he': 'שפה', 'ar': 'اللغة',
    'de': 'Sprache', 'fr': 'Langue', 'es': 'Idioma', 'it': 'Lingua',
    'nl': 'Taal', 'pt-br': 'Idioma', 'tr': 'Dil', 'ru': 'Язык',
    'ja': '言語', 'ko': '언어', 'zh-tw': '語言', 'zh-cn': '语言',
    'sv': 'Språk', 'da': 'Sprog', 'nb': 'Språk', 'fi': 'Kieli',
}
# 44px touch targets (assets/site.css is size-capped, so the style travels with the markup)
LINK_STYLE = 'display:inline-flex;align-items:center;min-height:44px;padding-inline:10px;font-weight:600;white-space:nowrap;text-decoration:none'
IDX = {'he': 1, 'ar': 2}
L10N = json.loads((ROOT / 'tools/l10n_strings.json').read_text(encoding='utf-8'))

# English source file -> served path. Order is the order in the sitemap.
TIER1 = [
    'index.html', 'about/index.html', 'support/index.html', 'notes/index.html',
    'ninely/index.html', 'baylight/index.html', 'paper-route/index.html', 'rayvane/index.html',
]
# Tier-1 pages that wait for a decision (reason shown in tests and in the PR).
DEFERRED = {
    'middle-east-2030/index.html':
        'hand-written en/he/ar pages (tools/test_me2030_hub.py); a fiction page about a real region gets '
        'a human read per language, so no other language is generated.',
}
# Links to pages outside Tier-1 that already have a better twin in the same language.
# One-URL demos that translate themselves: a localized page opens them with ?lang= (the code assets/i18n.js knows).
QUERY_LANG_PAGES = {
    '/baylight/dock/': None,
    '/ninely/play/': {'en', 'he', 'ar'},
    '/middle-east-2030/briefing/': {'en', 'he', 'ar'},
}
LINK_TWINS = {'he': {'/middle-east-2030/': '/middle-east-2030/he/'}, 'ar': {'/middle-east-2030/': '/middle-east-2030/ar/'}}

# Latin names that stay Latin inside Hebrew and Arabic text; the build wraps them in <bdi>.
WRAPPED = [
    'Middle East 2030: Politics Sim', 'Morning Paper Route: Bike Game', 'Ninely: Sudoku & Logic Puzzle',
    'Baylight: Parcel Sort Puzzle', 'RayVane: Laser & Mirror Puzzle',
    'Steam & Petals', 'Middle East 2030', 'Morning Paper Route', 'Ninely', 'Baylight', 'RayVane', 'Beamwise', 'aviisr games',
    'World Tour', 'Remove Auto Ads', 'RayVane Supporter', 'Night Sky Pack', 'Night Sky', 'Prism Pack',
    'aviisr@aviisrgames.com', '2.5D', 'X-Wing', 'Y-Wing', 'Swordfish', 'BFS', 'Daily Shot', 'Night Shift', 'Google AdSense', 'Global Privacy Control', 'Restore purchases', 'Do Not Track', 'Learn Sudoku Techniques',
]
PLAY_BADGE_FILE = {'he': 'iw', 'ar': 'ar'}
# Rendered width of Apple's badge at 44px high, per language (also in assets/play-badge.js).
APPLE_BADGE_WIDTH = {
    'he': 127, 'de': 132, 'fr': 139, 'es': 132, 'it': 132, 'nl': 132, 'pt-br': 132, 'tr': 166, 'ru': 132,
    'ja': 120, 'ko': 143, 'zh-tw': 120, 'zh-cn': 120, 'sv': 132, 'da': 132, 'nb': 132, 'fi': 157,
}


def url_path(rel):
    """/ninely/ for ninely/index.html, / for index.html."""
    rel = rel.replace('\\', '/')
    return '/' if rel == 'index.html' else '/' + rel[:-len('index.html')]


def localized_path(rel, lang):
    if lang == 'en':
        return url_path(rel)
    return '/' + lang + url_path(rel)


def tier1_paths():
    return {url_path(r): r for r in TIER1 + ['teahouse/index.html']}


def langs_for(rel, reg):
    """Tuple of all language codes (starting with 'en') that exist for `rel`."""
    if rel in ('index.html', 'about/index.html', 'support/index.html', 'notes/index.html'):
        return ('en',) + LANGS
    hub = rel[:-len('index.html')]
    game = next((g for g in reg['games'] if g['hub'] == hub), None)
    if not game:
        return ('en',)
    supported = {c.lower() for c in game.get('pageLanguages', game.get('inAppLanguages', []))}
    return ('en',) + tuple(l for l in LANGS if l in supported)


def lang_dir(lang):
    return 'rtl' if lang in RTL_LANGS else 'ltr'


# ---------------------------------------------------------------------------------------------------------
# String sources
# ---------------------------------------------------------------------------------------------------------

def _js_unescape(s):
    return (s.replace("\\'", "'").replace('\\"', '"').replace('\\n', '\n').replace('\\\\', '\\'))


def i18n_js_strings(lang):
    """The studio-wide strings of assets/i18n.js for one language (flat key -> text)."""
    lang = I18N_KEY.get(lang, lang)
    js = (ROOT / 'assets/i18n.js').read_text(encoding='utf-8')
    js = js[js.index('var AVIISR_STRINGS'):]
    m = re.search(r"\n    '%s': \{\n(.*?)\n    \}" % re.escape(lang), js, re.S)
    if not m:
        return {}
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
    """Unwrap data-lang blocks of `lang` (or 'en' for new languages), drop the others."""
    target = lang if lang in RTL_LANGS else 'en'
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
        if m.group('l') == target:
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


EXTRA_PROSE_BLOCKS = {
    'ninely/index.html': [
        ('ninely.lead', '<p class="lead" lang="en">', 'Number puzzles with Smart Hints that explain every step.'),
        ('ninely.ben', '<div lang="en">', '<ul class="benefits"><li>Smart Hints explain'),
        ('ninely.help', '<div lang="en">', '\n<p>Questions, problems or ideas?'),
    ],
    'paper-route/index.html': [
        ('mpr.about', '<div lang="en" dir="ltr" class="about">', '\n    <h2>About the Game</h2>'),
        ('mpr.help', '<div lang="en" dir="ltr">', '\n      <h2>Questions</h2>'),
    ],
    'rayvane/index.html': [
        ('rv.about', '<div lang="en" dir="ltr" class="about">', '\n    <h2>About the Game</h2>'),
        ('rv.help', '<div lang="en" dir="ltr">', '\n      <h2>Support and Contact</h2>'),
    ],
}


def apply_fragments(html, rel, lang):
    """Prose without keys. The body is searched; the element whose text starts with the English start gets
    its inner HTML replaced. Each start must match exactly one element, so a changed English source fails
    the build instead of leaving English text on a localized page."""
    cut = html.index('<body')
    head, body = html[:cut], html[cut:]
    for item in S.FRAGMENTS.get(rel, []):
        key, en_start, he, ar = item[:4]
        open_tag = item[4] if len(item) > 4 else None
        text = he if lang == 'he' else (ar if lang == 'ar' else L10N[lang]['fragments'][key])
        pat, fixed_tag = fragment_pattern(en_start, open_tag)
        found = list(pat.finditer(body))
        if len(found) != 1:
            raise ValueError('%s: fragment %s matches %d elements in the English source' % (rel, key, len(found)))
        m = found[0]
        tag = fixed_tag or m.group('tag')
        body = body[:m.start()] + m.group('open') + text + '</' + tag + '>' + body[m.end():]
    if lang not in RTL_LANGS:
        for key, open_tag, en_start in EXTRA_PROSE_BLOCKS.get(rel, []):
            text = L10N[lang]['fragments'][key]
            pat, fixed_tag = fragment_pattern(en_start, open_tag)
            found = list(pat.finditer(body))
            if len(found) != 1:
                raise ValueError('%s: extra block %s matches %d elements' % (rel, key, len(found)))
            m = found[0]
            body = body[:m.start()] + m.group('open') + text + '</' + fixed_tag + '>' + body[m.end():]
    return head + body


def drop_english_wrappers(html):
    """The English-only prose wrappers (lang="en" dir="ltr") held the text now translated."""
    return html.replace(' lang="en" dir="ltr"', '')


def rewrite_urls(html, rel, lang, reg=None):
    """Make relative URLs root-absolute, and point Tier-1 pages at their localized twin when available."""
    page_url = BASE + url_path(rel)
    tier1 = tier1_paths()
    twins = LINK_TWINS.get(lang, {})

    def fix(m):
        attr, value = m.group('attr'), m.group('v')
        if not value or re.match(r'^(#|mailto:|tel:|data:|javascript:|https?:)', value):
            return m.group(0)   # absolute URLs (canonical, alternates, stores) are already final
        full = urlsplit(urljoin(page_url, htmllib.unescape(value)))
        path = full.path or '/'
        if path.endswith('/index.html'):
            path = path[:-len('index.html')]
        def has_hreflang():
            tag_start = html.rfind('<', 0, m.start())
            tag_end = html.find('>', m.end())
            if tag_start == -1 or tag_end == -1:
                return False
            return bool(re.search(r'\bhreflang\s*=', html[tag_start:tag_end]))

        extra = ''
        if path in tier1 and attr == 'href':
            target_rel = tier1[path]
            if reg is None or lang in langs_for(target_rel, reg):
                path = '/' + lang + path
            elif not has_hreflang():
                extra = ' hreflang="en"'
        elif path in twins and attr == 'href':
            path = twins[path]
        if attr == 'href' and path in QUERY_LANG_PAGES:
            params = parse_qsl(full.query, keep_blank_values=True)
            if not any(k == 'lang' for k, _ in params):
                supported = QUERY_LANG_PAGES[path]
                if supported is None or lang in supported:
                    params.append(('lang', I18N_KEY.get(lang, lang)))
                else:
                    params.append(('lang', 'en'))
                    if not extra and not has_hreflang():
                        extra = ' hreflang="en"'
            full = full._replace(query=urlencode(params))
        new = path + ('?' + full.query if full.query else '') + ('#' + full.fragment if full.fragment else '')
        return '%s="%s"%s' % (attr, esc(new), extra)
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
    return MIXED_LINK.sub(one_box, ''.join(out))


# A link may be inline-flex (44px touch target); text and <bdi> siblings would then be separate flex items
# and lose the space between them, so such a label goes in one span.
MIXED_LINK = re.compile(r'(<a\b[^>]*>)([^<]*(?:<bdi>[^<]*</bdi>[^<]*)+)(</a>)')


def one_box(m):
    if not re.sub(r'<bdi>[^<]*</bdi>', '', m.group(2)).strip():
        return m.group(0)
    return '%s<span>%s</span>%s' % m.groups()


# ---------------------------------------------------------------------------------------------------------
# Head and chrome
# ---------------------------------------------------------------------------------------------------------

def alternates_block(rel, reg):
    en = BASE + url_path(rel)
    links = ['<link rel="alternate" hreflang="%s" href="%s">' % (c, BASE + localized_path(rel, c))
             for c in langs_for(rel, reg)]
    links.append('<link rel="alternate" hreflang="x-default" href="%s">' % en)
    return '\n'.join(links)


def lang_links(rel, current, reg):
    codes = langs_for(rel, reg)
    parts = []
    for code in codes:
        cur = ' aria-current="page"' if code == current else ''
        parts.append('<a href="%s" hreflang="%s" lang="%s"%s style="%s;color:#101426">%s</a>'
                     % (localized_path(rel, code), code, code, cur, LINK_STYLE, NATIVE[code]))
    summary_style = 'display:inline-flex;align-items:center;min-height:44px;padding-inline:12px;border:1px solid currentColor;border-radius:8px;cursor:pointer;font-weight:600;list-style:none'
    menu_style = 'position:absolute;inset-inline-end:0;top:100%;z-index:20;margin-top:4px;padding:6px;background:#fff;color:#101426;border:1px solid #bcbab5;border-radius:10px;box-shadow:0 10px 28px rgba(0,0,0,.18);display:grid;grid-template-columns:repeat(auto-fill,minmax(135px,1fr));gap:2px;min-width:290px;max-width:90vw'
    return ('<nav class="langbox" aria-label="%s">'
            '<details style="position:relative;display:inline-block">'
            '<summary style="%s">%s</summary>'
            '<div style="%s">%s</div>'
            '</details></nav>' % (LANG_LABEL[current], summary_style, NATIVE[current] + ' ▾', menu_style, ''.join(parts)))


LANGBOX_RE = re.compile(r'<div class="langbox"><label for="lang-switcher"[^>]*>[^<]*</label><nav class="lang"></nav></div>')
BARE_HEADER_RE = re.compile(r'(<nav class="links"[^>]*>.*?</nav>)\s*</div>\n</header>', re.S)


def put_lang_links(html, rel, current, reg):
    links = lang_links(rel, current, reg)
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
             '<meta property="og:type" content="website">\n<meta property="og:url" content="%s">\n'
             '<meta property="og:image" content="%s/assets/og/studio.jpg">\n'
             '<meta name="twitter:card" content="summary_large_image">'
             % (esc(m['title']), esc(m['desc']), BASE + url_path(rel), BASE))
    return re.sub(r'(<meta name="description" content="[^"]*">)', lambda mm: mm.group(1) + '\n' + block, html, count=1)


def english_page(rel, html, reg):
    """The English page with its language links, hreflang set, og:locale and a pinned (non-switching) engine."""
    html = ensure_og(html, rel)
    canon = '<link rel="canonical" href="%s">' % (BASE + url_path(rel))
    html = html.replace(canon, canon + '\n' + alternates_block(rel, reg), 1)
    html = html.replace('<meta property="og:url" content="%s">' % (BASE + url_path(rel)),
                        '<meta property="og:url" content="%s">\n<meta property="og:locale" content="en_US">' % (BASE + url_path(rel)), 1)
    html = put_lang_links(html, rel, 'en', reg)
    # The URL decides the language now: keep the engine from swapping text on a stored or browser choice.
    html = html.replace("defaultLang: 'en',", "defaultLang: 'en',\n    storageKey: 'aviisr_lang_en_page',\n    useBrowserLanguage: false,", 1)
    return html


def derived_meta(reg, rel, lang, en_html):
    """Fill the None entries: og fields from site/games.json, the rest from the English page."""
    if lang not in RTL_LANGS:
        return dict(L10N[lang]['meta'][rel])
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


def set_meta(html, lang, meta, rel, reg):
    url = BASE + localized_path(rel, lang)
    html = html.replace('<html lang="en">', '<html lang="%s" dir="%s">' % (lang, lang_dir(lang)), 1)
    for pattern, repl in (
        (r'<title>.*?</title>', '<title>%s</title>' % esc(meta['title'])),
        (r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(meta['desc'])),
        (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(meta['og_title'])),
        (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(meta['og_desc'])),
        (r'<meta property="og:url" content="[^"]*">(?:\n<meta property="og:locale"[^>]*>)?',
         '<meta property="og:url" content="%s">\n<meta property="og:locale" content="%s">' % (url, LOCALE[lang])),
        (r'<link rel="canonical" href="[^"]*">\n(?:<link rel="alternate"[^\n]*\n?)*',
         '<link rel="canonical" href="%s">\n%s\n' % (url, alternates_block(rel, reg))),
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
    because tools/test_allowlist.py requires it; assets/play-badge.js sets the localized alt at runtime.
    Apple's badge has no Arabic artwork, so Arabic keeps the English one."""
    if lang in APPLE_BADGE_WIDTH:
        html = html.replace('src="/assets/badges/app-store-en.svg" alt="" width="132"',
                            'src="/assets/badges/app-store-%s.svg" alt="" width="%d"' % (lang, APPLE_BADGE_WIDTH[lang]))
    if lang not in PLAY_BADGE_FILE:
        return html
    return html.replace('/assets/badges/google-play-en.png', '/assets/badges/google-play-%s.png' % PLAY_BADGE_FILE[lang])


def generic_attributes(html, lang, reg):
    """Attribute strings that repeat across pages (aria labels, QR alt, footer words, screenshot alts)."""
    if lang in RTL_LANGS:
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

    g_en = S.GENERIC
    g_tr = L10N[lang]['generic']
    html = html.replace('aria-label="%s"' % g_en['nav_main'][0], 'aria-label="%s"' % esc(g_tr['nav_main']))
    html = html.replace('>%s</a>' % g_en['foot_terms'][0], '>%s</a>' % esc(g_tr['foot_terms']))
    html = html.replace('>%s</a>' % g_en['foot_accessibility'][0], '>%s</a>' % esc(g_tr['foot_accessibility']))
    html = html.replace('alt="%s"' % g_en['qr_alt'][0], 'alt="%s"' % esc(g_tr['qr_alt']))
    shot_map = {
        'ninely': ['shot_ninely_1', 'shot_ninely_2', 'shot_ninely_3'],
        'baylight': ['shot_baylight_1', 'shot_baylight_2', 'shot_baylight_3'],
        'paper-route': ['shot_mpr_1', 'shot_mpr_2', 'shot_mpr_3'],
        'rayvane': ['shot_rv_1', 'shot_rv_2', 'shot_rv_3', 'shot_rv_4'],
    }
    for game in reg['games']:
        name = game['shortTitle']
        html = html.replace('aria-label="%s"' % esc(g_en['appstore_aria'][0].format(name=name)),
                            'aria-label="%s"' % esc(g_tr['appstore_aria'].format(name=name)))
        html = html.replace('aria-label="%s"' % esc(g_en['screens_aria'][0].format(name=name)),
                            'aria-label="%s"' % esc(g_tr['screens_aria'].format(name=name)))
        for idx, shot in enumerate(game['assets']['screenshots']):
            skey = shot_map.get(game['id'], [])
            if idx < len(skey) and skey[idx] in g_tr:
                html = html.replace('alt="%s"' % esc(shot['alt']['en']), 'alt="%s"' % esc(g_tr[skey[idx]]))
    return html


def shared_table(en_tables, lang):
    """Keys that several pages share (w_skip, w_games, ...): the first page that has one defines it."""
    out = {}
    for tbl in en_tables:
        for k, v in tbl.get(lang, {}).items():
            out.setdefault(k, v)
    return out


def hub_store_status(rel, lang, reg):
    """The hub's store line for this game: platforms from the English storeStatus in games.json. The
    translated wording comes from the two shared strings (w_storeStatus = Google Play only,
    b_note = Google Play and App Store)."""
    game_id = rel.split('/', 1)[0]
    game = next((g for g in reg['games'] if g['id'] == game_id), None)
    keys = L10N[lang]['keys']
    if game is None or 'w_storeStatus' not in keys or 'b_note' not in keys:
        return {}
    en = game['copy']['en']['storeStatus']
    if en == 'Google Play & App Store':
        template = keys['b_note']
    elif en == 'Google Play · Not on iPhone yet':
        template = keys['w_storeStatus']
    else:
        raise ValueError(f'{game_id}: no translated store line for {en!r}')
    return {'w_storeStatus': template, 'b_note': template}


def localize_store_titles(html, lang, reg):
    """Where site/games.json records the store name in this language (localizedStoreTitles), show it instead
    of the English one, both HTML-escaped and as written in JSON-LD. Other languages keep the English name."""
    for game in reg['games']:
        local = game.get('localizedStoreTitles', {}).get(lang)
        if local:
            title = game['storeTitle']
            html = html.replace(esc(title), esc(local)).replace(title, local)
    return html


def localize(rel, en_html, lang, missing, reg, common=None):
    """The static page for `lang`, from the rendered English source."""
    own = page_translations(en_html)
    table = {}
    table.update(common or {})
    table.update(i18n_js_strings(lang))
    if lang in RTL_LANGS:
        table.update(own.get(lang, {}))
        for k, v in S.PAGE_STRINGS.get(rel, {}).get(lang, {}).items():
            table[k] = v
    else:
        table.update(L10N[lang]['keys'])
        table.update(hub_store_status(rel, lang, reg))
    # English-only prose sections (data-en-only) are not translated; localized pages omit them
    en_html = re.sub(r'[ \t]*<section\b[^>]*\bdata-en-only\b[^>]*>.*?</section>\n*', '', en_html, flags=re.S)
    html = keep_language_blocks(en_html, lang)
    html = apply_i18n(html, table, rel, lang, missing)
    html = apply_fragments(html, rel, lang)
    html = drop_english_wrappers(html)
    if lang not in RTL_LANGS:
        # English blocks were translated in place: drop their lang="en" so the page's own lang applies
        # (the <html> tag and links are set later; the English switcher link keeps hreflang/lang="en").
        html = re.sub(r'(<(?!html\b|a\b|link\b)[a-z][a-z0-9]*\b[^>]*?)\slang="en"', r'\1', html)
    # drop the language engine: the URL is the language
    html = re.sub(r'<script src="[^"]*assets/i18n\.js"></script>\n', '', html)
    html = re.sub(r'<script>\n(?:(?!</script>).)*?AviisrI18n\.init\((?:(?!</script>).)*?</script>\n', '', html, flags=re.S)
    # the URL is the language here too: no browser-language switch on a localized copy
    html = re.sub(r'<script data-early-lang>.*?</script>\n', '', html, flags=re.S)
    # Domain verification and the AdSense account tag belong to the root page only.
    html = re.sub(r'<meta name="(?:google-site-verification|facebook-domain-verification|google-adsense-account)"[^>]*>\n', '', html)
    html = rewrite_urls(html, rel, lang, reg)  # before the head and language links, which are final already
    html = put_lang_links(html, rel, lang, reg)
    html = localize_badges(html, lang)
    html = generic_attributes(html, lang, reg)
    html = ensure_og(html, rel)
    html = set_meta(html, lang, derived_meta(reg, rel, lang, en_html), rel, reg)
    html = localize_store_titles(html, lang, reg)
    if lang in RTL_LANGS:
        html = wrap_names(html)
    return html.replace('\u2013', '-').replace('\u2014', '-')   # plain hyphens only


def output_rel(rel, lang):
    return lang + '/' + rel


def targets(renderers, reg):
    """[(output path, html)] for the English Tier-1 pages (with alternates) and their localized twins."""
    raw = {rel: renderers[rel](reg) for rel in TIER1}
    tables = [page_translations(h) for h in raw.values()]
    out = []
    missing = []
    for rel in TIER1:
        out.append((rel, english_page(rel, raw[rel], reg)))
        for lang in langs_for(rel, reg):
            if lang == 'en':
                continue
            out.append((output_rel(rel, lang), localize(rel, raw[rel], lang, missing, reg, shared_table(tables, lang))))
    if missing:
        raise SystemExit('Missing localized strings: ' + ', '.join('%s[%s]:%s' % m for m in missing))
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
            if all(S.META[rel][l].get(field) for l in ('he', 'ar')):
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


def write_csv_report(renderers, reg, out_path):
    raw = {rel: renderers[rel](reg) for rel in TIER1}
    en_i18n = i18n_js_strings('en')
    rows = []
    for rel in TIER1:
        en = english_meta(raw[rel])
        for field in ('title', 'desc', 'og_title', 'og_desc'):
            rows.append([f'{rel} meta.{field}', en[field]] + [L10N[l]['meta'][rel][field] for l in NEW_LANGS])
    for k, v in S.GENERIC.items():
        rows.append([f'generic.{k}', v[0]] + [L10N[l]['generic'][k] for l in NEW_LANGS])
    seen_keys = set()
    for rel in TIER1:
        own = page_translations(raw[rel]).get('en', {})
        for m in re.finditer(r'<(\w+)([^>]*?)\sdata-i18n="([^"]+)"([^>]*)>(.*?)</\1>', raw[rel], re.S):
            k = m.group(3)
            if k in seen_keys:
                continue
            seen_keys.add(k)
            en_val = en_i18n.get(k) or own.get(k) or re.sub(r'<[^>]+>', '', m.group(5)).strip()
            vals = []
            for l in NEW_LANGS:
                ij = i18n_js_strings(l)
                vals.append(ij.get(k) or L10N[l]['keys'].get(k, ''))
            rows.append([f'key.{k}', en_val] + vals)
    for rel, items in S.FRAGMENTS.items():
        body = raw[rel][raw[rel].index('<body'):]
        for item in items:
            key, en_start = item[0], item[1]
            pat, _ = fragment_pattern(en_start, item[4] if len(item) > 4 else None)
            m = pat.search(body)
            inner = re.sub(r'^<[^>]*>', '', m.group(0))
            inner = re.sub(r'</\w+>$', '', inner)
            rows.append([key, inner] + [L10N[l]['fragments'][key] for l in NEW_LANGS])
    for rel, blocks in EXTRA_PROSE_BLOCKS.items():
        for key, open_tag, en_start in blocks:
            rows.append([key, en_start.strip()] + [L10N[l]['fragments'][key] for l in NEW_LANGS])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['key', 'en'] + list(NEW_LANGS))
        w.writerows(rows)
    return len(rows)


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
    if '--csv' in sys.argv:
        path = Path(sys.argv[sys.argv.index('--csv') + 1])
        n = write_csv_report(renderers, reg, path)
        print('Wrote %d CSV rows to %s' % (n, path))
        return 0
    print('usage: tier1_localize.py --report PATH | --csv PATH')
    return 2


if __name__ == '__main__':
    sys.exit(main())
