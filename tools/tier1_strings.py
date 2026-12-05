#!/usr/bin/env python3
"""New Hebrew and Arabic strings for the static Tier-1 pages (owner decision D-04).

Everything that already exists in assets/i18n.js, in a page's own translation table or in site/games.json is
reused by tools/tier1_localize.py and is NOT repeated here. What is listed here is new copy that awaits the
owner's language review (D-10); `python3 tools/tier1_localize.py --report PATH` writes it out as a table.

Facts are identical to the English page. Product names stay in Latin script (the build wraps them in <bdi>).

Layout:
  META          page -> lang -> title, desc, og_title, og_desc (None = reuse what the page or site/games.json has)
  GENERIC       small attribute strings used on several pages: key -> (English, Hebrew, Arabic)
  PAGE_STRINGS  data-i18n keys a page has no table entry for (Baylight Arabic)
  FRAGMENTS     prose without keys: page -> [(key, English text start, Hebrew, Arabic[, opening tag])]
                The element whose text starts with the English start gets its whole inner HTML replaced.
                Links keep the href of the English source (the build rewrites them to the localized site).
"""

# ---------------------------------------------------------------------------------------------------------
# Page metadata
# ---------------------------------------------------------------------------------------------------------
META = {
    'index.html': {
        'he': {
            'title': 'aviisr games · משחקי מובייל קטנים, עשויים בקפידה',
            'desc': 'aviisr games יוצרים את Ninely, Middle East 2030, Morning Paper Route, Baylight, RayVane ו-Mila. שישה משחקים ב-Google Play כבר עכשיו; Middle East 2030, Baylight, Morning Paper Route, RayVane ו-Mila (בישראל) זמינים גם ב-iPhone.',
            'og_title': 'aviisr games · משחקי מובייל קטנים, עשויים בקפידה',
            'og_desc': 'Ninely, Middle East 2030, Morning Paper Route, Baylight ו-Mila.',
        },
        'ar': {
            'title': 'aviisr games · ألعاب هاتف صغيرة، مصنوعة بعناية',
            'desc': 'تصنع aviisr games ألعاب Ninely وMiddle East 2030 وMorning Paper Route وBaylight وRayVane وMila. ست ألعاب على Google Play الآن؛ وMiddle East 2030 وBaylight وMorning Paper Route وRayVane وMila (في إسرائيل) متوفرة أيضاً على iPhone.',
            'og_title': 'aviisr games · ألعاب هاتف صغيرة، مصنوعة بعناية',
            'og_desc': 'Ninely وMiddle East 2030 وMorning Paper Route وBaylight وMila.',
        },
    },
    'about/index.html': {
        'he': {
            'title': 'אודות aviisr games · משחקי מובייל קטנים, עשויים בקפידה',
            'desc': 'מי עומד מאחורי aviisr games, זמינות מאומתת בחנויות Google Play ו-App Store, ונוהלי פרסום ופרטיות.',
            'og_title': 'אודות aviisr games',
            'og_desc': 'מי עומד מאחורי aviisr games, זמינות מאומתת בחנויות Google Play ו-App Store, ונוהלי פרסום ופרטיות.',
        },
        'ar': {
            'title': 'حول aviisr games · ألعاب هاتف صغيرة، مصنوعة بعناية',
            'desc': 'من يصنع aviisr games، وتوافر الألعاب الموثَّق على Google Play وApp Store، وممارسات الإعلانات والخصوصية.',
            'og_title': 'حول aviisr games',
            'og_desc': 'من يصنع aviisr games، وتوافر الألعاب الموثَّق على Google Play وApp Store، وممارسات الإعلانات والخصوصية.',
        },
    },
    'support/index.html': {
        'he': {
            'title': 'תמיכה · aviisr games',
            'desc': 'עזרה לאפליקציות של aviisr games: Ninely, Middle East 2030, Morning Paper Route, Baylight ו-Mila.',
            'og_title': 'תמיכה · aviisr games',
            'og_desc': 'עזרה לאפליקציות של aviisr games: Ninely, Middle East 2030, Morning Paper Route, Baylight ו-Mila.',
        },
        'ar': {
            'title': 'الدعم · aviisr games',
            'desc': 'مساعدة لتطبيقات aviisr games: Ninely وMiddle East 2030 وMorning Paper Route وBaylight وMila.',
            'og_title': 'الدعم · aviisr games',
            'og_desc': 'مساعدة لتطبيقات aviisr games: Ninely وMiddle East 2030 وMorning Paper Route وBaylight وMila.',
        },
    },
    'notes/index.html': {
        'he': {
            'title': 'רשימות מ-aviisr games · יומני פיתוח ורשימות עיצוב',
            'desc': 'יומני פיתוח ורשימות עיצוב מ-aviisr games: איך הפאזלים שלנו נוצרים, נבדקים ומתוכננים.',
            'og_title': 'רשימות מ-aviisr games · יומני פיתוח ורשימות עיצוב',
            'og_desc': 'יומני פיתוח ורשימות עיצוב מ-aviisr games: איך הפאזלים שלנו נוצרים, נבדקים ומתוכננים.',
        },
        'ar': {
            'title': 'ملاحظات من aviisr games · مذكرات التطوير وملاحظات التصميم',
            'desc': 'مذكرات تطوير وملاحظات تصميم من aviisr games: كيف تُصنع ألغازنا وتُفحص وتُصمَّم.',
            'og_title': 'ملاحظات من aviisr games · مذكرات التطوير وملاحظات التصميم',
            'og_desc': 'مذكرات تطوير وملاحظات تصميم من aviisr games: كيف تُصنع ألغازنا وتُفحص وتُصمَّم.',
        },
    },
    'ninely/index.html': {
        'he': {
            'title': 'Ninely: Sudoku & Logic Puzzle · סודוקו עם רמזים שמלמדים',
            'desc': 'Ninely: סודוקו שמסביר כל צעד. הורידו ב-Google Play, שחקו בפאזל היומי בדפדפן, או קראו על עזרה ופרטיות.',
            'og_title': None, 'og_desc': None,
        },
        'ar': {
            'title': 'Ninely: Sudoku & Logic Puzzle · سودوكو بتلميحات تعلّمك',
            'desc': 'Ninely: سودوكو يشرح كل خطوة. نزّله من Google Play، أو العب لغز اليوم في المتصفح، أو اطّلع على معلومات المساعدة والخصوصية.',
            'og_title': None, 'og_desc': None,
        },
    },
    'baylight/index.html': {
        'he': {
            'title': 'Baylight: Parcel Sort Puzzle · פאזל מיון באגודל אחד',
            'desc': None, 'og_title': None, 'og_desc': None,
        },
        'ar': {
            'title': 'Baylight: Parcel Sort Puzzle · لغز فرز بإبهام واحد',
            'desc': 'Baylight: Parcel Sort Puzzle. انقر على رصيف، وكدّس ثلاثة طرود متطابقة، وأرسل الشاحنة. نزّلها من Google Play أو App Store، أو جرّب ساحة تحميل في المتصفح.',
            'og_title': None, 'og_desc': None,
        },
    },
    'paper-route/index.html': {
        'he': {
            'title': 'Morning Paper Route: Bike Game · ארקייד באגודל אחד',
            'desc': 'צאו למסלול הבוקר, זרקו את העיתון וחלקו לפני הזריחה. משחק ארקייד באופניים באגודל אחד ב-Google Play וב-App Store.',
            'og_title': None, 'og_desc': None,
        },
        'ar': {
            'title': 'Morning Paper Route: Bike Game · أركيد بإبهام واحد',
            'desc': 'انطلق في جولتك الصباحية، وارمِ الصحيفة وسلّمها قبل شروق الشمس. لعبة أركيد بالدراجة بإبهام واحد على Google Play وApp Store.',
            'og_title': None, 'og_desc': None,
        },
    },
    'rayvane/index.html': {
        'he': {
            'title': 'RayVane: Light Puzzle · פאזל החזרת אור ל-Android ול-iPhone',
            'desc': 'RayVane הוא פאזל החזרת אור: גוררים כדי לכוון קרן שמוחזרת מקירות, מראות, מסילות ובולמים ומדליקה מנורות ממוספרות. 54 שלבים חינמיים, Daily Shot ו-14 שפות. ב-Google Play וב-App Store.',
            'og_title': None, 'og_desc': None,
        },
        'ar': {
            'title': 'RayVane: Light Puzzle · لغز انعكاس الضوء لنظامي Android وiPhone',
            'desc': 'RayVane لغز انعكاس الضوء: اسحب لتوجيه شعاع يرتد عن الجدران والمرايا والسكك والمصدّات ليضيء المصابيح المرقّمة. 54 مستوى مجانياً، وDaily Shot، و14 لغة. على Google Play وApp Store.',
            'og_title': None, 'og_desc': None,
        },
    },
}

