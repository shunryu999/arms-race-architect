"""Build the two reading editions, sentence guide and portable archive from archive.json."""
import csv
import json
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://shunryu999.github.io/arms-race-architect/'
archive = json.loads((ROOT / 'archive.json').read_text())
edition = archive['reader_edition']
sources = {s['id']: s for s in archive['sources']}
claims = {c['id']: c for c in archive['homepage_claims']}
beats = edition['beats']
title = edition['title']
dek = claims['T02']['text']
seen = []
aliases = {
    4: ['kissinger'], 5: ['company-interests'], 7: ['critics', 'his-side'],
    8: ['deep-layer'], 9: ['take-action']
}
short = {
    'O04':'Schmidt named Google CEO', 'O12':'The five-game Seoul match', 'O15':'Wuzhen summit announcement',
    'O16':'AlphaGo’s next move', 'K05':'Google in Wuzhen', 'O20':'Google’s bid to return to China',
    'N06':'AI Superpowers', 'O17':'China’s national AI plan', 'O18':'AI and global security keynote',
    'P01':'Pentagon advisory board', 'P04':'FY2019 NDAA, §1051', 'D23':'Initial commission report',
    'P11':'Final report', 'P12':'Appendix E, p. 733', 'P05':'Rebellion founders’ interview',
    'D19':'Rebellion award FA701421C0027', 'N07':'Work elected to the board', 'P14':'SCSP launch',
    'N16':'After the commission', 'K13':'The Age of AI', 'K14':'Genesis', 'D18':'SandboxAQ launch',
    'R19':'CHIPS research award', 'R16':'Army counter-drone agreement', 'R18':'Perennial contract',
    'D22':'Three-year ordering ceiling', 'D21':'Swift Beat memorandum', 'P18':'Letter to Secretary Austin',
    'B01':'Warren presses the Pentagon', 'B02':'Coverage of the Bull Moose report',
    'B03':'Coverage of the Bull Moose report', 'B04':'Eric Schmidt Inc.', 'P22':'Schmidt’s China emails',
    'P21':'China-linked foundation investment', 'N01':'Order to begin bombing Cambodia',
    'N02':'Health effects of the bombing in Cambodia', 'N03':'Playing Both Sides', 'N04':'Withholding index, p. 2',
    'N05':'Agnotology', 'B05':'SD meets with Eric Schmidt', 'N08':'Kissinger’s business in China',
    'N09':'To Dare More Boldly', 'N10':'Ankara memorandum, p. 10', 'N11':'Cold War History',
    'N12':'Kissinger at 100', 'N13':'How to make a FOIA request', 'N14':'Presidents and congressional sessions',
    'N15':'The author’s recollections', 'G01':'AI and Japan’s Fifth Generation', 'O03':'Strategic Computing',
    'B06':'Find elected officials'
}

def link(url, label, cls=''):
    return f'<a class="{escape(cls)}" href="{escape(url, quote=True)}">{label}</a>'

def source_link(key, compact=False):
    s = sources[key]
    caption = short.get(key, s['title']) if compact else s['title']
    citation = link(s['url'], f'<b>{key}</b> · {escape(s["lead_author"])} · <cite>{escape(caption)}</cite>')
    alternatives = {
        'B01': ['CNBC text, mirror'], 'N10': ['FRUS archival reference', 'National Security Archive account'],
        'P01': ['Defense Department copy'], 'P12': ['Budget table, printed p. 733'],
        'P18': ['Senate PDF'], 'D19': ['Treasury award data'],
    }
    if not compact or key in ('B01', 'N10', 'P18', 'P12'):
        for url, label in zip(s.get('alternate_urls', []), alternatives.get(key, [])):
            citation += ' · ' + link(url, label)
    return citation

def source_url(claim):
    ref = claim['link']
    url = sources[ref['source']]['url']
    if ref.get('fragment'):
        url += '#:~:text=' + quote(ref['fragment'], safe='')
    return url

