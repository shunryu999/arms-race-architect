"""Build the static reader edition and its evidence table from archive.json."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json
import csv

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'archive.json').read_text())
sources = {r['id']: r for r in data['sources']}
claims = {r['id']: r for r in data['homepage_claims']}
public_url = 'https://shunryu999.github.io/arms-race-architect/'
used = []

def citation(source_id):
    s = sources[source_id]
    ref = f'<a href="{escape(s["url"], quote=True)}"><b>{source_id}</b> · {escape(s["lead_author"])} · <cite>{escape(s["title"])}</cite></a>'
    if source_id in ('B01','P12','D19','P18','P01') and s.get('alternate_urls'):
        label = {'B01':'Read the reproduced CNBC text','P12':'Read the table on p. 733','D19':'See Treasury’s award data','P18':'Read the Senate PDF','P01':'Read the Defense Department copy'}[source_id]
        ref += f' <a class="alternate" href="{escape(s["alternate_urls"][-1], quote=True)}">{label}</a>'
    return ref

def evidence(*ids):
    keys = list(dict.fromkeys(sid for id in ids for sid in claims[id]['sources']))
    return '<details class="evidence"><summary>Sources</summary><ul>'+''.join('<li>'+citation(sid)+'</li>' for sid in keys)+'</ul></details>'

def line(id, tag='p', style='', url=None):
    used.append(id)
    content = escape(claims[id]['text'])
    if id in ('H23','H24'):
        for title in ('The Age of AI','Genesis'):
            content = content.replace(title,f'<cite>{title}</cite>')
    if url:
        content = f'<a href="{escape(url,quote=True)}">{content}</a>'
    if tag == 'blockquote':
        content = '“'+content+'”'
    return f'<{tag} class="{style}" data-claim="{id}">{content}</{tag}>'

def card(title, ids):
    a,b,c=ids
    return (f'<article class="company"><h3>{title}</h3>'+line(a)+
            '<details class="record-panel"><summary>What the record shows / What it doesn’t</summary>'+
            '<div><h4>What the record shows</h4>'+line(b)+'<h4>What it doesn’t show</h4>'+line(c)+'</div></details>'+evidence(a,b,c)+'</article>')

def header():
    return ('<header class="mast"><div class="mast-inner"><a class="wordmark" href="index.html">Architect of Annihilation</a>'
            '<nav aria-label="Main navigation"><a href="index.html#company-interests">Money trail</a>'
            '<a href="index.html#his-side">His side</a><a href="archive.html">Research archive <span aria-hidden="true">↗</span></a></nav></div></header>')

def document(title, body,script=''):
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(title)}</title><meta name="description" content="Read the records on Eric Schmidt, federal AI policy and the companies he backed.">'
            '<link rel="stylesheet" href="homepage.css">'+script+'</head><body><a class="skip" href="#main">Skip to the story</a>'+header()+body+
            '<footer class="bottom"><span>Shunryu Garvey</span><nav aria-label="Footer"><a href="claim-guide.html">Homepage claim table</a> · <a href="archive.html#sources">Source library</a></nav></footer></body></html>')

hero = ('<main id="main" tabindex="-1"><section class="hero" id="overview" aria-labelledby="story-title">'
        '<div class="hero-text"><p class="byline">An investigation by Shunryu Garvey</p>'+
        line('H01','h1').replace('<h1 ','<h1 id="story-title" ')+line('H02','p','dek')+evidence('H01','H02')+'</div>'
        '<figure class="lead-photo"><img src="assets/schmidt-carter-pentagon.jpg" width="1000" height="666" fetchpriority="high" alt="Eric Schmidt and Ash Carter shake hands at the Pentagon.">'
        '<figcaption>'+line('H06','span')+' <span class="credit">Adrian Cadiz / US Department of Defense via DVIDS. Public domain.</span>'+evidence('H06')+'</figcaption></figure>'
        '<div class="hero-pair"><article><h2>His pitch</h2>'+line('H03','blockquote',url=sources['O18']['url'])+
        '<p class="quote-credit">Eric Schmidt · CNAS · November 1, 2017</p>'+line('H04')+evidence('H03','H04')+'</article>'
        '<article><h2>His financial stake</h2>'+line('H05','p','stake')+evidence('H05')+'</article></div></section>')
roles = ('<section class="roles" aria-label="Who decided, who profited and who pays"><article><h2>Who decided?</h2>'+line('H07')+evidence('H07')+'</article>'
         '<article><h2>Who profited?</h2>'+line('H08')+evidence('H08')+'</article>'
         '<article><h2>Who pays?</h2>'+line('H09')+line('H10')+evidence('H09','H10')+'</article></section>')
money = ('<section id="company-interests" class="chapter"><h2>The money trail</h2><div class="companies">'+
         ''.join(card(title,ids) for title,ids in [('Rebellion Defense',('H11','H12','H13')),('Perennial Autonomy',('H14','H15','H16')),
                  ('SandboxAQ',('H17','H18','H19')),('Swift Beat',('H20','H21','H22'))])+'</div></section>')
kissinger = ('<section class="chapter feature" id="kissinger"><div><h2>The next Kissinger?</h2>'+line('H25','p','argument')+'</div><div>'+
             line('H23')+line('H24')+evidence('H23','H24','H25')+'<a class="more" href="alphago-decisions.html#kissinger">Read what they wrote together →</a></div></section>')
critics = ('<section class="chapter" id="critics"><h2>Left and right agree on a question</h2>'+line('H26','p','intro')+evidence('H26')+
           '<div class="voices"><article><h3>Elizabeth Warren</h3>'+line('H27')+evidence('H27')+'</article><article><h3>Bull Moose Project</h3>'+
           line('H28')+evidence('H28')+'</article></div></section>')
defense = ('<section class="chapter" id="his-side"><h2>His side, answered</h2><div class="voices"><article><h3>The defense</h3>'+
           line('H29')+line('H30')+line('H31')+evidence('H29','H30','H31')+'</article><article><h3>Our answer</h3>'+
           line('H33','p','argument')+line('H32')+evidence('H32','H33')+'</article></div></section>')
history = ('<section class="chapter" id="deep-layer"><h2>Why I argue the race was built</h2>'+line('H34','p','intro')+
           '<div class="deep-links"><article><h3><a href="archive.html#japan">The Fifth Generation project</a></h3>'+line('H35')+'</article>'
           '<article><h3><a href="alphago-decisions.html">Which decisions did AlphaGo accelerate?</a></h3>'+line('H36')+'</article>'
           '<article><h3><a href="archive.html#claims">The 12 claims behind the argument</a></h3><p>Read each claim, inspect its sources and see where the evidence runs out.</p>'
           '<a class="more" href="archive.html#timeline-2017-11-01">Jump to Schmidt’s 2017 speech →</a></article></div>'+evidence('H34','H35','H36')+'</section>')
mail_subject=quote('The public record on Eric Schmidt and AI')
actions = ('<section class="chapter actions" id="take-action"><h2>What you can do</h2><div class="action-links">'+
           f'<a href="mailto:?subject={mail_subject}&amp;body={quote(public_url,safe="")}">Share the public archive by email <span aria-hidden="true">↗</span></a>'+
           f'<a href="{escape(sources["B07"]["url"])}">Join the Zen at the Edge of the World mailing list <span aria-hidden="true">↗</span></a>'+
           f'<a href="{escape(sources["B06"]["url"])}">Find your representatives <span aria-hidden="true">↗</span></a></div>'+
           '<p>Ask your representatives which financial interests federal advisers must disclose, when advisers must step aside, and which records the public can inspect.</p></section></main>')
# This map preserves URLs shared before the newspaper-style homepage. Ordinary in-page links remain native.
routing = '<script src="reader-links.js"></script>'
(ROOT/'index.html').write_text(document('Architect of Annihilation — Eric Schmidt and the AI arms race',hero+roles+money+kissinger+critics+defense+history+actions,routing))
assert len(used)==len(set(used)) and set(used)==set(claims),'Every homepage statement must have a unique evidence row'

table=[]
for id,row in claims.items():
    refs=''.join('<li>'+citation(s)+'</li>' for s in row['sources'])
    table.append(f'<tr id="{id.lower()}"><th scope="row">{id}<small>{escape(row["section"])}</small></th><td>{escape(row["text"])}'
                 + ('<small>'+escape(row['note'])+'</small>' if row.get('note') else '') +
                 f'</td><td>{escape(row["status"])}</td><td><ul>{refs}</ul></td></tr>')
guide=('<main id="main" class="guide" tabindex="-1"><a href="index.html">← Return to the story</a><h1>Homepage claim table</h1>'
       '<p>Documented means a record supports the statement as worded. Reported identifies a reliance on journalism or a watchdog’s account. Inference identifies an interpretation. A record of a criticism establishes who made it.</p>'
       '<table><caption>Homepage statements, quotations and their supporting records</caption><thead><tr><th scope="col">Location</th><th scope="col">Statement</th><th scope="col">Evidence status</th><th scope="col">Source ID, author and title</th></tr></thead><tbody>'+
       ''.join(table)+'</tbody></table><h2>Navigation and reader actions</h2><p>Section questions and invitations to read, share, subscribe and contact representatives are editorial prompts. '
       'The archive contains twelve research claims. The photo credit accompanies H06. The speaker, event and date accompany H03.</p><ul><li>'+citation('B06')+'</li><li>'+citation('B07')+'</li></ul></main>')
(ROOT/'claim-guide.html').write_text(document('Homepage claim table — Architect of Annihilation',guide))
(ROOT/'data.js').write_text('window.ARCHIVE = '+json.dumps(data,ensure_ascii=False,indent=2).replace('</','<\\/')+';\n')
fields=['id','title','publisher','published_date','event_date','url','type','verification','accessed_date','summary','supports','limits','locator','tags','lead_author']
with (ROOT/'sources.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fields,extrasaction='ignore',lineterminator='\n');writer.writeheader()
    for s in data['sources']:
        writer.writerow({**s,'tags':'; '.join(s.get('tags',[]))})