# ---------------------------------------------------------------------------------------------------------
# Small strings used on several pages. {name} is the app name.
# ---------------------------------------------------------------------------------------------------------
GENERIC = {
    'nav_main': ('Main', 'ניווט ראשי', 'التنقل الرئيسي'),
    'foot_terms': ('Terms', 'תנאי שימוש', 'الشروط'),
    'foot_accessibility': ('Accessibility', 'נגישות', 'إمكانية الوصول'),
    'qr_alt': ('QR code that opens this page on your phone',
               'קוד QR שפותח את הדף הזה בטלפון', 'رمز QR يفتح هذه الصفحة على هاتفك'),
    'appstore_aria': ('Download {name} on the App Store', 'הורדת {name} מ-App Store', 'نزّل {name} من App Store'),
    'screens_aria': ('{name} screenshots', 'צילומי מסך של {name}', 'لقطات شاشة من {name}'),
}

# ---------------------------------------------------------------------------------------------------------
# Keys the page table has no entry for. {verified} is filled from site/games.json.
# ---------------------------------------------------------------------------------------------------------
PAGE_STRINGS = {
    'baylight/index.html': {
        'ar': {
            'w_tagBay': 'لغز فرز',
            'b_tips': 'نصائح Baylight',
            'b_note': 'Google Play و App Store · تم التحقق {verified}',
            'b_dockCta': 'جرّب ساحة تحميل في المتصفح',
            'b_ben1': 'بلا مؤقّتات ولا أرواح ولا ضغط: لغز هادئ تلعبه بإبهام واحد.',
            'b_ben2': 'لكل لون نمطه الخاص، فاللعبة قابلة للعب بالكامل مع عمى الألوان.',
            'b_ben3': 'تعمل دون اتصال ودون حساب أو تسجيل دخول، عبر 100 مستوى قصير.',
            'b_link1': 'جرّب ساحة تحميل في المتصفح',
            'b_helpH': 'المساعدة والتواصل',
            'b_mail1': 'راسلنا على ',
            'b_mail2': '. أخبرنا بطراز جهازك وإصدار نظام التشغيل وما حدث. نردّ عبر البريد الإلكتروني.',
            'b_faqH': 'أسئلة شائعة',
            'b_q1h': 'رصيف عالق.',
            'b_q1b': 'لا شيء يضيع. التراجع مجاني مرتين في البداية، ثم مرة واحدة بعد بدء الإعلانات، أو يمكنك إعادة المستوى.',
            'b_q2h': 'الإعلانات.',
            'b_q2b': 'بعد الرصيف 5: لافتة صغيرة في الأعلى، وإعلان بملء الشاشة أحياناً بعد «التالي»، وفيديوهات اختيارية للحصول على مكافآت. شراء «بلا إعلانات» من المتجر يزيل الإعلانات.',
            'b_q3h': 'أريد إيقاف بيانات الاستخدام.',
            'b_q3a': 'عطِّل ',
            'b_q3s': 'الإعدادات > مشاركة بيانات الاستخدام',
            'b_q3z': '.',
            'b_q4h': 'أريد حذف بياناتي.',
            'b_q4b': 'احذف اللعبة لإزالة كل شيء من جهازك. وبالنسبة إلى البيانات التي تحتفظ بها Unity، راسلنا وسنساعدك.',
            'b_privH': 'الخصوصية',
            'b_priv1': 'اقرأ ',
            'b_privLink': 'سياسة الخصوصية (بالإنجليزية)',
            'b_priv2': '.',
            'b_aboutH': 'ما الذي يميّز Baylight',
            'b_about1': 'تكافئ كثير من ألغاز الفرز السرعة أو تعاقب على خطأ واحد. صُمّمت Baylight لتشعرك بأنك ترتّب ساحة تحميل في نهاية المناوبة: ببطء وبرضا وبتسامح. لا مؤقّتات ولا أرواح، فيمكنك التوقف في منتصف المستوى والتفكير والعودة دون أن تخسر شيئاً.',
            'b_about2': 'القاعدة بسيطة. تصل الطرود واحداً تلو الآخر، وتضغط على رصيف لتضع الطرد التالي، وتملأ ثلاثة طرود متطابقة شاحنة تغادر. ويأتي التحدي من المساحة المحدودة. كل طرد تضعه يغيّر ما تتيحه الحركات القليلة التالية، لذلك تكافئ اللعبة من ينظر إلى الأمام لا من يكتفي بردّ الفعل.',
            'b_about3': 'بضع عادات تسهّل المستويات. انظر إلى صف الطرود القادمة قبل أن تضغط، وقرّر أين سيذهب كل من الطردين أو الثلاثة التالية. خصّص رصيفاً واحداً للّون الذي تراه أكثر. استخدم المنصّة لركن طرد فقط حين تكسب بذلك حركة أفضل، فهي مورد محدود، واستعادة رصيف عالق أصعب من استعادة رصيف تركته فارغاً.',
            'b_about4': 'شكّلت إمكانية الوصول التصميم منذ البداية. لكل لون نمطه الخاص، فيستطيع اللاعبون المصابون بعمى الألوان التمييز بين الطرود بالشكل وحده، ولا يعتمد أي شيء في المستوى على سرعة ردّ الفعل. الجولات قصيرة واللعبة تعمل دون اتصال، ما يناسب الطريق إلى العمل أو غرفة الانتظار.',
            'b_about5a': 'إن أردت تجربة سريعة أولاً، فإن ',
            'b_about5b': 'ساحة التحميل في المتصفح',
            'b_about5c': ' تتيح لك تحميل لغز دون تثبيت أي شيء. وللاستراتيجية، اقرأ ',
            'b_about5d': 'نصائح Baylight: كيف تُفرغ ساحة تحميل (بالإنجليزية)',
            'b_about5e': '.',
        },
    },
}

