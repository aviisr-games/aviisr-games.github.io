#!/usr/bin/env python3
"""Generate pilot static HTML pages (Home, Ninely, Mila) from site/games.json.

Usage:
  python3 tools/build_site.py          # write index.html, ninely/index.html, mila/index.html
  python3 tools/build_site.py --check  # exit 1 if any generated file is out of date
"""

import html as htmllib
import json
from datetime import date, datetime, time, timezone
from email.utils import format_datetime
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
GAMES_PATH = ROOT / 'site/games.json'


def esc(text):
    return htmllib.escape(str(text), quote=True)


def load_registry():
    return json.loads(GAMES_PATH.read_text(encoding='utf-8'))


def platform_lines(games):
    gp_live = sum(1 for g in games if g.get('googlePlay', {}).get('status') == 'live')
    ios_apps = [g for g in games if g.get('appStore', {}).get('status') == 'live']
    android_only = sum(g['googlePlay']['status'] == 'live' and g not in ios_apps for g in games)

    def fmt_ios(g, lang):
        mkts = g.get('appStore', {}).get('markets', [])
        if lang == 'en':
            name = g['shortTitle']
            scope = 'Israel' if mkts == ['IL'] else ''
        elif lang == 'he':
            name = g['storeTitle'].split(' · ')[0]
            scope = 'ישראל' if mkts == ['IL'] else ''
        else:
            name = g['shortTitle']
            scope = 'إسرائيل' if mkts == ['IL'] else ''
        return f'{name} ({scope})' if scope else name

    def join_list(items, sep, last):
        return items[0] if len(items) == 1 else sep.join(items[:-1]) + last + items[-1]

    both_live = [g for g in games if g.get('googlePlay', {}).get('status') == 'live' and g in ios_apps]
    ios_only = [g for g in ios_apps if g.get('googlePlay', {}).get('status') != 'live']

    if android_only == 0:
        # Count apps available in both stores, plus any iOS-only titles.
        only = [g for g in ios_apps if g['appStore'].get('markets') == ['IL']]
        note = {'en': '', 'he': '', 'ar': ''}
        if only:
            note['en'] = f" ({join_list([g['shortTitle'] for g in only], ', ', ' and ')}: App Store in Israel only)"
            note['he'] = f" ({join_list([g['storeTitle'].split(' · ')[0] for g in only], ', ', ' ו-')}: ב-App Store בישראל בלבד)"
            note['ar'] = f" ({join_list([g['shortTitle'] for g in only], '، ', ' و')}: على App Store في إسرائيل فقط)"
        if ios_only:
            n_ios = len(ios_only)
            ios_extra = {
                'en': f" and {n_ios} on the App Store",
                'he': f" ו-{n_ios} ב-App Store",
                'ar': f" و{n_ios} على App Store",
            }
        else:
            ios_extra = {'en': '', 'he': '', 'ar': ''}
        n_both = len(both_live)
        return {
            'en': f"{n_both} apps on Google Play and the App Store{ios_extra['en']}{note['en']}, with browser previews below.",
            'he': f"{n_both} אפליקציות ב-Google Play וב-App Store{ios_extra['he']}{note['he']}, עם גרסאות דפדפן להלן.",
            'ar': f"{n_both} تطبيقات على Google Play وApp Store{ios_extra['ar']}{note['ar']}، مع نسخ متصفح أدناه.",
        }

    ios_en = join_list([fmt_ios(g, 'en') for g in ios_apps], ', ', ' and ')
    ios_he = join_list([fmt_ios(g, 'he') for g in ios_apps], ', ', ' ו-')
    ios_ar = join_list([fmt_ios(g, 'ar') for g in ios_apps], '، ', ' و')

    if android_only == 1:
        rest_en = 'the other game is Android-only for now'
        rest_he = 'המשחק האחר זמין כרגע ל-Android בלבד'
        rest_ar = 'واللعبة الأخرى لنظام Android حالياً'
    else:
        rest_en = f'the other {android_only} games are Android-only for now'
        rest_he = f'{android_only} המשחקים האחרים זמינים כרגע ל-Android בלבד'
        rest_ar = f'والألعاب الـ{android_only} الأخرى لنظام Android حالياً'
    en = (
        f'{gp_live} apps on Google Play. '
        f'{ios_en} are also on the App Store; {rest_en}, with browser previews below.'
    )
    he = (
        f'{gp_live} אפליקציות ב-Google Play. '
        f'{ios_he} זמינות גם ב-App Store; {rest_he}, עם גרסאות דפדפן להלן.'
    )
    ar = (
        f'{gp_live} تطبيقات على Google Play. '
        f'{ios_ar} متوفرة أيضاً على App Store؛ {rest_ar} مع نسخ متصفح أدناه.'
    )
    return {'en': en, 'he': he, 'ar': ar}


# Store buttons (shared component, see assets/play-badge.js). The official badge pair appears once per page;
# every further spot gets plain text buttons. App Store links carry the campaign of the Google link next to them.
APPLE_PT = '129578315'


def apple_url(g, play_url):
    """The App Store link with the campaign of `play_url`. Mila (children) is never tagged."""
    url = g['appStore']['url']
    if g['id'] == 'mila' or not play_url:
        return url
    campaign = parse_qs(urlsplit(play_url).query)['utm_campaign'][0]
    return f'{url}?pt={APPLE_PT}&ct={campaign}&mt=8'


def store_pair(g, play_url, indent, play_lang='en', apple_lang='en', aria=None):
    """The official pair, Apple first."""
    mila = g['id'] == 'mila'
    name = 'מילה · Mila' if mila else g['shortTitle']
    aria = aria or f'Download {g["shortTitle"]} on the App Store'
    private = ' referrerpolicy="no-referrer"' if mila else ''
    width = 127 if apple_lang == 'he' else 132
    return (
        f'{indent}<div class="stores" data-slot="hero">\n'
        f'{indent}  <a class="appstore-badge" href="{esc(apple_url(g, play_url))}" target="_blank" rel="noopener noreferrer"{private} '
        f'aria-label="{esc(aria)}"><img data-appstore-badge src="/assets/badges/app-store-{apple_lang}.svg" alt="" width="{width}" height="44"></a>\n'
        f'{indent}  <a class="play-badge" href="{esc(play_url)}"{private}><img data-play-badge data-app="{esc(name)}" '
        f'src="/assets/badges/google-play-{play_lang}.png" alt="Get it on Google Play: {esc(name)}" width="170" height="66"></a>\n'
        f'{indent}</div>'
    )


def store_text(g, play_url, slot, indent):
    """Plain text store buttons. The accessible names contain the visible label and the game."""
    name = 'מילה' if g['id'] == 'mila' else g['shortTitle']
    private = ' referrerpolicy="no-referrer"' if g['id'] == 'mila' else ''
    links = []
    if g['appStore']['status'] == 'live':
        links.append(f'<a class="store-link" href="{esc(apple_url(g, play_url))}" target="_blank" rel="noopener noreferrer"{private} '
                     f'aria-label="App Store: {esc(name)}">App Store</a>')
    if g["googlePlay"]["status"] == "live":
        links.append(f'<a class="store-link" href="{esc(play_url)}"{private} aria-label="Google Play: {esc(name)}">Google Play</a>')
    return f'{indent}<p class="store-text" data-slot="{slot}">' + ' '.join(links) + '</p>'


FREE_LINE = {
    'en': 'Free to play, with ads and optional purchases.',
    'he': 'חינם לשחק, עם פרסומות ורכישות אופציונליות.',
    'ar': 'مجانية اللعب، مع إعلانات ومشتريات اختيارية.',
}

# "Free, ads, purchases" blocks. Facts: the live App Store and Google Play pages (checked 2026-12-23). No prices.
BUY_HEAD = {'en': 'Free, ads, purchases', 'he': 'חינם, פרסומות ורכישות', 'ar': 'المجاني والإعلانات والمشتريات'}
MPR_BUY = {
    'en': ("The game is free to play. Bike and rider looks are earned in the game, with coins or rewards (a town's own looks need that town). The one exception is Early Bird, which comes only with the Welcome Pack.",
           'Ads: a short ad can play between days. A video during a ride plays only if you choose it for a reward.',
           'Purchases: "Remove Ads" turns off the ads between days, and the optional reward videos stay available. Extra towns are sold one by one or together in the World Tour bundle. The Welcome Pack is a one-time purchase: one town of your choice, the Early Bird look and 300 coins (600 coins instead of the town if you own them all).'),
    'he': ('המשחק חינמי. מראות לאופניים ולרוכב משיגים בתוך המשחק, במטבעות או כפרסים (המראות של עיירה דורשים גישה אליה). היוצא מן הכלל הוא "ציפור מוקדמת", שמגיע רק בחבילת הפתיחה.',
           'פרסומות: פרסומת קצרה עשויה להופיע בין הימים. באמצע רכיבה מוצג סרטון רק אם בוחרים לצפות בו תמורת תגמול.',
           'רכישות: "הסרת פרסומות" מבטלת את הפרסומות שבין הימים, וסרטוני התגמול האופציונליים נשארים זמינים. עיירות נוספות נמכרות אחת אחת או יחד בחבילת World Tour. חבילת הפתיחה היא רכישה חד-פעמית: עיירה לבחירתכם, מראה "ציפור מוקדמת" ו-300 מטבעות (600 מטבעות במקום העיירה אם כולן כבר שלכם).'),
    'ar': ('اللعبة مجانية. تحصل على مظاهر الدراجة والدرّاج من داخل اللعبة، بالعملات أو كمكافآت (مظاهر كل بلدة تتطلب الوصول إليها). الاستثناء الوحيد هو "الطائر المبكر" الذي يأتي مع حزمة الترحيب فقط.',
           'الإعلانات: قد يظهر إعلان قصير بين الأيام. ولا يُعرض فيديو أثناء الجولة إلا إذا اخترت مشاهدته مقابل مكافأة.',
           'المشتريات: «إزالة الإعلانات» توقف الإعلانات بين الأيام، وتبقى فيديوهات المكافآت الاختيارية متاحة. تُباع البلدات الإضافية واحدة واحدة أو معًا في حزمة World Tour. حزمة الترحيب شراء لمرة واحدة: بلدة من اختيارك ومظهر "الطائر المبكر" و300 عملة (أو 600 عملة بدلًا من البلدة إذا كنت تملكها كلها).'),
}
RV_BUY = {
    'en': ('100 puzzles, each one checked to be solvable, in four districts: Morning Coast, Blossom Hill, Lemon Square and Mint Gardens.',
           'Ads: reward videos are optional. At times an ad can appear between puzzles, never in your first session and never on the Daily.',
           'Purchases: Remove Auto Ads, the Night Sky Pack with an evening look, and RayVane Supporter, which includes both, are one-time purchases. Purchases made before 2.0 stay with the player.'),
    'he': ('100 שלבים, כולם נבדקו וניתנים לפתרון, בארבעה אזורים: חוף הבוקר, גבעת הפריחה, כיכר הלימון וגני המנטה.',
           'פרסומות: סרטונים לצפייה מרצון תמורת פרס הם אופציונליים. לעיתים עשויה להופיע פרסומת בין שלבים, אף פעם לא בהפעלה הראשונה ולא באתגר היומי.',
           'רכישות: הסרת פרסומות אוטומטיות, שמי לילה עם מראה של ערב וחבילת תומך של RayVane, שכוללת את שתיהן, הן רכישות חד־פעמיות. רכישות שנעשו לפני 2.0 נשארות אצל השחקן.'),
    'ar': ('100 مرحلة، كل واحدة مؤكدة قابلة للحل، في أربعة أحياء: ساحل الصباح وتل الزهر وساحة الليمون وحدائق النعناع.',
           'الإعلانات: مقاطع المكافأة اختيارية. قد يظهر إعلان من حين لآخر بين المراحل، ولا يظهر أبدًا في جلستك الأولى ولا في لغز اليوم.',
           'المشتريات: إزالة الإعلانات التلقائية، وسماء الليل بمظهر مسائي، وحزمة الداعم من RayVane التي تضم الاثنين، مشتريات لمرة واحدة. المشتريات التي تمت قبل 2.0 تبقى للاعب.'),
}
ME_BUY = {
    'en': ('The game is free to play, and no ad interrupts your first term.',
           'Ads: later play can include automatic ads. Reward videos are optional.',
           'Purchases: "Remove ads" is a one-time purchase that removes all ads, including reward videos: lifelines and bonuses then need no video, within the same limits. Cabinet Edition includes ad removal, newspaper styles and first-year scenario packs. Scenario packs are also sold separately.'),
    'he': ('המשחק חינמי, ואף פרסומת לא קוטעת את הקדנציה הראשונה.',
           'פרסומות: בהמשך המשחק עשויות להופיע פרסומות אוטומטיות. סרטוני תגמול הם אופציונליים.',
           'רכישות: "הסרת פרסומות" היא רכישה חד-פעמית שמסירה את כל הפרסומות, כולל סרטוני התגמול: העזרה והבונוסים זמינים בלי סרטון, באותן מגבלות. <bdi>Cabinet Edition</bdi> כוללת הסרת פרסומות, סגנונות עיתון וחבילות תרחישים של השנה הראשונה. חבילות תרחישים נמכרות גם בנפרד.'),
    'ar': ('اللعبة مجانية، ولا يقطع أي إعلان ولايتك الأولى.',
           'الإعلانات: قد تظهر إعلانات تلقائية في اللعب اللاحق. فيديوهات المكافآت اختيارية.',
           'المشتريات: «إزالة الإعلانات» عملية شراء لمرة واحدة تزيل كل الإعلانات، بما فيها فيديوهات المكافآت: تصبح أطواق النجاة والمكافآت متاحة بلا فيديو، ضمن الحدود نفسها. تشمل <bdi>Cabinet Edition</bdi> إزالة الإعلانات وأنماط الصحيفة وحزم سيناريوهات السنة الأولى. وتُباع حزم السيناريوهات أيضًا منفصلة.'),
}

# Middle East 2030 4.1 and 4.2. Both are live in both stores.
ME_41_HEAD = {
    'en': 'Version 4.1: War Room',
    'he': 'גרסה <bdi>4.1</bdi>: חדר המלחמה',
    'ar': 'الإصدار <bdi>4.1</bdi>: غرفة الحرب',
}
ME_41_STATUS = {
    'en': 'Version 4.1 with the War Room is out on Google Play and the App Store.',
    'he': 'גרסה <bdi>4.1</bdi> עם חדר המלחמה זמינה ב-<bdi>Google Play</bdi> וב-<bdi>App Store</bdi>.',
    'ar': 'الإصدار <bdi>4.1</bdi> مع غرفة الحرب متاح الآن على <bdi>Google Play</bdi> و<bdi>App Store</bdi>.',
}
ME_42_HEAD = {
    'en': 'What\'s new in version 4.2',
    'he': 'מה חדש בגרסה <bdi>4.2</bdi>',
    'ar': 'الجديد في الإصدار <bdi>4.2</bdi>',
}
ME_42_ITEMS = {
    'en': ('A clearer War Room map: every area name has its own plate, and your goal stays at the top.',
           'The attack card shows the strength of both sides next to the forecast.',
           'A new newspaper page sums up each war when it ends.',
           'Your Military Career now keeps your personal bests.'),
    'he': ('מפה ברורה יותר בחדר המלחמה: לכל שם של אזור יש תווית משלו, והמטרה שלכם תמיד מוצגת למעלה.',
           'כרטיס ההתקפה מראה את הכוח של שני הצדדים לצד התחזית.',
           'עמוד עיתון חדש מסכם כל מלחמה בסיומה.',
           'הקריירה הצבאית שומרת עכשיו את השיאים האישיים שלכם.'),
    'ar': ('خريطة أوضح في غرفة الحرب: لكل اسم منطقة بطاقته الخاصة، وهدفك ظاهر دائماً في الأعلى.',
           'تعرض بطاقة الهجوم قوة الطرفين إلى جانب التوقع.',
           'صفحة جريدة جديدة تلخص كل حرب عند نهايتها.',
           'تحفظ المسيرة العسكرية الآن أفضل نتائجك الشخصية.'),
}
ME_42_STATUS = {
    'en': 'Version 4.2 is out now on the App Store and Google Play.',
    'he': 'גרסה <bdi>4.2</bdi> זמינה עכשיו ב-<bdi>App Store</bdi> וב-<bdi>Google Play</bdi>.',
    'ar': 'الإصدار <bdi>4.2</bdi> متاح الآن على <bdi>App Store</bdi> و<bdi>Google Play</bdi>.',
}
# Approved store texts, copied verbatim: War Room paragraph, then the fiction sentence.
ME_WAR = {
    'en': ("War Room is a turn based war table on a map of the region inside Middle East 2030. Pick one of ten countries across eight scenarios, two free forever, and take and hold areas with infantry, tanks, artillery, planes and ships. Fight by hand or take the quick result. An Emergency Military Cabinet, Today's Table, a military career with ranks and medals, a turning point replay to share and a Friend Challenge. One purchase opens everything else; free wars stay free and the War Room has no ads. A fictional strategy game. Report a bug in Settings.",
           'Alternate 2030. Fictional strategy game. Borders and names express no opinion.'),
    'he': ('חדר המלחמה הוא שולחן מלחמה מבוסס תורות על מפה של האזור, בתוך המזרח התיכון 2030. בוחרים אחת מעשר מדינות בשמונה תרחישים, ושניים מהם חינם לתמיד, תופסים אזורים ושומרים עליהם עם חי״ר, טנקים, תותחים, מטוסים וספינות. נלחמים ידנית או בוחרים בתוצאה המהירה. הקבינט הצבאי, השולחן היומי, קריירה צבאית עם דרגות ועיטורים, שיתוף של נקודת המפנה ואתגר לחבר. רכישה אחת פותחת את כל השאר; מלחמות חינמיות נשארות חינמיות ואין פרסומות בחדר המלחמה. משחק אסטרטגיה בדיוני. דיווח על תקלה בהגדרות.',
           'מזרח תיכון 2030 חלופי. משחק אסטרטגיה בדיוני. הגבולות והשמות אינם מביעים עמדה.'),
    'ar': ('غرفة الحرب طاولة حرب قائمة على الأدوار على خريطة المنطقة، داخل «الشرق الأوسط 2030». اختاروا واحدة من عشر دول في ثمانية سيناريوهات، اثنان منها مجانيان إلى الأبد، واكسبوا مناطق واحتفظوا بها مع المشاة والدبابات والمدفعية والطائرات والسفن. قاتلوا يدويًا أو اختاروا النتيجة السريعة. المجلس العسكري الطارئ، وطاولة اليوم، ومسيرة عسكرية برتب وأوسمة، ومشاركة نقطة التحول، وتحدٍ لصديق. شراء واحد يفتح كل ما تبقى؛ الحروب المجانية تبقى مجانية ولا إعلانات في غرفة الحرب. لعبة استراتيجية خيالية. أبلغوا عن خلل من الإعدادات.',
           'عام 2030 بديل. لعبة استراتيجية خيالية. الحدود والأسماء لا تعبر عن أي موقف.'),
}


def buy_tables(prefix, facts):
    """data-i18n entries of a purchases block for the runtime languages."""
    out = {}
    for lang in ('en', 'he', 'ar'):
        out[lang] = {'w_freeLine': FREE_LINE[lang], 'w_buyH': BUY_HEAD[lang]}
        out[lang].update({f'{prefix}{n}': text for n, text in enumerate(facts[lang], 1)})
    return out


def buy_block(prefix, facts):
    paragraphs = ''.join(f'    <p data-i18n="{prefix}{n}">{esc(t)}</p>\n' for n, t in enumerate(facts['en'], 1))
    return ('  <section class="about" style="margin-top:32px" aria-labelledby="h-buy">\n'
            f'    <h2 id="h-buy" data-i18n="w_buyH">{esc(BUY_HEAD["en"])}</h2>\n' + paragraphs + '  </section>')


def me_buy_block(lang):
    direction = '' if lang == 'en' else ' dir="rtl"'
    paragraphs = ''.join(f'    <p>{t}</p>\n' for t in ME_BUY[lang])
    return (f'  <section class="about" style="margin-top:32px" lang="{lang}"{direction} aria-labelledby="h-buy">\n'
            f'    <h2 id="h-buy">{BUY_HEAD[lang]}</h2>\n' + paragraphs + '  </section>')


def me_war_block(lang):
    direction = '' if lang == 'en' else ' dir="rtl"'
    paragraphs = ''.join(f'    <p>{t}</p>\n' for t in (ME_41_STATUS[lang], *ME_WAR[lang]))
    return (f'  <section class="about" style="margin-top:32px" lang="{lang}"{direction} aria-labelledby="h-war">\n'
            f'    <h2 id="h-war">{ME_41_HEAD[lang]}</h2>\n' + paragraphs + '  </section>')


def me_42_block(lang):
    direction = '' if lang == 'en' else ' dir="rtl"'
    items = ''.join(f'      <li>{t}</li>\n' for t in ME_42_ITEMS[lang])
    return (f'  <section class="about" style="margin-top:32px" lang="{lang}"{direction} aria-labelledby="h-new42">\n'
            f'    <h2 id="h-new42">{ME_42_HEAD[lang]}</h2>\n    <ul>\n{items}    </ul>\n'
            f'    <p>{ME_42_STATUS[lang]}</p>\n  </section>')


def render_home(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    ninely = by_id['ninely']
    me2030 = by_id['middle-east-2030']
    baylight = by_id['baylight']
    lines = platform_lines(games)

    # Play Now companion deck links (Baylight + ME2030 + Sudoku Workshop)
    deck_html = []
    for g, sub_key in ((baylight, 'w_deckBay'), (me2030, 'w_deckMe')):
        deck_html.append(
            f'      <a class="decklink" href="{esc(g["browser"])}">'
            f'<img src="{esc(g["assets"]["icon"])}" alt="" width="{g["assets"]["iconWidth"]}" height="{g["assets"]["iconHeight"]}">'
            f'<span><strong><bdi>{esc(g["shortTitle"])}</bdi></strong>'
            f'<small data-i18n="{sub_key}">{esc(g["copy"]["en"]["ctaBrowser"])}</small></span></a>'
        )
    deck_html.append(
        '      <a class="decklink" href="ninely/strategy/">'
        '<img src="assets/icons/ninely.webp" alt="" width="128" height="128">'
        '<span><strong data-i18n="w_deckGuide">Sudoku workshop</strong>'
        '<small data-i18n="w_deckGuideSub">Learn a solving technique</small></span></a>'
    )

    # 5 collection cards generated from site/games.json
    cards_html = []
    learning_html = []
    for g in games:
        gid = g['id']
        copy_en = g['copy']['en']
        copy_he = g['copy']['he']
        is_mila = (gid == 'mila')
        lang_attrs = ' lang="he" dir="rtl"' if is_mila else ''
        display_copy = copy_he if is_mila else copy_en

        # Keys for dynamic translation (Mila stays isolated Hebrew unless explicit)
        tag_attr = f' data-i18n="card_tag_{gid}"' if not is_mila else ''
        lead_attr = f' data-i18n="card_lead_{gid}"' if not is_mila else ''
        status_attr = f' data-i18n="card_status_{gid}"' if not is_mila else ''
        browser_attr = f' data-i18n="card_browser_{gid}"' if not is_mila else ''

        flag_html = (
            '<span class="tag flag" data-i18n="w_fiction">Fiction</span>'
            if gid == 'middle-east-2030' else ''
        )

        # Title markup matches test_site_data & test_allowlist (<h3>{storeTitle}</h3>)
        if is_mila:
            title_inner = 'מילה · <bdi>Mila</bdi>'
        else:
            title_inner = esc(g['storeTitle'])

        acts = []
        if g.get('browser'):
            btn_cls = 'link' if gid == 'baylight' else 'btn'
            acts.append(
                f'          <a class="{btn_cls}" href="{esc(g["browser"])}"{browser_attr}>'
                f'{esc(display_copy["ctaBrowser"])}</a>'
            )
        text = store_text(g, g['playLink'], 'card', '          ')
        acts.insert(0, text)

        more_label = 'מידע להורים' if is_mila else 'About, help and privacy'
        more_attr = '' if is_mila else ' data-i18n="moreAbout"'
        more_sr = ': מילה' if is_mila else f': {esc(g["shortTitle"])}'

        (learning_html if is_mila else cards_html).append(
            f'<section id="{esc(gid)}" data-world="{esc(gid)}" class="game-card"{lang_attrs} '
            f'style="--paper:{esc(g["paperColor"])}" aria-label="{esc(g["storeTitle"])}">\n'
            f'  <div><span class="tag"{tag_attr}>{esc(display_copy["tag"])}</span>{flag_html}</div>\n'
            f'  <div class="id"><img src="{esc(g["assets"]["icon"])}" alt="" '
            f'width="{g["assets"]["iconWidth"]}" height="{g["assets"]["iconHeight"]}">'
            f'<h3>{title_inner}</h3></div>\n'
            f'  <p class="card-lead"{lead_attr}>{esc(display_copy["lead"])}</p>\n'
            f'  <p class="store-line"{status_attr}>{esc(display_copy["storeStatus"])}</p>\n'
            f'  <div class="acts">\n' + '\n'.join(acts) + '\n  </div>\n'
            f'  <a class="app-more" href="{esc(g["hub"])}"><span{more_attr}>{more_label}</span>'
            f'<span class="sr-only">{more_sr}</span></a>\n'
            '</section>'
        )

    # Build translations dict from site/games.json
    translations = {}
    base_ui = {
        'en': {
            'w_skip': 'Skip to content',
            'w_games': 'Games',
            'w_guides': 'Guides',
            'w_notes': 'Notes',
            'w_about': 'About',
            'w_security': 'Security',
            'w_lang': 'Language',
            'navSupport': 'Support',
            'navPrivacy': 'Privacy Policy',
            'w_featured': 'Featured game  /  Ninely',
            'w_heroStart': 'A little more',
            'w_heroAccent': 'logic.',
            'w_heroCaption': 'Ninely',
            'w_playKicker': 'Browser games',
            'w_playTitle': 'Play in your browser',
            'w_dailyKicker': 'Daily Sudoku  /  Ninely',
            'w_dailyTitle': 'Today’s puzzle',
            'w_dailyDesc': 'Open the board in your browser. A new puzzle arrives each day.',
            'w_alsoPlay': 'Also playable',
            'w_deckGuide': 'Sudoku workshop',
            'w_deckGuideSub': 'Learn a solving technique',
            'w_collection': 'The collection',
            'w_fiction': 'Fiction',
            'w_learning': 'Learning apps',
            'w_ios': 'Not on the App Store yet.',
            'moreAbout': 'About, help and privacy',
            'contactTitle': 'Studio Contact & Support',
            'contactSub': 'Player inquiries, bug reports, ad privacy requests, or business correspondence:',
            'platformLine': lines['en'],
            'w_deckBay': baylight['copy']['en']['ctaBrowser'],
            'w_deckMe': me2030['copy']['en']['ctaBrowser'],
        },
        'he': {
            'w_skip': 'דלגו לתוכן',
            'w_games': 'משחקים',
            'w_guides': 'מדריכים',
            'w_notes': 'רשימות',
            'w_about': 'אודות',
            'w_security': 'אבטחה',
            'w_lang': 'שפה',
            'navSupport': 'תמיכה',
            'navPrivacy': 'מדיניות פרטיות',
            'w_featured': 'המשחק הנבחר  /  Ninely',
            'w_heroStart': 'עוד רגע של',
            'w_heroAccent': 'היגיון.',
            'w_heroCaption': 'Ninely',
            'w_playKicker': 'משחקי דפדפן',
            'w_playTitle': 'משחקים בדפדפן',
            'w_dailyKicker': 'סודוקו יומי  /  Ninely',
            'w_dailyTitle': 'החידה של היום',
            'w_dailyDesc': 'פותחים את הלוח בדפדפן. בכל יום מחכה חידה חדשה.',
            'w_alsoPlay': 'עוד בדפדפן',
            'w_deckGuide': 'סדנת סודוקו',
            'w_deckGuideSub': 'ללימוד שיטת פתרון',
            'w_collection': 'המשחקים והאפליקציות',
            'w_fiction': 'בדיוני',
            'w_learning': 'אפליקציות לימוד',
            'w_ios': 'עדיין לא ב-App Store.',
            'moreAbout': 'מידע, עזרה ופרטיות',
            'contactTitle': 'יצירת קשר ותמיכה',
            'contactSub': 'פניות שחקנים, דיווח על תקלות, בקשות פרטיות או פניות עסקיות:',
            'platformLine': lines['he'],
            'w_deckBay': baylight['copy']['he']['ctaBrowser'],
            'w_deckMe': me2030['copy']['he']['ctaBrowser'],
        },
        'ar': {
            'w_skip': 'تخطَّ إلى المحتوى',
            'w_games': 'الألعاب',
            'w_guides': 'الأدلة',
            'w_notes': 'الملاحظات',
            'w_about': 'عن الاستوديو',
            'w_security': 'الأمان',
            'w_lang': 'اللغة',
            'navSupport': 'الدعم',
            'navPrivacy': 'سياسة الخصوصية',
            'w_featured': 'اللعبة المختارة  /  Ninely',
            'w_heroStart': 'لحظة أخرى من',
            'w_heroAccent': 'المنطق.',
            'w_heroCaption': 'Ninely',
            'w_playKicker': 'ألعاب المتصفح',
            'w_playTitle': 'العب في المتصفح',
            'w_dailyKicker': 'سودوكو يومي  /  Ninely',
            'w_dailyTitle': 'لغز اليوم',
            'w_dailyDesc': 'افتح اللوح في متصفحك. ينتظرك لغز جديد كل يوم.',
            'w_alsoPlay': 'متاح أيضاً في المتصفح',
            'w_deckGuide': 'ورشة السودوكو',
            'w_deckGuideSub': 'تعلّم تقنية حل',
            'w_collection': 'الألعاب والتطبيقات',
            'w_fiction': 'خيالي',
            'w_learning': 'تطبيقات تعليمية',
            'w_ios': 'ليست على App Store بعد.',
            'moreAbout': 'معلومات ومساعدة وخصوصية',
            'contactTitle': 'التواصل والدعم',
            'contactSub': 'استفسارات اللاعبين، تقارير الأخطاء، أو المراسلات الرسمية:',
            'platformLine': lines['ar'],
            'w_deckBay': baylight['copy']['ar']['ctaBrowser'],
            'w_deckMe': me2030['copy']['ar']['ctaBrowser'],
        },
    }
    for lang in ('en', 'he', 'ar'):
        tbl = dict(base_ui[lang])
        nc = ninely['copy'][lang]
        tbl['w_ninelyLead'] = nc['lead']
        tbl['w_ninelyHub'] = nc['ctaHub']
        tbl['w_ninelyBtn'] = nc['ctaBrowser']
        tbl['w_heroCaptionSub'] = nc['caption']
        for g in games:
            if g['id'] == 'mila':
                continue
            gc = g['copy'][lang]
            tbl[f'card_tag_{g["id"]}'] = gc['tag']
            tbl[f'card_lead_{g["id"]}'] = gc['lead']
            tbl[f'card_status_{g["id"]}'] = gc['storeStatus']
            if gc.get('ctaBrowser'):
                tbl[f'card_browser_{g["id"]}'] = gc['ctaBrowser']
        translations[lang] = tbl

    n_shot = ninely['assets']['screenshots'][0]
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>aviisr games · Small mobile games, made with care</title>
<meta name="description" content="aviisr games makes Ninely, Middle East 2030, Morning Paper Route, Baylight, RayVane, Steam &amp; Petals and Mila. Six games on Google Play now, all on iPhone too, plus Steam &amp; Petals on the App Store.">
<meta name="google-site-verification" content="oh0yHwl6YiX3dvIZYH5wIyc5pM6vJMYK3q-frBAYXlY">
<meta name="google-site-verification" content="oOOd1kEtVYr2Y1KLxcsYjZZEJLcLkjKQKhZO3RPxahU">
<meta name="facebook-domain-verification" content="ujlw9q4t20ufpcquni2zjk27ozhi6c">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="google-adsense-account" content="ca-pub-2451365263828795">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<link rel="canonical" href="https://aviisrgames.com/">
<meta property="og:title" content="aviisr games · Small mobile games, made with care">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/studio.jpg">
<meta property="og:description" content="Ninely, Middle East 2030, Morning Paper Route, Baylight, RayVane, Steam &amp; Petals and Mila.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="assets/site.css">
<link rel="stylesheet" href="assets/pilot-2.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "aviisr games",
  "url": "https://aviisrgames.com/",
  "logo": "https://aviisrgames.com/apple-touch-icon.png",
  "email": "aviisr@aviisrgames.com",
  "sameAs": [
    "https://www.youtube.com/@aviisrgames"
  ]
}}
</script>
<script src="assets/i18n.js"></script>
</head>
<body class="edition page-home">
<a class="skip-link" href="#main" data-i18n="w_skip">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="#games" data-i18n="w_games">Games</a><a href="ninely/strategy/" data-i18n="w_guides">Guides</a><a href="notes/" data-i18n="w_notes">Notes</a><a href="about/" data-i18n="w_about">About</a><a href="support/" data-i18n="navSupport">Support</a></nav>
  <div class="langbox"><label for="lang-switcher" data-i18n="w_lang">Language</label><nav class="lang"></nav></div>
