#!/usr/bin/env python3
"""Build a metadata-based public page for every unreviewed catalog item."""
import html
import json
import importlib.util
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://srisrithakur.com'
spec = importlib.util.spec_from_file_location('reviewed_resources', ROOT / 'tools/build-resource-pages.py')
reviewed_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reviewed_module)
REVIEWED = reviewed_module.REVIEWED

def esc(value):
    return html.escape(str(value or ''), quote=True)

def safe(url):
    try:
        return url if urlsplit(url).scheme in ('http', 'https') and urlsplit(url).netloc else ''
    except ValueError:
        return ''

def build():
    data = json.loads((ROOT / 'data/library/resources.json').read_text(encoding='utf-8'))
    resources = data['resources']
    ids = [int(item['id']) for item in resources]
    if len(ids) != len(set(ids)) or len(ids) != data['resourceCount']:
        raise ValueError('Catalog IDs or count are inconsistent')
    sitemap = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
    start, end = '<!-- CATALOG PAGES START -->', '<!-- CATALOG PAGES END -->'
    if start in sitemap:
        sitemap = sitemap[:sitemap.index(start)] + sitemap[sitemap.index(end)+len(end):]
    entries = []
    for item in resources:
        rid = int(item['id'])
        slug = REVIEWED[rid][0] if rid in REVIEWED else f'resource-{rid}'
        if rid in REVIEWED:
            continue
        title, group, category = item['title'], item['group'], item['category']
        language, fmt = item.get('language') or 'Unspecified', item.get('format') or 'Link'
        url, source_page = safe(item.get('sourceUrl', '')), safe(item.get('sourcePage', ''))
        canonical = f'{SITE}/library/{slug}'
        host = urlsplit(url).netloc if url else ''
        description = f'{title} is listed in {category or group}, in the Sri Sri Thakur resource catalog.'
        source_credit = f'<p>Source: <a href="{esc(source_page or url)}" rel="noopener noreferrer">{esc(host)}</a>.</p>' if url else '<p>The catalog does not include a source link for this item.</p>'
        action = f'<p><a class="button" href="{esc(url)}" rel="noopener noreferrer">Open original resource</a></p><p>The resource opens on its original website; download availability depends on that site.</p>' if url else '<p>A resource link is not currently available.</p>'
        page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Sri Sri Thakur Digital Library</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{esc(canonical)}"><link rel="icon" href="/images/favicon-32.png" sizes="32x32"><style>body{{margin:0;color:#1f211d;background:white;font:16px/1.7 system-ui,sans-serif}}a{{color:#86531f}}header,main,footer{{max-width:760px;margin:auto;padding:24px}}header{{border-bottom:1px solid #ecebe6}}main{{padding-top:64px;padding-bottom:80px}}h1{{font-size:clamp(2.2rem,6vw,3.7rem);line-height:1.1;letter-spacing:-.035em}}h2{{margin-top:2em}}.eyebrow{{color:#9a5f24;text-transform:uppercase;letter-spacing:.06em;font-size:.75rem}}.lead{{font-size:1.2rem}}.button{{display:inline-block;background:#1f211d;color:white;padding:12px 22px;border-radius:30px;text-decoration:none}}footer{{border-top:1px solid #ecebe6;color:#5a5c56;font-size:.9rem}}</style></head><body><header><a href="/">Sri Sri Thakur</a> · <a href="/library">Digital Library</a></header><main><p class="eyebrow">{esc(group)} · {esc(fmt.upper())}</p><h1>{esc(title)}</h1><p class="lead">{esc(description)}</p><h2>Resource details</h2><p>Collection: {esc(category or group)}<br>Language: {esc(language)}<br>Format: {esc(fmt)}</p><p>A detailed introduction is awaiting review of the source.</p>{source_credit}<h2>Open the resource</h2>{action}<p><a href="/library">← Return to the library</a></p></main><footer>Independent, non-commercial initiative. Not affiliated with Satsang, Deoghar.</footer></body></html>'''
        path = ROOT / 'library' / slug / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding='utf-8')
        entries.append(f'  <url><loc>{canonical}</loc></url>')
    block = start + '\n' + '\n'.join(entries) + '\n' + end + '\n'
    if '</urlset>' not in sitemap:
        raise ValueError('Sitemap is missing its closing tag')
    (ROOT / 'sitemap.xml').write_text(sitemap.replace('</urlset>', block + '</urlset>'), encoding='utf-8')
    print(f'Built {len(entries)} catalog pages; {len(REVIEWED)} reviewed pages retained')

if __name__ == '__main__':
    build()
