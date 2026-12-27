#!/usr/bin/env python3
"""Build reviewed resource pages. Add an entry only after reviewing its source."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://srisrithakur.com'
REVIEWED = {
    1: ('the-message-volume-1', 'The Message, Volume I',
        'The first volume of The Message presents Sri Sri Thakur Anukulchandra’s sayings in English. The linked file identifies itself as the Centenary Edition. Its introductory essay recounts the writer’s journey from scepticism to meeting Sri Sri Thakur, offering a personal account of the encounter before the collected sayings.',
        'The source archive describes this volume as inspirational utterances for humanity. Readers interested in its historical and devotional setting can begin with the introduction, then explore the sayings in the edition itself.'),
    3: ('the-message-volume-3', 'The Message, Volume III: Love, Service and Activity',
        'The third volume of The Message gathers Sri Sri Thakur Anukulchandra’s dictations on love, service and activity. Its foreword presents love as something expressed through practical care, work and attention to the needs of others.',
        'The foreword connects devotion to a living ideal with the effort to serve people according to their individual needs. This volume offers readers a way to explore how those ideas are presented in the source text.'),
    5: ('the-message-volume-5', 'The Message, Volume V: Principles of Conduct',
        'The fifth volume of The Message collects Sri Sri Thakur Anukulchandra’s dictations on principles of conduct. Its introduction focuses on the formation of character and on consistency between a person’s principles and everyday behaviour.',
        'The introduction discusses qualities such as honesty, responsibility, patience and consideration for others. It also places conduct within the work’s wider understanding of devotion to a living ideal and the growth of one’s surroundings.'),
    4: ('the-message-volume-4', 'The Message, Volume IV: Society and Public Life',
        'The fourth volume of The Message collects Sri Sri Thakur Anukulchandra’s dictations on politics, law and administration, social life, and resistance to evil. Its introduction describes the collection as addressing both individual welfare and the life of society.',
        'The introduction outlines chapters on government and justice, family and social organisation, and responses to wrongdoing. It notes that the individual dictations arose in particular historical circumstances, although those backgrounds are not supplied for each saying.'),
    6: ('the-message-volume-6', 'The Message, Volume VI: Character and Behaviour',
        'The sixth volume of The Message brings together Sri Sri Thakur Anukulchandra’s dictations on character and behaviour. Its introduction considers character through thoughts, words, actions and motives, and their expression in everyday habits.',
        'The introduction presents devotion to a living ideal as central to its understanding of personal development. It also describes the book as depicting varied traits, weaknesses and virtues to encourage reflection on one’s own conduct and relationships.'),
    8: ('the-message-volume-8', 'The Message, Volume VIII: Education and Other Subjects',
        'The eighth volume of The Message gathers Sri Sri Thakur Anukulchandra’s dictations under education, philosophy, science, psychology, health and economics. Its introduction describes these subjects as interconnected aspects of life.',
        'The introduction discusses education in relation to habits, individual abilities and the example of parents and teachers. It introduces sections on philosophical and scientific inquiry as well as health, while presenting the volume from the editor’s devotional perspective.'),
    13: ('lords-prayer', 'Lord’s Prayer: Sri Sri Thakur Anukulchandra',
        'Lord’s Prayer is a collection of prayers attributed to Sri Sri Thakur Anukulchandra. The foreword to the linked edition describes them as originally given in English and intended for devotional use.',
        'The PDF includes a foreword dated 1949 and a publisher’s preface to the second edition dated 1990. Readers can consult the original edition for the prayers and their devotional context.'),
    150: ('in-search-of-life-debesh-patra', 'In Search of Life: Sri Sri Thakur Shows Light',
        'In Search of Life: Sri Sri Thakur Shows Light is an article by Dr. Debesh C. Patra. It presents the author’s interpretation of Sri Sri Thakur Anukulchandra’s ideas as a framework for considering life in contemporary society.',
        'The article is arranged in two parts. The first discusses broad human questions including birth, heredity, destiny and the idea of an avatar; the second turns to personal practice, devotion, social relations and conduct. These are the author’s interpretations, rather than a work authored by Sri Sri Thakur.'),
}

def e(value):
    return html.escape(str(value), quote=True)

def build():
    catalog = json.loads((ROOT / 'data/library/resources.json').read_text(encoding='utf-8'))
    by_id = {int(item['id']): item for item in catalog['resources']}
    for resource_id, (slug, title, intro, context) in REVIEWED.items():
        item = by_id[resource_id]
        if not item['sourceUrl'].startswith('https://srisrithakuranukulchandra.com/'):
            raise ValueError('Unexpected source for ' + str(resource_id))
        url = f'{SITE}/library/{slug}'
        page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Sri Sri Thakur Digital Library</title>
<meta name="description" content="{e(intro[:155])}"><link rel="canonical" href="{e(url)}">
<meta property="og:type" content="article"><meta property="og:title" content="{e(title)}"><meta property="og:url" content="{e(url)}">
<link rel="icon" href="/images/favicon-32.png" sizes="32x32">
<style>body{{margin:0;color:#1f211d;background:#fff;font:16px/1.7 system-ui,sans-serif}}a{{color:#86531f}}header,main,footer{{max-width:760px;margin:auto;padding:24px}}header{{border-bottom:1px solid #ecebe6}}header a{{text-decoration:none;font-weight:600}}main{{padding-top:64px;padding-bottom:80px}}h1{{font-size:clamp(2.2rem,6vw,3.7rem);line-height:1.1;letter-spacing:-.035em}}h2{{margin-top:2.3em}}.eyebrow{{color:#9a5f24;text-transform:uppercase;letter-spacing:.06em;font-size:.75rem}}.lead{{font-size:1.2rem}}.meta{{color:#5a5c56}}.download{{display:inline-block;background:#1f211d;color:white;padding:12px 22px;border-radius:30px;text-decoration:none}}footer{{border-top:1px solid #ecebe6;color:#5a5c56;font-size:.9rem}}:focus-visible{{outline:2px solid #b87532;outline-offset:3px}}</style></head>
<body><header><a href="/">Sri Sri Thakur</a> · <a href="/library">Digital Library</a></header><main>
<p class="eyebrow">{e('Article about Sri Sri Thakur' if resource_id == 150 else 'Thakur’s works')} · English · {e(item['format'].upper())}</p><h1>{e(title)}</h1>
<p class="lead">{e(intro)}</p><h2>About this volume</h2><p>{e(context)}</p>
<p class="meta">This introduction is based on the opening pages of the linked edition and the source collection. The file is hosted by <a href="{e(item['sourcePage'])}">srisrithakuranukulchandra.com</a>; credit and thanks to its contributors.</p>
<h2>Read or download</h2><p>Open the original PDF on the source website. Your browser may offer a download option.</p><p><a class="download" href="{e(item['sourceUrl'])}" rel="noopener noreferrer">Open the original PDF</a></p>
<p><a href="/library">← Return to the library</a></p></main><footer>Independent, non-commercial initiative. Not affiliated with Satsang, Deoghar.</footer></body></html>'''
        path = ROOT / 'library' / slug / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding='utf-8')
    print(f'Built {len(REVIEWED)} reviewed resource pages')

if __name__ == '__main__':
    build()