</div>
</header>
<main id="main">

<section class="col editionlead" aria-labelledby="h-hero">
  <div>
    <p class="kicker" data-i18n="w_featured">Featured game  /  Ninely</p>
    <h1 id="h-hero"><span data-i18n="w_heroStart">A little more</span><br><em data-i18n="w_heroAccent">logic.</em></h1>
    <p class="lead" data-i18n="w_ninelyLead">{esc(ninely["copy"]["en"]["lead"])}</p>
{store_pair(ninely, ninely["playLink"], "    ")}
    <div class="actions">
      <a class="action action-secondary" href="{esc(ninely["hub"])}"><span data-i18n="w_ninelyHub">{esc(ninely["copy"]["en"]["ctaHub"])}</span></a>
      <a class="action action-secondary" href="{esc(ninely["browser"])}" data-i18n="w_ninelyBtn">{esc(ninely["copy"]["en"]["ctaBrowser"])}</a>
    </div>
    <p class="note" data-i18n="platformLine">{esc(lines["en"])}</p>
  </div>
  <figure class="featureposter">
    <div class="poster" style="--paper:{esc(ninely["paperColor"])}">
      <span class="poster-letter" aria-hidden="true" dir="ltr">{esc(ninely["posterLetter"])}</span>
      <span class="poster-ring" aria-hidden="true"></span>
      <img class="capture" src="{esc(n_shot["src"])}" alt="{esc(n_shot["alt"]["en"])}" width="{n_shot["width"]}" height="{n_shot["height"]}" fetchpriority="high">
    </div>
    <figcaption><span data-i18n="w_heroCaption">Ninely</span><span data-i18n="w_heroCaptionSub">{esc(ninely["copy"]["en"]["caption"])}</span></figcaption>
  </figure>
</section>

<section id="play-now" class="col playhero" aria-labelledby="h-play">
  <p class="kicker" data-i18n="w_playKicker">Browser games</p>
  <h2 id="h-play" data-i18n="w_playTitle">Play in your browser</h2>
  <div class="playlayout">
    <div class="playfocus">
      <div>
        <p class="kicker" data-i18n="w_dailyKicker">Daily Sudoku  /  Ninely</p>
        <h3 data-i18n="w_dailyTitle">Today’s puzzle</h3>
        <p data-i18n="w_dailyDesc">Open the board in your browser. A new puzzle arrives each day.</p>
        <a class="action" href="{esc(ninely["browser"])}" data-i18n="w_ninelyBtn">{esc(ninely["copy"]["en"]["ctaBrowser"])}</a>
      </div>
      <img class="playscreen" src="{esc(n_shot["src"])}" alt="" width="{n_shot["width"]}" height="{n_shot["height"]}" loading="lazy" decoding="async">
    </div>
    <div class="playlist">
      <h3 data-i18n="w_alsoPlay">Also playable</h3>
{chr(10).join(deck_html)}
    </div>
  </div>
</section>

<section class="col block" id="games" aria-labelledby="h-collection">
  <h2 id="h-collection" data-i18n="w_collection">The collection</h2>
  <div class="collection">
{chr(10).join(cards_html)}
  </div>
  <h2 class="learning" data-i18n="w_learning">Learning apps</h2>
  <div class="collection">
{chr(10).join(learning_html)}
  </div>
</section>

<section class="col studio" id="about-games" data-en-only lang="en" dir="ltr" aria-labelledby="h-aboutgames">
  <div class="card">
    <h2 id="h-aboutgames">What each game is about</h2>
    <p>aviisr games is a one-person studio, and every title here is small on purpose. This is a short tour of what you will find, with links to the pages that explain how each game works.</p>
    <p><strong>Ninely</strong> is a sudoku game that explains itself. When you ask for a hint, it names the technique and shows why the move works, and every puzzle is graded by the hardest human technique it needs, never by guessing. The <a href="ninely/strategy/">sudoku guides</a> teach those techniques one at a time, and two notes describe <a href="notes/ninely-daily-puzzle/">how the daily puzzle is made</a> and <a href="notes/ninely-technique-ladder/">how difficulty is graded</a>.</p>
    <p><strong>Middle East 2030</strong> is a political strategy game set in an invented 2030, and every event in it is fiction. You pick one of eight capitals, make one decision a month and read the morning paper to see what it did. The <a href="middle-east-2030/briefing/">3-month briefing</a> runs in your browser, and the <a href="middle-east-2030/guide/">chair guide</a> and a <a href="notes/middle-east-2030-design/">design note</a> explain the thinking behind it.</p>
    <p><strong>Baylight</strong> is a one-thumb sorting puzzle: tap a bay, match the colors and ship the truck. The browser docks are checked by a solver before they ship, which the <a href="notes/baylight-dock-solver/">dock solver note</a> walks through.</p>
    <p><strong>Morning Paper Route</strong> is a bike arcade game. You steer with one thumb, throw with the other, and a ride lasts a minute or two over seven authored days that get faster. See <a href="notes/morning-paper-route-design/">how it was designed</a>.</p>
    <p><strong>RayVane</strong> is a light puzzle. You turn arrows on roofs so the beam of light bounces off the arrows and the walls, and you light every lamp in few turns. It has 100 puzzles in four districts, each one checked by a solver, a new Daily puzzle every day, and 14 languages. The <a href="notes/rayvane-light-puzzles/">design note</a> describes how the version 1 levels were built and checked.</p>
    <p><strong>Steam &amp; Petals</strong> is a cozy teahouse game on the App Store. You listen to guests on a misty pier, brew the tea that fits their story, and watch each memory draw itself in steam.</p>
    <p><strong>Mila</strong> helps Hebrew-speaking children in grades 1 to 6 practise English through words, sounds and short stories, with printable worksheets for use away from the screen.</p>
    <p>New here? Start with the <a href="about/">About page</a> to see how we work, or read the <a href="notes/">studio notes</a> for the engineering behind the puzzles.</p>
  </div>
</section>

<section id="studio" class="col studio" aria-labelledby="h-studio">
  <div class="card">
    <h2 id="h-studio" data-i18n="contactTitle">Studio Contact &amp; Support</h2>
    <p data-i18n="contactSub">Player inquiries, bug reports, ad privacy requests, or business correspondence:</p>
    <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
  </div>
</section>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="about/" data-i18n="w_about">About</a> · <a href="notes/" data-i18n="w_notes">Notes</a> · <a href="support/" data-i18n="navSupport">Support</a> · <a href="privacy/" data-i18n="navPrivacy">Privacy Policy</a> · <a href="terms/">Terms</a> · <a href="mila/cancel/" hreflang="he" lang="he">ביטול עסקה או מנוי</a> · <a href="accessibility/">Accessibility</a> · <a href="press/" hreflang="en" lang="en">Press</a> · <a href="app-ads.txt">app-ads.txt</a> · <a href="ads.txt">ads.txt</a> · <a href=".well-known/security.txt" data-i18n="w_security">Security</a> · <a href="/pagetease/">PageTease (18+)</a></div>
  </div>
</footer>
</main>
<script>
(function () {{
  'use strict';

  var translations = {json.dumps(translations, ensure_ascii=False, indent=2)};

  var TITLES = {{
    en: "aviisr games · Small mobile games, made with care",
    he: "aviisr games · משחקי מובייל קטנים, עשויים בקפידה",
    ar: "aviisr games · ألعاب هاتف صغيرة، مصنوعة بعناية"
  }};

  AviisrI18n.init({{
    supported: ['en', 'he', 'ar'],
    translations: translations,
    defaultLang: 'en',
    onLanguageChange: function (lang) {{
      document.title = TITLES[lang] || TITLES.en;
    }}
  }});
}})();
</script>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="assets/site.js" defer></script>
</body>
</html>
'''


def render_ninely(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    n = by_id['ninely']
    siblings = [by_id['middle-east-2030'], by_id['baylight']]
    shots = n['assets']['screenshots']

    def shot_strip(lang, eager_first=False):
        aria = {'en': 'Ninely screenshots', 'he': 'צילומי מסך של Ninely', 'ar': 'لقطات شاشة من Ninely'}[lang]
        imgs = []
        for idx, s in enumerate(shots):
            attr = 'fetchpriority="high"' if (eager_first and idx == 0) else 'loading="lazy"'
            imgs.append(
                f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
                f'{attr} decoding="async" alt="{esc(s["alt"][lang])}">'
            )
        dir_attr = ' dir="rtl"' if lang in ('he', 'ar') else ''
        return (
            f'      <div data-lang="{lang}" lang="{lang}"{dir_attr}>'
            f'<div class="screens" role="region" aria-label="{esc(aria)}" tabindex="0">'
            + ''.join(imgs) + '</div></div>'
        )

    more_items = []
    for sib in siblings:
        key = 'w_meH' if sib['id'] == 'middle-east-2030' else 'w_bayH'
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b>{esc(sib["storeTitle"])}</b><span data-i18n="{key}">{esc(sib["copy"]["en"]["headline"])}</span></span></a></li>'
        )

    hub_translations = {
        'en': {
            'w_skip': 'Skip to content',
            'w_games': 'Games',
            'w_lang': 'Language',
            'w_tagNinely': n['copy']['en']['tag'],
            'w_ninelyH': n['copy']['en']['headline'],
            'w_ninelyBtn': n['copy']['en']['ctaBrowser'],
            'w_storeStatus': n['copy']['en']['storeStatus'],
            'w_freeLine': FREE_LINE['en'],
            'w_meH': siblings[0]['copy']['en']['headline'],
            'w_bayH': siblings[1]['copy']['en']['headline'],
            'w_guides': 'Strategy guides',
            'w_more': 'More from aviisr games',
        },
        'he': {
            'w_skip': 'דלגו לתוכן',
            'w_games': 'משחקים',
            'w_lang': 'שפה',
            'w_tagNinely': n['copy']['he']['tag'],
            'w_ninelyH': n['copy']['he']['headline'],
            'w_ninelyBtn': n['copy']['he']['ctaBrowser'],
            'w_storeStatus': n['copy']['he']['storeStatus'],
            'w_freeLine': FREE_LINE['he'],
            'w_meH': siblings[0]['copy']['he']['headline'],
            'w_bayH': siblings[1]['copy']['he']['headline'],
            'w_guides': 'מדריכי אסטרטגיה',
            'w_more': 'עוד מ-aviisr games',
        },
        'ar': {
            'w_skip': 'تخطَّ إلى المحتوى',
            'w_games': 'الألعاب',
            'w_lang': 'اللغة',
            'w_tagNinely': n['copy']['ar']['tag'],
            'w_ninelyH': n['copy']['ar']['headline'],
            'w_ninelyBtn': n['copy']['ar']['ctaBrowser'],
            'w_storeStatus': n['copy']['ar']['storeStatus'],
            'w_freeLine': FREE_LINE['ar'],
            'w_meH': siblings[0]['copy']['ar']['headline'],
            'w_bayH': siblings[1]['copy']['ar']['headline'],
            'w_guides': 'أدلة الاستراتيجيات',
            'w_more': 'المزيد من aviisr games',
        },
    }

    return f'''<!doctype html>