def statement(key, tag='span', extra='', quoted=False):
    c = claims[key]
    seen.append(key)
    txt = escape(c['text'])
    if 'link' in c:
        ref = c['link']
        if 'quote' in ref:
            q = escape(ref['quote'])
            txt = txt.replace(q, link(source_url(c), q))
        else:
            if quoted:
                txt = txt.replace('“','‘').replace('”','’')
            txt = link(source_url(c), ('“'+txt+'”') if quoted else txt)
    elif key == 'S411':
        for book in ('The Age of AI', 'Genesis'):
            txt = txt.replace(book, '<cite>'+book+'</cite>')
    cls = ' '.join(x for x in ('argument' if c['status']=='ARGUMENT' else '', extra) if x)
    return f'<{tag} id="line-{key.lower()}" data-claim="{key}" class="{cls}">{txt}</{tag}>'

def lines(keys):
    return ' '.join(statement(k) for k in keys)

def share():
    email = 'mailto:?subject='+quote(title)+'&body='+quote(BASE, safe='')
    return (f'<div class="share">{link(email, "Share by email")} '
            f'<button type="button" class="copy" data-copy="{BASE}" hidden>Copy link</button>'
            '<output class="copy-status" aria-live="polite"></output></div>')

def header():
    return ('<header class="mast"><div><a class="wordmark" href="index.html">Architect of Annihilation</a>'
            '<nav aria-label="Site"><a href="executive-summary.html">Two-minute version</a>'
            '<a href="archive.html">Research archive</a></nav></div></header>')

def document(page_title, body, page, social=False):
    meta = ''
    if social:
        for key,value in [('og:title',title),('og:description',dek),('og:image',BASE+'assets/next-kissinger-share.jpg'),
                          ('og:image:width','1200'),('og:image:height','630'),('og:image:alt','Eric Schmidt and Ash Carter at the Pentagon'),
                          ('og:type','article'),('og:url',BASE)]:
            meta += f'<meta property="{key}" content="{escape(value,quote=True)}">\n'
        meta += '<meta name="twitter:card" content="summary_large_image">\n'
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{escape(page_title)}</title><meta name="description" content="{escape(dek,quote=True)}">\n{meta}'
            '<link rel="stylesheet" href="homepage.css"><script defer src="reader-links.js"></script></head>\n'
            f'<body data-page="{page}"><a class="skip" href="#main">Skip to content</a>{header()}\n{body}\n'
            '<footer><a href="index.html">The Next Kissinger</a><a href="claim-guide.html">Claim guide</a>'
            '<a href="archive.html#sources">Source library</a></footer></body></html>\n')

def receipt(r):
    seen.append(r['id'])
    links = ''.join('<li>'+source_link(k, True)+'</li>' for k in r['sources'])
    return (f'<article class="receipt" data-claim="{r["id"]}" id="line-{r["id"].lower()}">'
            f'<p class="receipt-date">{escape(r["date"])}</p><h4>{escape(r["label"])}</h4><ul>{links}</ul></article>')

def paired(label, text):
    return '<div><h4>'+escape(label)+'</h4>'+text+'</div>'

