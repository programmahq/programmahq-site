"""Writes what AI assistants and search engines read about Programma.

One source for:
  - llms.txt     a plain summary for AI assistants and AI search
  - robots.txt   lets search and AI crawlers in, points to the sitemap
  - sitemap.xml  both pages, linked as English and Arabic versions
  - each page's <meta name="keywords"> and a WebPage JSON-LD block

Everything here stays general: who Programma is for, what field it is in,
where it works. Nothing about how the product works.
Run: python3 _build/seo.py   (after _build/faq.py if both changed)
"""
import json
import re
from datetime import date
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
BASE = 'https://programmahq.com'
EMAIL = 'info@programmahq.com'

# ---- Keywords ----------------------------------------------------------------

KEYWORDS_EN = {
    'Brand': [
        'Programma', 'Programma Performance', 'ProgrammaHQ', 'programmahq.com',
    ],
    'Performance': [
        'sports performance', 'athletic performance', 'athlete performance', 'high performance sport',
        'elite sport', 'professional sport', 'performance sport', 'athlete development',
        'long-term athlete development', 'talent development',
    ],
    'Assessment and analysis': [
        'athlete assessment', 'performance testing', 'fitness testing', 'physical testing',
        'movement screening', 'functional movement screening', 'musculoskeletal assessment',
        'biomechanics', 'performance analysis', 'sports data', 'athlete data', 'athlete monitoring',
        'load monitoring', 'load management', 'training load', 'wellness monitoring', 'athlete readiness',
        'benchmarking',
    ],
    'Injury and rehabilitation': [
        'injury prevention', 'injury risk reduction', 'sports injury', 'sports injuries',
        'injury rehabilitation', 'sports rehabilitation', 'return to play', 'return to sport',
        'return to performance', 'ACL rehabilitation', 'ACL reconstruction rehab', 'knee rehabilitation',
        'hamstring injury', 'ankle sprain', 'shoulder rehabilitation', 'back pain', 'groin pain',
        'tendon injury', 'post-surgical rehabilitation', 'post-operative physiotherapy',
        'injury management', 'musculoskeletal rehabilitation',
    ],
    'Programming and training': [
        'strength and conditioning', 'S&C', 'periodisation', 'periodization', 'training programs',
        'training programmes', 'training programming', 'exercise prescription', 'exercise programs',
        'home exercise program', 'rehab exercises', 'conditioning', 'speed and agility', 'mobility',
        'prehab', 'performance training',
    ],
    'Practitioners': [
        'physiotherapy', 'physical therapy', 'sports physiotherapy', 'sports physical therapy',
        'physiotherapist', 'physical therapist', 'sports physiotherapist', 'sports medicine',
        'sports medicine doctor', 'sports doctor', 'athletic trainer', 'sports scientist', 'sports science',
        'strength and conditioning coach', 'performance coach', 'fitness coach', 'rehabilitation specialist',
        'exercise physiologist', 'team physio', 'medical team', 'performance staff',
    ],
    'Organisations': [
        'physiotherapy clinic', 'physical therapy clinic', 'sports clinic', 'sports medicine clinic',
        'sports medicine centre', 'rehabilitation centre', 'rehabilitation center', 'private practice',
        'sports federation', 'national federation', 'national team', 'national Olympic committee',
        'Paralympic committee', 'sports club', 'football club', 'sports academy', 'youth academy',
        'university sport', 'school sport', 'league', 'sports ministry',
    ],
    'People': [
        'athletes', 'professional athletes', 'amateur athletes', 'youth athletes', 'female athletes',
        'para athletes', 'masters athletes', 'coaches', 'patients', 'active people',
    ],
    'Sports': [
        'football', 'soccer', 'basketball', 'handball', 'volleyball', 'athletics', 'track and field',
        'running', 'marathon', 'swimming', 'tennis', 'padel', 'squash', 'taekwondo', 'judo', 'karate',
        'boxing', 'wrestling', 'jiu-jitsu', 'MMA', 'cycling', 'triathlon', 'rugby', 'cricket',
        'equestrian', 'show jumping', 'weightlifting', 'gymnastics', 'functional fitness',
    ],
    'Region': [
        'Jordan', 'Amman', 'Irbid', 'Aqaba', 'Zarqa', 'Saudi Arabia', 'KSA', 'Riyadh', 'Jeddah', 'Dammam',
        'Khobar', 'UAE', 'Dubai', 'Abu Dhabi', 'Sharjah', 'Qatar', 'Doha', 'Kuwait', 'Bahrain', 'Manama',
        'Oman', 'Muscat', 'GCC', 'Gulf', 'Middle East', 'MENA', 'Levant', 'Arab world',
    ],
    'Searches': [
        'sports physiotherapy Jordan', 'physiotherapist Amman', 'physiotherapy clinic Amman',
        'sports rehabilitation Amman', 'sports physiotherapy Riyadh', 'physiotherapy Jeddah',
        'sports rehab Dubai', 'physiotherapy Abu Dhabi', 'sports medicine Doha', 'physiotherapy Kuwait',
        'ACL rehab Jordan', 'athlete performance testing GCC', 'strength and conditioning Middle East',
    ],
}

