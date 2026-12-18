# programmahq.com

Landing page for Programma Performance, served by GitHub Pages.

- `index.html` (English), `ar/index.html` (Arabic), `style.css`
- `llms.txt`, `robots.txt`, `sitemap.xml`: search and AI discovery
- `_build/faq.py`: the About questions, written into both pages
- `_build/seo.py`: keywords, `llms.txt`, `robots.txt`, `sitemap.xml` and page data
- `_build/art/`: sources for `og.png` and the icons

After editing a script, run `python3 _build/faq.py && python3 _build/seo.py`.
Folders starting with `_` are not published.