<html lang="en">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(n["storeTitle"])} · Sudoku with hints that teach</title>
<link rel="canonical" href="https://aviisrgames.com/ninely/">
<meta name="description" content="Ninely: Sudoku that explains every move. Get it on Google Play or the App Store, play the daily puzzle in your browser, or get help and privacy information.">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(n["storeTitle"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/ninely/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/ninely.jpg">
<meta property="og:description" content="{esc(n["copy"]["en"]["lead"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/hub.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "Ninely: Sudoku & Logic Puzzle",
  "description": "Sudoku that explains every move. Smart Hints teach the logic step by step, with a new daily puzzle every day.",
  "url": "https://aviisrgames.com/ninely/",
  "genre": ["Puzzle", "Logic"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": ["en", "he", "ar", "ja", "ko", "de", "fr", "nl", "es", "pt-BR", "zh-TW", "zh-CN", "it", "ru", "sv", "da", "nb", "fi"],
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }},
  "sameAs": [
    "https://play.google.com/store/apps/details?id=com.aviisrgames.ninely",
    "{esc(n["appStore"]["url"])}"
  ]
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main" data-i18n="w_skip">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="/" data-i18n="w_games">Games</a><a href="strategy/" data-i18n="w_guides">Strategy guides</a><a href="/support/" data-i18n="navSupport">Support</a></nav>
  <div class="langbox"><label for="lang-switcher" data-i18n="w_lang">Language</label><nav class="lang"></nav></div>
</div>
</header>
<main id="main">
<section class="mast" data-world="ninely" aria-labelledby="h-hub">
  <div class="col wrap">
    <div class="spread">
      <div class="copy">
        <span class="tag" data-i18n="w_tagNinely">{esc(n["copy"]["en"]["tag"])}</span>
        <div class="id"><img src="/{esc(n["assets"]["icon"])}" alt="" width="{n["assets"]["iconWidth"]}" height="{n["assets"]["iconHeight"]}"><h1 id="h-hub">{esc(n["storeTitle"])}</h1></div>
        <p class="hl" data-i18n="w_ninelyH">{esc(n["copy"]["en"]["headline"])}</p>
        <p class="lead" data-lang="en" lang="en">{esc(n["copy"]["en"]["hubLead"])}</p>
        <p class="lead" data-lang="he" lang="he" dir="rtl">{esc(n["copy"]["he"]["hubLead"])}</p>
        <p class="lead" data-lang="ar" lang="ar" dir="rtl">{esc(n["copy"]["ar"]["hubLead"])}</p>
        <p class="note" data-i18n="w_storeStatus" data-verified="{esc(n["verifiedOn"])}">{esc(hub_translations["en"]["w_storeStatus"])}</p>
{store_pair(n, n["hubPlayLink"], "        ")}
        <p class="note" data-i18n="w_freeLine">{FREE_LINE["en"]}</p>
        <div class="acts">
          <a class="btn" href="play/" data-i18n="w_ninelyBtn">{esc(n["copy"]["en"]["ctaBrowser"])}</a>
        </div>
      </div>
      <div class="shots">
{shot_strip("en", eager_first=True)}
{shot_strip("he")}
{shot_strip("ar")}
      </div>
    </div>
  </div>
</section>

<div class="col hubbody">
{store_text(n, n["hubPlayLink"], "mid", "  ")}
  <div data-lang="en" lang="en"><ul class="benefits"><li>Smart Hints explain the logic behind every move, so you learn instead of guessing.</li><li>Practice each technique in short drills and track your mastery.</li><li>A fresh daily challenge and five levels, from Easy to Master.</li></ul></div>
  <div data-lang="he" lang="he" dir="rtl"><ul class="benefits"><li>רמזים חכמים מסבירים את ההיגיון מאחורי כל צעד, כך שלומדים במקום לנחש.</li><li>תרגול כל טכניקה בתרגילים קצרים ומעקב אחר ההתקדמות.</li><li>אתגר יומי חדש וחמש רמות קושי, מקל ועד מאסטר.</li></ul></div>
  <div data-lang="ar" lang="ar" dir="rtl"><ul class="benefits"><li>تلميحات ذكية تشرح المنطق وراء كل خطوة، فتتعلّم بدل أن تخمّن.</li><li>تدرّب على كل تقنية في تمارين قصيرة وتابع تقدّمك.</li><li>تحدٍّ يومي جديد وخمسة مستويات، من السهل إلى الخبير.</li></ul></div>
  <ul class="hublinks"><li><a href="play/" data-i18n="tryInBrowser">Play in your browser</a></li><li><a href="strategy/" data-i18n="w_guides">Strategy guides</a></li></ul>
  <div class="qr-handoff"><img src="/assets/qr/ninely.svg" alt="QR code that opens this page on your phone" width="112" height="112"><p data-i18n="qrText">On a computer? Point your phone camera at the code to open this page on your phone, then tap Google Play or App Store.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more" data-i18n="w_more">More from aviisr games</h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>

  <section class="help" aria-labelledby="h-help">
    <h2 id="h-help" data-i18n="navSupport">Support</h2>
    <div data-lang="en" lang="en">
<p>Questions, problems or ideas? Write to us:</p>
<p class="mail"><a href="mailto:aviisr@aviisrgames.com?subject=Ninely%20support">aviisr@aviisrgames.com</a></p>
<p>Tip: in the game, <b>Settings &gt; Send feedback</b> writes the email for you and can attach a technical log. It helps us fix problems faster.</p>
<h2>Ads and privacy</h2>
<p>Choose personalized or non-personalized ads in <b>Settings</b>. You see the same number of ads either way. Usage statistics can be turned off in <b>Settings</b>. See the <a href="privacy.html">privacy policy</a>.</p>
<h2>Purchases</h2>
<p>Bought Ninely Pro (or, in earlier versions, Remove Ads or VIP) on another device or after reinstalling? Use <b>Settings &gt; Restore purchases</b>.</p>
    </div>
    <div data-lang="he" lang="he" dir="rtl">
<p>שאלות, תקלות או רעיונות? כתבו לנו:</p>
<p class="mail"><a href="mailto:aviisr@aviisrgames.com?subject=Ninely%20support">aviisr@aviisrgames.com</a></p>
<p>טיפ: במשחק, <b>הגדרות &gt; שליחת משוב</b> מכין את הדוא"ל ויכול לצרף יומן טכני. זה עוזר לנו לתקן מהר יותר.</p>
<h2>פרסומות ופרטיות</h2>
<p>אפשר לבחור פרסומות מותאמות או לא מותאמות ב<b>הגדרות</b>. מספר הפרסומות זהה בכל מקרה. את סטטיסטיקת השימוש אפשר לכבות ב<b>הגדרות</b>. פרטים ב<a href="privacy.html#he">מדיניות הפרטיות</a>.</p>
<h2>רכישות</h2>
<p>קנית Ninely Pro (או, בגרסאות קודמות, הסרת פרסומות או VIP) במכשיר אחר או לפני התקנה מחדש? <b>הגדרות &gt; שחזור רכישות</b>.</p>
    </div>
    <div data-lang="ar" lang="ar" dir="rtl">
<p>أسئلة أو مشكلات أو أفكار؟ راسلنا:</p>
<p class="mail"><a href="mailto:aviisr@aviisrgames.com?subject=Ninely%20support">aviisr@aviisrgames.com</a></p>
<p>نصيحة: في اللعبة، <b>الإعدادات &gt; إرسال ملاحظات</b> يجهّز الرسالة ويمكنه إرفاق سجل تقني. يساعدنا ذلك على إصلاح المشكلات بسرعة.</p>
<h2>الإعلانات والخصوصية</h2>
<p>اختر إعلانات مخصصة أو غير مخصصة من <b>الإعدادات</b>. عدد الإعلانات هو نفسه في الحالتين. ويمكن إيقاف إحصائيات الاستخدام من <b>الإعدادات</b>. التفاصيل في <a href="privacy.html#ar">سياسة الخصوصية</a>.</p>
<h2>المشتريات</h2>
<p>اشتريت Ninely Pro (أو «إزالة الإعلانات» أو VIP في الإصدارات السابقة) على جهاز آخر أو قبل إعادة التثبيت؟ <b>الإعدادات &gt; استعادة المشتريات</b>.</p>
    </div>
  </section>
  <section class="about" style="margin-top:32px" lang="en" dir="ltr" aria-labelledby="h-about">
    <h2 id="h-about">Why Ninely teaches instead of just checking</h2>
    <p>Most sudoku apps tell you a number is wrong and stop there. We built Ninely around a different question: when you are stuck, what is the next piece of reasoning you are missing? A Smart Hint names the technique, points at the cells involved and explains why the move is safe, so each hint is a small lesson you can reuse on the next puzzle.</p>
    <p>The five levels, from Easy to Master, are tied to the techniques a puzzle needs rather than to how few clues it shows. An Easy board can be finished with singles alone. Hard boards ask for pairs, and the top levels expect triples or fish patterns such as X-Wing and Swordfish. Moving up therefore means learning something new, not just playing faster.</p>
    <p>To play well, work in a steady order. Scan for singles first, add pencil marks only when the easy moves are gone, and remove a digit from the notes as soon as you place it. Treat a hint as feedback: ask which technique it used, and try to find the same pattern yourself next time. Short drills for each technique help it stick.</p>
    <p>The daily puzzle gives everyone the same board, so it works as a ten-minute habit. If you would rather read first, the <a href="strategy/how-to-solve-sudoku/">step-by-step solving guide</a> covers the whole ladder in plain language.</p>
    <p>Want to talk through techniques with other players? <a href="/go/nfb-en-hub/">Learn Sudoku Techniques</a> is a small public Facebook group run by the solo developer of Ninely at aviisr games. You do not need the app to join.</p>
  </section>
{store_text(n, n["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="/support/" data-i18n="navSupport">Support</a> · <a href="privacy.html" data-i18n="navPrivacy">Privacy Policy</a> · <a href="/" data-i18n="navAllGames">All Games</a></div>
  </div>
</footer>
</main>
<script src="../assets/i18n.js"></script>
<script>
  AviisrI18n.init({{
    supported: ['en', 'he', 'ar'],
    defaultLang: 'en',
    translations: {json.dumps(hub_translations, ensure_ascii=False, indent=4)}
  }});
</script>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="../assets/site.js" defer></script>
</body>
</html>
'''


def render_mila(reg):
    m = next(g for g in reg['games'] if g['id'] == 'mila')
    icon_rel = m['assets']['icon'].removeprefix('mila/')
    story_shot = m['assets']['screenshots'][0]
    home_shot = m['assets']['screenshots'][1]
    words_shot = m['assets']['screenshots'][2]

    # Worksheet cards generated directly from site/games.json (A07 parity)
    ws_cards = []
    ws_he = {}
    ws_en = {}
    for w in m['worksheets']:
        g = w['grade']
        ws_he[f'print{g}Title'] = w['heTitle']
        ws_he[f'print{g}Desc'] = w['heDesc']
        ws_he[f'print{g}Btn'] = w['heBtn']
        ws_en[f'print{g}Title'] = w['enTitle']
        ws_en[f'print{g}Desc'] = w['enDesc']
        ws_en[f'print{g}Btn'] = w['enBtn']
        ws_cards.append(
            f'          <div class="card print-card">\n'
            f'            <h3 data-i18n="print{g}Title">{esc(w["heTitle"])}</h3>\n'
            f'            <p data-i18n="print{g}Desc">{esc(w["heDesc"])}</p>\n'
            f'            <a class="btn-print-sheet" href="{esc(w["href"])}" data-i18n="print{g}Btn">{esc(w["heBtn"])}</a>\n'
            f'          </div>'
        )

    translations = {
        'he': {
            'skipLink': 'דילוג לתוכן',
            'navFamily': 'למשפחות',
            'navWorksheets': 'דפי עבודה להדפסה',
            'navSupport': 'תמיכה במילה',
            'navPrivacy': 'פרטיות',
            'navAllGames': 'כל המשחקים',
            'heroKicker': 'מילה · אנגלית לכיתות א׳–ו׳',
            'milaHeroStart': 'מילה: אפליקציה ללימוד',
            'milaHeroAccent': 'אנגלית לילדים',
            'milaHeroLead': m['copy']['he']['lead'],
            'storeStatus': m['copy']['he']['storeStatus'],
            'screenCap1': story_shot['alt']['he'],
            'screenCap2': home_shot['alt']['he'],
            'screenCap3': words_shot['alt']['he'],
            'sampleTitle': 'פעילות לדוגמה מתוך מילה',
            'sampleSub': 'כרטיסיית אוצר מילים והבנת הנקרא — האזנה איטית, תרגום עברי בלחיצה ומשפט דוגמה:',
            'sampleWordTrans': 'כלב',
            'sampleSentHeb': 'לדן יש כלב ידידותי.',
            'sampleNote': 'בלי עונשים ובלי פסילות: אחרי טעות מקבלים רמז ברור והסבר בעברית.',
            'curriculumTitle': 'התאמה לכיתות א׳–ו׳ ורשימות משרד החינוך',
            'curriculumDesc': 'באפליקציה 1,270 מילים בארבע רמות. מכיתה ג׳ מתרגלים גם מילים לפי רשימות משרד החינוך Pre-Band I ו-Band I. מילה אינה קשורה למשרד החינוך.',
            'grade12Badge': 'כיתות א׳–ב׳',
            'grade12Title': 'אנגלית בעל פה וללא קריאה',
            'grade12Desc': 'צלילים, אותיות ה-ABC והאזנה למילים ראשונות עם תמונות ברורות. הרמזים והעידוד מוקראים בקול בעברית (בכיתות א׳–ב׳ אין רשימת מילים רשמית של משרד החינוך).',
            'grade3Badge': 'כיתה ג׳',
            'grade3Title': 'אותיות, צלילים ומילים ראשונות',
            'grade3Desc': 'היכרות עם אותיות באנגלית, צלילים, אותיות ניקוד, מילים ראשונות (Pre-Band I), שיעורי קריאה קצרים "מצלילים לקריאה" והכתבה.',
            'grade4Badge': 'כיתה ד׳',
            'grade4Title': 'אוצר מילים וסיפורים קצרים',
            'grade4Desc': 'מילים מרשימת Pre-Band I, סיפורים קצרים להבנת הנקרא עם הקראה ותרגום לעברית, שיעורי קריאה והכתבה.',
            'grade56Badge': 'כיתות ה׳–ו׳',
            'grade56Title': 'אוצר מילים והבנת הנקרא',
            'grade56Desc': 'מילים מרשימת Band I, השלמת משפטים, סיפורים קצרים (54 סיפורים בסך הכל) עם בניית משפט על סיפור, הכתבה, אתגר השבוע שההורה מפעיל ואתגר האלופים.',
            'newTitle': 'חדש בגרסה 1.7.3',
            'new1': 'יותר מילים חדשות: באימון היומי יש לפחות 2 מילים חדשות, ורק כשמצטברות הרבה חזרות מתרגלים קודם את מה שכבר למדנו.',
            'new2': 'מילה שאין לה תרגיל כתיבה נחשבת למילה שנלמדה אחרי תשובות נכונות ב-4 ימים שונים.',
            'new3': 'בהשלמת משפט, המילה החסרה כבר לא נשמעת לפני התשובה. אין יותר תמונות כפולות באותה שאלה, וההקראה נעצרת כשעוברים הלאה.',
            'new4': 'ההתקדמות מוגנת יותר כשנגמר המקום במכשיר, ותיקונים למכשירים ישנים.',
            'pillarsTitle': 'רכישה חד-פעמית ופרטיות ללא פשרות',
            'pillarsSub': 'במילה אין פרסומות, אין מנוי חודשי ואין כלי מעקב או אנליטיקה.',
            'pil1Title': 'בלי פרסומות',
            'pil1Desc': 'אפס פרסומות קופצות, אפס סרטוני שיווק ואפס קידום משחקים אחרים.',
            'pil2Title': 'רכישה חד-פעמית (₪69.90)',
            'pil2Desc': 'מתחילים בחינם (10 מילים בכל קבוצה, לוח ABC ודוגמאות סיפור). הגרסה המלאה נפתחת בתשלום חד-פעמי מאחורי שער הורים.',
            'pil3Title': 'הלמידה נשמרת במכשיר',
            'pil3Desc': 'נתוני התרגול נשמרים במכשיר ועשויים להיכלל בגיבוי iCloud או Android. איננו שולחים אותם לשרתים שלנו. כשהורה מחבר מכשיר נוסף במשפחה, אישור הרכישה ומזהים אקראיים של המכשירים נשלחים לשרת שלנו. החנות מודיעה לנו על רכישות והחזרים. הפרטים במדיניות הפרטיות.',
            'privacyLink': 'לקריאת מדיניות הפרטיות המלאה של מילה ←',
            'printTitle': 'כרטיסיות ודפי עבודה להדפסה בבית',
            'guideLink': 'מדריך להורים: איך לתרגל אנגלית בבית בכיתה ג׳ ←',
            'printSub': 'בחרו את השכבה המדויקת — דף העבודה ומפתח התשובות נפתחים בהתאמה מלאה לשכבה שנבחרה.',
            'faqTitle': 'שאלות נפוצות',
            'faq1Q': 'לאילו כיתות האפליקציה מתאימה?',
            'faq1A': 'האפליקציה נבנתה במיוחד עבור ילדים בכיתות א׳ עד ו׳ בישראל. התוכן מותאם לשנת הלימודים וגם לתרגול קצר בחופשות.',
            'faq2Q': 'האם האפליקציה דורשת חיבור לאינטרנט?',
            'faq2A': 'לא. כל אוצר המילים, ההקלטות הקוליות והסיפורים שמורים בתוך האפליקציה. ניתן לתרגל ללא רשת.',
            'faq3Q': 'האם אפשר להשתמש בכמה ילדים באותו מכשיר?',
            'faq3A': 'כן. באזור ההורים תוכלו להוסיף פרופיל לכל ילד, עם רצף אימון ודו״ח שבועי נפרד. הרכישה מכסה את כל הילדים במכשיר.',
            'faq5Q': 'איך עובדת ההכתבה?',
            'faq5A': 'באזור ההורים בוחרים 5 עד 10 מילים מהמאגר. הילד או הילדה שומעים כל מילה ומקלידים אותה, ומילים שהיו קשות חוזרות בסבב נוסף. ההכתבה זמינה מכיתה ג׳.',
            'faq4Q': 'איך יוצרים קשר אם יש שאלה?',
            'faq4Pre': 'אפשר לכתוב אלינו ישירות לכתובת',
            'faq4Mid': 'או לבקר ב',
            'faq4Support': 'עמוד התמיכה של מילה',
            'footerCopy': '© aviisr games. כל הזכויות שמורות.',
            'footerNonAffil': 'מילה היא אפליקציה עצמאית שפותחה על ידי aviisr games לתרגול בבית לצד בית הספר, ואינה קשורה למשרד החינוך.',
            **ws_he,
        },
        'en': {
            'skipLink': 'Skip to content',
            'navFamily': 'For families',
            'navWorksheets': 'Worksheets (HE/EN)',
            'navSupport': 'Mila support',
            'navPrivacy': 'Privacy',
            'navAllGames': 'All Games',
            'heroKicker': 'Mila · English for Grades 1–6',
            'milaHeroStart': 'Mila: an English app',
            'milaHeroAccent': 'for Hebrew-speaking kids',
            'milaHeroLead': m['copy']['en']['lead'],
            'storeStatus': m['copy']['en']['storeStatus'],
            'screenCap1': story_shot['alt']['en'],
            'screenCap2': home_shot['alt']['en'],
            'screenCap3': words_shot['alt']['en'],
            'sampleTitle': 'Sample Activity Inside Mila',
            'sampleSub': 'A vocabulary & story card — clear pronunciation, instant Hebrew tap-translation, and an example sentence:',
            'sampleWordTrans': 'כלב (dog)',
            'sampleSentHeb': 'לדן יש כלב ידידותי.',
            'sampleNote': 'No penalties or lockouts: mistakes show a clear hint and Hebrew explanation.',
            'curriculumTitle': 'Grades 1–6 Alignment & Curriculum Fit',
            'curriculumDesc': 'Mila includes 1,270 words across four bands. From grade 3, words align with Ministry of Education Pre-Band I and Band I lists (Mila is independent and not affiliated with the Ministry).',
            'grade12Badge': 'Grades 1–2',
            'grade12Title': 'Spoken English before reading',
            'grade12Desc': 'Phonics, ABC letters, and listening to first words with clear pictures. Hints and encouragement are read aloud in Hebrew (grades 1–2 have no official Ministry word list).',
            'grade3Badge': 'Grade 3',
            'grade3Title': 'Letters, sounds and first words',
            'grade3Desc': 'English letters, sounds, vowels, first Pre-Band I words, short reading lessons ("From sounds to reading") and dictation.',
            'grade4Badge': 'Grade 4',
            'grade4Title': 'Vocabulary and short stories',
            'grade4Desc': 'Pre-Band I words, short reading-comprehension stories with read-aloud and Hebrew translation, reading lessons and dictation.',
            'grade56Badge': 'Grades 5–6',
            'grade56Title': 'Vocabulary and reading comprehension',
            'grade56Desc': 'Band I words, sentence completion, 54 illustrated short stories with sentence building, dictation, a weekly challenge that a parent switches on, and the Champions Challenge.',
            'newTitle': 'New in version 1.7.3',
            'new1': 'More new words: daily practice brings at least 2 new words, and pauses them only when many reviews are waiting.',
            'new2': 'Words with no spelling exercise are mastered after correct answers on 4 different days.',
            'new3': 'In sentence completion, the missing word is no longer spoken before the answer. No more repeated pictures in one question, and speech stops when you move on.',
            'new4': 'Progress is better protected when the device runs out of space, plus fixes for older devices.',
            'pillarsTitle': 'Fair One-Time Purchase & Privacy',
            'pillarsSub': 'Mila has zero ads, no monthly subscription, and zero third-party trackers.',
            'pil1Title': 'Zero Ads',
            'pil1Desc': 'No pop-ups, no video ads, and no cross-promotion to other studio games.',
            'pil2Title': 'One-Time Purchase (₪69.90)',
            'pil2Desc': 'Start free (10 words per band, ABC board, and story samples). Unlock all content once behind a parent math gate.',
            'pil3Title': 'Learning stays on your device',
            'pil3Desc': 'Practice data is saved on your device and may be included in an iCloud or Android backup. We do not send it to our servers. When a parent links another family device, the purchase receipt and random device IDs are sent to our server. The store notifies us of purchases and refunds. Details are in the privacy policy.',
            'privacyLink': 'Read Mila’s full privacy policy →',
            'printTitle': 'Printable Practice Sheets (Hebrew & English)',
            'guideLink': 'Parents’ guide: English practice at home in grade 3 (in Hebrew) →',
            'printSub': 'Pick the exact grade below. Note for adults: the printable sheets and answer keys are intentionally written in Hebrew and English for Hebrew-speaking learners.',
            'faqTitle': 'Frequently Asked Questions',
            'faq1Q': 'Which school grades is Mila designed for?',
            'faq1A': 'Mila is designed for Hebrew-speaking children in grades 1 through 6 in Israel, covering school-year vocabulary and short holiday refreshers.',
            'faq2Q': 'Does Mila require an internet connection?',
            'faq2A': 'No. All vocabulary, audio recordings, and stories are stored inside the app so children can practice offline anywhere.',
            'faq3Q': 'Can multiple children use the same device?',
            'faq3A': 'Yes. Inside the Parent Area you can add separate child profiles with individual streaks and weekly reports. The one-time unlock covers every child on the device.',
            'faq5Q': 'How does dictation work?',
            'faq5A': 'In the parent area you pick 5 to 10 words from the app\'s word list. The child hears each word and types it, and words that were hard come back in an extra round. Dictation is available from grade 3.',
            'faq4Q': 'How do we reach support?',
            'faq4Pre': 'Email us directly at',
            'faq4Mid': 'or visit the',
            'faq4Support': 'Mila support page',
            'footerCopy': '© aviisr games. All rights reserved.',
            'footerNonAffil': 'Mila is an independent app developed by aviisr games for home English practice alongside school. It is not affiliated with the Ministry of Education.',
            **ws_en,
        },
    }

    return f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
  <meta charset="utf-8">
  <link rel="icon" href="assets/icon-apple-il-128.webp" type="image/webp">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>אפליקציית מילה - אנגלית לילדים בכיתות א׳–ו׳</title>
  <meta name="description" content="אפליקציית מילה ללימוד אנגלית לילדים דוברי עברית בכיתות א׳–ו׳: אוצר מילים, צלילים וסיפורים, עם הסברים בעברית. מתחילים בחינם, בלי פרסומות ובלי מנוי.">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
  <link rel="canonical" href="https://aviisrgames.com/mila/">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://aviisrgames.com/mila/">
  <meta property="og:title" content="אפליקציית מילה - אנגלית לילדים בכיתות א׳–ו׳">
  <meta property="og:description" content="תרגול אנגלית בבית לילדים דוברי עברית. מילים, צלילים וסיפורים קצרים. בלי פרסומות או מנוי.">
  <meta property="og:image" content="https://aviisrgames.com/mila/assets/og-mila.png">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "מילה - אנגלית לילדים",
    "alternateName": ["אפליקציית מילה", "Mila - English for Kids"],
    "description": "English practice for Hebrew-speaking children in grades 1–6. Practice works offline. No ads or subscriptions.",
    "url": "https://aviisrgames.com/mila/",
    "applicationCategory": "EducationalApplication",
    "inLanguage": ["he", "en"],
    "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }}
  }}
  </script>
  <style>
    :root {{
      --cream:#faf5ff;--ink:#1e1435;--muted:#4f436b;--lilac:#d3b8fa;--accent:#5b21b6;--accent-dark:#43138c;
      --line:#d8c8ef;--surface:#ffffff;--success:#047857;
      --body:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Arial Hebrew",Arial,sans-serif;
      --serif:"Iowan Old Style",Baskerville,Georgia,"Times New Roman",serif;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--cream); color:var(--ink); font:400 1rem/1.6 var(--body); }}
    img {{ display:block; max-width:100%; }}
    a {{ color:var(--accent); font-weight:650; text-decoration-thickness:1px; text-underline-offset:.18em; }}
    a:hover {{ text-decoration-thickness:2px; }}
    :focus-visible {{ outline:3px solid #1e3a8a; outline-offset:3px; box-shadow:0 0 0 5px #fff; }}
    .skip-link {{ position:absolute; inset-inline-start:12px; top:-80px; z-index:99; background:#1e1435; color:#fff; padding:10px 14px; border-radius:8px; text-decoration:none; }}
    .skip-link:focus {{ top:8px; }}
    .wrap {{ width:min(92%,1200px); margin-inline:auto; }}
    header {{ border-block-end:1px solid var(--line); background:var(--cream); }}
    .bar {{ display:flex; flex-wrap:wrap; align-items:center; gap:8px 20px; min-height:74px; padding-block:8px; }}
    .brand {{ margin-inline-end:auto; display:inline-flex; align-items:center; min-height:44px; }}
    .brand img {{ width:128px; height:36px; }}
    .nav-links {{ display:flex; flex-wrap:wrap; align-items:center; gap:6px 18px; }}
    .nav-links a {{ display:inline-flex; align-items:center; min-height:44px; color:var(--ink); text-decoration:none; font-size:.96rem; }}
    .nav-links a:hover {{ text-decoration:underline; }}
    .lang-switcher {{ min-height:44px; padding-inline:10px; border:1px solid var(--line); border-radius:8px; background:#fff; color:var(--ink); font:inherit; }}

    .spread {{ display:grid; grid-template-columns:1.08fr .92fr; gap:4.5%; align-items:center; padding-block:clamp(28px,4vw,54px); border-block-end:1px solid var(--ink); }}
    .kicker {{ display:flex; align-items:center; gap:12px; margin:0 0 14px; font-weight:750; font-size:.86rem; color:var(--muted); }}
    .familyicon {{ width:50px; height:50px; border-radius:12px; border:1px solid var(--line); }}
    h1 {{ margin:0; font:800 clamp(2.4rem,5.2vw,4.3rem)/1.06 var(--body); letter-spacing:-.025em; color:var(--ink); }}
    html[lang=en] h1 {{ font-family:var(--serif); font-weight:600; }}
    h1 em {{ font-style:normal; color:var(--accent); }}
    .lead {{ margin:16px 0 0; font-size:clamp(1.08rem,1.5vw,1.25rem); max-width:40ch; }}
    .store-status {{ margin:12px 0 0; font-size:.9rem; font-weight:700; color:var(--accent-dark); }}
    .stores {{ display:flex; flex-wrap:wrap; align-items:center; gap:2px 12px; margin-top:20px; }}
    .stores a {{ display:inline-flex; align-items:center; min-height:44px; }}
    .stores .appstore-badge img {{ height:44px; width:auto; max-width:none; }}
    .stores .play-badge {{ margin-inline-start:-11px; }}
    .stores .play-badge img {{ height:66px; width:auto; max-width:none; }}
    .store-note {{ margin:4px 0 0; font-size:.86rem; color:var(--muted); }}

    .poster {{
      position:relative; isolation:isolate; display:grid; place-items:center; height:clamp(290px,31vw,430px);
      overflow:hidden; background:var(--lilac); border-radius:10px; border:1px solid rgba(30,20,53,.14);
    }}
    .poster-letter {{ position:absolute; inset-inline-start:-.04em; top:-.26em; font:italic 700 clamp(260px,32vw,440px)/1.1 var(--serif); color:rgba(91,33,182,.22); z-index:-1; user-select:none; }}
    .poster-ring {{ position:absolute; inset-inline-start:46%; top:6%; height:118%; aspect-ratio:1; border:1px solid rgba(255,255,255,.65); border-radius:50%; z-index:-1; }}
    .poster .capture {{ height:82%; width:auto; max-width:65%; object-fit:contain; transform:rotate(4deg); border-radius:14px; border:2px solid #101426; box-shadow:8px 12px 0 rgba(30,20,53,.28); background:#fff; }}

    section.band {{ padding-block:clamp(28px,3.8vw,46px); border-block-end:1px solid var(--line); }}
    section.band h2 {{ margin:0 0 10px; font:800 clamp(1.55rem,2.6vw,2.15rem)/1.15 var(--body); color:var(--ink); }}
    .section-sub {{ margin:0 0 22px; color:var(--muted); max-width:58ch; }}

    .sample-box {{ display:grid; grid-template-columns:minmax(220px,300px) 1fr; gap:20px; align-items:center; background:#fff; border:1px solid var(--line); border-radius:12px; padding:20px; }}
    .sample-card {{ background:#faf5ff; border:2px dashed var(--accent); border-radius:10px; padding:16px; text-align:center; }}
    .sample-emoji {{ font-size:2.4rem; line-height:1.2; }}
    .sample-word {{ font-size:1.45rem; font-weight:800; color:var(--ink); margin-top:4px; }}
    .sample-trans {{ font-weight:700; color:var(--accent-dark); margin:4px 0 8px; }}
    .sample-sent {{ font-size:.92rem; color:var(--muted); border-block-start:1px solid var(--line); padding-top:8px; }}

    .screenshots-row {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; margin-top:22px; }}
    .screenshot-card {{ background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
    .screenshot-card img {{ width:100%; height:auto; }}
    .screenshot-caption {{ padding:10px 12px; font-size:.9rem; font-weight:700; color:var(--ink); text-align:center; }}

    .grid-3 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:16px; }}
    .grid-2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:16px; }}
    .card {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:20px; }}
    .card h3 {{ margin:0 0 8px; font-size:1.15rem; color:var(--accent-dark); }}
    .card p {{ margin:0; color:var(--muted); font-size:.96rem; }}

    .grade-item {{ display:flex; align-items:flex-start; gap:14px; background:#fff; border:1px solid var(--line); border-radius:12px; padding:16px; margin-bottom:12px; }}
    .grade-badge {{ background:var(--accent); color:#fff; font-weight:800; padding:6px 12px; border-radius:8px; white-space:nowrap; font-size:.92rem; }}
    .grade-desc h3 {{ margin:0 0 4px; font-size:1.05rem; color:var(--ink); }}
    .grade-desc p {{ margin:0; font-size:.94rem; color:var(--muted); }}

    .print-card {{ display:flex; flex-direction:column; gap:10px; }}
    .btn-print-sheet {{
      margin-top:auto; display:inline-flex; align-items:center; justify-content:center; min-height:44px; padding:9px 14px;
      border-radius:8px; background:var(--accent); color:#fff; text-decoration:none; font-weight:700; font-size:.94rem;
    }}
    .btn-print-sheet:hover {{ background:var(--accent-dark); text-decoration:none; }}

    .new-list {{ margin:0; padding-inline-start:1.2em; color:var(--muted); }}
    .new-list li {{ margin-bottom:8px; }}
    .faq-item {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:18px; margin-bottom:12px; }}
    .faq-q {{ font-weight:800; color:var(--accent-dark); margin-bottom:6px; }}
    .faq-a {{ color:var(--muted); }}

    footer {{ background:#101426; color:#e7dfd1; padding-block:28px 34px; margin-top:32px; }}
    .foot {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:14px; }}
    .foot img {{ width:128px; height:36px; }}
    footer a {{ color:#fff4e4; text-decoration:none; }}
    footer a:hover {{ text-decoration:underline; }}
    .non-affil {{ font-size:.86rem; color:#c8c3d4; margin-top:12px; max-width:65ch; }}

    @media (max-width:820px) {{
      .spread,.sample-box,.screenshots-row {{ grid-template-columns:1fr; }}
    }}
    @media (max-width:640px) {{
      .nav-links {{ width:100%; border-block-start:1px solid var(--line); padding-top:6px; }}
      .grade-item {{ flex-direction:column; }}
    }}
    @media (prefers-reduced-motion:reduce) {{ * {{ transition:none !important; }} }}
  </style>
</head>
<body class="edition page-mila">
  <a class="skip-link" href="#main" data-i18n="skipLink">דילוג לתוכן</a>
  <header>
    <div class="wrap bar">
      <a class="brand" href="../" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
      <nav class="nav-links" aria-label="ניווט">
        <a href="#family" data-i18n="navFamily">למשפחות</a>
        <a href="worksheets/" data-i18n="navWorksheets">דפי עבודה להדפסה</a>
        <a href="support/" data-i18n="navSupport">תמיכה במילה</a>
        <a href="privacy/" data-i18n="navPrivacy">פרטיות</a>
        <a href="../" data-i18n="navAllGames">כל המשחקים</a>
      </nav>
      <nav class="lang" aria-label="שפה"></nav>
    </div>
  </header>

  <main id="main">
    <section class="wrap spread" aria-labelledby="h-mila">
      <div>
        <p class="kicker"><img class="familyicon" src="{esc(icon_rel)}" alt="איור מילה מתוך App Store" width="{m["assets"]["iconWidth"]}" height="{m["assets"]["iconHeight"]}"><span data-i18n="heroKicker">מילה · אנגלית לכיתות א׳–ו׳</span></p>
        <h1 id="h-mila"><span data-i18n="milaHeroStart">מילה: אפליקציה ללימוד</span><br><em data-i18n="milaHeroAccent">אנגלית לילדים</em></h1>
        <p class="lead" data-i18n="milaHeroLead">{esc(m["copy"]["he"]["lead"])}</p>
        <p class="store-status" data-i18n="storeStatus" data-verified="{esc(m["verifiedOn"])}">{esc(translations["he"]["storeStatus"])}</p>
{store_pair(m, m["hubPlayLink"], "        ", play_lang="iw", apple_lang="he", aria="הורדה ב-App Store")}
      </div>
      <div class="poster">
        <span class="poster-letter" aria-hidden="true" dir="ltr">{esc(m["posterLetter"])}</span>
        <span class="poster-ring" aria-hidden="true"></span>
        <img class="capture" src="{esc(story_shot["src"].removeprefix("mila/"))}" alt="{esc(story_shot["alt"]["he"])}" width="{story_shot["width"]}" height="{story_shot["height"]}" fetchpriority="high">
      </div>
    </section>

    <section class="wrap band" id="sample" aria-labelledby="h-sample">
      <h2 id="h-sample" data-i18n="sampleTitle">פעילות לדוגמה מתוך מילה</h2>
      <p class="section-sub" data-i18n="sampleSub">כרטיסיית אוצר מילים והבנת הנקרא — האזנה איטית, תרגום עברי בלחיצה ומשפט דוגמה:</p>
      <div class="sample-box">
        <div class="sample-card">
          <div class="sample-emoji" aria-hidden="true">🐶</div>
          <div class="sample-word" dir="ltr" lang="en">dog</div>
          <div class="sample-trans" data-i18n="sampleWordTrans">כלב</div>
          <div class="sample-sent"><div dir="ltr" lang="en">Dan has a friendly dog.</div><div data-i18n="sampleSentHeb">לדן יש כלב ידידותי.</div></div>
        </div>
        <div>
          <p data-i18n="sampleNote">בלי עונשים ובלי פסילות: אחרי טעות מקבלים רמז ברור והסבר בעברית.</p>
          <div class="screenshots-row" role="group" aria-label="צילומי מסך מהאפליקציה">
            <div class="screenshot-card"><img src="{esc(story_shot["src"].removeprefix("mila/"))}" alt="{esc(story_shot["alt"]["he"])}" width="{story_shot["width"]}" height="{story_shot["height"]}" loading="lazy"><div class="screenshot-caption" data-i18n="screenCap1">{esc(story_shot["alt"]["he"])}</div></div>
            <div class="screenshot-card"><img src="{esc(home_shot["src"].removeprefix("mila/"))}" alt="{esc(home_shot["alt"]["he"])}" width="{home_shot["width"]}" height="{home_shot["height"]}" loading="lazy"><div class="screenshot-caption" data-i18n="screenCap2">{esc(home_shot["alt"]["he"])}</div></div>
            <div class="screenshot-card"><img src="{esc(words_shot["src"].removeprefix("mila/"))}" alt="{esc(words_shot["alt"]["he"])}" width="{words_shot["width"]}" height="{words_shot["height"]}" loading="lazy"><div class="screenshot-caption" data-i18n="screenCap3">{esc(words_shot["alt"]["he"])}</div></div>
          </div>
        </div>
      </div>
    </section>

    <section class="wrap band" id="curriculum" aria-labelledby="h-curr">
      <h2 id="h-curr" data-i18n="curriculumTitle">התאמה לכיתות א׳–ו׳ ורשימות משרד החינוך</h2>
      <p class="section-sub" data-i18n="curriculumDesc">באפליקציה 1,270 מילים בארבע רמות. מכיתה ג׳ מתרגלים גם מילים לפי רשימות משרד החינוך Pre-Band I ו-Band I. מילה אינה קשורה למשרד החינוך.</p>
      <div class="grade-item"><div class="grade-badge" data-i18n="grade12Badge">כיתות א׳–ב׳</div><div class="grade-desc"><h3 data-i18n="grade12Title">אנגלית בעל פה וללא קריאה</h3><p data-i18n="grade12Desc">צלילים, אותיות ה-ABC והאזנה למילים ראשונות עם תמונות ברורות. הרמזים והעידוד מוקראים בקול בעברית (בכיתות א׳–ב׳ אין רשימת מילים רשמית של משרד החינוך).</p></div></div>
      <div class="grade-item"><div class="grade-badge" data-i18n="grade3Badge">כיתה ג׳</div><div class="grade-desc"><h3 data-i18n="grade3Title">אותיות, צלילים ומילים ראשונות</h3><p data-i18n="grade3Desc">היכרות עם אותיות באנגלית, צלילים, אותיות ניקוד, מילים ראשונות (Pre-Band I), שיעורי קריאה קצרים "מצלילים לקריאה" והכתבה.</p></div></div>
      <div class="grade-item"><div class="grade-badge" data-i18n="grade4Badge">כיתה ד׳</div><div class="grade-desc"><h3 data-i18n="grade4Title">אוצר מילים וסיפורים קצרים</h3><p data-i18n="grade4Desc">מילים מרשימת Pre-Band I, סיפורים קצרים להבנת הנקרא עם הקראה ותרגום לעברית, שיעורי קריאה והכתבה.</p></div></div>
      <div class="grade-item"><div class="grade-badge" data-i18n="grade56Badge">כיתות ה׳–ו׳</div><div class="grade-desc"><h3 data-i18n="grade56Title">אוצר מילים והבנת הנקרא</h3><p data-i18n="grade56Desc">מילים מרשימת Band I, השלמת משפטים, סיפורים קצרים (54 סיפורים בסך הכל) עם בניית משפט על סיפור, הכתבה, אתגר השבוע שההורה מפעיל ואתגר האלופים.</p></div></div>
    </section>

    <section class="wrap band" id="whatsnew" aria-labelledby="h-new">
      <h2 id="h-new" data-i18n="newTitle">{esc(translations["he"]["newTitle"])}</h2>
      <ul class="new-list">
        <li data-i18n="new1">{esc(translations["he"]["new1"])}</li>
        <li data-i18n="new2">{esc(translations["he"]["new2"])}</li>
        <li data-i18n="new3">{esc(translations["he"]["new3"])}</li>
        <li data-i18n="new4">{esc(translations["he"]["new4"])}</li>
      </ul>
    </section>

    <section class="wrap band" id="family" aria-labelledby="h-family">
      <h2 id="h-family" data-i18n="pillarsTitle">רכישה חד-פעמית ופרטיות ללא פשרות</h2>
      <p class="section-sub" data-i18n="pillarsSub">במילה אין פרסומות, אין מנוי חודשי ואין כלי מעקב או אנליטיקה.</p>
      <div class="grid-3">
        <div class="card"><h3 data-i18n="pil1Title">בלי פרסומות</h3><p data-i18n="pil1Desc">אפס פרסומות קופצות, אפס סרטוני שיווק ואפס קידום משחקים אחרים.</p></div>
        <div class="card"><h3 data-i18n="pil2Title">רכישה חד-פעמית (₪69.90)</h3><p data-i18n="pil2Desc">מתחילים בחינם (10 מילים בכל קבוצה, לוח ABC ודוגמאות סיפור). הגרסה המלאה נפתחת בתשלום חד-פעמי מאחורי שער הורים.</p></div>
        <div class="card"><h3 data-i18n="pil3Title">הלמידה נשמרת במכשיר</h3><p data-i18n="pil3Desc">נתוני התרגול נשמרים במכשיר ועשויים להיכלל בגיבוי iCloud או Android. איננו שולחים אותם לשרתים שלנו. כשהורה מחבר מכשיר נוסף במשפחה, אישור הרכישה ומזהים אקראיים של המכשירים נשלחים לשרת שלנו. החנות מודיעה לנו על רכישות והחזרים. הפרטים במדיניות הפרטיות.</p></div>
      </div>
      <p style="margin-top:16px;"><a href="privacy/" data-i18n="privacyLink">לקריאת מדיניות הפרטיות המלאה של מילה ←</a></p>
    </section>

    <section class="wrap band" id="printables" aria-labelledby="h-print">
      <h2 id="h-print" data-i18n="printTitle">כרטיסיות ודפי עבודה להדפסה בבית</h2>
      <p class="section-sub" data-i18n="printSub">בחרו את השכבה המדויקת — דף העבודה ומפתח התשובות נפתחים בהתאמה מלאה לשכבה שנבחרה.</p>
      <div class="grid-2">
{chr(10).join(ws_cards)}
      </div>
      <p style="margin-top:16px;"><a href="guides/english-at-home-grade-3/" hreflang="he" data-i18n="guideLink">מדריך להורים: איך לתרגל אנגלית בבית בכיתה ג׳ ←</a></p>
    </section>

    <section class="wrap band" id="faq" aria-labelledby="h-faq">
      <h2 id="h-faq" data-i18n="faqTitle">שאלות נפוצות</h2>
      <div class="faq-item"><div class="faq-q" data-i18n="faq1Q">{esc(translations["he"]["faq1Q"])}</div><div class="faq-a" data-i18n="faq1A">{esc(translations["he"]["faq1A"])}</div></div>
      <div class="faq-item"><div class="faq-q" data-i18n="faq2Q">{esc(translations["he"]["faq2Q"])}</div><div class="faq-a" data-i18n="faq2A">{esc(translations["he"]["faq2A"])}</div></div>
      <div class="faq-item"><div class="faq-q" data-i18n="faq3Q">{esc(translations["he"]["faq3Q"])}</div><div class="faq-a" data-i18n="faq3A">{esc(translations["he"]["faq3A"])}</div></div>
      <div class="faq-item"><div class="faq-q" data-i18n="faq5Q">{esc(translations["he"]["faq5Q"])}</div><div class="faq-a" data-i18n="faq5A">{esc(translations["he"]["faq5A"])}</div></div>
      <div class="faq-item"><div class="faq-q" data-i18n="faq4Q">{esc(translations["he"]["faq4Q"])}</div><div class="faq-a"><span data-i18n="faq4Pre">{esc(translations["he"]["faq4Pre"])}</span> <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a> <span data-i18n="faq4Mid">{esc(translations["he"]["faq4Mid"])}</span> <a href="support/" data-i18n="faq4Support">{esc(translations["he"]["faq4Support"])}</a>.</div></div>
    </section>
  </main>

  <footer>
    <div class="wrap foot">
      <img src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
      <div><a href="support/" data-i18n="navSupport">תמיכה במילה</a> · <a href="privacy/" data-i18n="navPrivacy">פרטיות</a> · <a href="worksheets/" data-i18n="navWorksheets">דפי עבודה להדפסה</a> · <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></div>
    </div>
    <div class="wrap">
      <p data-i18n="footerCopy">{esc(translations["he"]["footerCopy"])}</p>
      <p class="non-affil" data-i18n="footerNonAffil">{esc(translations["he"]["footerNonAffil"])}</p>
    </div>
  </footer>

<script src="assets/lang.js"></script>
<script>
  var MILA_TITLES = {{
    he: "אפליקציית מילה - אנגלית לילדים בכיתות א׳–ו׳",
    en: "Mila — English for Hebrew-Speaking Kids (Grades 1–6)"
  }};
  AviisrI18n.init({{
    supported: ['he', 'en'],
    defaultLang: 'he',
    storageKey: 'aviisr_lang_mila',
    useBrowserLanguage: false,
    onLanguageChange: function (lang) {{
      document.title = MILA_TITLES[lang] || MILA_TITLES.he;
      var row = document.querySelector('.screenshots-row');
      if (row) row.setAttribute('aria-label', lang === 'en' ? 'App screenshots' : 'צילומי מסך מהאפליקציה');
      var apple = document.querySelector('img[data-appstore-badge]');
      if (apple) {{
        apple.setAttribute('src', lang === 'en' ? '/assets/badges/app-store-en.svg' : '/assets/badges/app-store-he.svg');
        apple.setAttribute('width', lang === 'en' ? '132' : '127');
        apple.parentNode.setAttribute('aria-label', lang === 'en' ? 'Download Mila on the App Store' : 'הורדה ב-App Store');
      }}
      var badge = document.querySelector('img[data-play-badge]');
      if (badge) {{
        badge.setAttribute('src', lang === 'en' ? '/assets/badges/google-play-en.png' : '/assets/badges/google-play-iw.png');
        badge.alt = lang === 'en' ? 'Get it on Google Play: Mila' : 'השיגו ב-Google Play: מילה';
      }}
    }},
    translations: {json.dumps(translations, ensure_ascii=False, indent=6)}
  }});
</script>
</body>
</html>
'''


# Baylight hub: every visible string, English (static HTML) and Hebrew (AviisrI18n page table).
# Hebrew uses the game's own Hebrew terms (Localization/he.txt): bay = עמדה, dock = רציף, pallet = משטח,
# parcels = חבילות, Undo = ביטול, Next = הבא, No Ads = בלי פרסומות, Settings = הגדרות.
BAYLIGHT_STRINGS = [
    ('w_skip', 'Skip to content', 'דילוג לתוכן'),
    ('w_games', 'Games', 'משחקים'),
    ('b_tips', 'Baylight tips', 'טיפים ל-Baylight'),
    ('w_lang', 'Language', 'שפה'),
    ('w_tagBay', 'Sorting puzzle', 'פאזל מיון'),
    ('w_bayH', 'Match colors. Ship the truck.', 'התאימו צבעים. שלחו את המשאית.'),
    ('b_note', 'Google Play & App Store',
     'חינם להורדה ב-App Store ל-iPhone וב-Google Play ל-Android.'),
    ('b_dockCta', 'Load a dock in your browser', 'לנסות רציף בדפדפן'),
    ('b_ben1', 'No timers, no lives, no pressure: a calm puzzle you play with one thumb.',
     'בלי טיימרים, בלי חיים ובלי לחץ: פאזל רגוע שמשחקים באגודל אחד.'),
    ('b_ben2', 'Clean colors by default, with optional Shape marks in Settings that give every color its own pattern, so the game is fully playable with colorblindness.',
     'צבעים נקיים כברירת מחדל, ובהגדרות אפשר להפעיל "סימוני צורה" שנותנים לכל צבע דוגמה משלו, כך שאפשר לשחק בנוחות מלאה גם עם עיוורון צבעים.'),
    ('b_ben3', 'Plays offline with no account or sign-in, across 250 short levels.',
     'עובד גם בלי אינטרנט, בלי חשבון ובלי התחברות, עם 250 שלבים קצרים.'),
    ('b_ben4', 'Rush Hour: after Bay 15, an endless belt where you chase your own best score. One optional video lets you continue a run once.',
     'שעת השיא: אחרי עמדה 15, מסוע אינסופי שבו רודפים אחרי השיא האישי שלכם. סרטון אופציונלי אחד מאפשר להמשיך ריצה פעם אחת.'),
    ('b_ben5', 'The Pilot: a white parcel with an anchor that goes into any truck that already holds a parcel, found on a Specials shelf of 12 extra bays. It also appears in the campaign from Bay 161.',
     'הטייס: חבילה לבנה עם עוגן שנכנסת לכל משאית שכבר יש בה חבילה, במדף "מיוחדות" עם 12 עמדות נוספות. ובמסע הוא מופיע החל מעמדה 161.'),
    ('b_ben6', 'Tap the front parcel to load it when the move is clear. New players start in a bright Daylight look, and everyone can choose Daylight, Dusk or Night in Settings > Color theme.',
     'כשהמהלך ברור, הקשה על החבילה הקדמית טוענת אותה. שחקנים חדשים מתחילים במראה "אור יום" בהיר, וכולם יכולים לבחור "אור יום", "דמדומים" או "לילה" בהגדרות > ערכת צבעים.'),
    ('b_link1', 'Load a dock in your browser', 'לנסות רציף בדפדפן'),
    ('w_more', 'More from aviisr games', 'עוד מ-aviisr games'),
    ('w_ninelyH', '{ninely}', 'סודוקו שמסביר כל צעד.'),
    ('w_mprH', '{mpr}', 'חלקו את העיתונים לפני הזריחה.'),
    ('b_helpH', 'Help and contact', 'עזרה ויצירת קשר'),
    ('b_mail1', 'Email ', 'כתבו אל '),
    ('b_mail2', '. Tell us your device model, your operating system version and what happened. We reply by email.',
     '. ספרו לנו מה דגם המכשיר, איזו גרסת מערכת הפעלה מותקנת בו ומה קרה. אנחנו עונים במייל.'),
    ('b_faqH', 'Common questions', 'שאלות נפוצות'),
    ('b_q1h', 'A bay jammed.', 'עמדה נתקעה.'),
    ('b_q1b', 'Nothing is lost. Undo is free twice at first, then once after ads start, or restart the level.',
     'שום דבר לא אובד. ביטול חינם פעמיים בהתחלה, ואחר כך פעם אחת אחרי שהפרסומות מתחילות, או שאפשר להתחיל את השלב מחדש.'),
    ('b_q2h', 'Ads.', 'פרסומות.'),
    ('b_q2b', 'After Bay 5: a small banner on the result screen, never during play. After Bay 15: an occasional full-screen ad after Next, never in your first session and at least three minutes apart. Optional videos for bonuses, and one optional video to continue a Rush Hour run. No Ads in the shop removes the banner and the full-screen ads. The Captain\'s Bundle does the same.',
     'אחרי עמדה 5: באנר קטן במסך התוצאה, אף פעם לא בזמן המשחק. אחרי עמדה 15: מדי פעם פרסומת במסך מלא אחרי "הבא", אף פעם לא בהפעלה הראשונה ולפחות שלוש דקות בין פרסומת לפרסומת. סרטונים אופציונליים לבונוסים, וסרטון אופציונלי אחד כדי להמשיך ריצה בשעת השיא. הרכישה ״בלי פרסומות״ בחנות מסירה את הבאנר ואת הפרסומות במסך מלא. חבילת הקפטן עושה את אותו הדבר.'),
    ('b_q3h', 'I want to stop the usage data.', 'אני רוצה להפסיק את שליחת נתוני השימוש.'),
    ('b_q3a', 'Turn off ', 'כבו את '),
    ('b_q3s', 'Settings > Share usage data', 'הגדרות > שיתוף נתוני שימוש'),
    ('b_q3z', '.', '.'),
    ('b_q4h', 'I want my data deleted.', 'אני רוצה למחוק את הנתונים שלי.'),
    ('b_q4b', 'Delete the game to remove everything on your device. For data held by Unity, email us and we will help.',
     'מחקו את המשחק כדי להסיר את כל מה ששמור במכשיר. לנתונים שמוחזקים אצל Unity, כתבו לנו ונעזור.'),
    ('b_privH', 'Privacy', 'פרטיות'),
    ('b_priv1', 'Read the ', 'קראו את '),
    ('b_privLink', 'Privacy Policy', 'מדיניות הפרטיות (באנגלית)'),
    ('b_priv2', '.', '.'),
    ('b_aboutH', 'What makes Baylight different', 'מה מייחד את Baylight'),
    ('b_about1', 'Many sorting puzzles reward speed or punish a single mistake. Baylight was designed to feel like tidying a loading dock at the end of a shift: slow, satisfying and forgiving. There are no timers and no lives, so you can stop mid-level, think, and come back without losing anything.',
     'הרבה פאזלי מיון מתגמלים מהירות או מענישים על טעות אחת. את Baylight תכננו כך שירגיש כמו לסדר רציף טעינה בסוף משמרת: לאט, מספק ומסלחני. אין טיימרים ואין חיים, אז אפשר לעצור באמצע שלב, לחשוב ולחזור בלי לאבד כלום.'),
    ('b_about2', 'The rule is simple. Parcels arrive one after another, you tap a bay to place the next one, and parcels of one color fill a truck that drives away. Most trucks hold three parcels, some hold two or four. The challenge comes from limited space. Every parcel you place changes what the next few moves can do, so the game rewards looking ahead rather than reacting.',
     'הכלל פשוט. חבילות מגיעות בזו אחר זו, מקישים על עמדה כדי להניח את הבאה, וחבילות באותו צבע ממלאות משאית שיוצאת לדרך. ברוב המשאיות יש מקום לשלוש חבילות, ובחלקן לשתיים או לארבע. האתגר בא מהמקום המוגבל. כל חבילה שמניחים משנה את מה שאפשר לעשות בכמה המהלכים הבאים, ולכן המשחק מתגמל מי שמסתכל קדימה ולא מי שמגיב.'),
    ('b_about2b', 'Once you have cleared Bay 15 there is more to play. Rush Hour is a score mode with an endless belt: the run ends when the pallet is full, and your best score is saved with your progress. The Specials shelf adds 12 extra bays built around the Pilot, a white parcel with an anchor that fits into any truck already holding a parcel. Both are optional, and every regular bay can still be cleared without boosters. The Pilot also appears in the campaign from Bay 161.',
     'אחרי שמנקים את עמדה 15 יש עוד מה לשחק. שעת השיא היא מצב ניקוד עם מסוע אינסופי: הריצה נגמרת כשהמשטח מלא, והשיא שלכם נשמר יחד עם ההתקדמות. מדף "מיוחדות" מוסיף 12 עמדות נוספות סביב הטייס, חבילה לבנה עם עוגן שנכנסת לכל משאית שכבר יש בה חבילה. שניהם אופציונליים, וכל עמדה רגילה אפשר לפתור גם בלי עזרים. הטייס מופיע גם במסע, החל מעמדה 161.'),
    ('b_about2c', 'From Bay 4 some bays show an optional goal, such as keeping a pallet spot free, clearing without Undo, shipping one color first or clearing without a booster. A goal never fails a bay and gives no reward. Some bays also hide a gift parcel tied with a ribbon: clear that bay and you find a postcard in your depot.',
     'מעמדה 4 בחלק מהעמדות מופיעה מטרה אופציונלית, למשל להשאיר מקום פנוי על המשטח, לנקות בלי ביטול, לשלוח קודם משאית בצבע מסוים או לנקות בלי בוסטר. מטרה לא מכשילה עמדה ולא נותנת פרס. בחלק מהעמדות מסתתרת גם חבילת מתנה קשורה בסרט: מנקים את העמדה ומקבלים גלויה במחסן.'),
    ('b_about2d', 'Chapters 4 and 5 (Bays 61 to 100) add sealed crates: a crate with a wax seal opens only after you ship the truck in the seal\'s color first. Daily, Rush Hour and Specials now sit together in one Harbor hub, with your depot a tap away, and you can pick the sky, dock and lights of your harbor. Two optional supporter packs, Harbor Supporter and Captain\'s Bundle, are entirely your choice.',
     'בפרקים 4 ו-5 (עמדות 61 עד 100) מופיעים ארגזים חתומים: ארגז עם חותם שעווה נפתח רק אחרי ששולחים קודם את המשאית בצבע החותם. היומי, שעת השיא והמיוחדות נמצאים עכשיו יחד במרכז אחד, והמחסן במרחק הקשה, ואפשר לבחור שמיים, רציף ותאורה למראה של הרציף שלכם. שתי חבילות תמיכה אופציונליות, חבילת התומך וחבילת הקפטן, הן בחירה שלכם לגמרי.'),
    ('b_about2f', 'The Outer harbor, Bays 141 to 250, opens after you clear Bay 140. After Bay 250, earn three stars in each puzzle of the Weekly trio for an extra reward. Your campaign board and Undo history are saved automatically, so you can return to Home or close the app and pick up where you stopped.',
     'האזור החיצוני, עמדות 141 עד 250, נפתח אחרי שמנקים את עמדה 140. אחרי עמדה 250, שלושה כוכבים בכל אחד מהפאזלים של שלישיית השבוע מזכים בפרס נוסף. לוח המסע והיסטוריית הביטולים נשמרים אוטומטית, כך שאפשר לחזור לבית או לסגור את האפליקציה ולהמשיך מאותה נקודה.'),
    ('b_about2e', 'New in version 2.1.1: when a full truck leaves, the next one reverses into its place. The bay\'s goal now pops up as you start; tap to close it and keep playing, and tap the bay name at the top to see it again. Since version 2.1, hints come sooner on Bays 1 to 3, and on Bays 1 to 5 coming back takes you straight to your board. Home is simpler, parcels, trucks and sounds are livelier, and Bay 11 is easier.',
     'חדש בגרסה 2.1.1: כשמשאית מלאה יוצאת לדרך, הבאה נכנסת במקומה ברוורס. מטרת העמדה קופצת עכשיו על המסך כשמתחילים: נגיעה סוגרת אותה וממשיכים לשחק, והקשה על שם העמדה למעלה מציגה אותה שוב. ומאז גרסה 2.1, בעמדות 1 עד 3 הרמזים מגיעים מהר יותר, ובעמדות 1 עד 5 חזרה למשחק לוקחת אתכם ישר ללוח שלכם. מסך הבית פשוט יותר, החבילות, המשאיות והצלילים חיים יותר, ועמדה 11 קלה יותר.'),
    ('b_about3', 'A few habits make levels easier. Look at the queue of upcoming parcels before you tap, and decide where each of the next two or three will go. Keep one bay for the color you see most. Use the pallet to park a parcel only when it buys you a better move, since it is a limited resource and a bay that jams is harder to recover than one you left open.',
     'כמה הרגלים מקלים על השלבים. הסתכלו על תור החבילות הבאות לפני שאתם מקישים, והחליטו לאן תלכנה שתיים או שלוש החבילות הבאות. שמרו עמדה אחת לצבע שאתם רואים הכי הרבה. השתמשו במשטח כדי להחנות חבילה רק כשזה משפר את המהלך הבא, כי הוא משאב מוגבל, ועמדה שנתקעה קשה יותר להחזיר מעמדה שהשארתם פנויה.'),
    ('b_about4', 'Accessibility shaped the design from the start. Turn on Shape marks in Settings and every color carries its own pattern, so players with color blindness can tell parcels apart by shape alone. Nothing in a level depends on reaction speed. Rounds are short, and the game works offline, which makes it a good fit for a commute or a waiting room.',
     'נגישות עיצבה את המשחק כבר מההתחלה. הפעילו "סימוני צורה" בהגדרות ולכל צבע תהיה דוגמה משלו, כך ששחקנים עם עיוורון צבעים יכולים להבדיל בין חבילות לפי הצורה בלבד. שום דבר בשלב לא תלוי במהירות תגובה. הסבבים קצרים והמשחק עובד גם בלי אינטרנט, ולכן הוא מתאים לנסיעה או לחדר המתנה.'),
    ('b_about5a', 'If you want a taste first, the ', 'אם רוצים לטעום קודם, '),
    ('b_about5b', 'browser dock', 'הרציף בדפדפן'),
    ('b_about5c', ' lets you load a puzzle without installing anything. For strategy, read ',
     ' מאפשר לטעון חידה בלי להתקין כלום. לאסטרטגיה, קראו את '),
    ('b_about5d', 'Baylight tips: how to clear a dock', 'טיפים ל-Baylight: איך מפנים רציף (באנגלית)'),
    ('b_about5e', '.', '.'),
]
BAYLIGHT_ATTRS = {
    'en': {
        'title': None,  # filled from the page title at render time
        'desc': 'Baylight: Parcel Sort Puzzle. Tap a bay, match the colors, ship the truck. Get it on Google Play, the App Store, or load a dock in your browser.',
        'appStore': 'Download Baylight on the App Store',
        'shots': 'Baylight screenshots',
        'qr': 'QR code that opens this page on your phone',
    },
    'he': {
        'title': 'Baylight: Parcel Sort Puzzle · פאזל מיון באגודל אחד',
        'desc': 'Baylight: Parcel Sort Puzzle. הקישו על עמדה, התאימו צבעים ושלחו את המשאית. פאזל מיון רגוע באגודל אחד. חינם ב-Google Play וב-App Store, או לנסות רציף בדפדפן.',
        'appStore': 'הורדת Baylight מ-App Store',
        'shots': 'צילומי מסך של Baylight',
        'qr': 'קוד QR שפותח את הדף הזה בטלפון',
        'alts': ['עמדה 17: התאימו צבעים ושלחו את המשאית',
                 'עמדה 13: אין משאית מתאימה, אז מחנים את החבילה על המשטח',
                 'עמדה 61: ארגזים חתומים, שולחים קודם את צבע החותם'],
    },
}
# Page-level override: the shared he lead calls a bay "רציף"; the game calls it עמדה.
BAYLIGHT_HE_LEAD = 'הקישו על עמדה, התאימו צבעים ושלחו את המשאית. פאזל מיון רגוע באגודל אחד, בסבבים קצרים.'
BAYLIGHT_HE_QR = 'במחשב? כוונו את מצלמת הטלפון לקוד כדי לפתוח את הדף בטלפון, ואז הקישו על Google Play או על App Store.'


def render_baylight(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    b = by_id['baylight']
    siblings = [by_id['ninely'], by_id['paper-route']]
    shots = b['assets']['screenshots']
    imgs = []
    for idx, s in enumerate(shots):
        attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy"'
        imgs.append(
            f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
            f'{attr} decoding="async" alt="{esc(s["alt"]["en"])}">'
        )
    more_items = []
    for sib in siblings:
        key = 'w_ninelyH' if sib['id'] == 'ninely' else 'w_mprH'
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b>{esc(sib["storeTitle"])}</b><span data-i18n="{key}">{esc(sib["copy"]["en"]["headline"])}</span></span></a></li>'
        )
    fill = {'ninely': siblings[0]['copy']['en']['headline'], 'mpr': siblings[1]['copy']['en']['headline']}
    S = {k: (en.format(**fill) if '{' in en else en, he.format(**fill) if '{' in he else he) for k, en, he in BAYLIGHT_STRINGS}
    assert S['b_note'][0] == b['copy']['en']['storeStatus']

    def a(key):
        return f'data-i18n="{key}"'

    def tx(key):
        return esc(S[key][0])

    page_title = f'{b["storeTitle"]} · One-thumb sorting puzzle'
    attrs = {lang: dict(v) for lang, v in BAYLIGHT_ATTRS.items()}
    attrs['en']['title'] = page_title
    attrs['en']['alts'] = [sh['alt']['en'] for sh in shots]
    tr_en = {k: v[0] for k, v in S.items()}
    tr_he = {k: v[1] for k, v in S.items()}
    tr_he['baylightDesc'] = BAYLIGHT_HE_LEAD
    tr_he['qrText'] = BAYLIGHT_HE_QR
    tr_en['w_freeLine'], tr_he['w_freeLine'] = FREE_LINE['en'], FREE_LINE['he']

    def js_table(d):
        return ',\n'.join(f'      {k}: {json.dumps(v, ensure_ascii=False)}' for k, v in d.items())

    attrs_js = json.dumps(attrs, ensure_ascii=False)
    # English page only (localized copies drop it). Hebrew when the URL asks (?lang / #he), else the stored
    # choice (this page's, then the site-wide one), else a Hebrew browser. Campaign parameters are kept.
    early_he = """<script data-early-lang>
(function () {
  try {
    var d = document.documentElement, p = new URLSearchParams(location.search), h = location.hash.replace(/^#/, '');
    var q = p.get('lang'), ok = /^(en|he)$/;
    var explicit = (q && ok.test(q)) || ok.test(h);
    var nav = String(navigator.language || '').toLowerCase();
    var stored = null;
    try { stored = localStorage.getItem('aviisr_lang_en_page') || localStorage.getItem('aviisr_lang'); } catch (e) {}
    var lang = ok.test(q || '') ? q : (ok.test(h) ? h : (ok.test(stored || '') ? stored : (/^(he|iw)(-|$)/.test(nav) ? 'he' : 'en')));
    if (lang === 'he') {
      if (!explicit) {
        p.set('lang', 'he');
        try { history.replaceState(null, '', location.pathname + '?' + p.toString() + location.hash); } catch (e) {}
      }
      d.lang = 'he'; d.dir = 'rtl'; d.classList.add('i18n-wait');
      document.addEventListener('DOMContentLoaded', function () { d.classList.remove('i18n-wait'); });
    }
  } catch (e) {}
})();
</script>"""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{early_he}
<title>{esc(page_title)}</title>
<link rel="canonical" href="https://aviisrgames.com/baylight/">
<meta name="description" content="Baylight: Parcel Sort Puzzle. Tap a bay, match the colors, ship the truck. Get it on Google Play, the App Store, or load a dock in your browser.">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(b["storeTitle"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/baylight/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/baylight.jpg">
<meta property="og:description" content="{esc(b["copy"]["en"]["lead"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/hub.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "Baylight: Parcel Sort Puzzle",
  "description": "Tap a bay, match the colors, ship the truck. A one-thumb sorting puzzle in short rounds.",
  "url": "https://aviisrgames.com/baylight/",
  "genre": ["Puzzle", "Casual"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": ["en", "he", "ar"],
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }}
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main" {a("w_skip")}>{tx("w_skip")}</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="/" {a("w_games")}>{tx("w_games")}</a><a href="tips/" {a("b_tips")}>{tx("b_tips")}</a><a href="/support/" data-i18n="navSupport">Support</a></nav>
  <div class="langbox"><label for="lang-switcher" {a("w_lang")}>{tx("w_lang")}</label><nav class="lang"></nav></div>
</div>
</header>
<main id="main">
<section class="mast" data-world="baylight" aria-labelledby="h-hub">
  <div class="col wrap">
    <div class="spread">
      <div class="copy">
        <span class="tag" {a("w_tagBay")}>{esc(b["copy"]["en"]["tag"])}</span>
        <div class="id"><img src="/{esc(b["assets"]["icon"])}" alt="" width="{b["assets"]["iconWidth"]}" height="{b["assets"]["iconHeight"]}"><h1 id="h-hub">{esc(b["storeTitle"])}</h1></div>
        <p class="hl" data-i18n="w_bayH">{esc(b["copy"]["en"]["headline"])}</p>
        <p class="lead" data-i18n="baylightDesc">{esc(b["copy"]["en"]["lead"])}</p>
        <p class="note" {a("b_note")} data-verified="{esc(b["verifiedOn"])}">{tx("b_note")}</p>
{store_pair(b, b["hubPlayLink"], "        ")}
        <p class="note" data-i18n="w_freeLine">{FREE_LINE["en"]}</p>
        <div class="acts">
          <a class="btn" href="dock/" {a("b_dockCta")}>{esc(b["copy"]["en"]["ctaBrowser"])}</a>
        </div>
      </div>
      <div class="shots">
        <div class="screens" role="region" aria-label="Baylight screenshots" tabindex="0">{''.join(imgs)}</div>
      </div>
    </div>
  </div>
</section>

<div class="col hubbody">
{store_text(b, b["hubPlayLink"], "mid", "  ")}
  <ul class="benefits"><li {a("b_ben1")}>{tx("b_ben1")}</li><li {a("b_ben2")}>{tx("b_ben2")}</li><li {a("b_ben3")}>{tx("b_ben3")}</li><li {a("b_ben4")}>{tx("b_ben4")}</li><li {a("b_ben5")}>{tx("b_ben5")}</li><li {a("b_ben6")}>{tx("b_ben6")}</li></ul>
  <ul class="hublinks"><li><a href="dock/" {a("b_link1")}>{tx("b_link1")}</a></li><li><a href="tips/" {a("b_tips")}>{tx("b_tips")}</a></li></ul>
  <div class="qr-handoff"><img src="/assets/qr/baylight.svg" alt="QR code that opens this page on your phone" width="112" height="112"><p data-i18n="qrText">On a computer? Point your phone camera at the code to open this page on your phone, then tap Google Play or App Store.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more" {a("w_more")}>{tx("w_more")}</h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>

  <section class="help" aria-labelledby="h-help">
    <h2 id="h-help" data-i18n="navSupport">Support</h2>
    <h2 {a("b_helpH")}>{tx("b_helpH")}</h2>
    <p><span {a("b_mail1")}>{tx("b_mail1")}</span><a href="mailto:aviisr@aviisrgames.com?subject=Baylight%20support">aviisr@aviisrgames.com</a><span {a("b_mail2")}>{tx("b_mail2")}</span></p>
    <h2 {a("b_faqH")}>{tx("b_faqH")}</h2>
    <p><b {a("b_q1h")}>{tx("b_q1h")}</b> <span {a("b_q1b")}>{tx("b_q1b")}</span></p>
    <p><b {a("b_q2h")}>{tx("b_q2h")}</b> <span {a("b_q2b")}>{tx("b_q2b")}</span></p>
    <p><b {a("b_q3h")}>{tx("b_q3h")}</b> <span {a("b_q3a")}>{tx("b_q3a")}</span><b {a("b_q3s")}>{esc(S["b_q3s"][0])}</b><span {a("b_q3z")}>{tx("b_q3z")}</span></p>
    <p><b {a("b_q4h")}>{tx("b_q4h")}</b> <span {a("b_q4b")}>{tx("b_q4b")}</span></p>
    <h2 {a("b_privH")}>{tx("b_privH")}</h2>
    <p><span {a("b_priv1")}>{tx("b_priv1")}</span><a href="privacy.html" {a("b_privLink")}>{tx("b_privLink")}</a><span {a("b_priv2")}>{tx("b_priv2")}</span></p>
  </section>
  <section class="about" style="margin-top:32px" aria-labelledby="h-about">
    <h2 id="h-about" {a("b_aboutH")}>{tx("b_aboutH")}</h2>
    <p {a("b_about1")}>{tx("b_about1")}</p>
    <p {a("b_about2")}>{tx("b_about2")}</p>
    <p {a("b_about2b")}>{tx("b_about2b")}</p>
    <p {a("b_about2c")}>{tx("b_about2c")}</p>
    <p {a("b_about2d")}>{tx("b_about2d")}</p>
    <p {a("b_about2f")}>{tx("b_about2f")}</p>
    <p {a("b_about2e")}>{tx("b_about2e")}</p>
    <p {a("b_about3")}>{tx("b_about3")}</p>
    <p {a("b_about4")}>{tx("b_about4")}</p>
    <p><span {a("b_about5a")}>{tx("b_about5a")}</span><a href="dock/" {a("b_about5b")}>{tx("b_about5b")}</a><span {a("b_about5c")}>{tx("b_about5c")}</span><a href="tips/" {a("b_about5d")}>{tx("b_about5d")}</a><span {a("b_about5e")}>{tx("b_about5e")}</span></p>
  </section>
{store_text(b, b["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="/support/" data-i18n="navSupport">Support</a> · <a href="privacy.html" data-i18n="navPrivacy">Privacy Policy</a> · <a href="/" data-i18n="navAllGames">All Games</a></div>
  </div>
</footer>
</main>
<script src="../assets/i18n.js"></script>
<script>
  (function () {{
    var A = {attrs_js};
    function labels(lang) {{
      var t = A[lang] || A.en, q;
      document.title = t.title;
      q = document.querySelector('meta[name="description"]'); if (q) q.setAttribute('content', t.desc);
      q = document.querySelector('.stores .appstore-badge'); if (q) q.setAttribute('aria-label', t.appStore);
      q = document.querySelector('.screens'); if (q) q.setAttribute('aria-label', t.shots);
      q = document.querySelector('.qr-handoff img'); if (q) q.setAttribute('alt', t.qr);
      var imgs = document.querySelectorAll('.screens img');
      for (var i = 0; i < imgs.length && t.alts && t.alts[i]; i++) imgs[i].setAttribute('alt', t.alts[i]);
    }}
    AviisrI18n.init({{
      supported: ['en', 'he'],
      defaultLang: 'en',
      onLanguageChange: labels,
      translations: {{
        en: {{
{js_table(tr_en)}
        }},
        he: {{
{js_table(tr_he)}
        }}
      }}
    }});
  }})();
</script>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="../assets/site.js" defer></script>
</body>
</html>
'''


# The "What's New" block of the version players can install now.
MPR_WHATS_NEW = True
# Set to True (and rebuild) once 2.1.1 is live on the App Store: the "on its way" line then disappears.
MPR_IOS_LIVE = True


def render_paper_route(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    p = by_id['paper-route']
    siblings = [by_id['ninely'], by_id['baylight']]
    shots = p['assets']['screenshots']
    imgs = []
    for idx, s in enumerate(shots):
        attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy"'
        imgs.append(
            f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
            f'{attr} decoding="async" alt="{esc(s["alt"]["en"])}">'
        )
    more_items = []
    for sib in siblings:
        key = 'w_ninelyH' if sib['id'] == 'ninely' else 'w_bayH'
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b>{esc(sib["storeTitle"])}</b><span data-i18n="{key}">{esc(sib["copy"]["en"]["headline"])}</span></span></a></li>'
        )
    translations = {
        'en': {
            'w_skip': 'Skip to content',
            'w_games': 'Games',
            'navSupport': 'Support',
            'w_lang': 'Language',
            'mprEyebrow': 'New: Version 2.1',
            'mprHl': 'Ride the morning route through 10 towns with a new 2.5D look',
            'mprSub': 'Steer, dodge and land every newspaper in the mailbox as Sam or Zoe. The core game plays offline.',
            'mprNewH': "What's New in 2.1.1",
            'mprNewP': 'More life on the left side of the road: hedges, benches, lamps and more. Faster start: a new player is riding within seconds. New "Report a bug" button in Settings: write to us straight from the game. Small fixes and smoother play.',
            'mprNewS': 'Version 2.1.1 is on Google Play now and on its way to the App Store.',
            'w_mprH': p['copy']['en']['headline'],
            'w_storeStatus': p['copy']['en']['storeStatus'],
            'w_ninelyH': siblings[0]['copy']['en']['headline'],
            'w_bayH': siblings[1]['copy']['en']['headline'],
            'w_more': 'More from aviisr games',
            'navPrivacy': 'Privacy Policy',
            'navAllGames': 'All Games',
        },
        'he': {
            'w_skip': 'דלגו לתוכן',
            'w_games': 'משחקים',
            'navSupport': 'תמיכה',
            'w_lang': 'שפה',
            'mprEyebrow': 'חדש: גרסה 2.1',
            'mprHl': 'רכבו במסלול הבוקר ב-10 עיירות במראה 2.5D חדש',
            'mprSub': 'כוונו, התחמקו והנחיתו כל עיתון בתיבת הדואר, בתור סאם או זואי. המשחק עצמו פועל גם בלי אינטרנט.',
            'mprNewH': "מה חדש בגרסה 2.1.1",
            'mprNewP': 'רחוב עשיר יותר בצד שמאל של הכביש: שיחים, ספסלים, פנסים ועוד. התחלה מהירה: רוכב חדש יוצא לרכיבה תוך שניות. כפתור חדש "דיווח על באג" בהגדרות: כתבו לנו ישירות מתוך המשחק. תיקונים קטנים ומשחק יציב.',
            'mprNewS': 'גרסה 2.1.1 כבר ב-Google Play, ובקרוב גם ב-App Store.',
            'w_mprH': p['copy']['he']['headline'],
            'w_storeStatus': p['copy']['he']['storeStatus'],
            'w_ninelyH': siblings[0]['copy']['he']['headline'],
            'w_bayH': siblings[1]['copy']['he']['headline'],
            'w_more': 'עוד מ-aviisr games',
            'navPrivacy': 'מדיניות פרטיות',
            'navAllGames': 'כל המשחקים',
        },
        'ar': {
            'w_skip': 'تخطَّ إلى المحتوى',
            'w_games': 'الألعاب',
            'navSupport': 'الدعم',
            'w_lang': 'اللغة',
            'mprEyebrow': 'الإصدار 2.1 متوفر الآن',
            'mprHl': 'جولة الصباح في 10 بلدات بمظهر 2.5D جديد',
            'mprSub': 'وجّه دراجتك وتفادَ العقبات وأوصل كل جريدة إلى صندوق البريد بشخصية سام أو زوي. اللعب الأساسي يعمل بدون إنترنت.',
            'mprNewH': "الجديد في الإصدار 2.1.1",
            'mprNewP': 'طرف الطريق الأيسر أكثر حيوية: شجيرات ومقاعد وأعمدة إضاءة والمزيد. بداية أسرع: اللاعب الجديد ينطلق في ثوانٍ. زر جديد "الإبلاغ عن خطأ" في الإعدادات: اكتب لنا مباشرة من داخل اللعبة. إصلاحات صغيرة ولعب أكثر استقرارًا.',
            'mprNewS': 'الإصدار 2.1.1 متوفر الآن على Google Play، وقريبًا على App Store.',
            'w_mprH': p['copy']['ar']['headline'],
            'w_storeStatus': p['copy']['ar']['storeStatus'],
            'w_ninelyH': siblings[0]['copy']['ar']['headline'],
            'w_bayH': siblings[1]['copy']['ar']['headline'],
            'w_more': 'المزيد من aviisr games',
            'navPrivacy': 'سياسة الخصوصية',
            'navAllGames': 'جميع الألعاب',
        },
    }
    whats_new = ''
    if not MPR_WHATS_NEW:
        # The English page embeds this table, so the unreleased text must leave it too.
        for table in translations.values():
            del table['mprNewH'], table['mprNewP'], table['mprNewS']
    else:
        ios_line = f'    <p class="note" data-i18n="mprNewS">{esc(translations["en"]["mprNewS"])}</p>\n'
        if MPR_IOS_LIVE:
            ios_line = ''
            for table in translations.values():
                del table['mprNewS']
        whats_new = (
            f'  <div class="about whats-new">\n'
            f'    <h2 data-i18n="mprNewH">{esc(translations["en"]["mprNewH"])}</h2>\n'
            f'    <p data-i18n="mprNewP">{esc(translations["en"]["mprNewP"])}</p>\n'
            f'{ios_line}'
            f'  </div>\n'
        )
    for lang, extra in buy_tables('mpr_buy', MPR_BUY).items():
        translations[lang].update(extra)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["storeTitle"])} · One-thumb arcade</title>
<meta name="description" content="Ride your morning route, throw the paper and deliver before sunrise. A one-thumb bike arcade game on Google Play and the App Store.">
<link rel="canonical" href="https://aviisrgames.com/paper-route/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(p["storeTitle"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/paper-route/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/paper-route.jpg">
<meta property="og:description" content="{esc(p["copy"]["en"]["headline"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/hub.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "Morning Paper Route: Bike Game",
  "description": "Ride your morning route, throw the paper and deliver before sunrise. A one-thumb bike arcade game on Google Play and the App Store.",
  "url": "https://aviisrgames.com/paper-route/",
  "genre": ["Arcade", "Action"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": ["en", "he", "ar", "tr", "de", "fr", "es", "it", "nl", "ja", "ko", "pt-BR", "ru", "zh-TW"],
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }},
  "sameAs": [
    "https://play.google.com/store/apps/details?id={esc(p["googlePlay"]["package"])}",
    "{esc(p["appStore"]["url"])}"
  ]
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main" data-i18n="w_skip">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="/" data-i18n="w_games">Games</a><a href="/support/" data-i18n="navSupport">Support</a></nav>
  <div class="langbox"><label for="lang-switcher" data-i18n="w_lang">Language</label><nav class="lang"></nav></div>
</div>
</header>
<main id="main">
<section class="mast" data-world="paper-route" aria-labelledby="h-hub">
  <div class="col wrap">
    <div class="spread">
      <div class="copy">
        <span class="tag" data-i18n="mprEyebrow">{esc(translations["en"]["mprEyebrow"])}</span>
        <div class="id"><img src="/{esc(p["assets"]["icon"])}" alt="" width="{p["assets"]["iconWidth"]}" height="{p["assets"]["iconHeight"]}"><h1 id="h-hub">{esc(p["storeTitle"])}</h1></div>
        <p class="hl" data-i18n="mprHl">{esc(translations["en"]["mprHl"])}</p>
        <p class="lead" data-i18n="mprSub">{esc(translations["en"]["mprSub"])}</p>
        <p class="note" data-i18n="w_storeStatus" data-verified="{esc(p["verifiedOn"])}">{esc(translations["en"]["w_storeStatus"])}</p>
{store_pair(p, p["hubPlayLink"], "        ")}
        <p class="note" data-i18n="w_freeLine">{FREE_LINE["en"]}</p>
      </div>
      <div class="shots">
        <div class="screens" role="region" aria-label="Morning Paper Route screenshots" tabindex="0">{''.join(imgs)}</div>
      </div>
    </div>
  </div>
</section>

<div class="col hubbody">
{whats_new}{store_text(p, p["hubPlayLink"], "mid", "  ")}
  <div data-lang="en" lang="en" dir="ltr" class="about">
    <h2>About the Game</h2>
    <p>Steer with one thumb, throw with the other, and land the morning paper in every subscriber's mailbox.</p>
    <h3>10 towns, a new 2.5D look</h3>
    <p>Each town has its own house fronts and trees: Sunny Suburbs, San Francisco, Tokyo, New York, London, Rosh HaAyin, Haifa, Tel Aviv, Seoul, Amsterdam. The new look is on from the first ride.</p>
    <h3>Sam or Zoe, your view</h3>
    <p>Pick your courier. If you prefer a straight view down the street, turn on the Classic camera in Settings.</p>
    <h3>More to ride for</h3>
    <p>New coin shop picks every Monday, City Week events on some weeks, and an optional ad to ride a locked town once a day.</p>
    <ul class="benefits">
      <li>7 days that get faster and busier: chasing dogs, cars backing out, drones, skaters</li>
      <li>Mailbox or porch, combos, wheelie throws, close calls, window bonuses and a bonus run at the end of each day</li>
      <li>3 stars per day, personal bests, daily missions, and a week that loops at a higher speed</li>
      <li>Throw-path preview, one-handed and left-handed controls, haptics, Reduced Motion, 14 languages</li>
    </ul>
  </div>
  <div data-lang="he" lang="he" dir="rtl" class="about">
    <h2>על המשחק</h2>
    <p>כוונו באגודל אחד, זרקו עם השני, והנחיתו את עיתון הבוקר בתיבת הדואר של כל מנוי.</p>
    <h3>10 עיירות במראה <bdi>2.5D</bdi> חדש</h3>
    <p>לכל עיירה בתים ועצים משלה: פרברים שטופי שמש, סן פרנסיסקו, טוקיו, ניו יורק, לונדון, ראש העין, חיפה, תל אביב, סיאול, אמסטרדם. המראה החדש פעיל כבר מהרכיבה הראשונה.</p>
    <h3>סאם או זואי, והמבט שנוח לכם</h3>
    <p>בחרו שליח. מי שמעדיפים מבט ישר לאורך הרחוב יכולים להפעיל בהגדרות מצלמה קלאסית.</p>
    <h3>עוד סיבות לצאת לרכיבה</h3>
    <p>פריטים חדשים בחנות המטבעות בכל יום שני, אירועי שבוע העיר בחלק מהשבועות ופרסומת (לא חובה) שפותחת רכיבה אחת ביום בעיירה נעולה.</p>
    <ul class="benefits">
      <li>7 ימים שהולכים והופכים מהירים ועמוסים יותר: כלבים רודפים, מכוניות שיוצאות ברוורס, רחפנים, גולשי סקייטבורד</li>
      <li>תיבת דואר או מרפסת, קומבואים, זריקות בזמן רכיבה על גלגל אחד, חמיקות בקושי, בונוסי חלונות וסבב בונוס בסוף כל יום</li>
      <li>3 כוכבים בכל יום, שיאים אישיים, משימות יומיות, ושבוע שחוזר על עצמו במהירות גבוהה יותר</li>
      <li>תצוגה מקדימה של מסלול הזריקה, שליטה ביד אחת ומצב לשמאליים, רטט, הפחתת תנועה, 14 שפות</li>
    </ul>
  </div>
  <div data-lang="ar" lang="ar" dir="rtl" class="about">
    <h2>عن اللعبة</h2>
    <p>وجّه الدراجة بإبهام واحد، وارمِ الصحيفة بالآخر، واجعلها تهبط في صندوق بريد كل مشترك.</p>
    <h3>10 بلدات بمظهر <bdi>2.5D</bdi> جديد</h3>
    <p>لكل بلدة واجهات منازلها وأشجارها: الضواحي المشمسة، سان فرانسيسكو، طوكيو، نيويورك، لندن، روش هعين، حيفا، تل أبيب، سيول، أمستردام. المظهر الجديد يعمل من أول جولة.</p>
    <h3>سام أو زوي، والرؤية التي تناسبك</h3>
    <p>اختر من يوصل الصحف. وإذا كنت تفضّل الرؤية المستقيمة على طول الشارع، فعّل الكاميرا الكلاسيكية من الإعدادات.</p>
    <h3>أسباب أكثر للانطلاق</h3>
    <p>اختيارات جديدة في متجر العملات كل اثنين، وفعاليات أسبوع المدينة في بعض الأسابيع، وإعلان اختياري يفتح جولة واحدة يوميًا في بلدة مقفلة.</p>
    <ul class="benefits">
      <li>7 أيام تزداد سرعةً وازدحامًا: كلاب تطارد، وسيارات تخرج إلى الخلف، وطائرات مسيّرة، ومتزلجون</li>
      <li>صندوق بريد أو شرفة، وسلاسل متتالية، ورميات أثناء رفع العجلة، ونجاة بشق الأنفس، ومكافآت النوافذ، وجولة مكافأة في نهاية كل يوم</li>
      <li>3 نجوم في كل يوم، وأفضل نتائجك الشخصية، ومهام يومية، وأسبوع يتكرر بسرعة أعلى</li>
      <li>معاينة مسار الرمي، وتحكم بيد واحدة ووضع لمستخدمي اليد اليسرى، واهتزاز لمسي، وتقليل الحركة، و14 لغة</li>
    </ul>
  </div>
  <ul class="hublinks"><li><a href="privacy/" data-i18n="navPrivacy">Privacy Policy</a></li></ul>
{buy_block("mpr_buy", MPR_BUY)}
  <div class="qr-handoff"><img src="/assets/qr/paper-route.svg" alt="QR code that opens this page on your phone" width="112" height="112"><p data-i18n="qrText">On a computer? Point your phone camera at the code to open this page on your phone, then tap Google Play or App Store.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more" data-i18n="w_more">More from aviisr games</h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>

  <section class="help" aria-labelledby="h-help">
    <h2 id="h-help" data-i18n="navSupport">Support</h2>
    <div data-lang="en" lang="en" dir="ltr">
      <h2>Questions</h2>
      <p><strong>Are there ads?</strong> Optional video ads can revive you, refill your papers or double your coins, and a short ad can play between days, never during a ride and never in your first three rides. An optional video also lets you ride a locked town once a day.</p>
      <p><strong>How do I remove ads?</strong> Buy "Remove ads" once in Settings or the Shop. It turns off the ad between days. The optional reward videos (revive, extra papers, double coins) stay available whenever you want them.</p>
      <p><strong>I reinstalled or changed phones.</strong> Open Settings and tap "Restore purchases" (signed in to the same Google Play or App Store account).</p>
      <p><strong>How do I turn off personalized ads?</strong> Settings &gt; Ad privacy choices &gt; Non-personalized ads. On iPhone you can also turn off tracking in the system Settings.</p>
      <p><strong>Does the game need the internet?</strong> No, you can play offline. Ads and purchases need a connection.</p>
      <p><strong>I saw an inappropriate ad.</strong> Use "Report an ad" in Settings, or email us.</p>
      <h2>Support and Contact</h2>
      <p>Found a problem or have an idea? Use "Report a bug" in Settings, or write to us:</p>
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <p><a href="privacy/">Read our Privacy Policy →</a></p>
    </div>
    <div data-lang="he" lang="he" dir="rtl">
      <h2>שאלות</h2>
      <p><strong>יש פרסומות?</strong> פרסומות וידאו אופציונליות יכולות להחיות אתכם, למלא את מלאי העיתונים או להכפיל את המטבעות, ופרסומת קצרה עשויה להופיע בין הימים, אף פעם לא באמצע רכיבה ולא בשלוש הרכיבות הראשונות. סרטון לפי בחירה פותח גם רכיבה אחת ביום בעיירה נעולה.</p>
      <p><strong>איך מסירים פרסומות?</strong> קנו פעם אחת "הסרת פרסומות" בהגדרות או בחנות. זה מבטל את הפרסומת שבין הימים. סרטוני התגמול האופציונליים (החייאה, עיתונים נוספים, הכפלת מטבעות) נשארים זמינים בכל עת שתרצו.</p>
      <p><strong>התקנתי מחדש או החלפתי טלפון.</strong> פתחו את ההגדרות והקישו על "שחזור רכישות" (מחוברים לאותו חשבון <bdi>Google Play</bdi> או <bdi>App Store</bdi>).</p>
      <p><strong>איך מכבים פרסומות מותאמות אישית?</strong> הגדרות &gt; בחירות פרטיות בפרסומות &gt; פרסומות לא מותאמות. ב<bdi>iPhone</bdi> אפשר גם לכבות מעקב בהגדרות המערכת.</p>
      <p><strong>האם המשחק צריך אינטרנט?</strong> לא, אפשר לשחק ללא חיבור. פרסומות ורכישות דורשות חיבור.</p>
      <p><strong>ראיתי פרסומת לא הולמת.</strong> השתמשו ב"דיווח על פרסומת" בהגדרות, או כתבו לנו בדוא"ל.</p>
      <h2>תמיכה ויצירת קשר</h2>
      <p>מצאתם בעיה או יש לכם רעיון? השתמשו ב"דיווח על באג" בהגדרות, או כתבו לנו:</p>
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <p><a href="privacy/">לקריאת מדיניות הפרטיות שלנו ←</a></p>
    </div>
    <div data-lang="ar" lang="ar" dir="rtl">
      <h2>أسئلة</h2>
      <p><strong>هل توجد إعلانات؟</strong> يمكن لإعلانات الفيديو الاختيارية أن تعيدك إلى اللعب، أو تملأ مخزون الصحف، أو تضاعف عملاتك. وقد يظهر إعلان قصير بين الأيام، ولا يظهر أبدًا أثناء الجولة ولا في جولاتك الثلاث الأولى. ويمكن لفيديو اختياري أيضًا أن يفتح جولة واحدة يوميًا في بلدة مقفلة.</p>
      <p><strong>كيف أزيل الإعلانات؟</strong> اشترِ "إزالة الإعلانات" مرة واحدة من الإعدادات أو من المتجر. يوقف ذلك الإعلان بين الأيام. تبقى إعلانات المكافآت الاختيارية (الإحياء، وصحف إضافية، ومضاعفة العملات) متاحة متى شئت.</p>
      <p><strong>أعدت التثبيت أو غيّرت الهاتف.</strong> افتح الإعدادات واضغط "استعادة المشتريات" (مع تسجيل الدخول إلى حساب <bdi>Google Play</bdi> أو <bdi>App Store</bdi> نفسه).</p>
      <p><strong>كيف أوقف الإعلانات المخصصة؟</strong> الإعدادات &gt; خيارات خصوصية الإعلانات &gt; إعلانات غير مخصصة. على <bdi>iPhone</bdi> يمكنك أيضًا إيقاف التتبع من إعدادات النظام.</p>
      <p><strong>هل تحتاج اللعبة إلى الإنترنت؟</strong> لا، يمكنك اللعب دون اتصال. الإعلانات والمشتريات تحتاج إلى اتصال.</p>
      <p><strong>رأيت إعلانًا غير لائق.</strong> استخدم "الإبلاغ عن إعلان" في الإعدادات، أو راسلنا بالبريد.</p>
      <h2>الدعم والتواصل</h2>
      <p>وجدت مشكلة أو لديك فكرة؟ استخدم "الإبلاغ عن خطأ" في الإعدادات، أو راسلنا:</p>
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <p><a href="privacy/">اقرأ سياسة الخصوصية ←</a></p>
    </div>
  </section>
{store_text(p, p["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="/support/" data-i18n="navSupport">Support</a> · <a href="privacy/" data-i18n="navPrivacy">Privacy Policy</a> · <a href="/" data-i18n="navAllGames">All Games</a></div>
  </div>
</footer>
</main>
<script src="../assets/i18n.js"></script>
<script>
  AviisrI18n.init({{
    supported: ['en', 'he', 'ar'],
    defaultLang: 'en',
    translations: {json.dumps(translations, ensure_ascii=False, indent=6)}
  }});
</script>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="../assets/site.js" defer></script>
</body>
</html>
'''


def render_rayvane(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    p = by_id['rayvane']
    siblings = [by_id['ninely'], by_id['baylight']]
    shots = p['assets']['screenshots']
    imgs = []
    for idx, s in enumerate(shots):
        attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy"'
        imgs.append(
            f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
            f'{attr} decoding="async" alt="{esc(s["alt"]["en"])}">'
        )
    more_items = []
    for sib in siblings:
        key = 'w_ninelyH' if sib['id'] == 'ninely' else 'w_bayH'
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b>{esc(sib["storeTitle"])}</b><span data-i18n="{key}">{esc(sib["copy"]["en"]["headline"])}</span></span></a></li>'
        )
    translations = {
        'en': {
            'w_skip': 'Skip to content',
            'w_games': 'Games',
            'navSupport': 'Support',
            'w_lang': 'Language',
            'w_tagRv': p['copy']['en']['tag'],
            'w_rvH': p['copy']['en']['headline'],
            'rvDesc': p['copy']['en']['lead'],
            'w_storeStatus': p['copy']['en']['storeStatus'],
            'w_ninelyH': siblings[0]['copy']['en']['headline'],
            'w_bayH': siblings[1]['copy']['en']['headline'],
            'w_more': 'More from aviisr games',
            'navPrivacy': 'Privacy Policy',
            'navAllGames': 'All Games',
            'rvNewH': "What's new in 2.0",
            'rvNewP1': 'RayVane is all new. Turn the arrows, guide the light and colour the city. 100 new puzzles, a new Daily every day and a bright new look. Your Glow is still here, and your old stars became Glow.',
            'rvNewP2': 'Remove Auto Ads, Night Sky and Supporter stay yours.',
        },
        'he': {
            'w_skip': 'דלגו לתוכן',
            'w_games': 'משחקים',
            'navSupport': 'תמיכה',
            'w_lang': 'שפה',
            'w_tagRv': p['copy']['he']['tag'],
            'w_rvH': p['copy']['he']['headline'],
            'rvDesc': p['copy']['he']['lead'],
            'w_storeStatus': p['copy']['he']['storeStatus'],
            'w_ninelyH': siblings[0]['copy']['he']['headline'],
            'w_bayH': siblings[1]['copy']['he']['headline'],
            'w_more': 'עוד מ-aviisr games',
            'navPrivacy': 'מדיניות פרטיות',
            'navAllGames': 'כל המשחקים',
            'rvNewH': 'מה חדש בגרסה 2.0',
            'rvNewP1': 'RayVane במראה חדש לגמרי. סובבו את החצים, הובילו את האור וצבעו את העיר. 100 שלבים חדשים, אתגר יומי חדש בכל יום ומראה בהיר וחדש. הזוהר שלכם נשמר, והכוכבים הישנים הפכו לזוהר.',
            'rvNewP2': 'הסרת פרסומות אוטומטיות, שמי לילה וחבילת תומך נשארות שלכם.',
        },
        'ar': {
            'w_skip': 'تخطَّ إلى المحتوى',
            'w_games': 'الألعاب',
            'navSupport': 'الدعم',
            'w_lang': 'اللغة',
            'w_tagRv': p['copy']['ar']['tag'],
            'w_rvH': p['copy']['ar']['headline'],
            'rvDesc': p['copy']['ar']['lead'],
            'w_storeStatus': p['copy']['ar']['storeStatus'],
            'w_ninelyH': siblings[0]['copy']['ar']['headline'],
            'w_bayH': siblings[1]['copy']['ar']['headline'],
            'w_more': 'المزيد من aviisr games',
            'navPrivacy': 'سياسة الخصوصية',
            'navAllGames': 'جميع الألعاب',
            'rvNewH': 'الجديد في الإصدار 2.0',
            'rvNewP1': 'RayVane بمظهر جديد كليًا. أديروا الأسهم، وجّهوا الضوء ولوّنوا المدينة. 100 مرحلة جديدة، ولغز يومي جديد كل يوم، ومظهر مشرق وجديد. وهجكم ما زال هنا، ونجومكم القديمة أصبحت وهجًا.',
            'rvNewP2': 'إزالة الإعلانات التلقائية وسماء الليل وحزمة الداعم باقية لكم.',
        },
    }
    for lang, extra in buy_tables('rv_buy', RV_BUY).items():
        translations[lang].update(extra)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["storeTitle"])} · Light-reflection puzzle for Android and iPhone</title>
<meta name="description" content="RayVane is a bright, calm puzzle where one clever turn sends light across the rooftops. Turn arrows on roofs to bounce a beam off the arrows and the walls and light every lamp, in 100 puzzles across four districts. A new Daily puzzle every day, 14 languages, on Google Play and the App Store.">
<link rel="canonical" href="https://aviisrgames.com/rayvane/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(p["storeTitle"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/rayvane/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/rayvane.jpg">
<meta property="og:description" content="{esc(p["copy"]["en"]["headline"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/hub.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "RayVane: Laser & Mirror Puzzle",
  "description": "RayVane is a bright, calm puzzle where one clever turn sends light across the rooftops. Turn arrows on roofs to bounce a beam off the arrows and the walls and light every lamp, in 100 puzzles across four districts. A new Daily puzzle every day, 14 languages, on Google Play and the App Store.",
  "url": "https://aviisrgames.com/rayvane/",
  "genre": ["Puzzle"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": ["en", "he", "ar"],
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }},
  "sameAs": [
    "https://play.google.com/store/apps/details?id={esc(p["googlePlay"]["package"])}",
    "{esc(p["appStore"]["url"])}"
  ]
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main" data-i18n="w_skip">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="/" data-i18n="w_games">Games</a><a href="/support/" data-i18n="navSupport">Support</a></nav>
  <div class="langbox"><label for="lang-switcher" data-i18n="w_lang">Language</label><nav class="lang"></nav></div>
</div>
</header>
<main id="main">
<section class="mast" data-world="rayvane" aria-labelledby="h-hub">
  <div class="col wrap">
    <div class="spread">
      <div class="copy">
        <span class="tag" data-i18n="w_tagRv">{esc(p["copy"]["en"]["tag"])}</span>
        <div class="id"><img src="/{esc(p["assets"]["icon"])}" alt="" width="{p["assets"]["iconWidth"]}" height="{p["assets"]["iconHeight"]}"><h1 id="h-hub">{esc(p["storeTitle"])}</h1></div>
        <p class="hl" data-i18n="w_rvH">{esc(p["copy"]["en"]["headline"])}</p>
        <p class="lead" data-i18n="rvDesc">{esc(p["copy"]["en"]["lead"])}</p>
        <p class="note" data-i18n="w_storeStatus" data-verified="{esc(p["verifiedOn"])}">{esc(translations["en"]["w_storeStatus"])}</p>
{store_pair(p, p["hubPlayLink"], "        ")}
        <p class="note" data-i18n="w_freeLine">{FREE_LINE["en"]}</p>
      </div>
      <div class="shots">
        <div class="screens" role="region" aria-label="RayVane screenshots" tabindex="0">{''.join(imgs)}</div>
      </div>
    </div>
  </div>
</section>

<div class="col hubbody">
  <div class="about whats-new">
    <h2 data-i18n="rvNewH">{esc(translations["en"]["rvNewH"])}</h2>
    <p data-i18n="rvNewP1">{esc(translations["en"]["rvNewP1"])}</p>
    <p data-i18n="rvNewP2">{esc(translations["en"]["rvNewP2"])}</p>
  </div>
{store_text(p, p["hubPlayLink"], "mid", "  ")}
  <div data-lang="en" lang="en" dir="ltr" class="about">
    <h2>About the Game</h2>
    <p>RayVane is a bright, calm puzzle where one clever turn sends light across the rooftops. Turn an arrow on a roof, like a weather vane, and the beam of light changes direction. The beam bounces off the arrows and off the walls, drawing a new path across the city with every step you take. Find the few turns that light every lamp, and watch the street fill with colour.</p>
    <ul class="benefits">
      <li>Turn the arrows: tap one side for a step, or drag to turn several steps at once</li>
      <li>Light every lamp with as few turns as you can</li>
      <li>100 puzzles, each one checked to be solvable, in four districts: Morning Coast, Blossom Hill, Lemon Square and Mint Gardens</li>
      <li>A new Daily puzzle every day, with rankings for your daily streak</li>
      <li>A hint when you are stuck, and undo for every turn</li>
      <li>No time limit and no lives. Take your time and plan your turns</li>
      <li>Arrow skins bought with Glow, earned by playing</li>
      <li>Plays offline, and no account is needed</li>
      <li>14 languages, including Hebrew and Arabic</li>
      <li>An optional daily reminder, off until you switch it on</li>
      <li>Plays full screen on iPad and Android tablets, with a layout made for bigger screens</li>
      <li>Free to play on Android and iPhone</li>
    </ul>
  </div>
  <div data-lang="he" lang="he" dir="rtl" class="about">
    <h2>על המשחק</h2>
    <p>RayVane הוא פאזל בהיר ושקט: סיבוב אחד חכם וקרן אור עוברת בין הגגות. סובבו חץ על גג וקרן האור משנה כיוון. הקרן קופצת מהחצים ומהקירות, וכל צעד משרטט דרך חדשה בעיר. מצאו את הסיבובים המעטים שמאירים כל מנורה, וראו איך הרחוב מתמלא בצבע.</p>
    <ul class="benefits">
      <li>סובבו את החצים: הקישו על צד אחד לצעד אחד, או גררו כדי לסובב כמה צעדים בבת אחת</li>
      <li>האירו כל מנורה בכמה שפחות סיבובים</li>
      <li>100 שלבים, כולם נבדקו וניתנים לפתרון, בארבעה אזורים: חוף הבוקר, גבעת הפריחה, כיכר הלימון וגני המנטה</li>
      <li>אתגר יומי חדש בכל יום, עם טבלת המובילים לרצף היומי שלכם</li>
      <li>רמז כשנתקעים וביטול לכל סיבוב</li>
      <li>בלי מגבלת זמן ובלי מגבלת ניסיונות. שחקו בקצב שלכם ותכננו את הסיבובים</li>
      <li>עיצובי החצים נקנים בזוהר שמרוויחים במשחק</li>
      <li>אפשר לשחק בלי אינטרנט, ובלי חשבון</li>
      <li>14 שפות, כולל עברית וערבית</li>
      <li>תזכורת יומית אופציונלית, כבויה עד שמפעילים אותה</li>
      <li>משחקים במסך מלא ב-iPad ובטאבלטים של Android, עם פריסה שנבנתה למסכים גדולים</li>
      <li>חינם לשחק ב-Android וב-iPhone</li>
    </ul>
  </div>
  <div data-lang="ar" lang="ar" dir="rtl" class="about">
    <h2>عن اللعبة</h2>
    <p>RayVane لغز مشرق وهادئ: دورة واحدة ذكية ويمضي شعاع الضوء بين الأسطح. أديروا السهم على سطح، فيتغير اتجاه شعاع الضوء. يرتد الشعاع عن الأسهم وعن الجدران، ويرسم مع كل خطوة طريقًا جديدًا في المدينة. اعثروا على الدورات القليلة التي تضيء كل مصباح، وشاهدوا الشارع يكتسي بالألوان.</p>
    <ul class="benefits">
      <li>أديروا الأسهم: اضغطوا على أحد الجانبين لخطوة واحدة أو اسحبوا لتدوير عدة خطوات مرة واحدة</li>
      <li>أضِيئوا كل مصباح بأقل عدد ممكن من الدورات</li>
      <li>100 مرحلة، كل واحدة مؤكدة قابلة للحل، في أربعة أحياء: ساحل الصباح وتل الزهر وساحة الليمون وحدائق النعناع</li>
      <li>لغز اليوم جديد كل يوم، مع لوحة المتصدرين لتتابعك اليومي</li>
      <li>تلميح عندما تتعثرون، وتراجع عن كل دورة</li>
      <li>بلا حد زمني وبلا عدد محدود من المحاولات. خذوا وقتكم وخطّطوا لدوراتكم</li>
      <li>أشكال الأسهم تُشترى بالوهج الذي تكسبه من اللعب</li>
      <li>يُلعب بدون إنترنت، ولا حاجة إلى حساب</li>
      <li>14 لغة، منها العبرية والعربية</li>
      <li>تذكير يومي اختياري، متوقف إلى أن تشغّلوه</li>
      <li>تُلعب بملء الشاشة على iPad وأجهزة Android اللوحية، بتصميم مخصّص للشاشات الأكبر</li>
      <li>مجانية اللعب على Android وiPhone</li>
    </ul>
  </div>
{buy_block("rv_buy", RV_BUY)}
  <ul class="hublinks"><li><a href="privacy.html" data-i18n="navPrivacy">Privacy Policy</a></li></ul>

  <section class="about" data-en-only lang="en" dir="ltr" aria-labelledby="h-how" style="margin-top:32px">
    <h2 id="h-how">How RayVane works and how to play it well</h2>
    <p>RayVane is a bright, calm puzzle about turning arrows. You turn an arrow on a roof, like a weather vane, and the beam of light changes direction. The beam bounces off the arrows and off the walls, drawing a new path across the city with every step you take. Tap one side of an arrow for a step, or drag to turn several steps at once. Light every lamp in as few turns as you can.</p>
    <p>The game has 100 puzzles in four districts: Morning Coast, Blossom Hill, Lemon Square and Mint Gardens. Each puzzle was checked by a solver. There is a new Daily puzzle every day, with rankings for your daily streak. A hint is there when you are stuck, and you can undo every turn. There is no time limit and there are no lives, so you can take your time and plan your turns.</p>
    <p>Arrow skins are bought with Glow, which you earn by playing. The game plays offline and needs no account. It comes in 14 languages, including Hebrew and Arabic, and has an optional daily reminder that stays off until you switch it on. It plays full screen on iPad and Android tablets. RayVane is free to play, with optional reward videos and, at times, an ad between puzzles, never in your first session and never on the Daily. One-time purchases are Remove Auto Ads, the Night Sky Pack with an evening look, and RayVane Supporter, which includes both.</p>
    <p>A few habits help. Look at the lamps that are still dark and ask which arrow or wall could send the beam to them. Undo is free for every turn, so it costs nothing to test a route one turn at a time. On the Daily, everyone gets the same puzzle each day, so rankings compare like with like. For a closer look at how the first version of the game was built and checked, read <a href="/notes/rayvane-light-puzzles/">how RayVane's light puzzles are designed and checked</a>; that note describes version 1, and version 2.0 has new puzzles with turning arrows.</p>
  </section>

  <div class="qr-handoff"><img src="/assets/qr/rayvane.svg" alt="QR code that opens this page on your phone" width="112" height="112"><p data-i18n="qrText">On a computer? Point your phone camera at the code to open this page on your phone, then tap Google Play or App Store.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more" data-i18n="w_more">More from aviisr games</h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>

  <section class="help" aria-labelledby="h-help">
    <h2 id="h-help" data-i18n="navSupport">Support</h2>
    <div data-lang="en" lang="en" dir="ltr">
      <h2>Support and Contact</h2>
      <p>Found a problem or have an idea? Write to us with your device model and what happened:</p>
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <p><a href="privacy.html">Read our Privacy Policy →</a></p>
    </div>
    <div data-lang="he" lang="he" dir="rtl">
      <h2>תמיכה ויצירת קשר</h2>
      <p>מצאתם בעיה או יש לכם רעיון? כתבו לנו עם דגם המכשיר ומה קרה:</p>
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <p><a href="privacy.html">לקריאת מדיניות הפרטיות שלנו ←</a></p>
    </div>
    <div data-lang="ar" lang="ar" dir="rtl">
      <h2>الدعم والتواصل</h2>
      <p>وجدت مشكلة أو لديك فكرة؟ راسلنا مع طراز جهازك وما حدث:</p>
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <p><a href="privacy.html">اقرأ سياسة الخصوصية ←</a></p>
    </div>
  </section>
{store_text(p, p["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="/support/" data-i18n="navSupport">Support</a> · <a href="privacy.html" data-i18n="navPrivacy">Privacy Policy</a> · <a href="/" data-i18n="navAllGames">All Games</a></div>
  </div>
</footer>
</main>
<script src="../assets/i18n.js"></script>
<script>
  AviisrI18n.init({{
    supported: ['en', 'he', 'ar'],
    defaultLang: 'en',
    translations: {json.dumps(translations, ensure_ascii=False, indent=6)}
  }});
</script>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="../assets/site.js" defer></script>
</body>
</html>
'''


def render_me2030_en(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    me = by_id['middle-east-2030']
    siblings = [by_id['ninely'], by_id['baylight']]
    shots = me['assets']['screenshots']
    imgs = []
    for idx, s in enumerate(shots):
        attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy"'
        imgs.append(
            f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
            f'{attr} decoding="async" alt="{esc(s["alt"]["en"])}">'
        )
    more_items = []
    for sib in siblings:
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b>{esc(sib["storeTitle"])}</b><span>{esc(sib["copy"]["en"]["headline"])}</span></span></a></li>'
        )
    return f'''<!doctype html>
<html lang="en">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(me["storeTitle"])}</title>
<meta name="description" content="Middle East 2030 is a geopolitical strategy game and political simulator for Android and iPhone. A work of fiction. Lead a nation and see tomorrow's front page.">
<link rel="canonical" href="https://aviisrgames.com/middle-east-2030/">
<link rel="alternate" hreflang="en" href="https://aviisrgames.com/middle-east-2030/">
<link rel="alternate" hreflang="he" href="https://aviisrgames.com/middle-east-2030/he/">
<link rel="alternate" hreflang="ar" href="https://aviisrgames.com/middle-east-2030/ar/">
<link rel="alternate" hreflang="x-default" href="https://aviisrgames.com/middle-east-2030/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(me["storeTitle"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aviisrgames.com/middle-east-2030/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/middle-east-2030.jpg">
<meta property="og:description" content="Govern one month at a time and read tomorrow's front page on your term.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/hub.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
<link rel="stylesheet" href="../assets/hub-me2030.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "Middle East 2030: Politics Sim",
  "description": "Deep political strategy simulation set in 2030. Choose from 8 regional capitals and read tomorrow's morning front page.",
  "url": "https://aviisrgames.com/middle-east-2030/",
  "genre": ["Strategy", "Simulation"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": ["en", "he", "ar", "tr", "de", "fr", "es", "ja", "ko", "pt-BR", "ru", "nl", "it", "zh-TW"],
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }},
  "sameAs": [
    "https://play.google.com/store/apps/details?id={esc(me["googlePlay"]["package"])}",
    "{esc(me["appStore"]["url"])}"
  ]
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="/">Games</a><a href="guide/">Strategy guide</a><a href="/support/">Support</a></nav>
  <nav class="langbox" aria-label="Language"><a id="he" href="he/" hreflang="he" lang="he">עברית</a> <a id="ar" href="ar/" hreflang="ar" lang="ar" dir="rtl">العربية</a></nav>
</div>
</header>
<main id="main">
<section class="mast me" data-world="middle-east-2030" aria-labelledby="h-hub">
  <div class="col">
    <div class="plate">
      <h1 id="h-hub">{esc(me["storeTitle"])}</h1>
      <p class="dateline"><span>Morning edition</span><span>An invented 2030</span><span>aviisr games</span></p>
    </div>
    <p class="fiction" role="note">A political strategy game for Android and iPhone. A work of fiction set in an invented 2030: no event, headline or leader in it is real.</p>
    <div class="wrap">
      <div class="copy">
        <p class="hl">{esc(me["copy"]["en"]["headline"])}</p>
{store_pair(me, me["hubPlayLink"], "        ")}
        <p class="note">{FREE_LINE["en"]}</p>
        <div class="acts">
          <a class="btn" href="briefing/">Play the 3-month briefing</a>
        </div>
        <p class="lead">Pick one of eight capitals, take the chair, and govern one month at a time through a term of three to ten months. Each month one decision is enough (a second is optional), then one tap prints the morning paper and tomorrow's front page shows what your choices did.</p>
        <p class="lead">New players get a short, guided first term of three months (the tour ends at their first paper), and every finished term builds a career: Rising Leader, Negotiator, Strategist, Veteran, Statesman.</p>
        <p class="note" data-verified="{esc(me["verifiedOn"])}">Google Play &amp; App Store</p>
        <p class="guide"><a class="link" href="guide/">Coalition Strategy &amp; Chair Guide</a></p>
      </div>
      <div class="shots">
        <div class="screens" role="region" aria-label="Middle East 2030 screenshots" tabindex="0">{''.join(imgs)}</div>
      </div>
    </div>
    <div class="cols">
      <div><span class="k">Each month</span><h2>One decision is enough</h2><p>A second is optional. Then one tap prints the morning paper.</p></div>
      <div><span class="k">The morning after</span><h2>Read what you did</h2><p>Tomorrow's front page shows what your choices did.</p></div>
      <div><span class="k">Term after term</span><h2>Build a career</h2><p>Rising Leader, Negotiator, Strategist, Veteran, Statesman.</p></div>
    </div>
  </div>
</section>

<div class="col hubbody">
{store_text(me, me["hubPlayLink"], "mid", "  ")}
  <ul class="hublinks"><li><a href="guide/">Scenario Timeline &amp; Chair Guide</a></li><li><a href="support/">Support &amp; Help</a></li><li><a href="privacy/">Privacy Policy</a></li></ul>
  <section class="about" style="margin-top:32px" lang="en" dir="ltr" aria-labelledby="h-new">
    <h2 id="h-new">What's new in version 4.0</h2>
    <p>We rebuilt the game from the ground up. Your saved game, Archive and purchases stay with you.</p>
    <ul>
      <li>Some of your decisions now come back: a later crisis names the month and your choice.</li>
      <li>Open a country's Dossier from the map to see relations, agreements, what you can do and why something is blocked.</li>
      <li>"What I promised" on the month screen shows goals and demands.</li>
      <li>Back after a break? Get a short recap.</li>
    </ul>
    <p>Version 4.0 is out on Google Play and the App Store.</p>
  </section>
{me_war_block("en")}
{me_42_block("en")}
{me_buy_block("en")}
  <div class="qr-handoff"><img src="/assets/qr/middle-east-2030.svg" alt="QR code that opens this page on your phone" width="112" height="112"><p>On a computer? Point your phone camera at the code to open this page on your phone, then tap Google Play or App Store.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more">More from aviisr games</h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>
  <section class="about" style="margin-top:32px" lang="en" dir="ltr" aria-labelledby="h-about">
    <h2 id="h-about">About the game and how to play it well</h2>
    <p>Middle East 2030 is a work of fiction. It takes place in an invented 2030, and every event, headline and leader in it is made up for the game. It is a strategy simulation meant to be read and thought about. The age rating is 18+ on the App Store and depends on the country on Google Play. In the political game, consequences are shown through newspaper headlines and numbers, not graphic scenes.</p>
    <p>We chose a morning newspaper as the main screen because it makes cause and effect easy to see. You act in the evening, and the next front page tells you what happened. That loop teaches the central lesson of the game: a choice that helps one group can cost you trust with another, and the bill often arrives a month later.</p>
    <p>Each term is short, three to ten months, so you can finish one in a sitting and try a different approach straight away. The eight capitals start with different pressures, which is why the same decision can work well in one chair and badly in another.</p>
    <p>To do well, avoid chasing a single measure. Check every gauge before you commit, notice which problem is growing fastest and deal with it early, and keep the optional second decision for the month when you can afford it. Losing a term is useful, because the paper explains why. The <a href="briefing/">3-month briefing</a> runs in your browser, and the <a href="guide/">chair guide</a> describes each starting position.</p>
  </section>
  <section class="about" style="margin-top:32px" lang="en" dir="ltr" aria-labelledby="h-turn">
    <h2 id="h-turn">What a turn looks like</h2>
    <p>You govern one month at a time. A month opens with its biggest problem, and you read what each option would move before you choose. One decision is enough to settle the month, and a second is optional. A third is possible, but it costs political capital, so extra action is always a trade. When you are ready you tap once to print the morning paper, and the next front page reports what your choices did.</p>
    <p>Three gauges keep you in office: Coalition, Economy and Stability. A choice that helps one of them often costs another, and the cost frequently shows up a month later. If a crisis is still open when you try to print, the game asks first, and printing anyway needs a press and hold, because skipping a crisis has a price.</p>
    <p>Your first term is guided. A short tour with a Next button and a step counter explains the gauges, how each option shows what it moves, the Print button and the paper line that says why something changed. It ends at your first paper, and you can skip it at any time. After that you are on your own.</p>
    <p>You choose from eight capitals. They share the same rules but start with different political systems, gauges and pressures, so the same decision can work well from one chair and badly from another. Everything in the game is invented: the ministers, newspapers and crises are made up, and no one in it is a real person.</p>
    <p>Terms are short, so losing is part of learning. Every finished term builds a career, from Rising Leader to Negotiator, Strategist, Veteran and Statesman. To see the thinking behind these choices, read the <a href="/notes/middle-east-2030-design/">design note</a>.</p>
  </section>
{store_text(me, me["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="support/">Support</a> · <a href="privacy/">Privacy Policy</a> · <a href="/">All Games</a></div>
  </div>
</footer>
</main>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="../assets/site.js" defer></script>
</body>
</html>
'''


def render_me2030_he(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    me = by_id['middle-east-2030']
    siblings = [by_id['ninely'], by_id['baylight']]
    shots = me['assets']['screenshots']
    imgs = []
    for idx, s in enumerate(shots):
        attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy"'
        imgs.append(
            f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
            f'{attr} decoding="async" alt="{esc(s["alt"]["he"])}">'
        )
    more_items = []
    for sib in siblings:
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b><bdi>{esc(sib["storeTitle"])}</bdi></b><span>{esc(sib["copy"]["he"]["headline"])}</span></span></a></li>'
        )
    return f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>המזרח התיכון 2030: משחק פוליטי</title>
<meta name="description" content="משחק אסטרטגיה וסימולציה פוליטית ל-Android ול-iPhone. יצירת בדיון המתרחשת בשנת 2030 מומצאת. בחרו אחת משמונה בירות, החליטו חודש אחר חודש וקראו את עיתון הבוקר.">
<link rel="canonical" href="https://aviisrgames.com/middle-east-2030/he/">
<link rel="alternate" hreflang="en" href="https://aviisrgames.com/middle-east-2030/">
<link rel="alternate" hreflang="he" href="https://aviisrgames.com/middle-east-2030/he/">
<link rel="alternate" hreflang="ar" href="https://aviisrgames.com/middle-east-2030/ar/">
<link rel="alternate" hreflang="x-default" href="https://aviisrgames.com/middle-east-2030/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="המזרח התיכון 2030: משחק פוליטי">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL">
<meta property="og:url" content="https://aviisrgames.com/middle-east-2030/he/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/middle-east-2030.jpg">
<meta property="og:description" content="הובילו את המדינה חודש אחר חודש, והכותרת של מחר מראה את ההשפעה של ההחלטות שלכם.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/hub.css">
<link rel="stylesheet" href="/assets/pilot-2.css">
<link rel="stylesheet" href="/assets/hub-me2030.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "המזרח התיכון 2030: משחק פוליטי",
  "alternateName": "Middle East 2030: Politics Sim",
  "description": "הובילו את המדינה חודש אחר חודש, והכותרת של מחר מראה את ההשפעה של ההחלטות שלכם.",
  "url": "https://aviisrgames.com/middle-east-2030/he/",
  "genre": ["Strategy", "Simulation"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": "he",
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }},
  "sameAs": [
    "https://play.google.com/store/apps/details?id={esc(me["googlePlay"]["package"])}",
    "{esc(me["appStore"]["url"])}"
  ]
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main">דלגו לתוכן</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="ראשי"><a href="/">משחקים</a><a href="/middle-east-2030/guide/">מדריך אסטרטגיה</a><a href="/support/">תמיכה</a></nav>
  <nav class="langbox" aria-label="שפה"><a href="/middle-east-2030/" hreflang="en" lang="en" dir="ltr">English</a> <a href="/middle-east-2030/ar/" hreflang="ar" lang="ar">العربية</a></nav>
</div>
</header>
<main id="main">
<section class="mast me" data-world="middle-east-2030" aria-labelledby="h-hub">
  <div class="col">
    <div class="plate">
      <h1 id="h-hub">המזרח התיכון 2030: משחק פוליטי</h1>
      <p class="dateline"><span>מהדורת הבוקר</span><span>2030 מומצאת</span><span><bdi>aviisr games</bdi></span></p>
    </div>
    <p class="fiction" role="note">משחק אסטרטגיה וסימולציה פוליטית ל-<bdi>Android</bdi> ול-<bdi>iPhone</bdi>. יצירת בדיון המתרחשת בשנת 2030 מומצאת. שום אירוע, כותרת או מנהיג במשחק אינם אמיתיים.</p>
    <div class="wrap">
      <div class="copy">
        <p class="hl">{esc(me["copy"]["he"]["headline"])}</p>
{store_pair(me, me["hubPlayLink"], "        ", play_lang="iw", apple_lang="he", aria="הורדת Middle East 2030 מ-App Store")}
        <p class="note">{FREE_LINE["he"]}</p>
        <div class="acts">
          <a class="btn" href="/middle-east-2030/briefing/?lang=he">שחקו בתדרוך המשברים</a>
        </div>
        <p class="lead">בחרו אחת משמונה בירות, שבו בכיסא המנהיג והובילו את המדינה חודש אחר חודש לאורך קדנציה מלאה. בכל חודש מספיקה החלטה אחת (השנייה רשות), ואז הקשה אחת מדפיסה את עיתון הבוקר, והכותרת של מחר מראה את ההשפעה של ההחלטות שלכם.</p>
        <p class="lead">שחקנים חדשים מקבלים קדנציה ראשונה קצרה של שלושה חודשים, עם הדרכה שמסתיימת בעיתון הראשון, וכל קדנציה שמסתיימת בונה קריירה: כוכב עולה, מגשר, אסטרטג, ותיק, מדינאי.</p>
        <p class="note" data-verified="{esc(me["verifiedOn"])}"><bdi>Google Play</bdi> ו-<bdi>App Store</bdi></p>
        <p class="guide"><a class="link" href="/middle-east-2030/guide/">מדריך אסטרטגיה וכיסאות (<bdi>EN</bdi>)</a></p>
      </div>
      <div class="shots">
        <div class="screens" role="region" aria-label="צילומי מסך מהמשחק" tabindex="0">{''.join(imgs)}</div>
      </div>
    </div>
    <div class="cols">
      <div><span class="k">בכל חודש</span><h2>החלטה אחת מספיקה</h2><p>השנייה רשות. ואז הקשה אחת מדפיסה את עיתון הבוקר.</p></div>
      <div><span class="k">בבוקר שאחרי</span><h2>קראו את ההשפעה של הבחירות שלכם</h2><p>הכותרת של מחר מראה את ההשפעה של ההחלטות שלכם.</p></div>
      <div><span class="k">קדנציה אחר קדנציה</span><h2>בנו קריירה</h2><p>כוכב עולה, מגשר, אסטרטג, ותיק, מדינאי.</p></div>
    </div>
  </div>
</section>

<div class="col hubbody">
{store_text(me, me["hubPlayLink"], "mid", "  ")}
  <ul class="hublinks"><li><a href="/middle-east-2030/guide/">מדריך אסטרטגיה</a></li><li><a href="/middle-east-2030/support/#he">תמיכה ושירות</a></li><li><a href="/middle-east-2030/privacy/">מדיניות פרטיות</a></li></ul>
  <section class="about" style="margin-top:32px" lang="he" dir="rtl" aria-labelledby="h-new">
    <h2 id="h-new">מה חדש בגרסה <bdi>4.0</bdi></h2>
    <p>בנינו את המשחק מחדש מהיסוד. המשחק השמור, הארכיון והרכישות נשארים איתכם.</p>
    <ul>
      <li>חלק מההחלטות שלכם חוזרות אליכם: משבר בהמשך מזכיר את החודש ואת מה שבחרתם.</li>
      <li>פותחים מהמפה "תיק מדינה" ורואים יחסים, הסכמים, מה אפשר לעשות ולמה משהו חסום.</li>
      <li>במסך החודש, "מה הבטחתי" מציג יעדים ודרישות.</li>
      <li>חוזרים אחרי הפסקה? מחכה לכם תקציר קצר.</li>
    </ul>
    <p>גרסה <bdi>4.0</bdi> כבר זמינה ב-<bdi>Google Play</bdi> וב-<bdi>App Store</bdi>.</p>
  </section>
{me_war_block("he")}
{me_42_block("he")}
{me_buy_block("he")}
  <div class="qr-handoff"><img src="/assets/qr/middle-east-2030.svg" alt="קוד QR שפותח את דף המשחק בטלפון" width="112" height="112"><p>במחשב? כוונו את מצלמת הטלפון לקוד כדי לפתוח את הדף הזה בטלפון, ואז הקישו על <bdi>Google Play</bdi> או על <bdi>App Store</bdi>.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more">עוד מ-<bdi>aviisr games</bdi></h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>
  <section class="about" style="margin-top:32px" lang="he" dir="rtl" aria-labelledby="h-about">
    <h2 id="h-about">על המשחק ואיך משחקים אותו היטב</h2>
    <p>"המזרח התיכון 2030" הוא יצירת בדיון. הוא מתרחש בשנת 2030 מומצאת, וכל אירוע, כותרת ומנהיג בו הם המצאה לצורך המשחק. זו סימולציית אסטרטגיה שנועדה לקריאה ולמחשבה. דירוג הגיל הוא <bdi>18+</bdi> ב-<bdi>App Store</bdi>, וב-<bdi>Google Play</bdi> הוא משתנה לפי מדינה. במשחק הפוליטי התוצאות מוצגות דרך כותרות עיתון ומספרים, ולא דרך תמונות קשות.</p>
    <p>בחרנו בעיתון בוקר כמסך המרכזי כי הוא הופך את הקשר בין פעולה לתוצאה לברור. אתם מחליטים בערב, והשער של למחרת מספר לכם מה קרה. הלולאה הזו מלמדת את הלקח המרכזי של המשחק: בחירה שמסייעת לקבוצה אחת עלולה לעלות לכם באמון של קבוצה אחרת, והחשבון מגיע לא פעם רק חודש אחר כך.</p>
    <h3>איך נראית קדנציה</h3>
    <p>קדנציה נמשכת שלושה עד עשרה חודשים, ולכן אפשר לסיים אחת בישיבה אחת ולנסות גישה אחרת מיד אחר כך. בכל חודש מספיקה החלטה אחת, והשנייה היא רשות. אחר כך הקשה אחת מדפיסה את עיתון הבוקר, והשער של מחר מראה את ההשפעה של ההחלטות שלכם.</p>
    <p>הקדנציה הראשונה מודרכת. סיור קצר עם כפתור "הבא" ומונה שלבים מלווה אתכם עד לעיתון הראשון, ואפשר לדלג עליו בכל רגע. אחרי זה המשחק משאיר אתכם לבד, פרט לכמה טיפים חד-פעמיים.</p>
    <h3>שמונה בירות וקריירה</h3>
    <p>אתם בוחרים אחת משמונה בירות. לכולן אותם כללי ליבה, אבל לכל אחת מערכת פוליטית אחרת, מדדי פתיחה אחרים ולחצים אחרים. לכן אותה החלטה יכולה לעבוד היטב בכיסא אחד ולהיכשל בכיסא אחר.</p>
    <p>כל קדנציה שמסתיימת בונה קריירה בת חמש דרגות, השמורות בארכיון שלכם: כוכב עולה, מגשר, אסטרטג, ותיק, מדינאי. את הדרגה הראשונה מקבלים על סיום קדנציה ראשונה, בין שניצחתם ובין שהפסדתם, כך שגם הפסד נחשב.</p>
    <h3>טיפים למשחק טוב</h3>
    <p>אל תרדפו אחרי מדד אחד. בדקו את כל המדדים לפני שאתם מחליטים, שימו לב לבעיה שגדלה הכי מהר וטפלו בה מוקדם, ושמרו את ההחלטה השנייה לחודש שבו אתם יכולים להרשות אותה לעצמכם. הפסד של קדנציה הוא שימושי, כי העיתון מסביר למה זה קרה.</p>
    <p>אפשר לנסות קודם את <a href="/middle-east-2030/briefing/?lang=he">תדרוך המשברים של שלושה חודשים</a> בדפדפן. בו שלוש החלטות חודשיות, שתי אפשרויות בכל אחת, ושמונה מסלולים אפשריים. <a href="/middle-east-2030/guide/">מדריך הכיסאות</a> (באנגלית) מתאר כל נקודת פתיחה. שאלות? כתבו אלינו דרך עמוד <a href="/middle-east-2030/support/#he">התמיכה</a>.</p>
  </section>
{store_text(me, me["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© <bdi>aviisr games</bdi> · <a href="/middle-east-2030/support/#he">תמיכה</a> · <a href="/middle-east-2030/privacy/">מדיניות פרטיות</a> · <a href="/">כל המשחקים</a></div>
  </div>
</footer>
</main>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="/assets/site.js" defer></script>
</body>
</html>
'''



def render_me2030_ar(reg):
    games = reg['games']
    by_id = {g['id']: g for g in games}
    me = by_id['middle-east-2030']
    siblings = [by_id['ninely'], by_id['baylight']]
    shots = me['assets']['screenshots']
    imgs = []
    for idx, s in enumerate(shots):
        attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy"'
        imgs.append(
            f'<img src="/{esc(s["src"])}" width="{s["width"]}" height="{s["height"]}" '
            f'{attr} decoding="async" alt="{esc(s["alt"]["ar"])}">'
        )
    more_items = []
    for sib in siblings:
        more_items.append(
            f'      <li><a class="mini" data-world="{esc(sib["id"])}" href="/{esc(sib["hub"])}">'
            f'<img src="/{esc(sib["assets"]["icon"])}" alt="" width="{sib["assets"]["iconWidth"]}" height="{sib["assets"]["iconHeight"]}">'
            f'<span><b><bdi>{esc(sib["storeTitle"])}</bdi></b><span>{esc(sib["copy"]["ar"]["headline"])}</span></span></a></li>'
        )
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://*.goatcounter.com; object-src 'none'; base-uri 'self';">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>الشرق الأوسط 2030: محاكي سياسي</title>
<meta name="description" content="لعبة استراتيجية ومحاكاة سياسية لأجهزة Android وiPhone. عمل خيالي تدور أحداثه في عام 2030 متخيَّل. اختر إحدى العواصم الثماني، واتخذ قراراتك شهرًا بعد شهر، واقرأ صحيفة الصباح.">
<link rel="canonical" href="https://aviisrgames.com/middle-east-2030/ar/">
<link rel="alternate" hreflang="en" href="https://aviisrgames.com/middle-east-2030/">
<link rel="alternate" hreflang="he" href="https://aviisrgames.com/middle-east-2030/he/">
<link rel="alternate" hreflang="ar" href="https://aviisrgames.com/middle-east-2030/ar/">
<link rel="alternate" hreflang="x-default" href="https://aviisrgames.com/middle-east-2030/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="الشرق الأوسط 2030: محاكي سياسي">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_AR">
<meta property="og:url" content="https://aviisrgames.com/middle-east-2030/ar/">
<meta property="og:image" content="https://aviisrgames.com/assets/og/middle-east-2030.jpg">
<meta property="og:description" content="قُد بلدك شهرًا بعد شهر، والصفحة الأولى في صباح الغد تُظهر أثر قراراتك.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/hub.css">
<link rel="stylesheet" href="/assets/pilot-2.css">
<link rel="stylesheet" href="/assets/hub-me2030.css">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "VideoGame",
  "name": "الشرق الأوسط 2030: محاكي سياسي",
  "alternateName": "Middle East 2030: Politics Sim",
  "description": "قُد بلدك شهرًا بعد شهر، والصفحة الأولى في صباح الغد تُظهر أثر قراراتك.",
  "url": "https://aviisrgames.com/middle-east-2030/ar/",
  "genre": ["Strategy", "Simulation"],
  "gamePlatform": ["Android", "iOS"],
  "applicationCategory": "GameApplication",
  "operatingSystem": "Android, iOS",
  "inLanguage": "ar",
  "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
  "author": {{ "@type": "Organization", "name": "aviisr games", "email": "aviisr@aviisrgames.com" }},
  "sameAs": [
    "https://play.google.com/store/apps/details?id={esc(me["googlePlay"]["package"])}",
    "{esc(me["appStore"]["url"])}"
  ]
}}
</script>
</head>
<body class="edition page-game">
<a class="skip-link" href="#main">تخطَّ إلى المحتوى</a>
<header>
<div class="col bar">
  <a class="logo" href="/" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="الرئيسية"><a href="/ar/">الألعاب</a><a href="/middle-east-2030/guide/">دليل الاستراتيجية (<bdi>EN</bdi>)</a><a href="/ar/support/">الدعم</a></nav>
  <nav class="langbox" aria-label="اللغة"><a href="/middle-east-2030/" hreflang="en" lang="en" dir="ltr">English</a> <a href="/middle-east-2030/he/" hreflang="he" lang="he">עברית</a></nav>
</div>
</header>
<main id="main">
<section class="mast me" data-world="middle-east-2030" aria-labelledby="h-hub">
  <div class="col">
    <div class="plate">
      <h1 id="h-hub">الشرق الأوسط 2030: محاكي سياسي</h1>
      <p class="dateline"><span>طبعة الصباح</span><span>2030 متخيَّل</span><span><bdi>aviisr games</bdi></span></p>
    </div>
    <p class="fiction" role="note">لعبة استراتيجية ومحاكاة سياسية لأجهزة <bdi>Android</bdi> و<bdi>iPhone</bdi>. عمل خيالي تدور أحداثه في عام 2030 متخيَّل. لا حدث ولا عنوان ولا قائد في اللعبة حقيقي.</p>
    <div class="wrap">
      <div class="copy">
        <p class="hl">{esc(me["copy"]["ar"]["headline"])}</p>
{store_pair(me, me["hubPlayLink"], "        ", play_lang="ar", apple_lang="en", aria="نزّل Middle East 2030 من App Store")}
        <p class="note">{FREE_LINE["ar"]}</p>
        <div class="acts">
          <a class="btn" href="/middle-east-2030/briefing/?lang=ar">{esc(me["copy"]["ar"]["ctaBrowser"])}</a>
        </div>
        <p class="lead">اختر إحدى العواصم الثماني، واجلس على كرسي القائد، وقُد البلد شهرًا بعد شهر طوال ولاية كاملة. يكفي قرار واحد كل شهر (والثاني اختياري)، ثم تطبع نقرة واحدة صحيفة الصباح، ويُظهر عنوان الغد أثر قراراتك.</p>
        <p class="lead">يحصل اللاعبون الجدد على ولاية أولى قصيرة مدتها ثلاثة أشهر، تبدأ بإرشاد ينتهي عند الصحيفة الأولى، وكل ولاية تُكملها تبني مسيرة: نجم صاعد، وسيط، استراتيجي، مخضرم، رجل دولة.</p>
        <p class="note" data-verified="{esc(me["verifiedOn"])}"><bdi>Google Play</bdi> و<bdi>App Store</bdi></p>
        <p class="guide"><a class="link" href="/middle-east-2030/guide/">دليل الاستراتيجية والكراسي (<bdi>EN</bdi>)</a></p>
      </div>
      <div class="shots">
        <div class="screens" role="region" aria-label="لقطات شاشة من اللعبة" tabindex="0">{''.join(imgs)}</div>
      </div>
    </div>
    <div class="cols">
      <div><span class="k">كل شهر</span><h2>قرار واحد يكفي</h2><p>الثاني اختياري. ثم تطبع نقرة واحدة صحيفة الصباح.</p></div>
      <div><span class="k">في الصباح التالي</span><h2>اقرأ أثر اختياراتك</h2><p>يُظهر عنوان الغد أثر قراراتك.</p></div>
      <div><span class="k">ولاية بعد ولاية</span><h2>ابنِ مسيرة</h2><p>نجم صاعد، وسيط، استراتيجي، مخضرم، رجل دولة.</p></div>
    </div>
  </div>
</section>

<div class="col hubbody">
{store_text(me, me["hubPlayLink"], "mid", "  ")}
  <ul class="hublinks"><li><a href="/middle-east-2030/guide/">دليل الاستراتيجية (<bdi>EN</bdi>)</a></li><li><a href="/middle-east-2030/support/">الدعم والخدمة (<bdi>EN</bdi>)</a></li><li><a href="/middle-east-2030/privacy/">سياسة الخصوصية (<bdi>EN</bdi>)</a></li></ul>
  <section class="about" style="margin-top:32px" lang="ar" dir="rtl" aria-labelledby="h-new">
    <h2 id="h-new">الجديد في الإصدار <bdi>4.0</bdi></h2>
    <p>أعدنا بناء اللعبة من الأساس. تبقى معك لعبتك المحفوظة وأرشيفك ومشترياتك.</p>
    <ul>
      <li>بعض قراراتك تعود إليك الآن: أزمة لاحقة تذكّرك بالشهر وبما اخترته.</li>
      <li>افتح «ملف الدولة» من الخريطة لترى العلاقات والاتفاقيات وما يمكنك فعله، ولماذا يتعذر أمر ما.</li>
      <li>«ما وعدتُ به» في شاشة الشهر يعرض الأهداف والمطالب.</li>
      <li>عدت بعد انقطاع؟ ينتظرك ملخص قصير.</li>
    </ul>
    <p>الإصدار <bdi>4.0</bdi> متاح الآن على <bdi>Google Play</bdi> و<bdi>App Store</bdi>.</p>
  </section>
{me_war_block("ar")}
{me_42_block("ar")}
{me_buy_block("ar")}
  <div class="qr-handoff"><img src="/assets/qr/middle-east-2030.svg" alt="رمز QR يفتح صفحة اللعبة على الهاتف" width="112" height="112"><p>على الكمبيوتر؟ وجّه كاميرا الهاتف إلى الرمز لفتح هذه الصفحة على الهاتف، ثم اضغط على <bdi>Google Play</bdi> أو <bdi>App Store</bdi>.</p></div>

  <section class="more" aria-labelledby="h-more">
    <h2 id="h-more">المزيد من <bdi>aviisr games</bdi></h2>
    <ul class="minis">
{chr(10).join(more_items)}
    </ul>
  </section>
  <section class="about" style="margin-top:32px" lang="ar" dir="rtl" aria-labelledby="h-about">
    <h2 id="h-about">عن اللعبة وكيف تلعبها جيدًا</h2>
    <p>«الشرق الأوسط 2030» عمل خيالي. تدور أحداثه في عام 2030 متخيَّل، وكل حدث وعنوان وقائد فيه من ابتكار اللعبة. إنها محاكاة استراتيجية للقراءة والتفكير. التصنيف العمري هو <bdi>18+</bdi> على <bdi>App Store</bdi>، ويختلف حسب البلد على <bdi>Google Play</bdi>. في اللعبة السياسية تظهر النتائج من خلال عناوين الصحف والأرقام، لا من خلال صور قاسية.</p>
    <p>اخترنا صحيفة الصباح شاشةً رئيسية لأنها توضح الصلة بين الفعل ونتيجته. تقرر في المساء، وتخبرك الصفحة الأولى في اليوم التالي بما حدث. وتعلّمك هذه الحلقة الدرس الأساسي في اللعبة: القرار الذي يساعد فئة قد يكلّفك ثقة فئة أخرى، وكثيرًا ما يصل الحساب بعد شهر.</p>
    <h3>كيف تبدو الولاية</h3>
    <p>تستمر الولاية من ثلاثة إلى عشرة أشهر، لذا يمكنك إنهاء ولاية في جلسة واحدة وتجربة أسلوب مختلف فورًا. يكفي قرار واحد كل شهر، والثاني اختياري. ثم تطبع نقرة واحدة صحيفة الصباح، وتُظهر الصفحة الأولى في الغد أثر قراراتك.</p>
    <p>الولاية الأولى مُرشَدة. جولة قصيرة بزر «التالي» وعدّاد للخطوات ترافقك حتى الصحيفة الأولى، ويمكنك تخطّيها في أي لحظة. بعدها تتركك اللعبة وحدك، باستثناء بعض النصائح التي تظهر مرة واحدة.</p>
    <h3>ثماني عواصم ومسيرة</h3>
    <p>تختار إحدى العواصم الثماني. للعواصم كلها القواعد الأساسية نفسها، لكن لكل منها نظامًا سياسيًا مختلفًا ومؤشرات بداية مختلفة وضغوطًا مختلفة. لذلك قد ينجح القرار نفسه على كرسي ويفشل على كرسي آخر.</p>
    <p>كل ولاية تُكملها تبني مسيرة من خمس رتب تُحفظ في أرشيفك: نجم صاعد، وسيط، استراتيجي، مخضرم، رجل دولة. تنال الرتبة الأولى عند إكمال ولايتك الأولى، سواء فزت أو خسرت، فحتى الخسارة تُحتسب.</p>
    <h3>نصائح للعب الجيد</h3>
    <p>لا تطارد مؤشرًا واحدًا. راجع كل المؤشرات قبل أن تقرر، وانتبه إلى المشكلة التي تكبر بأسرع وتيرة وعالجها مبكرًا، واحتفظ بالقرار الثاني للشهر الذي تستطيع فيه تحمّله. خسارة الولاية مفيدة، لأن الصحيفة تشرح سبب حدوثها.</p>
    <p>يمكنك أن تجرّب أولًا <a href="/middle-east-2030/briefing/?lang=ar">إحاطة الأزمات لثلاثة أشهر</a> في المتصفح. فيها ثلاثة قرارات شهرية، وخياران في كل قرار، وثمانية مسارات ممكنة. ويصف <a href="/middle-east-2030/guide/">دليل الكراسي</a> (بالإنجليزية) كل نقطة بداية. لديك أسئلة؟ اكتب إلينا عبر صفحة <a href="/middle-east-2030/support/">الدعم</a>.</p>
  </section>
{store_text(me, me["hubPlayLink"], "end", "  ")}
</div>

<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© <bdi>aviisr games</bdi> · <a href="/middle-east-2030/support/">الدعم</a> · <a href="/middle-east-2030/privacy/">سياسة الخصوصية</a> · <a href="/ar/">كل الألعاب</a></div>
  </div>
</footer>
</main>
<script src="/assets/play-badge.js"></script>
<script src="/assets/count.js" defer></script>
<script src="/assets/site.js" defer></script>
</body>
</html>
'''

def studio_header_and_footer(has_lang=False):
    lang_nav = '<div class="langbox"><label for="lang-switcher" data-i18n="w_lang">Language</label><nav class="lang"></nav></div>' if has_lang else ''
    header = f'''<a class="skip-link" href="#main" data-i18n="w_skip">Skip to content</a>
<header>
<div class="col bar">
  <a class="logo" href="../" aria-label="aviisr games"><img src="/assets/logo/wordmark-light.svg" alt="" width="128" height="36"></a>
  <nav class="links" aria-label="Main"><a href="../" data-i18n="w_games">Games</a><a href="../ninely/strategy/" data-i18n="w_guides">Guides</a><a href="../notes/" data-i18n="w_notes">Notes</a><a href="../about/" data-i18n="w_about">About</a><a href="../support/" data-i18n="navSupport">Support</a></nav>
  {lang_nav}
</div>
</header>'''
    footer = '''<footer>
  <div class="col">
    <img class="foot-brand" src="/assets/logo/wordmark-dark.svg" alt="aviisr games" width="128" height="36">
    <div>© aviisr games · <a href="../" data-i18n="w_games">Games</a> · <a href="../about/" data-i18n="w_about">About</a> · <a href="../notes/" data-i18n="w_notes">Notes</a> · <a href="../support/" data-i18n="navSupport">Support</a> · <a href="../privacy/" data-i18n="navPrivacy">Privacy Policy</a> · <a href="/terms/">Terms</a> · <a href="/accessibility/">Accessibility</a> · <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></div>
  </div>
</footer>'''
    return header, footer


def render_about(reg):
    header, footer = studio_header_and_footer(has_lang=True)
    translations = {
        'en': {
            'w_skip': 'Skip to content', 'w_games': 'Games', 'w_guides': 'Guides', 'w_notes': 'Notes',
            'w_about': 'About', 'navSupport': 'Support', 'navPrivacy': 'Privacy Policy', 'w_lang': 'Language',
            'h1': 'About aviisr games',
            'sub': 'An independent studio making small mobile games, and writing about how they work.',
            'whoH': 'Who we are',
            'who1': 'aviisr games is a one-person studio run by Avi Israeli. We publish six titles on both Google Play and the App Store — Ninely (a sudoku game that explains every move), Middle East 2030 (a political strategy simulation set in an invented 2030), Baylight (a one-thumb truck-sorting puzzle), Morning Paper Route (a bike arcade game), RayVane (a light-reflection puzzle) and Mila (an English-learning app for children in Hebrew-speaking families) — plus Steam & Petals (a cozy teahouse game) on the App Store.',
            'who2': 'The games are small on purpose. Each one tries to do one thing well, to start fast and to respect the player\'s time and privacy. This website follows the same rule: static pages, no accounts, no sign-up forms, and an aggregate visit counter that excludes children\'s and policy pages.',
            'whatH': 'What you will find here',
            'what1': 'Game pages: each public title has its own hub with verified store links, real screenshots and, where available, a browser version you can try without installing anything.',
            'what2': 'Sudoku guides: twelve step-by-step guides to human-logic solving techniques, from naked singles to Swordfish and Y-Wing, with solver-checked example boards.',
            'what3': 'Strategy guide: a companion dossier for Middle East 2030 covering the eight playable capitals, monthly choices and briefing outcomes.',
            'what4': 'Devlog notes: short notes on how we generate puzzles, verify browser solvers and design game rules.',
            'what5': 'Printable worksheets: free Hebrew and English flashcards and practice sheets for Mila learners, with matched answer keys.',
            'adsH': 'Advertising and privacy',
            'adsP': 'Our mobile games on Google Play and the App Store are free and may show ads or offer optional purchases, as described in each game\'s privacy policy; Mila is available on Google Play and the App Store with no ads and a one-time unlock. On this website, only the 12 Sudoku strategy guide pages and the Middle East 2030 strategy guide load advertising via Google AdSense (when permitted by consent and Global Privacy Control). Game hubs, browser playables, notes, About, support pages, privacy pages and every Mila page are ad-free.',
            'contactH': 'Contact',
            'contactP': 'Questions, bug reports, corrections to a guide, or business enquiries are all welcome. Tell us the page or app, your device and what happened. We reply by email.',
        },
        'he': {
            'w_skip': 'דלגו לתוכן', 'w_games': 'משחקים', 'w_guides': 'מדריכים', 'w_notes': 'רשימות',
            'w_about': 'אודות', 'navSupport': 'תמיכה', 'navPrivacy': 'מדיניות פרטיות', 'w_lang': 'שפה',
            'h1': 'אודות aviisr games',
            'sub': 'סטודיו עצמאי שיוצר משחקי מובייל קטנים וכותב בשקיפות על אופן הפיתוח שלהם.',
            'whoH': 'מי אנחנו',
            'who1': 'aviisr games הוא סטודיו עצמאי של אבי ישראלי. שישה מהכותרים שלנו זמינים ב-Google Play וב-App Store: Ninely (סודוקו שמסביר כל צעד), Middle East 2030 (סימולציית אסטרטגיה בדיונית), Baylight (פאזל מיון משלוחים), Morning Paper Route (ארקייד אופניים), RayVane (פאזל החזרי אור) ומילה (לימוד אנגלית לילדים דוברי עברית) — ו-Steam & Petals זמין ב-App Store.',
            'who2': 'המשחקים קצרים וממוקדים בכוונה. גם האתר בנוי באותה גישה: דפים סטטיים, בלי חשבונות משתמש, בלי טפסי הרשמה ועם מונה כללי שמחריג לחלוטין דפי ילדים, תמיכה ופרטיות.',
            'whatH': 'מה תמצאו באתר',
            'what1': 'דפי משחקים: דף ייעודי לכל כותר עם קישורי חנויות מאומתים, צילומי מסך אמיתיים וגרסאות דפדפן להתנסות מיידית.',
            'what2': 'מדריכי סודוקו: תריסר מדריכים לשיטות פתרון מבוססות היגיון, עם לוחות דוגמה שנבדקו בתוכנה לפתרון יחיד.',
            'what3': 'מדריך אסטרטגיה: מדריך נלווה ל-Middle East 2030 הכולל את שמונה הבירות ו-8 תוצאות התדריך.',
            'what4': 'רשימות פיתוח (Notes): הסברים טכניים על מחולל הסודוקו היומי, בודק הפתרונות של Baylight ותכנון המשחקים.',
            'what5': 'דפי עבודה להדפסה: כרטיסיות ודפי תרגול בעברית ובאנגלית לתלמידי מילה, עם מפתחות תשובות תואמים.',
            'adsH': 'פרסום ופרטיות',
            'adsP': 'המשחקים החינמיים בחנויות עשויים להציג פרסומות או הצעות רכישה כמפורט במדיניות הפרטיות של כל משחק; מילה זמינה ב-Google Play וב-App Store ללא פרסומות ובמודל רכישה חד-פעמית. באתר עצמו, פרסומות Google AdSense נטענות אך ורק ב-12 מדריכי הסודוקו ובמדריך האסטרטגיה של Middle East 2030 (בכפוף להסכמה ול-Global Privacy Control). דפי הבית, המשחקים, התמיכה, הפרטיות, אודות וכל דפי מילה נקיים מפרסומות.',
            'contactH': 'יצירת קשר',
            'contactP': 'שאלות, דיווחים על תקלות, הערות למדריכים או פניות עסקיות יתקבלו בברכה. ציינו את האפליקציה או העמוד ואת דגם המכשיר ונחזור אליכם בדוא״ל.',
        },
        'ar': {
            'w_skip': 'تخطَّ إلى المحتوى', 'w_games': 'الألعاب', 'w_guides': 'الأدلة', 'w_notes': 'الملاحظات',
            'w_about': 'عن الاستوديو', 'navSupport': 'الدعم', 'navPrivacy': 'سياسة الخصوصية', 'w_lang': 'اللغة',
            'h1': 'عن aviisr games',
            'sub': 'استوديو مستقل يصنع ألعاب هاتف صغيرة ويشرح آلية عملها بوضوح.',
            'whoH': 'من نحن',
            'who1': 'aviisr games استوديو مستقل يديره آفي إسرائيلي. تتوفر ستة من عناويننا على Google Play وApp Store: Ninely وMiddle East 2030 وBaylight وMorning Paper Route وRayVane وميلا، كما يتوفر Steam & Petals على App Store.',
            'who2': 'صُممت الألعاب لتكون خفيفة وسريعة وتحترم وقت اللاعب وخصوصيته. وهذا الموقع يتبع المبدأ نفسه: صفحات ثابتة بلا حسابات وبلا تتبع شخصي.',
            'whatH': 'ماذا ستجد هنا',
            'what1': 'صفحات الألعاب: صفحة لكل عنوان مع روابط متاجر موثقة ولقطات حقيقية وتجارب متصفح.',
            'what2': 'أدلة السودوكو: 12 دليلاً لتقنيات الحل المنطقي بأمثلة متحقق منها برمجياً.',
            'what3': 'دليل الاستراتيجية لـ Middle East 2030 وتفاصيل العواصم الثماني.',
            'what4': 'ملاحظات التطوير حول توليد الألغاز وبرامج التحقق.',
            'what5': 'أوراق عمل قابلة للطباعة لتطبيق ميلا مع مفاتيح الحل.',
            'adsH': 'الإعلانات والخصوصية',
            'adsP': 'على هذا الموقع، تظهر إعلانات Google AdSense فقط على صفحات أدلة السودوكو الـ12 ودليل Middle East 2030 (وفق إعدادات الخصوصية والموافقة). أما صفحات الألعاب والدعم والخصوصية وعن الاستوديو وجميع صفحات ميلا فهي خالية من الإعلانات تماماً.',
            'contactH': 'التواصل',
            'contactP': 'نرحب بأسئلتكم وتقارير الأخطاء واقتراحات التحسين عبر البريد الإلكتروني.',
        },
    }
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>About aviisr games · Small mobile games, made with care</title>
<meta name="description" content="Who makes aviisr games, verified store availability across Google Play and the App Store, and advertising and privacy practices.">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
<link rel="canonical" href="https://aviisrgames.com/about/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
</head>
<body class="edition page-studio">
{header}
<main id="main" class="col studio" style="max-width:920px;padding-block:32px 48px">
  <h1 data-i18n="h1" style="font-size:clamp(2rem,4.5vw,3.1rem)">About aviisr games</h1>
  <p class="lead" data-i18n="sub" style="margin-bottom:24px">An independent studio making small mobile games, and writing about how they work.</p>

  <section class="card">
    <h2 data-i18n="whoH">Who we are</h2>
    <p data-i18n="who1">{esc(translations["en"]["who1"])}</p>
    <p data-i18n="who2">{esc(translations["en"]["who2"])}</p>
  </section>

  <section class="card">
    <h2 data-i18n="whatH">What you will find here</h2>
    <ul>
      <li data-i18n="what1">{esc(translations["en"]["what1"])}</li>
      <li data-i18n="what2">{esc(translations["en"]["what2"])}</li>
      <li data-i18n="what3">{esc(translations["en"]["what3"])}</li>
      <li data-i18n="what4">{esc(translations["en"]["what4"])}</li>
      <li data-i18n="what5">{esc(translations["en"]["what5"])}</li>
    </ul>
    <p style="margin-top:12px"><a href="../ninely/strategy/">Sudoku guides</a> · <a href="../middle-east-2030/guide/">Middle East 2030 guide</a> · <a href="../notes/">Studio notes</a></p>
  </section>

  <section class="card" data-en-only lang="en" dir="ltr">
    <h2>How the games are made and tested</h2>
    <p>Most of our puzzles are checked by a program before any player sees them. Ninely boards are generated from the date, a solver confirms each has exactly one solution, and a second solver that only uses named human techniques grades it, so a puzzle labelled Hard really needs a hard technique. RayVane's 100 puzzles are each checked by a solver, so a puzzle that cannot be won never ships. Baylight browser docks are searched breadth-first, so a dock that cannot be won never ships.</p>
    <p>Those checks are written as automated tests, and when a rule is broken the tests fail. Hand-made content gets the same treatment: the example boards in our sudoku guides are verified by a solver, and the Middle East 2030 briefing routes into a fixed set of eight outcomes that we can list and test. Judgement still matters, especially for game feel and difficulty, which no test can fully capture.</p>
    <p>We design for short sessions. Morning Paper Route rides take a minute or two, Baylight rounds are brief, and a Middle East 2030 term is three to ten months of play.</p>
  </section>

  <section class="card" data-en-only lang="en" dir="ltr">
    <h2>Languages and reading</h2>
    <p>Several games ship in many languages, including right-to-left Hebrew and Arabic: RayVane and Morning Paper Route in 14 languages each. Mila is written for Hebrew-speaking children learning English. This website is available in English, Hebrew and Arabic, with more languages on the home page, and its layout mirrors correctly for right-to-left reading.</p>
    <p>Our <a href="../notes/">studio notes</a> are written in plain language for anyone curious about how a puzzle is built, and we try to state limits as well as strengths. If a guide is wrong or a level seems impossible, tell us and we will check it. You can read how we approach <a href="../accessibility/">accessibility</a> and find press facts on the <a href="../press/">press page</a>.</p>
  </section>

  <section class="card">
    <h2 data-i18n="adsH">Advertising and privacy</h2>
    <p data-i18n="adsP">{esc(translations["en"]["adsP"])}</p>
    <p><a href="../privacy/" data-i18n="navPrivacy">Privacy Policy</a></p>
  </section>

  <section class="card">
    <h2 data-i18n="contactH">Contact</h2>
    <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
    <p data-i18n="contactP">{esc(translations["en"]["contactP"])}</p>
    <p><a href="../support/" data-i18n="navSupport">Support</a></p>
  </section>
</main>
{footer}
<script src="../assets/i18n.js"></script>
<script>
  AviisrI18n.init({{
    supported: ['en', 'he', 'ar'],
    defaultLang: 'en',
    translations: {json.dumps(translations, ensure_ascii=False, indent=4)}
  }});
</script>
<script src="../assets/site.js" defer></script>
</body>
</html>
'''


# The "Copy address" button beside the support email (assets/copy-mail.js shows it).
COPY_STYLE = ('min-height:44px;min-width:44px;margin-block:6px;margin-inline-start:4px;padding:8px 14px;font:inherit;font-weight:600;'
              'color:#101426;background:#fff;border:1px solid #101426;border-radius:8px;cursor:pointer')


def render_support(reg):
    header, footer = studio_header_and_footer(has_lang=True)
    translations = {
        'en': {
            'copy_btn': 'Copy address', 'copy_done': 'Copied',
            'copy_fail': 'Could not copy. The address is selected, copy it from there.',
            'w_skip': 'Skip to content', 'w_games': 'Games', 'w_guides': 'Guides', 'w_notes': 'Notes',
            'w_about': 'About', 'navSupport': 'Support', 'navPrivacy': 'Privacy Policy', 'w_lang': 'Language',
            'h1': 'Support',
            'sub': 'Help for each of our apps, or write to the studio directly.',
            'pickH': 'Pick your app',
            'writeH': 'Write to us',
            'write1': 'Tell us the app, your device model, the operating system version and what happened. We reply by email.',
            'write2': 'Purchases are made through Google Play or the App Store. To restore an eligible purchase after reinstalling or switching devices, use Restore purchases inside the app Settings screen.',
        },
        'he': {
            'copy_btn': 'העתקת הכתובת', 'copy_done': 'הכתובת הועתקה',
            'copy_fail': 'ההעתקה לא הצליחה. הכתובת מסומנת, אפשר להעתיק אותה משם.',
            'w_skip': 'דלגו לתוכן', 'w_games': 'משחקים', 'w_guides': 'מדריכים', 'w_notes': 'רשימות',
            'w_about': 'אודות', 'navSupport': 'תמיכה', 'navPrivacy': 'מדיניות פרטיות', 'w_lang': 'שפה',
            'h1': 'תמיכה ועזרה',
            'sub': 'בחרו את המשחק או האפליקציה לקבלת עזרה, או כתבו לנו ישירות.',
            'pickH': 'בחרו אפליקציה',
            'writeH': 'כתבו לנו',
            'write1': 'ציינו את שם האפליקציה, דגם המכשיר, גרסת מערכת ההפעלה ומה קרה. אנו עונים בדוא״ל.',
            'write2': 'רכישות מתבצעות דרך Google Play או App Store. לשחזור רכישה אחרי התקנה מחדש או החלפת מכשיר, השתמשו באפשרות שחזור רכישות (Restore purchases) במסך ההגדרות באפליקציה.',
        },
        'ar': {
            'copy_btn': 'نسخ العنوان', 'copy_done': 'تم النسخ',
            'copy_fail': 'تعذّر النسخ. العنوان محدَّد، انسخه من مكانه.',
            'w_skip': 'تخطَّ إلى المحتوى', 'w_games': 'الألعاب', 'w_guides': 'الأدلة', 'w_notes': 'الملاحظات',
            'w_about': 'عن الاستوديو', 'navSupport': 'الدعم', 'navPrivacy': 'سياسة الخصوصية', 'w_lang': 'اللغة',
            'h1': 'الدعم',
            'sub': 'المساعدة لكل تطبيق أو تواصل معنا مباشرة.',
            'pickH': 'اختر التطبيق',
            'writeH': 'راسلنا',
            'write1': 'اذكر اسم التطبيق وطراز الجهاز وإصدار النظام وما حدث وسنرد عبر البريد الإلكتروني.',
            'write2': 'تتم المشتريات عبر Google Play أو App Store. لاستعادة المشتريات بعد إعادة التثبيت، استخدم خيار استعادة المشتريات في إعدادات التطبيق.',
        },
    }
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Support · aviisr games</title>
<meta name="description" content="Help for aviisr games apps: Ninely, Middle East 2030, Morning Paper Route, Baylight and Mila.">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
<link rel="canonical" href="https://aviisrgames.com/support/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
</head>
<body class="edition page-studio">
{header}
<main id="main" class="col studio" style="max-width:920px;padding-block:32px 48px">
  <h1 data-i18n="h1" style="font-size:clamp(2rem,4.5vw,3.1rem)">Support</h1>
  <p class="lead" data-i18n="sub" style="margin-bottom:24px">Help for each of our apps, or write to the studio directly.</p>

  <section class="card">
    <h2 data-i18n="pickH">Pick your app</h2>
    <ul>
      <li><a href="../ninely/">Ninely: Sudoku &amp; Logic Puzzle</a></li>
      <li><a href="../middle-east-2030/support/">Middle East 2030: Politics Sim</a></li>
      <li><a href="../paper-route/">Morning Paper Route: Bike Game</a></li>
      <li><a href="../baylight/">Baylight: Parcel Sort Puzzle</a></li>
      <li><a href="../rayvane/">RayVane: Laser &amp; Mirror Puzzle</a></li>
      <li><a href="../mila/support/" lang="he" dir="rtl">מילה · Mila (תמיכה בעברית)</a></li>
    </ul>
  </section>

  <section class="card">
    <h2 data-i18n="writeH">Write to us</h2>
    <div style="display:flex;flex-wrap:wrap;align-items:center;column-gap:8px">
      <p class="mail"><a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
      <button type="button" data-copy="aviisr@aviisrgames.com" data-i18n="copy_btn" style="{COPY_STYLE}" hidden>Copy address</button>
      <span role="status" style="flex-basis:100%;min-height:1.5em"></span>
      <span data-copy-done data-i18n="copy_done" hidden>Copied</span><span data-copy-fail data-i18n="copy_fail" hidden>Could not copy. The address is selected, copy it from there.</span>
    </div>
    <p data-i18n="write1">{esc(translations["en"]["write1"])}</p>
    <p data-i18n="write2">{esc(translations["en"]["write2"])}</p>
  </section>

  <div lang="en" dir="ltr">
  <section class="card">
    <h2>What to include in a report</h2>
    <p>A good report lets us reproduce the problem without a long exchange of emails. When you write to <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>, please tell us:</p>
    <ul>
      <li>The name of the app, and the page address if the problem is on this website.</li>
      <li>Your device model and the operating system version.</li>
      <li>What you did, what you expected to happen and what happened instead.</li>
      <li>Whether it happens every time or only sometimes, and whether it started after a reinstall or a change of device.</li>
      <li>A screenshot, if you can attach one. Please do not send passwords or payment details: we never need them.</li>
    </ul>
    <p>Some apps help you write the message. In Ninely (Settings, Send feedback) and Morning Paper Route (Settings, Report a bug) the game prepares the email for you. In Ninely it can also attach a technical log, which helps us fix problems faster. Our Middle East 2030 and Mila support pages say that we usually reply within a day or two. We answer by email, so please check your spam folder if you are waiting for a reply.</p>
  </section>

  <section class="card">
    <h2>Help for each game</h2>
    <p>Each game has its own page with store links, and most have a short help section. These are the questions people ask most often, and where the answers are.</p>
    <ul>
      <li><a href="../ninely/"><b>Ninely</b></a>: purchases, ads and usage statistics are explained on the game page. If you bought Ninely Pro (or, in earlier versions, Remove Ads or VIP) on another device or before a reinstall, open Settings and tap Restore purchases. New to sudoku? The <a href="../ninely/strategy/">strategy guides</a> and the <a href="../ninely/play/">browser warmup</a> are free to read and play.</li>
      <li><a href="../middle-east-2030/support/"><b>Middle East 2030</b></a>: its own support page covers restoring purchases and offline play. The <a href="../middle-east-2030/guide/">strategy guide</a> explains the monthly decisions, and the <a href="../middle-east-2030/briefing/">3-month briefing</a> is a short sample you can play in your browser.</li>
      <li><a href="../paper-route/"><b>Morning Paper Route</b></a>: the game page answers questions about ads, Remove ads, restoring purchases, personalized ads and offline play, and shows where to use Report an ad in Settings.</li>
      <li><a href="../baylight/"><b>Baylight</b></a>: the game page covers jammed bays, ads, turning off usage data and deleting your data. The <a href="../baylight/tips/">Baylight tips</a> page has strategy help.</li>
      <li><a href="../rayvane/"><b>RayVane</b></a> (formerly Beamwise): on Google Play and the App Store. For a problem, write to us with your device model and what happened.</li>
      <li><a href="../teahouse/"><b>Steam &amp; Petals</b></a>: on the App Store. For a problem, write to us with your device model and what happened.</li>
      <li><a href="../mila/support/" lang="he" dir="rtl"><b>מילה · Mila</b></a>: the Mila support page is in Hebrew and covers the full version, restoring purchases and moving progress to a new phone.</li>
    </ul>
  </section>

  <section class="card">
    <h2>Privacy and your data</h2>
    <p>Every app has its own privacy policy, and the <a href="../privacy/">studio privacy page</a> links to all of them and explains what this website collects. In short, the website has no accounts and no forms, and it loads no third-party fonts or cross-site trackers.</p>
    <p>If you want to see, correct or delete personal data we hold about you, write to <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>. The studio privacy page describes these rights in the section on Israeli privacy law. For a game, say which app you mean, because each app handles its data as set out in its own policy.</p>
  </section>

  <section class="card">
    <h2>Frequently asked questions</h2>
    <h3>Where can I get your games?</h3>
    <p>Six titles are on both Google Play and the App Store, and Steam &amp; Petals is on the App Store. Each game page shows its current store links, so check there for your device.</p>
    <h3>Do I need an account to play?</h3>
    <p>No account is needed on this website, and the browser games and guides work without signing in. Purchases in the apps are made through your Google Play or App Store account, so restoring them means signing in to the same store account.</p>
    <h3>Can I play without an internet connection?</h3>
    <p>Middle East 2030, Morning Paper Route, Baylight and Mila can be played offline, according to their own pages. Ads and purchases need a connection where a game has them.</p>
    <h3>Which pages on this website show ads?</h3>
    <p>Only the twelve Sudoku strategy guide pages and the Middle East 2030 strategy guide can load advertising. Game pages, browser games, notes, About, support and privacy pages, and every Mila page do not. See the <a href="../about/">About page</a> and the <a href="../privacy/">privacy page</a> for details.</p>
    <h3>I found a mistake in a guide or a note. What should I do?</h3>
    <p>Please write to us with the page and what looks wrong. The worked boards in our <a href="../ninely/strategy/">sudoku guides</a> are checked with a solver, and we want to correct errors in the guides and <a href="../notes/">notes</a> quickly.</p>
  </section>
  </div>
</main>
{footer}
<script src="../assets/i18n.js"></script>
<script>
  AviisrI18n.init({{
    supported: ['en', 'he', 'ar'],
    defaultLang: 'en',
    translations: {json.dumps(translations, ensure_ascii=False, indent=4)}
  }});
</script>
<script src="../assets/site.js" defer></script>
<script src="/assets/copy-mail.js" defer></script>
</body>
</html>
'''


def render_privacy(reg):
    header, footer = studio_header_and_footer(has_lang=False)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Privacy · aviisr games</title>
<meta name="description" content="Privacy policies for each aviisr games app, and for this website, which has no accounts and no forms, and loads ads only on the 13 reviewed guide pages.">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
<link rel="canonical" href="https://aviisrgames.com/privacy/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
</head>
<body class="edition page-studio">
{header}
<main id="main" class="col studio" style="max-width:920px;padding-block:32px 48px">
  <h1 style="font-size:clamp(2rem,4.5vw,3.1rem)">Privacy</h1>
  <p class="lead" style="margin-bottom:24px">Each app has its own privacy policy. This page also explains what this website collects.</p>

  <section class="card">
    <h2>App privacy policies</h2>
    <ul>
      <li><a href="../ninely/privacy.html">Ninely: Sudoku &amp; Logic Puzzle</a></li>
      <li><a href="../middle-east-2030/privacy/">Middle East 2030: Politics Sim</a></li>
      <li><a href="../paper-route/privacy/">Morning Paper Route: Bike Game</a></li>
      <li><a href="../baylight/privacy.html">Baylight: Parcel Sort Puzzle</a></li>
      <li><a href="../rayvane/privacy.html">RayVane (formerly Beamwise)</a></li>
      <li><a href="../teahouse/privacy.html">Steam &amp; Petals</a></li>
      <li><a href="../mila/privacy/" lang="he" dir="rtl">מילה · Mila (מדיניות פרטיות בעברית)</a></li>
    </ul>
  </section>

  <section class="card">
    <h2>This website</h2>
    <ul>
      <li><b>No accounts, no forms.</b> The site loads no third-party fonts or cross-site trackers. Apart from the advertising described below, which runs only on 13 specific guide pages, the website sets no cookies.</li>
      <li><b>Visit counting.</b> Selected studio, game and guide pages, including the Ninely Facebook-group redirect pages under /go/nfb-*, include an aggregate counter (GoatCounter) that adds up totals only. The group redirect pages count visits to each redirect path, not Facebook group joins. They send no cookies or personal identifiers to GoatCounter. After the redirect, Facebook processes the visit under its own privacy policy. The counter records page paths, referring origin, browser/OS family (from headers without saving raw headers), outbound store clicks to Google Play and the App Store, which position on the page was clicked, home game-card clicks, QR/YouTube entry tags, first browser move/hint/completion events, language switcher picks, and contact email clicks. If the link you arrived from carries a campaign tag, it may be carried in the address to the next page and to the store link, and counted with the store click. The tag is not stored in your browser and we add no identifiers to it. Nothing links events together or identifies visitors. It never loads on any Mila page, support page or privacy page, ignores visitors with Do Not Track or Global Privacy Control, and excludes Mila links on shared pages.</li>
      <li><b>Advertising on 13 reviewed guide pages.</b> Only the 12 Sudoku strategy guides (<code>/ninely/strategy/how-to-solve-sudoku/</code>, <code>glossary/</code>, and the 10 technique guides) and the Middle East 2030 strategy guide (<code>/middle-east-2030/guide/</code>) load Google AdSense and Google Funding Choices. Where loaded and permitted, Google and its partners may use cookies, beacons or IP addresses to serve and measure ads. See <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">how Google uses partner-site data</a>, manage ad personalization at <a href="https://adssettings.google.com" rel="noopener">adssettings.google.com</a>, or opt out via <a href="https://www.aboutads.info" rel="noopener">aboutads.info</a>. Ads are never loaded on home, game hubs, playables, privacy or support pages, or any Mila page.</li>
      <li><b>Your choice in the EEA, the UK and Switzerland, and Global Privacy Control.</b> Visitors with Global Privacy Control enabled never load ad code. In consent-required regions, Google's TCF consent dialog asks before personalized/cookie-based ads load, and an on-page <b>Privacy settings</b> link lets you revisit or withdraw consent at any time.</li>
      <li><b>PageTease (18+) section.</b> Pages under <code>/pagetease/</code> are for adults aged 18 and over. The age question there is a self-declaration; we do not verify age or collect anything. If you confirm, that answer is stored only in your browser (<code>localStorage</code>) and never leaves your device. These pages load no ads and no visit counter.</li>
      <li><b>Language choice.</b> Your selected display language is stored locally in your browser (<code>localStorage</code>) and never leaves your device.</li>
      <li><b>Ninely daily puzzle.</b> The <a href="../ninely/play/">daily puzzle page</a> saves today's progress (the digits you entered, your time and the number of hints used) and your streak (current, best and the last day solved) in your browser (<code>localStorage</code>). This saved data stays on your device and is not sent to us; a result leaves your device only if you share it yourself. The <b>Clear my data on this device</b> button on that page removes it.</li>
      <li><b>Hosting.</b> Hosted on GitHub Pages, which keeps standard edge/server access logs under GitHub's privacy statement.</li>
    </ul>
    <p>Questions: <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a></p>
  </section>
<section class="card">
<h2 style="margin-top:0">Israeli Privacy Protection Law (Amendment 13)</h2>
<p>In accordance with Israel's Protection of Privacy Law, 5741-1981 (as amended by Amendment 13, effective August 14, 2025):</p>
<ul>
<li><b>Database controller &amp; contact:</b> aviisr games (Avi Israeli Rozin, Israel), <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>.</li>
<li><b>Voluntary provision &amp; consequences:</b> You are not legally required to provide personal data to browse this site. All pages and browser games work without an account or forms. If you decline ad cookies or enable Do Not Track / Global Privacy Control, you can still use the entire site; optional features such as personalised ads on guide pages or email support replies require the relevant data.</li>
<li><b>Third-party recipients &amp; cross-border transfers:</b> Technical request data or advertising data on guide pages may be processed by our infrastructure and service providers — GitHub Pages (hosting), GoatCounter (cookieless aggregate visit totals), Google (AdSense on allowlisted guide pages and Gmail for support emails you send us) — including servers in the United States and the European Union.</li>
<li><b>Your statutory rights:</b> Under Section 13 (right to inspect personal data) and Section 14 (right to request correction or deletion of inaccurate, incomplete, unclear, or outdated personal data) of the Protection of Privacy Law, you may submit a request at any time to <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>.</li>
</ul>
</section>
</main>
{footer}
</body>
</html>
'''


# The notes, newest first: (slug, publication date, title, summary). The notes index and notes/feed.xml are built
# from this list; titles and summaries are HTML text.
NOTES = [
    ('ninely-technique-ladder', '2026-12-04',
     'The Ninely technique ladder: how difficulty is graded',
     'Why Ninely grades a sudoku by the hardest technique it needs, and which technique belongs to which of the five levels, from Easy to Master.'),
    ('rayvane-light-puzzles', '2026-12-04',
     "How RayVane's light puzzles are designed and checked",
     'How a beam, mirrors and numbered lamps become a level, and how a solver sweeps every aim angle to prove each level can be won.'),
    ('morning-paper-route-design', '2026-12-04',
     'Designing Morning Paper Route: one thumb to steer, one to throw',
     'The ride-and-throw loop, the controls, the seven days that speed up, and how stars and a looping week keep a short game going.'),
    ('ninely-daily-puzzle', '2026-11-24',
     'How the Ninely daily puzzle is made',
     "How each day's Ninely puzzle is generated, verified for a unique solution, and graded by solver technique tier."),
    ('baylight-dock-solver', '2026-11-24',
     'Building a solver-checked puzzle for the browser',
     'How the Baylight browser dock uses a BFS state solver to validate winnable docks and step hints.'),
    ('middle-east-2030-design', '2026-11-24',
     'Designing Middle East 2030: one decision a month and a morning paper',
     'Why the game is set in an invented 2030, its monthly decision loop, and the guided first term.'),
]
FEED_URL = 'https://aviisrgames.com/notes/feed.xml'


def note_items():
    out = []
    for slug, iso, title, summary in NOTES:
        d = date.fromisoformat(iso)
        out.append(f'      <li><a href="./{slug}/"><b>{title}</b></a> <small>({d.day} {d:%b %Y})</small><br>{summary}</li>\n')
    return ''.join(out)


def render_feed():
    """RSS 2.0. Dates are the notes' publication dates, so the output never depends on the clock."""
    def when(iso):
        return format_datetime(datetime.combine(date.fromisoformat(iso), time(), timezone.utc))
    items = ''
    for slug, iso, title, summary in sorted(NOTES, key=lambda n: n[1], reverse=True):
        url = f'https://aviisrgames.com/notes/{slug}/'
        items += f"""  <item>
    <title>{esc(htmllib.unescape(title))}</title>
    <link>{url}</link>
    <guid isPermaLink="true">{url}</guid>
    <pubDate>{when(iso)}</pubDate>
    <description>{esc(htmllib.unescape(summary))}</description>
  </item>
"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Notes from aviisr games</title>
  <link>https://aviisrgames.com/notes/</link>
  <description>Devlogs and design notes from aviisr games: how our puzzles are made, checked and designed.</description>
  <language>en</language>
  <lastBuildDate>{when(max(n[1] for n in NOTES))}</lastBuildDate>
  <atom:link href="{FEED_URL}" rel="self" type="application/rss+xml"/>
{items}</channel>
</rss>
"""


def render_notes(reg):
    header, footer = studio_header_and_footer(has_lang=False)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Notes from aviisr games · Devlogs and design notes</title>
<meta name="description" content="Devlogs and design notes from aviisr games: how our puzzles are made, checked and designed.">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'self';">
<link rel="canonical" href="https://aviisrgames.com/notes/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="aviisr games RSS" href="{FEED_URL}">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/pilot-2.css">
</head>
<body class="edition page-studio">
{header}
<main id="main" class="col studio" style="max-width:920px;padding-block:32px 48px">
  <h1 style="font-size:clamp(2rem,4.5vw,3.1rem)">Notes from aviisr games</h1>
  <p class="lead" style="margin-bottom:24px">Devlogs and design notes from a small studio.</p>
  <p style="margin:-16px 0 16px"><a href="/notes/feed.xml" type="application/rss+xml" hreflang="en" style="display:inline-flex;align-items:center;min-height:44px;min-width:44px;font-weight:600">RSS</a></p>

  <section class="card">
    <h2>About these notes</h2>
    <p>We make small mobile games, and we like to explain how they work. These notes cover real engineering and design decisions in more detail than a store listing allows. Each one picks a single question, such as how a daily puzzle is generated, how a solver proves a level can be won, or why a game is built around one decision a month, and answers it in plain language.</p>
    <p>The notes are written by aviisr games, a small independent studio, and they describe what our generators, solvers and game rules actually do. We try to say what the games do rather than what we hope they do, and where we know of a limit, we say so. Three themes come up again and again: puzzles that are checked by a program before a player sees them, difficulty that is measured instead of guessed, and short sessions that respect your time.</p>
    <p>Spot an error or want a note on a topic? Write to <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>.</p>
  </section>

  <section class="card">
    <h2>Notes</h2>
    <ul>
{note_items()}    </ul>
  </section>

  <section class="card" data-en-only>
    <h2>What each note covers</h2>
    <p><strong>The Ninely technique ladder.</strong> Ninely grades a sudoku by the hardest human technique a solver must use, not by how many clues are printed. This note lists the nine techniques the engine ranks, shows how they fall into five levels from Easy to Master, and explains why a naked single sits one rung above a hidden single.</p>
    <p><strong>How RayVane's light puzzles are designed and checked.</strong> It describes version 1 of the game: the pieces of a level (lamps, rails, bumpers and a prism), the rules for awkward cases such as a grazing beam, and the angle-sweep solver that measures how much room for error a level allows. It also covers how the version 1 Daily Shot was accepted or rejected.</p>
    <p><strong>Designing Morning Paper Route.</strong> This one is about controls and pacing: a throw preview, a left-handed layout, seven authored days whose speed rises toward a cap, and how stars and a repeating week keep a two-minute game worth another ride.</p>
    <p><strong>How the Ninely daily puzzle is made.</strong> It follows a puzzle from the date seed to the board, covering symmetric digging, a count of solutions that stops at two, tier-specific clue ranges and the weekly rhythm from easy Mondays to harder weekends.</p>
    <p><strong>Building a solver-checked puzzle for the browser.</strong> It explains what a Baylight game state is, how a breadth-first search finds a shortest winning sequence, and why the Step Solver Move button searches again from wherever you are.</p>
    <p><strong>Designing Middle East 2030.</strong> It explains why the game is set in an invented 2030, how the monthly loop with its three gauges works, what the guided first term teaches and how eight capitals create different games from one set of rules.</p>
  </section>

  <section class="card">
    <h2>More to read</h2>
    <p>Explore the <a href="../ninely/strategy/">Sudoku guides hub</a> and the <a href="../ninely/strategy/glossary/">Sudoku glossary</a>, read the <a href="../middle-east-2030/guide/">Middle East 2030 strategy guide</a>, or see all of our games on the <a href="../">home page</a>. New notes are added from time to time and appear at the top of the list, newest first.</p>
  </section>
</main>
{footer}
</body>
</html>
'''


TARGETS = [
    ('index.html', render_home),
    ('ninely/index.html', render_ninely),
    ('mila/index.html', render_mila),
    ('baylight/index.html', render_baylight),
    ('paper-route/index.html', render_paper_route),
    ('rayvane/index.html', render_rayvane),
    ('middle-east-2030/index.html', render_me2030_en),
    ('middle-east-2030/he/index.html', render_me2030_he),
    ('middle-east-2030/ar/index.html', render_me2030_ar),
    ('about/index.html', render_about),
    ('support/index.html', render_support),
    ('privacy/index.html', render_privacy),
    ('notes/index.html', render_notes),
]


def main():
    import tier1_localize
    reg = load_registry()
    check_mode = '--check' in sys.argv
    stale = []
    renderers = dict(TARGETS)
    # Tier-1 pages (English with hreflang and language links, plus their he/ar twins) come from tier1_localize.
    outputs = [(rel, fn(reg)) for rel, fn in TARGETS if rel not in tier1_localize.TIER1]
    outputs += tier1_localize.targets(renderers, reg)
    import teahouse
    outputs += teahouse.targets(reg)
    outputs.append(('notes/feed.xml', render_feed()))
    for rel, rendered in outputs:
        path = ROOT / rel
        if check_mode:
            current = path.read_text(encoding='utf-8') if path.exists() else ''
            if current != rendered:
                stale.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rendered, encoding='utf-8')
            print(f'Wrote {rel}')
    if check_mode:
        if stale:
            print('Stale generated files:', ', '.join(stale))
            print('Run: python3 tools/build_site.py')
            return 1
        print('All generated pilot pages are up to date.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