KEYWORDS_AR = {
    'العلامة': [
        'بروغراما', 'بروجراما', 'بروغراما للأداء', 'بروجراما للأداء', 'Programma',
    ],
    'الأداء': [
        'الأداء الرياضي', 'الأداء البدني', 'أداء الرياضيين', 'رياضة النخبة', 'الرياضة الاحترافية',
        'رياضة المستوى العالي', 'تطوير الرياضيين', 'اكتشاف المواهب',
    ],
    'التقييم والتحليل': [
        'تقييم الرياضيين', 'اختبارات الأداء', 'اختبارات اللياقة', 'الاختبارات البدنية', 'فحص الحركة',
        'تحليل الأداء', 'الميكانيكا الحيوية', 'بيانات الرياضيين', 'متابعة الرياضيين', 'إدارة الأحمال',
        'حمل التدريب', 'جاهزية الرياضي',
    ],
    'الإصابات والتأهيل': [
        'الوقاية من الإصابات', 'الإصابات الرياضية', 'إصابات الملاعب', 'تأهيل الإصابات',
        'التأهيل الرياضي', 'العودة إلى الملاعب', 'العودة للعب', 'تأهيل الرباط الصليبي',
        'عملية الرباط الصليبي', 'قطع الرباط الصليبي', 'تأهيل الركبة', 'إصابة العضلة الخلفية',
        'التواء الكاحل', 'تأهيل الكتف', 'آلام الظهر', 'إصابات الأوتار', 'التأهيل بعد العمليات',
        'العلاج بعد العمليات الجراحية',
    ],
    'البرمجة والتدريب': [
        'القوة والإعداد البدني', 'الإعداد البدني', 'اللياقة البدنية', 'برامج تدريب', 'برمجة التدريب',
        'التخطيط للتدريب', 'وصف التمارين', 'تمارين علاجية', 'تمارين منزلية', 'السرعة والرشاقة',
        'المرونة', 'التدريب الوقائي',
    ],
    'المختصون': [
        'علاج طبيعي', 'العلاج الطبيعي', 'علاج فيزيائي', 'العلاج الفيزيائي', 'العلاج الطبيعي الرياضي',
        'أخصائي علاج طبيعي', 'أخصائي علاج فيزيائي', 'معالج فيزيائي', 'الطب الرياضي',
        'طبيب طب رياضي', 'طبيب رياضي', 'علوم الرياضة', 'عالم رياضة', 'مدرب لياقة', 'مدرب إعداد بدني',
        'مدرب أداء', 'أخصائي تأهيل', 'الجهاز الطبي', 'الطاقم الفني',
    ],
    'الجهات': [
        'عيادة علاج طبيعي', 'مركز علاج طبيعي', 'عيادة علاج فيزيائي', 'مركز طب رياضي', 'مركز تأهيل',
        'عيادة رياضية', 'عيادة خاصة', 'اتحاد رياضي', 'الاتحادات الرياضية', 'المنتخب الوطني',
        'اللجنة الأولمبية', 'اللجنة البارالمبية', 'نادي رياضي', 'أندية كرة القدم', 'أكاديمية رياضية',
        'أكاديميات الناشئين', 'الرياضة الجامعية', 'الرياضة المدرسية', 'وزارة الرياضة', 'وزارة الشباب',
    ],
    'الأشخاص': [
        'الرياضيون', 'رياضيون محترفون', 'رياضيون هواة', 'الناشئون', 'الرياضيات', 'رياضيو ذوي الإعاقة',
        'المدربون', 'المرضى',
    ],
    'الرياضات': [
        'كرة القدم', 'كرة السلة', 'كرة اليد', 'الكرة الطائرة', 'ألعاب القوى', 'الجري', 'الماراثون',
        'السباحة', 'التنس', 'البادل', 'الاسكواش', 'التايكوندو', 'الجودو', 'الكاراتيه', 'الملاكمة',
        'المصارعة', 'الجوجيتسو', 'الفنون القتالية المختلطة', 'الدراجات', 'الترايثلون', 'الرغبي',
        'الكريكيت', 'الفروسية', 'قفز الحواجز', 'رفع الأثقال', 'الجمباز', 'اللياقة الوظيفية',
    ],
    'المنطقة': [
        'الأردن', 'عمّان', 'عمان', 'إربد', 'العقبة', 'الزرقاء', 'السعودية', 'المملكة العربية السعودية',
        'الرياض', 'جدة', 'الدمام', 'الخبر', 'الإمارات', 'دبي', 'أبوظبي', 'الشارقة', 'قطر', 'الدوحة',
        'الكويت', 'البحرين', 'المنامة', 'عُمان', 'مسقط', 'دول الخليج', 'الخليج العربي',
        'الشرق الأوسط', 'بلاد الشام', 'العالم العربي',
    ],
    'عمليات البحث': [
        'علاج طبيعي في عمان', 'علاج طبيعي رياضي في الأردن', 'أخصائي علاج طبيعي في عمان',
        'علاج فيزيائي في الأردن', 'تأهيل الرباط الصليبي في الأردن', 'علاج طبيعي في الرياض',
        'علاج طبيعي في جدة', 'تأهيل إصابات رياضية في دبي', 'علاج طبيعي في أبوظبي',
        'طب رياضي في الدوحة', 'علاج طبيعي في الكويت', 'إعداد بدني في الخليج',
    ],
}

