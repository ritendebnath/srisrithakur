#!/usr/bin/env python3
"""Build a metadata-based public page for every unreviewed catalog item."""
import html
import json
import importlib.util
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://srisrithakur.com'
spec = importlib.util.spec_from_file_location('reviewed_resources', ROOT / 'tools/build-resource-pages.py')
reviewed_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reviewed_module)
REVIEWED = reviewed_module.REVIEWED
INTRODUCTIONS = {
    301: ('Where Do We Begin From? is an essay by Dr. D. C. Patra about development, governance and the search for solutions to social problems.', 'The author begins with observations from a policy conference and argues that Sri Sri Thakur Anukulchandra’s ideas can offer a framework for practical contributions to social well-being.'),
    302: ('Love & Lore - the Twin Twinkles is a devotional essay by Dr. D. C. Patra on qualities he associates with Sri Sri Thakur Anukulchandra.', 'The writer reflects on love, joy and the relationship between Thakur and devotees, presenting these qualities through personal belief and devotional imagery.'),
    303: ('You Do Exist and So… is a devotional essay by Dr. D. C. Patra on individual existence and the relationship between a follower and a spiritual guide.', 'The article considers personal responsibility, work, self-development and care for one’s surroundings within the author’s understanding of an ideal-centred life.'),
    304: ('The Generation That Is Destined to Carry the Cross is an essay by Dr. D. C. Patra about generations of Sri Sri Thakur Anukulchandra’s followers.', 'The author describes his generation as a bridge between people who met Thakur and future readers who will know him through history and literature. Its reflections on his passing express the author’s devotional perspective.'),
    305: ('Conscious Capitalism and Swastyayani is an essay by Dr. D. C. Patra comparing ideas in contemporary business discussion with his understanding of Sri Sri Thakur Anukulchandra’s economic outlook.', 'The author discusses service, organizational culture and Swastyayani as a proposed framework for community well-being. The comparisons and claims about economic outcomes are the author’s own.'),
    306: ('People Suffer Owing to Leaders’ Mistakes is an essay by Dr. D. C. Patra on political leadership, historical change and the effects of upheaval on ordinary people.', 'Prompted by works about Indian independence and partition, the writer reflects on the gap between leaders’ intentions and outcomes, and on the burdens borne by families and communities.'),
    307: ('Culture at Workplace is a paper by Dr. D. C. Patra examining the relationship between professional conduct, organizations and broader social culture.', 'Its introduction outlines three parts: a discussion of cultural foundations, an analysis of corruption, and a case study of work culture in the Indian army. The paper presents the author’s proposed interpretation of these connections.'),
    308: ('Devotion Makes It Easy is a devotional essay by Dr. D. C. Patra about faith and the challenges of thinking about religion.', 'The author responds to a published interview with philosopher Alain de Botton and explains how devotion and practical conduct fit within his understanding of Sri Sri Thakur Anukulchandra’s teachings.'),
    309: ('Those of Us, Who… is a devotional essay by Dr. D. C. Patra on faith, personal responsibility and being a follower of Sri Sri Thakur Anukulchandra.', 'The writer argues against simple comparisons between spiritual communities and emphasizes what individuals make of their beliefs through conduct and experience.'),
    310: ('Sri Sri Thakur Found Meaning in Tradition is an essay by Dr. D. C. Patra on tradition, religious practice and Sri Sri Thakur Anukulchandra’s ideas.', 'The first part considers the relationship between religious principles, practices and institutions. It presents the author’s view of how traditions can retain continuity while responding to changing circumstances.'),
    291: ('Sri Sri Thakur’s Healing Touch & Sterling Job is an article by Dr. D. C. Patra that introduces a remembered account of a devotee’s encounter with Sri Sri Thakur Anukulchandra.', 'The author translates portions of a letter attributed to Gurudas Bandopadhay and published in a Bengali magazine. The personal recollection is presented as a devotee’s account rather than as independently verified history or medical guidance.'),
    292: ('Sri Sri Thakur Goes Well with Einstein is a devotional reflection by Dr. D. C. Patra, prompted by a quotation attributed in a newspaper to Albert Einstein.', 'The author uses the quotation to reflect on the universe, ignorance and spiritual understanding. The comparison expresses his personal interpretation; the essay itself notes uncertainty about the quotation’s original context.'),
    293: ('Labour for Love, subtitled Labour for the Lord, is an essay by Dr. D. C. Patra on the relationship between devotion and work in the life of a follower.', 'The writer discusses istakarma, or work for the Ideal, and considers how practices such as yajan, yaajan and istabhrity may be understood after Sri Sri Thakur’s lifetime.'),
    294: ('Proselytizing - Not in Thakur’s Vocabulary is an essay by Dr. D. C. Patra about religious identity and following Sri Sri Thakur Anukulchandra.', 'The author argues that accepting Thakur as a spiritual guide need not require abandoning one’s inherited religious affiliation. The article presents this as his interpretation of Thakur’s outlook.'),
    295: ('God Manages Human Weakness is an essay by Dr. D. C. Patra that reflects on human weakness and religious belief.', 'Beginning with a reported remark from a letter by Albert Einstein, the author discusses the idea of human limitations and his understanding of how faith and a spiritual ideal may address them.'),
    296: ('Who Made Statue out of Thakur? is a devotional essay by Dr. D. C. Patra on how followers remember and relate to Sri Sri Thakur Anukulchandra.', 'The writer contrasts a living relationship with an ideal against a merely static image, and reflects on the human and divine dimensions that devotees associate with Thakur.'),
    297: ('Is Thakur off the Scene and out of Touch? is an essay by Dr. D. C. Patra addressing later generations of Sri Sri Thakur Anukulchandra’s followers.', 'The author compares the experience of early devotees who met Thakur with the responsibilities of later followers, and discusses his belief that Thakur remains a living ideal.'),
    298: ('Surrender to Thy Ideal is a devotional essay by Dr. D. C. Patra, dated 15 November 2012, on the meaning of surrender in following Sri Sri Thakur Anukulchandra.', 'The author describes surrender as active acceptance expressed through belief and conduct, rather than passivity. The essay relates this interpretation to adherence, work and the responsibilities of followers.'),
    299: ('Does Knowing Thakur Mean Everything to Us? is a devotional essay by Dr. D. C. Patra about the ways followers come to understand Sri Sri Thakur Anukulchandra.', 'The writer frames the discussion through the idea of revelation and recalls episodes from Thakur’s life as understood by devotees. The narrative and theological claims are the author’s perspective.'),
    300: ('Sri Sri Thakur in Everything is an article by Dr. D. C. Patra reflecting on care for nature, animals and the surrounding environment.', 'The article includes a reported account of a bird shelter at Himaitpur, drawing on a Bengali recollection attributed to Jaylal Roy. Its stories are presented as reported recollections, not independently verified events.'),
    281: ('Thakur - the Beloved is a devotional essay about the relationship between Sri Sri Thakur Anukulchandra and his followers, expressed through the language of love.', 'The author contrasts forms of love shaped by expectation with unconditional love and reflects on how devotion can influence conduct, decisions and service.'),
    282: ('Thakur - the Mystery is a devotional reflection dated 18 June 2012 on the difficulty of fully knowing Sri Sri Thakur Anukulchandra.', 'The author connects the mystery of Thakur with the complexity of life, then asks readers to reflect on how personal experience and conduct shape their understanding.'),
    283: ('Spirituality Simplified is an essay examining approaches to spirituality and the author’s understanding of Sri Sri Thakur Anukulchandra’s example.', 'The article considers the growth and commercialization of spiritual practices and contrasts these trends with the practical, ideal-centred life the writer associates with Thakur.'),
    284: ('Prayer in Essence and in Practice is a reflection on prayer within the author’s understanding of Sri Sri Thakur Anukulchandra’s teachings.', 'The essay presents prayer as involving desire, faith and purposeful action, and discusses the relationship between a devotee’s effort and divine guidance as a devotional belief.'),
    285: ('My Own Thakur is a devotional essay about the sense of personal closeness that followers may feel toward Sri Sri Thakur Anukulchandra.', 'The writer reflects on relationships remembered by earlier disciples and asks how followers who did not meet Thakur can understand intimacy and presence today.'),
    286: ('It Is Double Wonder: Not Single is a two-part devotional essay about Sri Sri Thakur Anukulchandra and human potential.', 'The first part considers qualities the author attributes to Thakur. The second turns to the capacities and possibilities the author sees in each person.'),
    287: ('Can We See a Social Revolution? is an essay relating the author’s observations of Anna Hazare’s anti-corruption movement to ideas associated with Sri Sri Thakur Anukulchandra.', 'The writer reflects on individual character, public mobilization and the use of media and technology in social change. Its contemporary political observations are the author’s perspective at the time of writing.'),
    288: ('Janmastami - Let Us Make It Real is a devotional reflection on the celebration of Krishna Janmashtami and its significance for religious life.', 'The author considers festival practices and the idea of recurring incarnations, connecting these themes to a view of devotion and spiritual renewal.'),
    289: ('India @ 65 - Its Eternal Credo in Question is an Independence Day essay by Dr. D. C. Patra about India’s development and the author’s understanding of Sri Sri Thakur Anukulchandra’s contribution.', 'The article introduces themes of national life, a shared mission and the role of individuals. Its accounts of historical visits and influence are the author’s claims and are not independently established by this catalog summary.'),
    290: ('Mission Mars & Mission Man is an essay by Dr. D. C. Patra comparing scientific exploration with the development of human potential.', 'The author uses the Mars mission as a starting point for a devotional reflection on curiosity, science and the “man-making” mission he associates with Sri Sri Thakur Anukulchandra. Historical and scientific claims are presented as the writer’s interpretation.'),
    271: ('How Sri Sri Thakur Might Be Feeling Now? is a reflection dated 1 April 2012 on discipleship and the responsibilities of followers of Sri Sri Thakur Anukulchandra.', 'The writer questions whether belonging to a spiritual community is itself a mark of superiority, and calls instead for introspection, personal transformation and conduct that benefits one’s surroundings.'),
    272: ('This document records a speech delivered by Dr. D. C. Patra at the Sri Sri Thakur Anukul Chandra Research Academy in Kolkata on 8 April 2012, during a programme marking Prafulla Kumar Das’s birth centenary.', 'The speech reflects on Sri Sri Thakur’s life, his legacy after 1969 and the responsibilities of devotees. It speaks from the author’s devotional perspective and addresses an audience gathered to commemorate an associate of Thakur.'),
    273: ('What Are These Temples For? is a 2012 reflection on temples dedicated to Sri Sri Thakur Anukulchandra and the ways devotees preserve his image and teachings.', 'The author describes temple complexes and their uses, then asks how symbolic worship relates to following an ideal in everyday life. The article raises these questions as a matter for reflection rather than a simple opposition to temples.'),
    274: ('Thakur and the World: Poles Apart? examines the writer’s perception of tensions between Sri Sri Thakur Anukulchandra’s movement and the wider society.', 'The article offers the author’s account of the movement’s spread, the varied backgrounds of followers and their reasons for approaching Thakur. Its historical characterisations and estimates are the writer’s own and should be read in that context.'),
    275: ('Ten Reasons as to Why Sri Sri Thakur Is Not So Popular? is an essay asking why the author believes Sri Sri Thakur Anukulchandra and his message were less widely known than expected.', 'The writer explores possible explanations, including approaches to publicity, personal contact and the role of disciples in communicating a spiritual message. The premise and explanations are presented as the author’s perspective.'),
    276: ('Come to Me is a devotional reflection dated 7 May 2012 on Sri Sri Thakur Anukulchandra’s invitation to followers and the idea of receiving grace.', 'Using images of sunlight and rain, the author considers openness, readiness and responsibility as conditions for receiving and using spiritual guidance. The article expresses the writer’s devotional beliefs.'),
    277: ('Dayal (Gracious) Thakur is a devotional essay dated 14 May 2012 about the meaning of the epithet “Dayal” for followers of Sri Sri Thakur Anukulchandra.', 'The writer asks how grace might be understood and recognised, referring to accounts of compassion and help, and connects receiving grace with faith and action. These are the author’s reflections rather than independently verified claims.'),
    278: ('125th Anniversary is a short reflection, dated 20 May 2012, on the significance of Sri Sri Thakur Anukulchandra’s 125th birth-anniversary year.', 'The author notes contemporary celebrations and asks readers to reflect on the responsibility of devotees to carry the mission forward. The article leaves that question open rather than setting out a detailed programme.'),
    279: ('The Arbiter is a reflection dated 27 May 2012 that begins with a reported encounter involving Sri Sri Thakur Anukulchandra and the wife of Edmund Spencer.', 'The author discusses Spencer and Ray Hauserman as devotees and uses the reported exchange about a horoscope to reflect on faith and destiny. The anecdote is presented as the author’s account, not as an independently established event.'),
    280: ('Thakur’s Smile is a devotional reflection dated 3 June 2012 on how the writer understands Sri Sri Thakur Anukulchandra’s smile and its meaning for devotees.', 'The article moves from photographs and recollections of Thakur to the writer’s interpretation of joy, reassurance and spiritual transformation. Its descriptions express a devotee’s perspective.'),
    10: ('Chalar Saathi, presented in the linked English edition as Companion on the Way, is a collection of Sri Sri Thakur Anukulchandra’s sayings. The document names Satsang Publishing House, Deoghar, as publisher.', 'The edition begins with a section titled The Revealed and presents its material in short, numbered poetic passages. Readers can explore the original text for its devotional imagery and reflections on the Word, existence and becoming.'),
    11: ('Glowing Go of Life, Volume I is an English collection of messages of Sri Sri Thakur Anukulchandra published by Satsang Publishing House. Its introduction relates the collection to the Bengali work Jeevan-Deepti.', 'The introduction says the messages were selected from different books around the interdependence of people and the relationship between individual and collective well-being. It also identifies the people involved in compiling and translating the collection.'),
    12: ('Glowing Go of Life, Volume II, also identified as Jeevan-Deepti, is an English collection published by Satsang Publishing House. The linked edition lists topics connected with devotion, community and spiritual leadership.', 'Its contents include Istabhriti and Swastyayani, what happens after a prophet’s passing, the acharyya, and resistance to evil. A glossary follows the selections in the edition.'),
    14: ('Magna Dicta is a collection of numbered English sayings attributed in the linked edition to Sri Sri Thakur Anukulchandra. The sayings are presented as compact statements and verse-like passages.', 'The opening selections touch on character, love, service and adherence to an ideal. The individual passages can be read in the original document, where their wording and sequence are preserved.'),
    15: ('Narir-Niti, titled Woman’s Code in the linked English edition, presents sayings of Sri Sri Thakur Anukulchandra concerning women, conduct and service. The edition identifies Satsang Publishing House as publisher.', 'The text is arranged as short numbered passages and includes discussion of care, work and relationships. Its guidance reflects the social and devotional perspectives of its edition and is best read in that context.'),
    2: ('The Message, Volume II brings together Sri Sri Thakur Anukulchandra’s English dictations on Dharma, the Ideal and their pursuit. The foreword explains how the sayings were arranged into a series of volumes by subject.', 'The foreword presents Dharma as concerned with sustaining and nurturing individual and collective life. It describes devotion to an Ideal and practical disciplines such as prayer, meditation, service and self-examination as themes in the volume.'),
    7: ('The Message, Volume VII is a collection of Sri Sri Thakur Anukulchandra’s English sayings. The linked centenary edition groups its material under topics including varna, culture, tradition, marriage, heredity and family life.', 'The edition’s opening list also names genetics and eugenics among its subjects. The material reflects its own historical and devotional context; its claims about heredity and social classification should not be treated as current scientific or medical guidance.'),
    9: ('The Message, Volume IX is a collection of English sayings attributed to Sri Sri Thakur Anukulchandra. The linked document identifies itself as a birth-centenary edition.', 'The text includes sections titled Universal Law and Miscellaneous. Readers can consult the original edition for the individual sayings and their arrangement.'),
    251: ('Beauty and Bliss: Contemporary Works on Sri Sri Thakur Anukul Chandra is a collection by Dr. Debesh C. Patra. Its preface introduces the book as a gathering of articles written from the author’s experience and reflection on Sri Sri Thakur.', 'The preface considers the continuing influence of a spiritual teacher and the role devotees see for themselves in carrying that work forward. It describes the individual pieces as contemporary writings arising from experience, reflection and creative effort.'),
    267: ('The Future, Fate and Fulfilment for 2026 is a New Year reflection by Dr. Debesh Patra, presented on behalf of the Institute of Indo-Aryan Studies and dated 31 December 2025.', 'The article reflects on uncertainty, technological and geopolitical change, and the need for introspection. From a devotional perspective, its author considers the relationship between fate, personal effort and Sri Sri Thakur Anukulchandra’s guidance.'),
    270: ('Reflection, Transmission, and the Philosophy of Thakur is a paper by Dr. Debesh Patra, offered by the Institute of Indo-Aryan Studies for Pahila Baisakh in April 2025.', 'The paper uses reflection and transmission of light and energy as analogies for how the author understands a spiritual teacher’s influence. Its sections explore receptivity, Sri Sri Thakur’s mission and the potential of humanity; the comparison is presented as the author’s philosophical interpretation.'),
    241: ('Satyanusaran, also known in English as The Pursuit of Truth, presents Sri Sri Thakur Anukulchandra’s reflections on spiritual life and conduct. The linked English edition begins with an account of how the work came to be written.', 'The introduction relates that Atulchandra Bhattacharya asked Thakur to record his thoughts, which he wrote in a notebook at Himaitpur. The book then offers reflections for readers seeking to put its ideas into practice.'),
    256: ('Destiny Demystified is a book by Dr. Debesh C. Patra, published by the Institute of Indo-Aryan Studies, that discusses destiny through Sri Sri Thakur Anukulchandra’s perspective.', 'Its contents include a case study, chapters on destiny and disease, and appendices on death and correspondence. The book presents a devotional interpretation; its discussions of illness and treatment should not replace medical care.'),
}