def render_block(block):
    kind, keys, label = block['kind'], block['lines'], escape(block['label'])
    if kind in ('prose','pull'):
        return f'<p class="{kind}">{lines(keys)}</p>'
    if kind=='scene':
        return f'<div class="scene"><h3>{label}</h3><p>{lines(keys)}</p></div>'
    if kind=='redaction':
        return ('<figure class="redaction"><small>Illustration of the withholding</small><div aria-hidden="true" class="bars"><i></i><i></i><i></i></div>'
                f'<figcaption>{lines(keys)}</figcaption></figure>')
    if kind=='quote':
        return f'<figure class="testimony"><figcaption>{label}</figcaption>'+statement(keys[0],'blockquote',quoted=True)+link(source_url(claims[keys[0]]),'Read the full sentence ↗','source-jump')+'</figure>'
    if kind=='exchange':
        return ('<div class="exchange"><h3>From the audience</h3><p><b>Questioner</b> '+statement(keys[0],quoted=True)+'</p>'
                '<p>'+statement(keys[1])+'</p>'
                +link(source_url(claims[keys[0]]),'Read the full exchange ↗','source-jump')+'</div>')
    if kind=='prediction':
        return ('<div class="device"><h3>'+label+'</h3><div class="paired">'
                +paired('November 2017 · The prediction','<p>'+statement(keys[0])+'</p>'+link(source_url(claims[keys[0]]),'Read the full prediction ↗','source-jump'))
                +paired('September 2019 · The board seat','<p>'+lines(keys[1:])+'</p>')+'</div></div>')
    if kind=='ledger':
        rows=[]
        for key in keys:
            seen.append(key)
            cells=claims[key]['text'].split(' | ')
            assert len(cells)==4
            rows.append(f'<tr data-claim="{key}" id="line-{key.lower()}"><th scope="row">{escape(cells[0])}</th>'+''.join(f'<td><span class="mobile-label" aria-hidden="true">{col}</span>{escape(c)}</td>' for c,col in zip(cells[1:],('His role','Public money','Date')))+'</tr>')
        return ('<table class="ledger"><caption>Follow the money</caption><thead><tr><th scope="col">Company</th><th scope="col">His role</th>'
                '<th scope="col">Public money</th><th scope="col">Date</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>')
    if kind=='split':
        return ('<div class="device"><h3 class="sr-only">Public and private records</h3><div class="paired">'
                +paired('In public','<p class="date">November 2017</p><p>'+lines(keys[:1])+'</p>')
                +paired('In private','<p class="date">2019 · reported April 2024</p><p>'+lines(keys[1:])+'</p>')+'</div></div>')
    if kind=='memcon':
        return ('<figure class="testimony"><figcaption>Ankara memorandum · page 10</figcaption>'
                +''.join(statement(k,'blockquote',quoted=True) for k in keys)+'</figure>')
    if kind=='defense':
        return '<aside class="defense"><h3>The view from above</h3><p>'+lines(keys)+'</p></aside>'
    if kind=='terms':
        out=[]
        for key in keys[1:]:
            seen.append(key)
            term,action=claims[key]['text'].split(' | ')
            out.append(f'<li id="line-{key.lower()}" data-claim="{key}"><b>{escape(term)}</b>{escape(action)}</li>')
        return '<div class="terms">'+statement(keys[0],'h3')+'<ol>'+''.join(out)+'</ol></div>'
    if kind=='history':
        return '<p class="prose">'+lines(keys)+'</p>'+link('archive.html#japan','The first time they did this: Japan’s Fifth Generation and the AI scare of the 1980s →','further')
    if kind=='action':
        return ('<aside class="actions"><h3>What you can do</h3><p>'+lines(keys)+'</p><div class="action-links">'
                +link(sources['B06']['url'],'Find your representatives')+link(sources['N13']['url'],'How to file a FOIA request')
                +link(sources['B07']['url'],'Join the Zen at the Edge of the World mailing list')+link('archive.html','Read the full archive')+'</div>'+share()+'</aside>')
    raise ValueError(kind)

def chapter(b):
    anchors=''.join('<span class="anchor" id="'+a+'"></span>' for a in aliases.get(b['number'],[]))
    body='\n'.join(render_block(g) for g in b['blocks'] if g['kind']!='action')
    if b['number']==3: body+=link('alphago-decisions.html','The loop: the full record →','further')
    cards=''.join(receipt(r) for r in b['receipts'])
    under=('<aside class="waterline"><h3>Below the waterline</h3><p>'+lines(b['gaps'])+'</p></aside>') if b['gaps'] else '<hr class="tidemark">'
    actions=''.join(render_block(g) for g in b['blocks'] if g['kind']=='action')
    name=statement('S700') if b['number']==7 else escape(b['title'])
    return (f'<section class="beat" id="{b["slug"]}" aria-labelledby="beat-{b["number"]}">{anchors}'
            f'<h2 id="beat-{b["number"]}">{name}</h2><div class="narrative">{body}</div>'
            f'<aside class="receipts"><h3>Receipts</h3><div>{cards}</div></aside>{under}{actions}</section>')

hero=('<header class="hero" id="overview"><div class="hero-copy" id="story-title">'+statement('T01','h1')+statement('T02','p','dek')+statement('T03','p','byline')+'</div>'
      '<figure><img src="assets/schmidt-carter-pentagon.jpg" width="1000" height="666" fetchpriority="high" alt="Eric Schmidt, left, shaking hands with Ash Carter at the Pentagon.">'
      '<figcaption>'+statement('T04')+' '+statement('T05','span','credit')+' '+link(sources['B05']['url'],'B05 · Adrian Cadiz, SD meets with Eric Schmidt')+'</figcaption></figure></header>')