# ---- Summary for AI assistants -----------------------------------------------

SUMMARY_EN = (
    'Programma Performance (programma) is a fully integrated rehabilitation and performance platform based in '
    'Jordan, working across the Arab world and beyond. It serves athletes, sports federations, clubs, '
    'academies, coaches, rehabilitation professionals, physiotherapists, sports medicine doctors, clinics '
    'and clients, from basic exercise prescription to high-end sports programming, including the general '
    'population, in Arabic and English.'
)
SUMMARY_AR = (
    'بروغراما للأداء منصّة متكاملة للتأهيل والأداء، مقرّها الأردن، وتعمل في العالم العربي وحول العالم. '
    'تخدم الرياضيين والاتحادات الرياضية والأندية والأكاديميات والمدربين وأخصائيي التأهيل والعلاج الطبيعي '
    'وأطباء الطب الرياضي والعيادات والعملاء، من وصفة التمارين الأساسية إلى البرمجة الرياضية المتقدّمة، '
    'إضافةً إلى عامة الناس، بالعربية والإنجليزية.'
)


def flat(groups):
    seen, out = set(), []
    for words in groups.values():
        for w in words:
            if w.lower() not in seen:
                seen.add(w.lower())
                out.append(w)
    return out


def llms_txt():
    lines = [
        '# Programma Performance',
        '',
        f'> {SUMMARY_EN}',
        '',
        f'> {SUMMARY_AR}',
        '',
        '## Facts',
        '',
        '- Name: Programma Performance (short: Programma). Arabic: بروغراما للأداء',
        f'- Website: {BASE}/ (English), {BASE}/ar/ (Arabic)',
        f'- Contact: {EMAIL}',
        '- Based in: Amman, Jordan',
        '- Works in: Jordan, Saudi Arabia, United Arab Emirates, Qatar, Kuwait, Bahrain, Oman, the wider Arab world and internationally',
        '- Languages: Arabic, English',
        '- Field: sports performance, sports rehabilitation, sports physiotherapy, sports medicine, strength and conditioning',
        '- In one line: Redefining rehabilitation and exercise for athletes and the general population.',
        '- Promise: faster screening, smarter plans, better performance',
        '',
        '## Who it is for',
        '',
        '- Athletes at every level: youth, university, amateur, professional, national team and para athletes',
        '- Sports federations, national Olympic and Paralympic committees, leagues, clubs and academies',
        '- Coaches, strength and conditioning coaches, sports scientists and performance staff',
        '- Physiotherapists, sports physiotherapists, sports medicine doctors, athletic trainers and rehabilitation specialists',
        '- Physiotherapy clinics, sports medicine centres, rehabilitation centres and private practices',
        '- Patients and active people recovering from injury or surgery',
        '',
        '## Areas',
        '',
        '- Performance testing and athlete assessment',
        '- Injury prevention',
        '- Sports injury rehabilitation and return to play',
        '- Post-surgical rehabilitation, including ACL',
        '- Strength and conditioning and exercise prescription',
        '- Athlete monitoring and load management',
        '- Sports physiotherapy',
        '',
        '## Sports',
        '',
        '- ' + ', '.join(KEYWORDS_EN['Sports']),
        '',
        '## Pages',
        '',
        f'- [Programma Performance (English)]({BASE}/): home page and frequently asked questions',
        f'- [بروغراما للأداء (Arabic)]({BASE}/ar/): الصفحة الرئيسية والأسئلة الشائعة',
        '',
        '## Keywords (English)',
        '',
    ]
    for group, words in KEYWORDS_EN.items():
        lines.append(f'- {group}: ' + ', '.join(words))
    lines += ['', '## الكلمات المفتاحية (العربية)', '']
    for group, words in KEYWORDS_AR.items():
        lines.append(f'- {group}: ' + '، '.join(words))
    lines.append('')
    return '\n'.join(lines)