# ---------------------------------------------------------------------------------------------------------
# Prose without keys
# ---------------------------------------------------------------------------------------------------------
FRAGMENTS = {
    'ninely/index.html': [
        ('ninely.about.h2', 'Why Ninely teaches instead of just checking',
         'למה Ninely מלמד ולא רק בודק',
         'لماذا يعلّمك Ninely بدل أن يكتفي بالتحقق'),
        ('ninely.about.p1', 'Most sudoku apps tell you a number is wrong',
         'רוב אפליקציות הסודוקו אומרות לכם שמספר שגוי ונעצרות שם. את Ninely בנינו סביב שאלה אחרת: כשאתם תקועים, איזה חלק בהיגיון חסר לכם כדי להתקדם? רמז חכם נותן שם לשיטה, מצביע על התאים המעורבים ומסביר למה הצעד בטוח, כך שכל רמז הוא שיעור קטן שאפשר להשתמש בו שוב בפאזל הבא.',
         'تكتفي معظم تطبيقات السودوكو بإخبارك أن رقماً ما خاطئ ثم تتوقف. بنينا Ninely حول سؤال مختلف: حين تعلق، ما الخطوة المنطقية التي تنقصك؟ يسمّي التلميح الذكي التقنية، ويشير إلى الخلايا المعنية، ويشرح لماذا الحركة آمنة، فيصبح كل تلميح درساً صغيراً يمكنك إعادة استخدامه في اللغز التالي.'),
        ('ninely.about.p2', 'The five levels, from Easy to Master',
         'חמש הרמות, מקל ועד מאסטר, קשורות לשיטות שהפאזל דורש ולא לכמה רמזים מופיעים בו. לוח קל אפשר להשלים עם מהלכי יחיד בלבד. לוחות קשים דורשים זוגות, והרמות הגבוהות מצפות לשלשות או לדפוסי דג כמו X-Wing ו-Swordfish. לכן לעלות רמה פירושו ללמוד משהו חדש, לא פשוט לשחק מהר יותר.',
         'ترتبط المستويات الخمسة، من السهل إلى الخبير، بالتقنيات التي يحتاج إليها اللغز لا بقلّة الأرقام الظاهرة فيه. يمكن إنهاء لوح سهل بالأرقام المفردة وحدها. أما الألواح الصعبة فتتطلب الأزواج، وتتوقع المستويات العليا الثلاثيات أو أنماط «السمكة» مثل X-Wing وSwordfish. لذلك يعني الارتقاء تعلّم شيء جديد لا اللعب بسرعة أكبر.'),
        ('ninely.about.p3', 'To play well, work in a steady order',
         'כדי לשחק טוב, עובדים בסדר קבוע. סרקו קודם מהלכי יחיד, הוסיפו הערות עיפרון רק כשהמהלכים הקלים נגמרו, ומחקו ספרה מההערות ברגע שהנחתם אותה. התייחסו לרמז כאל משוב: שאלו באיזו שיטה הוא השתמש, ונסו למצוא את אותו דפוס בעצמכם בפעם הבאה. תרגילים קצרים לכל שיטה עוזרים לה להיקלט.',
         'للّعب بشكل جيد، اعمل بترتيب ثابت. ابحث عن الأرقام المفردة أولاً، وأضف علامات القلم الرصاص فقط عندما تنفد الحركات السهلة، وأزل الرقم من الملاحظات فور وضعه. تعامل مع التلميح كملاحظة تعليمية: اسأل أي تقنية استخدم، وحاول إيجاد النمط نفسه بنفسك في المرة القادمة. تساعد التمارين القصيرة لكل تقنية على ترسيخها.'),
        ('ninely.about.p4', 'The daily puzzle gives everyone the same board',
         'הפאזל היומי נותן לכולם את אותו לוח, ולכן הוא מתאים להרגל של עשר דקות. אם אתם מעדיפים לקרוא קודם, <a href="strategy/how-to-solve-sudoku/">מדריך הפתרון צעד אחר צעד</a> מכסה את כל הסולם בשפה פשוטה.',
         'يمنح اللغز اليومي الجميع اللوح نفسه، لذا يصلح عادةً لعشر دقائق يومياً. وإن كنت تفضّل القراءة أولاً، فإن <a href="strategy/how-to-solve-sudoku/">دليل الحل خطوة بخطوة</a> يغطي السلّم كاملاً بلغة بسيطة.'),
        ('ninely.about.p5', 'Want to talk through techniques with other players?',
         'רוצים לדבר על שיטות פתרון עם שחקנים אחרים? <a href="/go/nfb-en-hub/">Learn Sudoku Techniques</a> היא קבוצת פייסבוק ציבורית קטנה שמנהל המפתח היחיד של Ninely ב-aviisr games. אין צורך באפליקציה כדי להצטרף.',
         'هل تريد مناقشة التقنيات مع لاعبين آخرين؟ <a href="/go/nfb-en-hub/">Learn Sudoku Techniques</a> مجموعة عامة صغيرة على فيسبوك يديرها المطوّر الوحيد لـ Ninely في aviisr games. لا تحتاج إلى التطبيق للانضمام.'),
    ],
    'about/index.html': [
        ('about.links', '<a href="../ninely/strategy/">Sudoku guides</a>',
         '<a href="../ninely/strategy/">מדריכי סודוקו</a> · <a href="../middle-east-2030/guide/">מדריך Middle East 2030</a> · <a href="../notes/">רשימות הסטודיו</a>',
         '<a href="../ninely/strategy/">أدلة السودوكو</a> · <a href="../middle-east-2030/guide/">دليل Middle East 2030</a> · <a href="../notes/">ملاحظات الاستوديو</a>'),
    ],
    'support/index.html': [
        ('support.report.h2', 'What to include in a report',
         'מה לכלול בדיווח', 'ما الذي ينبغي أن يتضمنه البلاغ'),
        ('support.report.p', 'A good report lets us reproduce the problem',
         'דיווח טוב מאפשר לנו לשחזר את הבעיה בלי חילופי מיילים ארוכים. כשכותבים אל <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>, נא לציין:',
         'يتيح لنا البلاغ الجيد إعادة إنتاج المشكلة دون تبادل طويل للرسائل. عند الكتابة إلى <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>، يُرجى ذكر ما يلي:'),
        ('support.report.li1', 'The name of the app, and the page address',
         'שם האפליקציה, וכתובת הדף אם הבעיה היא באתר הזה.',
         'اسم التطبيق، وعنوان الصفحة إن كانت المشكلة في هذا الموقع.'),
        ('support.report.li2', 'Your device model and the operating system version.',
         'דגם המכשיר וגרסת מערכת ההפעלה.',
         'طراز جهازك وإصدار نظام التشغيل.'),
        ('support.report.li3', 'What you did, what you expected to happen',
         'מה עשיתם, מה ציפיתם שיקרה ומה קרה בפועל.',
         'ما الذي فعلته، وما الذي توقعت حدوثه، وما الذي حدث بدلاً من ذلك.'),
        ('support.report.li4', 'Whether it happens every time or only sometimes',
         'האם זה קורה בכל פעם או רק לפעמים, והאם זה התחיל אחרי התקנה מחדש או החלפת מכשיר.',
         'هل يحدث ذلك في كل مرة أم أحياناً فقط، وهل بدأ بعد إعادة التثبيت أو تغيير الجهاز.'),
        ('support.report.li5', 'A screenshot, if you can attach one.',
         'צילום מסך, אם אפשר לצרף. נא לא לשלוח סיסמאות או פרטי תשלום: אנחנו אף פעם לא צריכים אותם.',
         'لقطة شاشة إن أمكنك إرفاقها. يُرجى عدم إرسال كلمات المرور أو بيانات الدفع: لا نحتاج إليها أبداً.'),
        ('support.report.p2', 'Some apps help you write the message.',
         'חלק מהאפליקציות עוזרות לכתוב את ההודעה. ב-Ninely וב-Morning Paper Route יש בהגדרות אפשרות של שליחת משוב שמכינה את המייל בשבילכם. ב-Ninely אפשר גם לצרף יומן טכני, שעוזר לנו לתקן תקלות מהר יותר. בדפי התמיכה של Middle East 2030 ושל Mila כתוב שאנחנו בדרך כלל עונים תוך יום או יומיים. אנחנו עונים במייל, ולכן אם אתם מחכים לתשובה כדאי לבדוק גם בתיקיית הספאם.',
         'تساعدك بعض التطبيقات في كتابة الرسالة. في Ninely وMorning Paper Route تتضمّن الإعدادات خيار «إرسال ملاحظات» الذي يجهّز البريد الإلكتروني نيابةً عنك. وفي Ninely يمكنه أيضاً إرفاق سجل تقني يساعدنا على إصلاح المشكلات بسرعة أكبر. وتذكر صفحتا الدعم الخاصتان بـ Middle East 2030 وMila أننا نردّ عادةً خلال يوم أو يومين. نجيب عبر البريد الإلكتروني، لذا يُرجى مراجعة مجلد الرسائل غير المرغوب فيها إن كنت تنتظر رداً.'),
        ('support.games.h2', 'Help for each game',
         'עזרה לכל משחק', 'المساعدة لكل لعبة'),
        ('support.games.p', 'Each game has its own page with store links',
         'לכל משחק יש דף משלו עם קישורים לחנויות, ולרובם גם פינת עזרה קצרה. אלה השאלות שנשאלות הכי הרבה ואיפה התשובות.',
         'لكل لعبة صفحتها الخاصة مع روابط المتاجر، ولمعظمها قسم مساعدة قصير. هذه هي الأسئلة الأكثر شيوعاً وأماكن إجاباتها.'),
        ('support.games.ninely', '<a href="../ninely/"><b>Ninely</b></a>: purchases',
         '<a href="../ninely/"><b>Ninely</b></a>: רכישות, פרסומות וסטטיסטיקות שימוש מוסברות בדף המשחק. אם קניתם הסרת פרסומות או VIP במכשיר אחר או לפני התקנה מחדש, פתחו את ההגדרות והקישו על שחזור רכישות. חדשים בסודוקו? <a href="../ninely/strategy/">מדריכי האסטרטגיה</a> וה<a href="../ninely/play/">חימום בדפדפן</a> פתוחים לקריאה ולמשחק בחינם.',
         '<a href="../ninely/"><b>Ninely</b></a>: تجد شرح المشتريات والإعلانات وإحصاءات الاستخدام في صفحة اللعبة. إن اشتريت «إزالة الإعلانات» أو VIP على جهاز آخر أو قبل إعادة التثبيت، فافتح الإعدادات واضغط على «استعادة المشتريات». هل أنت جديد على السودوكو؟ <a href="../ninely/strategy/">أدلة الاستراتيجيات</a> و<a href="../ninely/play/">التسخين في المتصفح</a> مجانية للقراءة واللعب.',
         '<li>'),
        ('support.games.me2030', '<a href="../middle-east-2030/support/"><b>Middle East 2030</b></a>: its own support page',
         '<a href="../middle-east-2030/support/"><b>Middle East 2030</b></a>: בדף התמיכה שלו מוסבר איך משחזרים רכישות ואיך משחקים בלי חיבור לאינטרנט. <a href="../middle-east-2030/guide/">מדריך האסטרטגיה</a> מסביר את ההחלטות החודשיות, וה<a href="../middle-east-2030/briefing/">תדריך בן שלושת החודשים</a> הוא דוגמה קצרה שאפשר לשחק בה בדפדפן.',
         '<a href="../middle-east-2030/support/"><b>Middle East 2030</b></a>: تغطي صفحة الدعم الخاصة بها استعادة المشتريات واللعب دون اتصال بالإنترنت. ويشرح <a href="../middle-east-2030/guide/">دليل الاستراتيجية</a> القرارات الشهرية، أما <a href="../middle-east-2030/briefing/">إحاطة الأشهر الثلاثة</a> فهي عيّنة قصيرة يمكنك لعبها في المتصفح.',
         '<li>'),
        ('support.games.mpr', '<a href="../paper-route/"><b>Morning Paper Route</b></a>: the game page',
         '<a href="../paper-route/"><b>Morning Paper Route</b></a>: דף המשחק עונה על שאלות על פרסומות, הסרת פרסומות, שחזור רכישות, פרסומות מותאמות ומשחק בלי חיבור, ומראה איפה להשתמש בדיווח על פרסומת בהגדרות.',
         '<a href="../paper-route/"><b>Morning Paper Route</b></a>: تجيب صفحة اللعبة عن الأسئلة المتعلقة بالإعلانات وإزالة الإعلانات واستعادة المشتريات والإعلانات المخصصة واللعب دون اتصال، وتوضح مكان استخدام «الإبلاغ عن إعلان» في الإعدادات.',
         '<li>'),
        ('support.games.baylight', '<a href="../baylight/"><b>Baylight</b></a>: the game page',
         '<a href="../baylight/"><b>Baylight</b></a>: דף המשחק מכסה עמדות תקועות, פרסומות, כיבוי נתוני שימוש ומחיקת הנתונים שלכם. בדף <a href="../baylight/tips/">הטיפים ל-Baylight</a> יש עזרה באסטרטגיה.',
         '<a href="../baylight/"><b>Baylight</b></a>: تغطي صفحة اللعبة الأرصفة العالقة والإعلانات وإيقاف بيانات الاستخدام وحذف بياناتك. وتتضمن صفحة <a href="../baylight/tips/">نصائح Baylight</a> مساعدة في الاستراتيجية.',
         '<li>'),
        ('support.games.rayvane', '<a href="../rayvane/"><b>RayVane</b></a> (formerly Beamwise)',
         '<a href="../rayvane/"><b>RayVane</b></a> (לשעבר Beamwise): זמין ב-Google Play, וב-App Store בחלק מהמדינות. אם יש בעיה, כתבו לנו את דגם המכשיר ומה קרה.',
         '<a href="../rayvane/"><b>RayVane</b></a> (سابقاً Beamwise): متوفرة على Google Play، وعلى App Store في بعض الدول. إن واجهتك مشكلة، فراسلنا مع طراز جهازك وما حدث.',
         '<li>'),
        ('support.games.mila', '<a href="../mila/support/" lang="he" dir="rtl"><b>מילה · Mila</b></a>: the Mila support page',
         '<a href="../mila/support/" lang="he" dir="rtl"><b>מילה · Mila</b></a>: דף התמיכה של Mila הוא בעברית ומכסה את הגרסה המלאה, שחזור רכישות והעברת ההתקדמות לטלפון חדש.',
         '<a href="../mila/support/" lang="he" dir="rtl"><b>מילה · Mila</b></a>: صفحة دعم Mila باللغة العبرية وتغطي النسخة الكاملة واستعادة المشتريات ونقل التقدم إلى هاتف جديد.',
         '<li>'),
        ('support.privacy.h2', 'Privacy and your data',
         'פרטיות והנתונים שלכם', 'الخصوصية وبياناتك'),
        ('support.privacy.p1', 'Every app has its own privacy policy',
         'לכל אפליקציה יש מדיניות פרטיות משלה, ו<a href="../privacy/">דף הפרטיות של הסטודיו</a> מפנה לכולן ומסביר מה האתר הזה אוסף. בקצרה: באתר אין חשבונות ואין טפסים, והוא לא טוען גופנים של צד שלישי או כלי מעקב בין אתרים.',
         'لكل تطبيق سياسة خصوصية خاصة به، وتحيل <a href="../privacy/">صفحة خصوصية الاستوديو</a> إليها جميعاً وتشرح ما يجمعه هذا الموقع. باختصار: لا توجد في الموقع حسابات ولا نماذج، ولا يحمّل خطوطاً من جهات خارجية ولا أدوات تتبّع عبر المواقع.'),
        ('support.privacy.p2', 'If you want to see, correct or delete personal data',
         'אם אתם רוצים לעיין במידע אישי שאנחנו מחזיקים עליכם, לתקן אותו או למחוק אותו, כתבו אל <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>. דף הפרטיות של הסטודיו מתאר את הזכויות האלה בסעיף על דיני הפרטיות בישראל. אם מדובר במשחק, ציינו על איזו אפליקציה מדובר, כי כל אפליקציה מטפלת בנתונים שלה כפי שנקבע במדיניות שלה.',
         'إن أردت الاطّلاع على بيانات شخصية نحتفظ بها عنك أو تصحيحها أو حذفها، فراسلنا على <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>. وتصف صفحة خصوصية الاستوديو هذه الحقوق في القسم الخاص بقانون الخصوصية الإسرائيلي. وفي حال كانت المسألة تخص لعبة، فاذكر أي تطبيق تقصد، لأن كل تطبيق يتعامل مع بياناته وفق سياسته الخاصة.'),
        ('support.faq.h2', 'Frequently asked questions',
         'שאלות נפוצות', 'الأسئلة الشائعة'),
        ('support.faq.q1', 'Where can I get your games?',
         'איפה אפשר להשיג את המשחקים?', 'أين أحصل على ألعابكم؟'),
        ('support.faq.a1', 'All six titles are on Google Play',
         'כל ששת הכותרים זמינים ב-Google Play, וכמה מהם זמינים גם ב-App Store. בדף של כל משחק מופיעים קישורי החנויות העדכניים, אז כדאי לבדוק שם מה מתאים למכשיר שלכם.',
         'جميع الألعاب الست متوفرة على Google Play، وعدد منها متوفر أيضاً على App Store. تعرض صفحة كل لعبة روابط المتاجر الحالية، فراجعها لمعرفة ما يناسب جهازك.'),
        ('support.faq.q2', 'Do I need an account to play?',
         'האם צריך חשבון כדי לשחק?', 'هل أحتاج إلى حساب للعب؟'),
        ('support.faq.a2', 'No account is needed on this website',
         'באתר הזה לא צריך חשבון, ואפשר לשחק במשחקי הדפדפן ולקרוא את המדריכים בלי להתחבר. רכישות באפליקציות מתבצעות דרך חשבון Google Play או App Store שלכם, ולכן שחזור שלהן מחייב להתחבר לאותו חשבון חנות.',
         'لا حاجة إلى حساب في هذا الموقع، وتعمل ألعاب المتصفح والأدلة دون تسجيل دخول. وتتم المشتريات داخل التطبيقات عبر حسابك على Google Play أو App Store، لذا فاستعادتها تعني تسجيل الدخول إلى حساب المتجر نفسه.'),
        ('support.faq.q3', 'Can I play without an internet connection?',
         'אפשר לשחק בלי חיבור לאינטרנט?', 'هل يمكنني اللعب دون اتصال بالإنترنت؟'),
        ('support.faq.a3', 'Middle East 2030, Morning Paper Route, Baylight and Mila can be played offline',
         'אפשר לשחק ב-Middle East 2030, ב-Morning Paper Route, ב-Baylight וב-Mila גם בלי חיבור, לפי הדפים של המשחקים עצמם. פרסומות ורכישות דורשות חיבור במשחקים שיש בהם אותן.',
         'يمكن لعب Middle East 2030 وMorning Paper Route وBaylight وMila دون اتصال بالإنترنت، بحسب صفحاتها. أما الإعلانات والمشتريات فتحتاج إلى اتصال في الألعاب التي تتضمنها.'),
        ('support.faq.q4', 'Which pages on this website show ads?',
         'אילו דפים באתר מציגים פרסומות?', 'أي صفحات في هذا الموقع تعرض إعلانات؟'),
        ('support.faq.a4', 'Only the twelve Sudoku strategy guide pages',
         'רק שנים-עשר דפי מדריכי האסטרטגיה לסודוקו ומדריך האסטרטגיה של Middle East 2030 יכולים לטעון פרסומות. דפי המשחקים, משחקי הדפדפן, הרשימות, דפי אודות, תמיכה ופרטיות וכל דפי Mila אינם עושים זאת. פרטים נוספים ב<a href="../about/">דף אודות</a> וב<a href="../privacy/">דף הפרטיות</a>.',
         'يمكن فقط لصفحات أدلة استراتيجية السودوكو الاثنتي عشرة ودليل استراتيجية Middle East 2030 تحميل الإعلانات. أما صفحات الألعاب وألعاب المتصفح والملاحظات وصفحات «حول» والدعم والخصوصية وكل صفحات Mila فلا تفعل ذلك. راجع <a href="../about/">صفحة «حول»</a> و<a href="../privacy/">صفحة الخصوصية</a> للتفاصيل.'),
        ('support.faq.q5', 'I found a mistake in a guide or a note.',
         'מצאתי טעות במדריך או ברשימה. מה לעשות?', 'وجدت خطأً في دليل أو ملاحظة. ماذا أفعل؟'),
        ('support.faq.a5', 'Please write to us with the page and what looks wrong.',
         'כתבו לנו איזה דף ומה נראה לכם שגוי. הלוחות המפורטים ב<a href="../ninely/strategy/">מדריכי הסודוקו</a> שלנו נבדקים בתוכנת פתרון, ואנחנו רוצים לתקן במהירות טעויות במדריכים וב<a href="../notes/">רשימות</a>.',
         'راسلنا مع ذكر الصفحة وما يبدو خاطئاً. تُفحص اللوحات المحلولة في <a href="../ninely/strategy/">أدلة السودوكو</a> لدينا بمحلّل آلي، ونريد تصحيح الأخطاء في الأدلة و<a href="../notes/">الملاحظات</a> بسرعة.'),
    ],
    'notes/index.html': [
        ('notes.h1', 'Notes from aviisr games',
         'רשימות מ-aviisr games', 'ملاحظات من aviisr games'),
        ('notes.lead', 'Devlogs and design notes from a small studio.',
         'יומני פיתוח ורשימות עיצוב מסטודיו קטן.', 'مذكرات تطوير وملاحظات تصميم من استوديو صغير.'),
        ('notes.about.h2', 'About these notes',
         'על הרשימות האלה', 'عن هذه الملاحظات'),
        ('notes.about.p1', 'We make small mobile games, and we like to explain',
         'אנחנו יוצרים משחקי מובייל קטנים, ואנחנו אוהבים להסביר איך הם עובדים. הרשימות האלה עוסקות בהחלטות הנדסה ועיצוב אמיתיות בפירוט רב יותר ממה שרשימת חנות מאפשרת. כל רשימה בוחרת שאלה אחת, למשל איך נוצר פאזל יומי, איך פותר מוכיח שאפשר לנצח בשלב, או למה משחק בנוי סביב החלטה אחת בחודש, ועונה עליה בשפה פשוטה.',
         'نصنع ألعاب هاتف صغيرة ونحب أن نشرح كيف تعمل. تتناول هذه الملاحظات قرارات هندسية وتصميمية حقيقية بتفصيل أكبر مما تتيحه صفحة المتجر. تختار كل ملاحظة سؤالاً واحداً، مثل كيف يُولَّد اللغز اليومي، أو كيف يثبت المحلّل أن المستوى قابل للفوز، أو لماذا بُنيت لعبة حول قرار واحد في الشهر، وتجيب عنه بلغة بسيطة.'),
        ('notes.about.p2', 'The notes are written by aviisr games',
         'את הרשימות כותב aviisr games, סטודיו עצמאי קטן, והן מתארות מה המחוללים, הפותרים וכללי המשחק שלנו עושים בפועל. אנחנו מנסים לומר מה המשחקים עושים ולא מה אנחנו מקווים שהם יעשו, ואם אנחנו מכירים מגבלה, אנחנו אומרים אותה. שלושה נושאים חוזרים שוב ושוב: פאזלים שתוכנה בודקת לפני ששחקן רואה אותם, קושי שנמדד ולא מנוחש, ומפגשים קצרים שמכבדים את הזמן שלכם.',
         'يكتب هذه الملاحظات aviisr games، استوديو مستقل صغير، وهي تصف ما تفعله مولّداتنا ومحلّلاتنا وقواعد ألعابنا فعلاً. نحاول أن نقول ما تفعله الألعاب لا ما نأمل أن تفعله، وحين نعرف حدّاً ما نذكره. وثلاثة محاور تتكرر: ألغاز يفحصها برنامج قبل أن يراها اللاعب، وصعوبة تُقاس بدل أن تُخمَّن، وجلسات قصيرة تحترم وقتك.'),
        ('notes.about.p3', 'Spot an error or want a note on a topic?',
         'מצאתם טעות או רוצים רשימה בנושא מסוים? כתבו אל <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>.',
         'لاحظت خطأً أو تريد ملاحظة عن موضوع معيّن؟ راسلنا على <a href="mailto:aviisr@aviisrgames.com">aviisr@aviisrgames.com</a>.'),
        ('notes.list.h2', 'Notes',
         'רשימות', 'ملاحظات', '<h2>'),
        ('notes.n1', '<a href="./ninely-technique-ladder/">',
         '<a href="./ninely-technique-ladder/"><b>סולם השיטות של Ninely: איך מדרגים קושי</b></a> <small>(4 בדצמבר 2026 · באנגלית)</small><br>למה Ninely מדרג סודוקו לפי השיטה הקשה ביותר שהוא דורש, ואיזו שיטה שייכת לאיזו מחמש הרמות, מקל ועד מאסטר.',
         '<a href="./ninely-technique-ladder/"><b>سلّم تقنيات Ninely: كيف تُقاس الصعوبة</b></a> <small>(4 ديسمبر 2026 · بالإنجليزية)</small><br>لماذا يصنّف Ninely السودوكو بحسب أصعب تقنية يحتاج إليها، وأي تقنية تنتمي إلى أي من المستويات الخمسة، من السهل إلى الخبير.',
         '<li>'),
        ('notes.n2', '<a href="./rayvane-light-puzzles/">',
         '<a href="./rayvane-light-puzzles/"><b>איך מתכננים ובודקים את פאזלי האור של RayVane</b></a> <small>(4 בדצמבר 2026 · באנגלית)</small><br>איך קרן, מראות ומנורות ממוספרות הופכות לשלב, ואיך פותר סורק כל זווית כיוון כדי להוכיח שאפשר לנצח בכל שלב.',
         '<a href="./rayvane-light-puzzles/"><b>كيف تُصمَّم ألغاز الضوء في RayVane وتُفحص</b></a> <small>(4 ديسمبر 2026 · بالإنجليزية)</small><br>كيف يتحول الشعاع والمرايا والمصابيح المرقّمة إلى مستوى، وكيف يفحص المحلّل كل زاوية تصويب ليثبت أن كل مستوى يمكن الفوز به.',
         '<li>'),
        ('notes.n3', '<a href="./morning-paper-route-design/">',
         '<a href="./morning-paper-route-design/"><b>מעצבים את Morning Paper Route: אגודל אחד לנהיגה, אחד לזריקה</b></a> <small>(4 בדצמבר 2026 · באנגלית)</small><br>לולאת הרכיבה והזריקה, הבקרים, שבעת הימים שהולכים ומאיצים, ואיך כוכבים ושבוע שחוזר על עצמו מחזיקים משחק קצר בחיים.',
         '<a href="./morning-paper-route-design/"><b>تصميم Morning Paper Route: إبهام للتوجيه وإبهام للرمي</b></a> <small>(4 ديسمبر 2026 · بالإنجليزية)</small><br>حلقة الركوب والرمي، وأدوات التحكم، والأيام السبعة التي تتسارع، وكيف تُبقي النجوم والأسبوع المتكرر اللعبة القصيرة مستمرة.',
         '<li>'),
        ('notes.n4', '<a href="./ninely-daily-puzzle/">',
         '<a href="./ninely-daily-puzzle/"><b>איך נוצר הפאזל היומי של Ninely</b></a> <small>(24 בנובמבר 2026 · באנגלית)</small><br>איך הפאזל של Ninely בכל יום מיוצר, מאומת לפתרון יחיד ומדורג לפי רמת השיטה של הפותר.',
         '<a href="./ninely-daily-puzzle/"><b>كيف يُصنع لغز Ninely اليومي</b></a> <small>(24 نوفمبر 2026 · بالإنجليزية)</small><br>كيف يُولَّد لغز Ninely كل يوم، ويُتحقق من أن له حلاً وحيداً، ويُصنَّف بحسب مستوى تقنية المحلّل.',
         '<li>'),
        ('notes.n5', '<a href="./baylight-dock-solver/">',
         '<a href="./baylight-dock-solver/"><b>בונים פאזל שפותר בודק בשביל הדפדפן</b></a> <small>(24 בנובמבר 2026 · באנגלית)</small><br>איך הרציף בדפדפן של Baylight משתמש בפותר מצבים מסוג BFS כדי לאמת רציפים שאפשר לנצח בהם ולהפיק רמזים צעד אחר צעד.',
         '<a href="./baylight-dock-solver/"><b>بناء لغز يفحصه محلّل للمتصفح</b></a> <small>(24 نوفمبر 2026 · بالإنجليزية)</small><br>كيف تستخدم ساحة التحميل في المتصفح من Baylight محلّل حالات BFS للتحقق من الساحات القابلة للفوز وتوليد تلميحات خطوة بخطوة.',
         '<li>'),
        ('notes.n6', '<a href="./middle-east-2030-design/">',
         '<a href="./middle-east-2030-design/"><b>מעצבים את Middle East 2030: החלטה אחת בחודש ועיתון בוקר</b></a> <small>(24 בנובמבר 2026 · באנגלית)</small><br>למה המשחק מתרחש ב-2030 מומצאת, לולאת ההחלטות החודשית שלו והקדנציה הראשונה המודרכת.',
         '<a href="./middle-east-2030-design/"><b>تصميم Middle East 2030: قرار واحد في الشهر وصحيفة صباحية</b></a> <small>(24 نوفمبر 2026 · بالإنجليزية)</small><br>لماذا تدور اللعبة في عام 2030 مُختلق، وحلقة قراراتها الشهرية، وولايتها الأولى الموجَّهة.',
         '<li>'),
        ('notes.more.h2', 'More to read',
         'עוד לקריאה', 'للمزيد من القراءة'),
        ('notes.more.p', 'Explore the <a href="../ninely/strategy/">',
         'עיינו ב<a href="../ninely/strategy/">מרכז מדריכי הסודוקו</a> וב<a href="../ninely/strategy/glossary/">מילון הסודוקו</a>, קראו את <a href="../middle-east-2030/guide/">מדריך האסטרטגיה של Middle East 2030</a>, או ראו את כל המשחקים שלנו ב<a href="../">דף הבית</a>. רשימות חדשות מתווספות מדי פעם ומופיעות בראש הרשימה, מהחדשה לישנה.',
         'تصفّح <a href="../ninely/strategy/">مركز أدلة السودوكو</a> و<a href="../ninely/strategy/glossary/">قاموس السودوكو</a>، أو اقرأ <a href="../middle-east-2030/guide/">دليل استراتيجية Middle East 2030</a>، أو شاهد جميع ألعابنا في <a href="../">الصفحة الرئيسية</a>. تُضاف ملاحظات جديدة من حين إلى آخر وتظهر أعلى القائمة، الأحدث أولاً.'),
    ],
}