contents='<details class="contents"><summary>In this story</summary><ol>'+''.join(f'<li>{link("#"+b["slug"],escape(b["title"]))}</li>' for b in beats)+'</ol></details>'
story='<main id="main" tabindex="-1">'+hero+contents+'\n'+'\n'.join(chapter(b) for b in beats)+'</main>'
assert len(seen)==len(set(seen)) and set(seen)==set(claims), 'Every active sentence or receipt needs one guide row'
(ROOT/'index.html').write_text(document(title,story,'story',social=True))

def guide_row(k):
    c=claims[k]
    refs=''.join('<li>'+source_link(s)+'</li>' for s in c['sources'])
    locator=link('index.html#line-'+k.lower(),escape(c['section']))
    detail='<small>'+escape(c['note'])+'</small>' if c['note'] else ''
    return (f'<tr id="{k.lower()}"><th scope="row">{k}<small>{locator}</small></th><td>{escape(c["text"])}{detail}</td>'
            f'<td><b class="status">{c["status"]}</b></td><td><ul>{refs}</ul></td></tr>')
guide=('<main id="main" class="reference"><h1>Claim guide</h1><p>Each row links a sentence, excerpt or receipt to its place in the story. '
       'FACT identifies a documented statement or an attributed account. ARGUMENT marks Garvey’s reading. GAP identifies a limit in the public record.</p>'
       '<p id="author-note"><b>Author’s source note · N15</b> Shunryu Garvey supplied the Stanford recollection and the 2018 market conversation for this essay. '
       'The words attributed to the other person are reproduced from Garvey’s memory. The person is anonymous.</p>'
       '<table><caption>The Next Kissinger · sentence-by-sentence evidence</caption><thead><tr><th scope="col">Location</th><th scope="col">Statement</th>'
       '<th scope="col">Status</th><th scope="col">Source ID, author and title</th></tr></thead><tbody>'+''.join(guide_row(k) for k in seen)+'</tbody></table></main>')
(ROOT/'claim-guide.html').write_text(document('Claim guide — '+title,guide,'guide'))

bullets=[
    ('the-loop','At Wuzhen, Schmidt encouraged Chinese firms to use Google’s AI software. Months later he cited Chinese scientists’ attendance there in his case for U.S. action.'),
    ('the-machine','Schmidt and Robert Work led the commission that proposed $62 billion for non-defense AI research over five years. Schmidt later funded a private successor modeled on Kissinger’s Cold War project.'),
    ('the-money','Schmidt sat on Rebellion Defense’s board, backed Perennial Autonomy, chaired SandboxAQ and signed a Ukrainian drone-production agreement for Swift Beat. Ukraine said it would get the drones at cost.'),
    ('what-they-let-you-see','The commission identified 38 pages of financial disclosure. Its public records index says it withheld every page in response to a Freedom of Information Act request.'),
    ('next-forty-years','Across four administrations, Schmidt moved among federal boards, private policy work and defense companies. Garvey argues that these institutions can sustain an arms race for decades.')
]
summary=('<main id="main" class="short-read"><a href="index.html">← The Next Kissinger</a><h1>The two-minute version</h1><ul>'+
         ''.join(f'<li>{escape(t)} {link("index.html#"+slug,"Read the receipts →")}</li>' for slug,t in bullets)+'</ul>'+share()+'</main>')
(ROOT/'executive-summary.html').write_text(document('The two-minute version — '+title,summary,'summary'))
(ROOT/'data.js').write_text('window.ARCHIVE = '+json.dumps(archive,ensure_ascii=False,indent=2).replace('</','<\\/')+';\n')
fields=['id','title','publisher','published_date','event_date','url','type','verification','accessed_date','summary','supports','limits','locator','tags','lead_author']
with (ROOT/'sources.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fields,extrasaction='ignore',lineterminator='\n')
    writer.writeheader()
    for s in archive['sources']:
        writer.writerow({**s,'tags':'; '.join(s.get('tags',[]))})