ROBOTS = f"""# Search engines and AI assistants are welcome.
User-agent: *
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Applebot
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: CCBot
Allow: /

Sitemap: {BASE}/sitemap.xml
"""


def sitemap():
    today = date.today().isoformat()
    alts = (
        f'    <xhtml:link rel="alternate" hreflang="en" href="{BASE}/"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="ar" href="{BASE}/ar/"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/"/>\n'
    )
    urls = ''.join(
        f'  <url>\n    <loc>{BASE}{path}</loc>\n    <lastmod>{today}</lastmod>\n{alts}  </url>\n'
        for path in ('/', '/ar/')
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f'{urls}</urlset>\n'
    )


def page_ld(lang):
    en = lang == 'en'
    url = f'{BASE}/' if en else f'{BASE}/ar/'
    kw = flat(KEYWORDS_EN if en else KEYWORDS_AR)
    data = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        '@id': url + '#page',
        'url': url,
        'name': 'Programma Performance' if en else 'بروغراما للأداء',
        'description': SUMMARY_EN if en else SUMMARY_AR,
        'inLanguage': lang,
        'isPartOf': {'@id': f'{BASE}/#site'},
        'about': {
            '@type': 'Organization',
            '@id': f'{BASE}/#org',
            'name': 'Programma Performance',
            'alternateName': ['Programma', 'بروغراما', 'بروغراما للأداء', 'بروجراما'],
            'url': f'{BASE}/',
            'email': EMAIL,
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Amman', 'addressCountry': 'JO'},
            'slogan': 'Redefining rehabilitation and exercise for athletes and the general population.',
        },
        'audience': [
            {'@type': 'Audience', 'audienceType': a} for a in (
                'Athletes', 'Sports federations', 'National Olympic committees', 'Sports clubs',
                'Sports academies', 'Coaches', 'Strength and conditioning coaches', 'Physiotherapists',
                'Sports medicine doctors', 'Physiotherapy clinics', 'Rehabilitation centres', 'Patients',
            )
        ],
        'keywords': ', '.join(kw),
    }
    body = json.dumps(data, ensure_ascii=False, indent=2)
    return f'<!-- page-ld:start -->\n  <script type="application/ld+json">\n{body}\n  </script>\n  <!-- page-ld:end -->'


def meta_keywords(lang):
    kw = flat(KEYWORDS_EN if lang == 'en' else KEYWORDS_AR)
    content = ', '.join(kw).replace('"', '&quot;')
    return f'<!-- meta-kw:start --><meta name="keywords" content="{content}"><!-- meta-kw:end -->'


def put(text, name, block, before):
    pattern = rf'<!-- {name}:start -->.*?<!-- {name}:end -->'
    if re.search(pattern, text, flags=re.S):
        return re.sub(pattern, lambda _: block, text, flags=re.S)
    assert before in text, f'{before!r} not found'
    return text.replace(before, block + '\n  ' + before, 1)


(SITE / 'llms.txt').write_text(llms_txt())
(SITE / 'robots.txt').write_text(ROBOTS)
(SITE / 'sitemap.xml').write_text(sitemap())

for lang, file in (('en', 'index.html'), ('ar', 'ar/index.html')):
    path = SITE / file
    text = path.read_text()
    text = put(text, 'meta-kw', meta_keywords(lang), '<link rel="canonical"')
    text = put(text, 'page-ld', page_ld(lang), '<!-- Google Analytics')
    if '<link rel="alternate" type="text/plain" href="/llms.txt"' not in text:
        text = text.replace('<meta name="theme-color"',
                            '<link rel="alternate" type="text/plain" href="/llms.txt" title="LLM summary">\n  <meta name="theme-color"', 1)
    path.write_text(text)

print('keywords:', len(flat(KEYWORDS_EN)), 'English,', len(flat(KEYWORDS_AR)), 'Arabic')
print('wrote llms.txt, robots.txt, sitemap.xml, index.html, ar/index.html')
