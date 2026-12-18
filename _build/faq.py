"""Writes the "About" dropdowns and their FAQ search data into both pages.

The questions live here once, so the visible text and the JSON-LD that
Google and AI search read always match. Run: python3 _build/faq.py
"""
import html
import json
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
EMAIL = 'info@programmahq.com'

EN = {
    'file': 'index.html',
    'heading': 'About programma',
    'url': 'https://programmahq.com/',
    'faq': [
        ('What is programma?', ['A fully integrated platform that streamlines the entire rehabilitation '
                                'and performance process.']),
        ('Who is it for?', ['For rehabilitation professionals, sports medicine doctors, clinics, coaches, '
                            'clubs, academies, federations, athletes, and clients.']),
        ('What does it cover?', ['Evidence-based treatment protocols, sport and exercise programming, '
                                 'performance testing, injury prevention, rehabilitation, return to play, '
                                 'strength and conditioning, sports physiotherapy.']),
        ('Which clients?', ['Anyone requiring basic exercise prescription to high-end sports programming.']),
        ('Where?', ['Based in Jordan, working across the Arab world and beyond.']),
    ],
}

AR = {
    'file': 'ar/index.html',
    'heading': 'عن بروغراما',
    'url': 'https://programmahq.com/ar/',
    'faq': [
        ('ما هي بروغراما؟', ['منصّة متكاملة تُبسّط مسار التأهيل والأداء بالكامل.']),
        ('لمن؟', ['لأخصائيي التأهيل، وأطباء الطب الرياضي، والعيادات، والمدربين، والأندية، '
                  'والأكاديميات، والاتحادات، والرياضيين، والعملاء.']),
        ('ماذا تشمل؟', ['بروتوكولات علاج قائمة على الأدلة، وبرمجة التمارين والرياضة، واختبارات الأداء، '
                        'والوقاية من الإصابات، والتأهيل، والعودة إلى الملاعب، والقوة والإعداد البدني، '
                        'والعلاج الطبيعي الرياضي.']),
        ('أي عملاء؟', ['كل من يحتاج إلى وصفة تمارين أساسية وصولًا إلى برمجة رياضية متقدّمة.']),
        ('أين؟', ['مقرّنا الأردن، ونعمل في العالم العربي وحول العالم.']),
    ],
}


def link_email(text):
    safe = html.escape(text)
    return safe.replace(EMAIL, f'<a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a>')


def section(page):
    items = []
    for q, paras in page['faq']:
        body = '\n'.join(f'            <p>{link_email(p)}</p>' for p in paras)
        items.append(
            '        <details>\n'
            f'          <summary>{html.escape(q)}</summary>\n'
            '          <div class="answer">\n'
            f'{body}\n'
            '          </div>\n'
            '        </details>'
        )
    return (
        '<!-- about:start -->\n'
        '      <section class="about" aria-labelledby="about-title">\n'
        f'        <h2 id="about-title">{html.escape(page["heading"])}</h2>\n'
        + '\n'.join(items) + '\n'
        '      </section>\n'
        '      <!-- about:end -->'
    )


def faq_jsonld(page):
    data = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        '@id': page['url'] + '#faq',
        'url': page['url'],
        'inLanguage': 'ar' if page is AR else 'en',
        'publisher': {'@id': 'https://programmahq.com/#org'},
        'mainEntity': [
            {
                '@type': 'Question',
                'name': q,
                'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(paras)},
            }
            for q, paras in page['faq']
        ],
    }
    body = json.dumps(data, ensure_ascii=False, indent=2)
    return f'<!-- faq-ld:start -->\n  <script type="application/ld+json">\n{body}\n  </script>\n  <!-- faq-ld:end -->'


for page in (EN, AR):
    path = SITE / page['file']
    text = path.read_text()

    if '<!-- about:start -->' in text:
        text = re.sub(r'<!-- about:start -->.*?<!-- about:end -->', lambda _: section(page), text, flags=re.S)
    else:
        text = text.replace('    </main>', '      ' + section(page) + '\n    </main>', 1)

    if '<!-- faq-ld:start -->' in text:
        text = re.sub(r'<!-- faq-ld:start -->.*?<!-- faq-ld:end -->', lambda _: faq_jsonld(page), text, flags=re.S)
    else:
        text = text.replace('  <!-- Google Analytics', faq_jsonld(page) + '\n\n  <!-- Google Analytics', 1)

    path.write_text(text)
    print('wrote', page['file'])
