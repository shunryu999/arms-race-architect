'use strict';
const D=window.ARCHIVE;
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const sources=new Map(D.sources.map(s=>[s.id,s]));
const citations = ids => {
 const records = (ids || []).map(id => sources.get(id)).filter(Boolean);
 if (!records.length) return '';
 const links = records.map(record => `<button class="cite" data-source="${esc(record.id)}">${esc(record.id)} · ${esc(record.lead_author)} · <cite>${esc(record.title)}</cite></button>`).join('');
 return `<details class="archive-citations"><summary>Sources (${records.length})</summary><div class="cites">${links}</div></details>`;
};
const access={full_text:'Full text inspected',excerpt:'Excerpt inspected',metadata:'Metadata only'};
const nodeLabels={'Eric and Wendy Schmidt Fund for Strategic Innovation':'Schmidt strategic fund'};
function showSource(id){const s=sources.get(id);if(!s)return;$('#dialog-content').innerHTML=`<h2>${esc(s.title)}</h2><p>${esc(s.publisher)} · ${esc(s.published_date||'Date not established')} · ${esc(s.type)}</p><p>${esc(s.summary)}</p><dl><dt>Supports</dt><dd>${esc(s.supports)}</dd><dt>Limits</dt><dd>${esc(s.limits)}</dd><dt>Access / locator</dt><dd>${esc(access[s.verification]||s.verification)} · ${esc(s.locator||'See source and research notes')}</dd><dt>Event date / inspected</dt><dd>${esc(s.event_date||'Not specified')} / ${esc(s.accessed_date)}</dd>${s.quote?`<dt>Short excerpt</dt><dd>“${esc(s.quote)}”</dd>`:''}<dt>Lead author</dt><dd>${esc(s.lead_author)}</dd><dt>Source ID</dt><dd>${esc(s.id)}</dd></dl><p><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">Open original source</a></p>${(s.alternate_urls || []).map(url => `<p><a href="${esc(url)}" target="_blank" rel="noopener noreferrer">Alternate copy or underlying data</a></p>`).join('')}`;$('#source-dialog').showModal()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-source]');if(b)showSource(b.dataset.source)});$('#close-dialog').onclick=()=>$('#source-dialog').close();$('#source-dialog').addEventListener('click',e=>{if(e.target===$('#source-dialog'))$('#source-dialog').close()});
const pivotDate = '2017-11-01';
const pivotAnchor = 'timeline-' + pivotDate;
function route() {
 const anchor = location.hash.slice(1) || 'overview';
 const views = ['overview', 'timeline', 'network', 'money', 'sources', 'method'];
 const view = anchor === pivotAnchor ? 'timeline' : views.includes(anchor) ? anchor : 'overview';
 document.querySelectorAll('.view').forEach(section => { section.hidden = section.id !== view; });
 document.querySelectorAll('[data-view]').forEach(link => {
  if (link.dataset.view === view) link.setAttribute('aria-current', 'page');
  else link.removeAttribute('aria-current');
 });
 if (anchor === pivotAnchor && !document.getElementById(anchor)) {
  $('#timeline-search').value = '';
  $('#track-filter').value = 'all';
  timeline();
 }
 if (['japan', 'claims', pivotAnchor].includes(anchor)) {
  document.getElementById(anchor)?.scrollIntoView();
 }
}
window.addEventListener('hashchange', route);
$('#nav-count').textContent=D.sources.length;
$('#stats').innerHTML=[['2001–2026','Core period · historical context before 2001'],[D.sources.length,'Source records'],[D.claims.length,'Claims with evidence status'],[D.edges.length,'Sourced relationships']].map(x=>`<div class="stat"><strong>${esc(x[0])}</strong><span>${esc(x[1])}</span></div>`).join('');
$('#claims').innerHTML=D.claims.map((c,i)=>`<details class="claim"><summary><span class="claim-num">${String(i+1).padStart(2,'0')}</span><span class="claim-title">${esc(c.title)}</span><span class="badge ${esc(c.status.toLowerCase().replaceAll(' ','-'))}">${esc(c.status)}</span></summary><div class="claim-body"><p>${esc(c.finding)}</p><p class="source-limit"><b>Limit:</b> ${esc(c.limit)}</p>${citations(c.sources)}</div></details>`).join('');
$('#history-cites').innerHTML=citations(D.history_sources);$('#design-cites').innerHTML=citations(['X02','X03']);
function showMechanism(index){
 const m=D.mechanism[index];
 document.querySelectorAll('[data-mechanism]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.mechanism)===index)));
 $('#mechanism-panel').innerHTML=`<h3>${esc(m.stage)}</h3><div class="comparison-pair"><article><p class="eyebrow">JAPAN / 1980s</p><p>${esc(m.japan)}</p><p class="small">My 2019 article, ${esc(m.japan_pages)}</p>${citations(['G01'])}</article><article><p class="eyebrow">SCHMIDT / 2010s–2020s</p><p>${esc(m.modern)}</p><p class="small evidence-state">${esc(m.status)}</p>${citations(m.modern_sources)}</article></div><div class="trace-question"><b>What to trace next</b><p>${esc(m.question)}</p></div>`;
}
$('#mechanism-tabs').innerHTML=D.mechanism.map((m,i)=>`<button data-mechanism="${i}" aria-pressed="${i===0}">${esc(m.stage)}</button>`).join('');
document.querySelectorAll('[data-mechanism]').forEach(b=>b.onclick=()=>showMechanism(Number(b.dataset.mechanism)));
showMechanism(0);
$('#policy-program').innerHTML=D.policy_program.map(p=>`<article><h3>${esc(p.title)}</h3><p>${esc(p.text)}</p>${citations(p.sources)}</article>`).join('');
const tracks={technology:'Technology & China',policy:'Policy & advocacy',capital:'Capital & ventures',context:'Historical context'};
function timeline() {
 const query = $('#timeline-search').value.toLowerCase();
 const track = $('#track-filter').value;
 const rows = D.events.filter(event =>
  (track === 'all' || event.track === track) && JSON.stringify(event).toLowerCase().includes(query));
 $('#event-count').textContent = `${rows.length} events shown`;
 $('#events').innerHTML = rows.map(event => {
  const isPivot = event.date === pivotDate;
  const attributes = isPivot ? `class="event pivot-event" id="${pivotAnchor}"` : 'class="event"';
  const further = isPivot ? '<p class="event-reading"><a href="alphago-decisions.html#washington">Compare Schmidt’s two speeches</a> · <a href="alphago-decisions.html#work-carter">Follow Work and Carter</a> · <a href="alphago-decisions.html#kissinger">Read the Kissinger connection</a></p>' : '';
  return `<article ${attributes}><div class="event-date">${esc(event.date)}</div><div class="track">${esc(tracks[event.track] || event.track)}</div><div><h3>${esc(event.title)}</h3><p>${esc(event.description)}</p>${event.caveat ? `<p class="small"><b>Reading note:</b> ${esc(event.caveat)}</p>` : ''}${citations(event.sources)}${further}</div></article>`;
 }).join('') || '<p class="empty">No matching events. Try another term or track.</p>';
}
$('#timeline-search').oninput = timeline;
$('#track-filter').onchange = timeline;
timeline();
route();
document.querySelectorAll(`a[href="#${pivotAnchor}"]`).forEach(link =>
 link.addEventListener('click', () => { if (location.hash === link.hash) route(); }));
function relation(e){return `<div class="relation"><b>${esc(e.from)} · ${esc(e.relation)} · ${esc(e.to)}</b><p>${esc(e.date)} · ${esc(e.type)}</p><p>${esc(e.note)}</p>${citations(e.sources)}</div>`}
let selected='Eric Schmidt';
const allNames=[...new Set(D.edges.flatMap(e=>[e.from,e.to]))].sort();
$('#node-focus').innerHTML=allNames.map(n=>`<option ${n===selected?'selected':''}>${esc(n)}</option>`).join('');
function selectNode(name){selected=name;$('#node-focus').value=name;drawNetwork()}
function drawNetwork(){
 const filter=$('#edge-filter').value;
 const allEdges=D.edges.filter(e=>filter==='all'||e.type===filter);
 const edges=allEdges.filter(e=>e.from===selected||e.to===selected);
 const other=[...new Set(edges.flatMap(e=>[e.from,e.to]))].filter(n=>n!==selected);
 const names=[selected,...other];
 const rows=Math.ceil(other.length/2),height=Math.max(330,rows*85+100);
 const pos=new Map([[selected,{x:330,y:height/2}]]);
 other.forEach((n,i)=>pos.set(n,{x:i%2?545:115,y:55+Math.floor(i/2)*((height-110)/Math.max(1,rows-1))}));
 let svg=`<svg viewBox="0 0 660 ${height}" role="group" aria-label="Connections of ${esc(selected)}"><title>Connections of ${esc(selected)}</title>`;
 edges.forEach(e=>{const a=pos.get(e.from),b=pos.get(e.to);svg+=`<path class="edge ${esc(e.type)}" d="M${a.x},${a.y} C${(a.x+b.x)/2},${a.y} ${(a.x+b.x)/2},${b.y} ${b.x},${b.y}"><title>${esc(e.from+' '+e.relation+' '+e.to)}</title></path>`});
 names.forEach(n=>{const p=pos.get(n),label=nodeLabels[n]||n,parts=label.length>20?label.split(' '):[label];let lines=[label];if(parts.length>1){const mid=Math.ceil(parts.length/2);lines=[parts.slice(0,mid).join(' '),parts.slice(mid).join(' ')]}svg+=`<g class="node ${n===selected?'central selected':''}" data-node="${esc(n)}" tabindex="0" role="button" aria-label="Inspect ${esc(n)}" transform="translate(${p.x},${p.y})"><title>${esc(n)}</title><rect x="-94" y="-28" width="188" height="56"/>${lines.map((line,i)=>`<text text-anchor="middle" y="${lines.length===1?5:(i?15:-4)}">${esc(line)}</text>`).join('')}</g>`});
 svg+='</svg>';$('#network-canvas').innerHTML=svg;
 $('#node-detail').innerHTML=`<p class="eyebrow">${edges.length} DOCUMENTED RELATIONSHIPS</p><h3>${esc(selected)}</h3><p class="small">Solid gray: corporate or research. Dashed blue: policy. Red: investment or funding. Lines are unweighted.</p>`+(edges.map(relation).join('')||'<p>No relationships in this category. Choose another filter.</p>');
 document.querySelectorAll('[data-node]').forEach(n=>{n.onclick=()=>selectNode(n.dataset.node);n.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectNode(n.dataset.node);const focused=document.querySelector(`[data-node="${CSS.escape(selected)}"]`);focused?.focus()}}});
 $('#edge-list').innerHTML=allEdges.map(relation).join('')||'<p>No relationships in this view.</p>';
}
$('#node-focus').onchange=()=>selectNode($('#node-focus').value);$('#edge-filter').onchange=drawNetwork;drawNetwork();
$('#budget-chart').innerHTML=D.budget?.values?.length?`<div class="budget-bars" role="img" aria-label="Proposed annual non-defense federal AI R and D: 2 billion in fiscal 2022, 4 in 2023, 8 in 2024, 16 in 2025 and 32 in 2026. Recommendations, not actual spending.">${D.budget.values.map(b=>`<div class="bar-col"><div class="bar" style="height:${b.value/32*100}%"><b>$${b.value}B</b></div><span>FY ${b.year}</span></div>`).join('')}</div>`:'<p class="small">Funding records are being reconciled against the original report.</p>';
$('#budget-note').innerHTML=esc(D.budget?.note||'')+citations(D.budget?.sources);
$('#money-rows').innerHTML=D.money.map(m=>`<tr><td><strong>${esc(m.entity)}</strong><span class="small">${esc(m.date)}</span></td><td>${esc(m.display_amount)}</td><td><b>${esc(m.category)}</b><p>${esc(m.description)}</p>${citations(m.sources)}</td><td>${esc(m.relationship)}<span class="small">${esc(m.limit)}</span></td></tr>`).join('');
const years=[...new Set(D.sources.map(s=>(s.published_date||'').slice(0,4)).filter(y=>/^\d{4}$/.test(y)))].sort().reverse();$('#source-year').innerHTML+=[...years].map(y=>`<option>${y}</option>`).join('');
function renderSources(){const q=$('#source-search').value.toLowerCase(),type=$('#source-type').value,verification=$('#source-access').value,year=$('#source-year').value;const rows=D.sources.filter(s=>(type==='all'||s.type===type)&&(verification==='all'||s.verification===verification)&&(year==='all'||(s.published_date||'').startsWith(year))&&JSON.stringify(s).toLowerCase().includes(q)).sort((a,b)=>(b.published_date||'').localeCompare(a.published_date||''));$('#source-count').textContent=`${rows.length} of ${D.sources.length} source records shown`;$('#source-list').innerHTML=rows.map(s=>`<article class="source-card" id="source-${esc(s.id)}"><div class="source-meta"><b>${esc(s.id)} / ${esc(s.type)}</b><span>${esc(s.published_date||'Undated')}</span><span>${esc(s.lead_author)} · ${esc(s.publisher)}</span><span>${esc(access[s.verification]||s.verification)}</span></div><div><h3><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a></h3><p>${esc(s.summary)}</p><p class="source-limit"><b>Limits:</b> ${esc(s.limits)}</p><div class="source-actions"><button data-source="${esc(s.id)}">Inspect evidence record</button><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">Original source</a></div></div></article>`).join('')||'<p class="empty">No matching sources. Clear a filter or try a broader search.</p>'}['source-search','source-type','source-access','source-year'].forEach(id=>$('#'+id).addEventListener(id==='source-search'?'input':'change',renderSources));renderSources();
$('#coverage').textContent=D.coverage;$('#questions').innerHTML=D.questions.map(q=>`<article class="question"><b>${esc(q.title)}</b><p>${esc(q.detail)}</p></article>`).join('');

$('#draft-audit').innerHTML=(D.draft_audit||[]).map(a=>`<article class="question"><span class="badge">${esc(a.status)}</span><h3>${esc(a.claim)}</h3><p>${esc(a.correction)}</p>${citations(a.source_ids)}</article>`).join('');