def esc(value):
    return html.escape(str(value or ''), quote=True)

def safe(url):
    try:
        return url if urlsplit(url).scheme in ('http', 'https') and urlsplit(url).netloc else ''
    except ValueError:
        return ''

def make_slug(item):
    def words(text):
        ascii_text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()
        return re.sub(r'[^a-z0-9]+', '-', ascii_text).strip('-')
    title = words(item.get('title', ''))
    if len(re.sub(r'[^a-z]', '', title)) < 3:
        title = words(item.get('category', '')) or words(item.get('group', '')) or 'resource'
    language = words(item.get('language', '')) if item.get('language') not in ('', 'Unspecified') else ''
    base = '-'.join(filter(None, (title[:70].strip('-'), language)))
    return f'{base}-{int(item["id"])}'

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
    entries, redirects = [], []
    for item in resources:
        rid = int(item['id'])
        slug = REVIEWED[rid][0] if rid in REVIEWED else item.get('detailSlug') or make_slug(item)
        item['detailSlug'] = slug
        if rid in REVIEWED:
            continue
        title, group, category = item['title'], item['group'], item['category']
        language, fmt = item.get('language') or 'Unspecified', item.get('format') or 'Link'
        url, source_page = safe(item.get('sourceUrl', '')), safe(item.get('sourcePage', ''))
        canonical = f'{SITE}/library/{slug}'
        host = urlsplit(url).netloc if url else ''
        description = INTRODUCTIONS.get(rid, (f'{title}. {category or group}. {language}; {fmt}. Explore the catalog record and original source.', ''))[0]
        introduction = (f'<h2>Summary</h2><p>{esc(INTRODUCTIONS[rid][1])}</p>' if rid in INTRODUCTIONS else '<p>A detailed introduction is awaiting review of the source.</p>')
        source_credit = f'<p>Source: <a href="{esc(source_page or url)}" rel="noopener noreferrer">{esc(host)}</a>.</p>' if url else '<p>The catalog does not include a source link for this item.</p>'
        action = f'<p><a class="button" href="{esc(url)}" rel="noopener noreferrer">Open original resource</a></p><p>The resource opens on its original website; download availability depends on that site.</p>' if url else '<p>A resource link is not currently available.</p>'
        page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Sri Sri Thakur Digital Library</title><meta name="description" content="{esc(description[:200])}"><link rel="canonical" href="{esc(canonical)}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description[:200])}"><meta property="og:url" content="{esc(canonical)}"><meta name="twitter:card" content="summary"><link rel="icon" href="/images/favicon-32.png" sizes="32x32"><style>body{{margin:0;color:#1f211d;background:white;font:16px/1.7 system-ui,sans-serif}}a{{color:#86531f}}header,main,footer{{max-width:760px;margin:auto;padding:24px}}header{{border-bottom:1px solid #ecebe6}}main{{padding-top:64px;padding-bottom:80px}}h1{{font-size:clamp(2.2rem,6vw,3.7rem);line-height:1.1;letter-spacing:-.035em}}h2{{margin-top:2em}}.eyebrow{{color:#9a5f24;text-transform:uppercase;letter-spacing:.06em;font-size:.75rem}}.lead{{font-size:1.2rem}}.button{{display:inline-block;background:#1f211d;color:white;padding:12px 22px;border-radius:30px;text-decoration:none}}footer{{border-top:1px solid #ecebe6;color:#5a5c56;font-size:.9rem}}</style></head><body><header><a href="/">Sri Sri Thakur</a> · <a href="/library">Digital Library</a></header><main><p class="eyebrow">{esc(group)} · {esc(fmt.upper())}</p><h1>{esc(title)}</h1><p class="lead">{esc(description)}</p>{introduction}<h2>Resource details</h2><p>Collection: {esc(category or group)}<br>Language: {esc(language)}<br>Format: {esc(fmt)}</p>{source_credit}<h2>Open the resource</h2>{action}<p><a href="/library">← Return to the library</a></p></main><footer>Independent, non-commercial initiative. Not affiliated with Satsang, Deoghar.</footer></body></html>'''
        path = ROOT / 'library' / slug / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding='utf-8')
        entries.append(f'  <url><loc>{canonical}</loc></url>')
        redirects.append(f'/library/resource-{rid} /library/{slug} 301')
        for old_slug in item.get('previousSlugs', []):
            if old_slug != slug:
                redirects.append(f'/library/{old_slug} /library/{slug} 301')
    block = start + '\n' + '\n'.join(entries) + '\n' + end + '\n'
    if '</urlset>' not in sitemap:
        raise ValueError('Sitemap is missing its closing tag')
    (ROOT / 'sitemap.xml').write_text(sitemap.replace('</urlset>', block + '</urlset>'), encoding='utf-8')
    redirects_path = ROOT / '_redirects'
    rules = redirects_path.read_text(encoding='utf-8')
    rs, re_ = '# CATALOG REDIRECTS START', '# CATALOG REDIRECTS END'
    if rs in rules:
        rules = rules[:rules.index(rs)] + rules[rules.index(re_)+len(re_):]
    redirects_path.write_text(rules.rstrip()+'\n\n'+rs+'\n'+'\n'.join(redirects)+'\n'+re_+'\n', encoding='utf-8')
    (ROOT / 'data/library/resources.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')
    print(f'Built {len(entries)} catalog pages; {len(REVIEWED)} reviewed pages retained')

if __name__ == '__main__':
    build()
