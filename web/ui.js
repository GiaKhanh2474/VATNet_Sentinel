'use strict';
const $=id=>document.getElementById(id),root=$('root'),modal=$('modal');
const icons={
network:'M6 7l4.5 9m3 0L18 7M7.5 5h9 M7.5 5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M21.5 5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0M15 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
data:'M4 6 Q4 2 12 2T20 6V18Q20 22 12 22T4 18ZM4 6Q4 10 12 10T20 6M4 12Q4 16 12 16T20 12',
file:'M5 3h9l5 5v13H5ZM14 3v6h5M9 12h6m-6 4h5',
book:'M3 5q5-2 9 1 4-3 9-1v15q-5-2-9 0-4-2-9 0ZM12 6v14',
pulse:'M2 12h5l3-9 4 18 3-9h5',review:'M8 5H5v16h14V5h-3M9 3h6v4H9Zm-1 11 3 3 5-6',
check:'M5 12l4 4 10-10', plus:'M12 5v14M5 12h14',minus:'M5 12h14',right:'M4 12h16m-6-6 6 6-6 6',
home:'M3 21h18M5 21V4h9v17m0-12h5v12M8 8h3m-3 4h3m-3 4h2',calendar:'M3 6h18v15H3ZM7 3v5m10-5v5M3 11h18',
zoom:'M21 21l-5-5M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0', reset:'M3 11A9 9 0 1 1 6 19M3 4v7h7',
expand:'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6',filter:'M3 7h10m4 0h4M3 17h4m4 0h10M13 4v6M8 14v6',
layers:'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
close:'M5 5l14 14M19 5 5 19',info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v6M12 7v.5',
shield:'M12 2l9 4v5q0 7-9 11-9-4-9-11V6ZM8 12l3 3 5-6',out:'M14 3h7v7m0-7L10 14M9 5H4v15h15v-5',
download:'M4 16v5h16v-5M12 2v13m-5-5 5 5 5-5',spark:'M10 4q0 8-8 9 8 0 8 9 1-9 9-9-8-1-9-9ZM19 2v6m-3-3h6',
menu:'M3 6h18M3 12h18M3 18h18',arrow:'M9 5l7 7-7 7',clock:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
warn:'M12 3L2 21h20ZM12 10v4m0 3v.25',play:'M6 3v18l15-9Z',table:'M3 4h18v16H3ZM3 9h18M3 14h18M10 9v11'
};
const ico=(n,s=18)=>`<svg aria-hidden="true" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[n]}"/></svg>`;
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num=v=>v.toLocaleString('en-US'), money=v=>(v/100).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}), pad=v=>String(v).padStart(2,'0');
const date=s=>new Date(s+'T12:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});
const badge=(s,c='')=>`<span class="badge ${c}">${esc(s)}</span>`;
const btn=(a,t,i='',c='',v='')=>`<button class="btn ${c}" data-a="${a}" data-v="${esc(v)}">${i?ico(i,16):''}${esc(t)}</button>`;
const iconBtn=(a,i,title)=>`<button title="${title}" aria-label="${title}" class="icon" data-a="${a}">${ico(i)}</button>`;
const kv=(a,b)=>`<div class="kv"><span>${esc(a)}</span><b>${esc(b)}</b></div>`;
const table=(head,rows,empty='No rows match the current filter.')=>`<div class="scroll"><table><thead><tr>${head.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${rows.length?rows.map(c=>'<tr>'+c.map(v=>`<td>${v}</td>`).join('')+'</tr>').join(''):`<tr><td colspan="${head.length}">${empty}</td></tr>`}</tbody></table></div>`;
const nav=[['data','Overview & data'],['network','Network explorer'],['file','Candidate details'],['book','Evidence library'],['pulse','Agent activity'],['review','Human review']];
const initial={fixture:'mixed',profile:'local',start:'2026-01-01',end:'2026-12-31'};
let token,revision,r,g,group,catalog,page=1,busy=false,camera,view='3D',metric='count',scope='group',index=0,query='',tipTimer,expiresAt,expired=false;
function notify(msg){clearTimeout(tipTimer);$('toast').textContent=msg;$('toast').classList.add('show');tipTimer=setTimeout(()=>$('toast').classList.remove('show'),5400)}
function openModal(title,inner,wide=false){
  modal.className=wide?'wide':'';
  modal.innerHTML=`<div class="modalHead"><h2>${esc(title)}</h2>${iconBtn('close','close','Close dialog')}</div><div class="modalBody stack">${inner}</div>`;
  if(!modal.open)modal.showModal();
}
async function post(path,data){
  const resp=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Sentinel':token},body:JSON.stringify({revision,...data})});
  if(!resp.ok)throw Error((await resp.json()).error||'Unable to complete action.');
  return resp
}
function apply(s){
  revision=s.revision;r=s.run;g=r?.graph;group=r?.group;
  expiresAt=Date.now()+1000*(r?.remaining||0);expired=false;
}
async function act(action,payload={}){
  const response=await post('action',{action,payload});apply(await response.json())
}
async function perform(fn){
  if(busy)return;busy=true;document.body.classList.add('busy');
  try{await fn()}catch(e){
    const msg=e.message==='Failed to fetch'?'Cannot reach the local server. Check the terminal and refresh.':e.message;
    if(modal.open){
      const err=modal.querySelector('.err')||document.createElement('div');err.className='err notice warning';err.setAttribute('role','alert');err.textContent=msg;
      modal.querySelector('.modalBody').prepend(err)
    }else if(!$('main'))root.innerHTML=`<div class="loading">${esc(msg)} ${btn('reload','Retry','reset')}</div>`;
    else notify(msg)
  }finally{busy=false;document.body.classList.remove('busy')}
}
const go=(p,top=true)=>{page=p;query='';index=0;scope='group';modal.close();render();if(top)window.scrollTo(0,0)};
function statusLabel(){
  return !r.snapshot?'No active review':!r.history.length?'Review pending':r.history.at(-1).action==='CLOSE_REVIEW'?'Review closed':'Evidence requested'
}
function render(){
  camera?.destroy();camera=null;
  const n=g?.candidates.length||0;
  root.innerHTML=`<aside id="sidebar"><div class="brand"><img src="/mark.svg" alt=""><div>VATNet<span>SENTINEL</span></div></div>
    <div class="sideTitle">Workspace</div><nav>${nav.map(([i,name],j)=>`<button data-a="nav" data-v="${j}" ${page===j?'aria-current="page"':''}>${ico(i)}${name}${j===2&&n?`<em>${n}</em>`:''}</button>`).join('')}</nav>
    <a href="/" style="color:#86e8d2;margin:15px 12px">City workspace ↗</a><div class="spacer"></div><div class="dataset"><span><i></i> Local workspace</span><b>${r.options.fixture==='mixed'?'Mixed':'Clean'} invoices</b><small>${num(r.total)} synthetic records</small></div>
    <button class="help" data-a="help">${ico('info')} Quick guide</button></aside>
    <div class="screen"><header><div class="flex"><button class="mobile icon" aria-label="Menu" data-a="menu">${ico('menu')}</button><span class="crumb">Invoice intelligence ${ico('arrow',13)}</span><b>${nav[page][1]}</b></div>
    <div class="flex">${badge('Synthetic data','gold')}<span class="run" title="${r.id}">Run ${r.id.slice(0,8)}</span>${btn('new','New analysis','plus','primary')}</div></header>
    <main tabindex="-1" id="main">
    ${r.mode==='DEGRADED'?'<div class="notice warning">Degraded mode. Model and supporting record retrieval are off. Only arithmetic checks are available. Export is disabled.</div>':''}
    <div id="expired" hidden class="notice warning">Run expired. You can inspect existing results. Start a new analysis to continue.</div>
    <div class="heading"><div><h1>${nav[page][1]}</h1><p>${[
    'Check file integrity, exclusions and validation results before interpreting the network.',
    'Explore invoice relationships between fictional companies.',
    'Trace the review trigger to its source and test a competing explanation.',
    'Inspect the supporting records and the status of external references.',
    'Follow the operations executed for this run, in order.',
    'Record your decision and download the current synthetic review.'
    ][page]}</p></div>
    ${page===1||page===0?btn('new',date(r.options.start)+' – '+date(r.options.end),'calendar','date'):badge(page===5?statusLabel():r.mode==='DEGRADED'?'Records only':'Local model','mint')}</div>
    ${[overview,explorer,details,evidence,activity,review][page]()}</main>
    <footer>${ico('shield',15)} Fictional companies only. Invoices do not prove payment or intent. Market conduct is not assessed. <span>Classic lab</span></footer></div>`;
  if(page===1&&g){mountRows();mountGraph()}
  if(page===3)filterCatalog();
  tick()
}
function tick(){
  if(!$('expired'))return; const s=Math.max(0,Math.ceil((expiresAt-Date.now())/1000));expired=!s;$('expired').hidden=!expired;
  if($('timeLeft'))$('timeLeft').textContent=Math.floor(s/60)+':'+pad(s%60)
}
setInterval(tick,1000);
function stats(list){return '<div class="stats">'+list.map(([i,name,v,sub],j)=>`<div class="stat"><div class="symbol k${j}">${ico(i,21)}</div><div><span>${name}</span><strong>${v}</strong><small>${sub}</small></div></div>`).join('')+'</div>'}
function overview(){
 const m=r.manifest;
 return stats([['home','Companies',num(Object.keys(r.registry).length),'Registry entries'],['file','Input invoices',num(r.total),'Full year'],['check','Accepted',num(r.accepted),r.warnings.length+' within tolerance warning(s)'],['filter','Excluded',num(r.rejected.length),'Outside the graph']])+`
 <div class="split"><section class="card pad stack"><div class="between"><h2>Dataset provenance</h2>${badge('Hash checked','mint')}</div>
 ${kv('Fixture',m.fixture_id)}${kv('Generation seed',m.seed)}${kv('Observation year','2026') }${kv('Illustrative VAT rates','0%, 5%, 10%')}
 <small>Dataset SHA-256</small><code>${m.dataset_hash}</code>
 <p>${r.options.fixture==='mixed'?'The mixed file contains deliberate record defects and one small rounding difference.':'The clean comparison shares the same base records. It is not an independent test.'} Both files contain fictional companies. No uploads or tax system connections are available.</p>
 </section><section class="card pad stack"><h2>Validation checks</h2>
 <p>Each invoice must reference two different registered firms. Active records use CNY. VAT must match the rounded calculation exactly. A one-cent gross difference remains visible for review.</p>
 ${kv('Accepted + excluded',num(r.accepted)+' + '+num(r.rejected.length)+' = '+num(r.total))}
 ${kv('Window',r.options.start+' to '+r.options.end)}
 ${g?kv('In-window net','CNY '+money(g.net)):''}
 ${g?btn('nav','Open network','network','primary',1):btn('analyze','Run analysis','play','primary')}
 ${btn('new','Change fixture or dates','filter')}</section></div>
 <section class="card"><div class="sectionHead"><h2>Excluded records</h2>${badge(r.rejected.length+' records')}</div>
 ${table(['Data row','Invoice','Reason codes'],r.rejected.map(x=>[x.row,x.id||'Invalid ID',x.reasons.join(', ')]),'All invoice records passed validation.')}</section>`
}
function notReady(){return `<section class="card empty"><h2>Fixture validated</h2><p>Run the analysis to build a network for these dates.</p>${btn('analyze','Run analysis','play','primary')}</section>`}
function chooseGroup(){
 if(!g?.groups.length)return '';
 return `<label class="control">Group<select id="groups" aria-label="Select group">${g.groups.map(x=>`<option value="${x.id}" ${group.id===x.id?'selected':''}>Group ${pad(x.number)}${x.candidate?' · Review':''} (${x.members.length})</option>`).join('')}</select></label>`
}
function explorer(){
 if(!g)return notReady();
 return stats([['home','Companies',num(Object.keys(r.registry).length),num(g.active)+' active in window'],
 ['file','Invoices',num(g.rows.length),'CNY '+money(g.net)+' net'],['network','Relationships',num(g.edges.length),'Seller to buyer'],['layers','Review candidates',g.candidates.length,'Across '+g.groups.length+' groups']])+
 `<div class="workbench"><section class="scene" id="scene">
 <div class="graphTop"><h2>${ico('network')} Invoice network</h2><div class="flex"><div class="switch">${['3D','2D','Table'].map(x=>btn('view',x,'',x===view?'on':'',x)).join('')}</div>${iconBtn('expand','expand','Toggle expanded view')}</div></div>
 <div id="viewport">${view==='Table'?'<div id="connections"></div>':`<canvas id="graph" tabindex="0" aria-label="Invoice network. Use arrows to rotate, Shift and arrows to pan, plus and minus to zoom, zero to reset. Switch to Table for accessible data."></canvas>
 <div class="legend"><span><i></i>Selected group</span><span><i></i>Other firms</span><span><i></i>Warning link</span></div>
 <div class="maptools">${iconBtn('in','plus','Zoom in')}${iconBtn('out','minus','Zoom out')}${iconBtn('reset','reset','Reset camera')}</div>
 <div id="tip" hidden></div>${!g.edges.length?'<div class="noEdges">No invoices in this window. All firms are isolated.</div>':''}`}</div>
 <div class="graphFoot"><span>${view==='Table'?'Directed links · click to inspect':view==='3D'?'Drag to rotate · Shift + drag to pan':'Drag to pan · Scroll to zoom'}</span>
 ${view!=='Table'?`<label>Line width <select aria-label="Edge thickness" id="metric"><option value="count">Invoice count</option><option value="net" ${metric==='net'?'selected':''}>Net amount</option></select></label>`:'<span>Net in CNY</span>'}</div></section>
 <section class="card inspector stack"><div class="between"><h2>Group inspector</h2>${iconBtn('meaning','info','How are groups selected?')}</div>
 ${group?`${chooseGroup()}<div class="groupStats"><div><small>Companies</small><b>${group.members.length}</b></div><div><small>Invoices</small><b>${num(group.count)}</b></div></div>
 ${kv('Incident net','CNY '+money(group.net))}
 ${group.candidate?`<div class="reason"><span>${ico('spark',17)} Agent finding</span><p>${group.warnings.length===1?'One invoice has a CNY 0.01 difference between gross and net plus VAT.':'Check the invoices with a gross difference.'}</p>
 ${btn('invoice',group.warnings[0],'file','link',group.warnings[0])}</div>
 ${btn('nav','Inspect candidate','right','primary fill',2)}`:`<div class="reason neutral"><span>${ico('check',16)} No review trigger</span><p>No incident invoice has a qualifying difference. High connectivity alone does not trigger review.</p></div>${btn('nav','Inspect group','right','fill',2)}`}`:'<p>No connected groups in this window.</p>'+btn('new','Change dates','calendar')}</section></div>
 <section class="card" id="ledger"><div class="sectionHead"><div><h2>Invoice records</h2><p id="rowCount"></p></div>
 <div class="flex filters"><label class="search">${ico('zoom',16)}<input id="query" type="search" placeholder="Invoice or firm ID" aria-label="Search records" value="${esc(query)}"></label>
 <select id="scope" aria-label="Record scope">${[['group','Selected group'],['all','All invoices'],['warn','Warnings'],['internal','Internal'],['inbound','Inbound'],['outbound','Outbound']].map(([k,v])=>`<option value="${k}" ${scope===k?'selected':''}>${v}</option>`).join('')}</select></div></div>
 <div id="rows"></div></section>`
}

function mountGraph(){
  camera?.destroy();camera=null;
  if(view==='Table'){
    $('connections').innerHTML=table(['Seller','Buyer','Invoices','Net CNY'],g.edges.map((e,i)=>[btn('link',e.s,'','link',i),e.b,e.count,money(e.net)]),'No links in this window.');return
  }
  try{camera=drawNetwork($('graph'),g,group,view,metric,inspect)}
  catch{$('viewport').innerHTML='<div class="noEdges">Drawing unavailable. Choose Table to inspect the data.</div>'}
}
function mountRows(){
  const mem=new Set(group?.members||[]);
  const matches=g.rows.filter(x=>{
    const a=mem.has(x.s),b=mem.has(x.b);
    const include={group:a||b,all:true,warn:!!x.delta,internal:a&&b,inbound:!a&&b,outbound:a&&!b};
    return include[scope]&&(x.s+' '+x.b+' '+x.id).includes(query.trim().toUpperCase())
  }).sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta)||b.date.localeCompare(a.date));
  const pageSize=10, pages=Math.max(1,Math.ceil(matches.length/pageSize));
  index=Math.max(0,Math.min(index,pages-1));
  $('rowCount').textContent=num(matches.length)+' records · CNY '+money(matches.reduce((s,x)=>s+x.net,0))+' net';
  $('rows').innerHTML=table(['Invoice ID','Issue date','Seller','Buyer','Net CNY','VAT CNY','Gross CNY','Check'],
   matches.slice(index*pageSize,(index+1)*pageSize).map(x=>[btn('invoice',x.id,'','link',x.id),x.date,
   btn('firm',x.s,'','link dark',x.s),btn('firm',x.b,'','link dark',x.b),money(x.net),money(x.vat),money(x.gross),x.delta?badge('Δ 0.01','gold'):badge('Exact','mint')]))+
  `<div class="pager">${btn('prev','Previous','','mini')}<span>Page ${index+1} of ${pages}</span>${btn('next','Next','','mini')}</div>`;
  $('rows').querySelector('[data-a=prev]').disabled=!index;$('rows').querySelector('[data-a=next]').disabled=index>=pages-1
}
function invoice(id){
 const x=g.rows.find(x=>x.id===id);
 if(!x)return;
 openModal(id,`<div class="between">${badge(x.delta?'Within tolerance':'Reconciled',x.delta?'gold':'mint')}<small>invoices.csv / data row ${x.row}</small></div>
 ${kv('Issue date',x.date)}${kv('Seller',x.s)}${kv('Buyer',x.b)}${kv('Net','CNY '+money(x.net))}${kv('VAT at '+x.rate+'%','CNY '+money(x.vat))}${kv('Expected gross','CNY '+money(x.net+x.vat))}${kv('Recorded gross','CNY '+money(x.gross))}
 <div class="notice ${x.delta?'warning':''}">Gross minus net and VAT equals CNY ${money(x.delta)}. ${x.delta?'The accepted row stays in the graph. Review the original rounding detail.':'The amounts reconcile exactly.'}</div>
 <p>All amounts describe a fictional invoice. The record does not show payment or delivery.</p>
 <div class="flex">${btn('firm','Inspect seller','home','',x.s)}${btn('firm','Inspect buyer','home','',x.b)}</div>`)
}
function inspect(item){
 if(typeof item!=='string'){
  openModal('Directed relationship',kv('Seller',item.s)+kv('Buyer',item.b)+kv('Invoice count',item.count)+kv('Net','CNY '+money(item.net))+
     item.ids.map(k=>btn('invoice',k,'file','',k)).join(''));return
 }
 const gr=g.groups.find(x=>x.members.includes(item)),related=g.rows.filter(x=>x.s===item||x.b===item);
 openModal(item,kv('Sector',r.registry[item])+kv('Membership',gr?'Group '+pad(gr.number):'Isolated firm')+
 kv('Issued',related.filter(x=>x.s===item).length)+kv('Received',related.filter(x=>x.b===item).length)+kv('Incident net','CNY '+money(related.reduce((s,x)=>s+x.net,0)))+
 (gr&&gr.id!==group?.id?btn('select','Analyze this group','network','primary',gr.id):'')+
 table(['Invoice','Direction','Net CNY'],related.map(x=>[btn('invoice',x.id,'','link',x.id),x.s===item?'Issued':'Received',money(x.net)]),'No activity in this period.'))
}
function details(){
 if(!g)return notReady();
 if(!group)return '<section class="card empty">No groups in the selected window.</section>';
 const a=r.snapshot?.claim;
 return `<div class="between toolbar">${chooseGroup()}<div class="flex">${g.candidates.filter(k=>k!==group.id).map(k=>btn('select','Review group '+pad(g.groups.find(x=>x.id===k).number),'arrow','',k)).join('')}${btn('nav','View network','network','',1)}</div></div>
 <div class="split detail"><div class="stack">
 <section class="card pad stack"><div class="between"><h2>Group ${pad(group.number)}</h2>${badge(group.candidate?'Candidate for review':'No review trigger',group.candidate?'gold':'mint')}</div>
 ${a?`<p class="lead">${a.observation}</p><div class="flex">${group.warnings.map(id=>btn('invoice',id,'file','',id)).join('')}${btn('nav','See evidence','book','link',3)}</div>
 <div class="notice">${ico('spark')}<div><b>${r.challenged?'Challenge response':'Reason for selection'}</b><p>${a.answer}</p></div></div>
 <h3>Possible explanation</h3><p>${a.alternative}</p><h3>Missing evidence</h3><p>${a.gap}</p>
 <p>${a.legal}</p>${btn('nav','Go to human review','right','primary',5)}`:'<p>These companies form a descriptive community. No incident record satisfies the one-cent review rule. Choose a candidate or change the date window.</p>'}</section>
 ${a&&r.mode==='LOCAL_ML'?`<section class="card pad stack"><h2>Challenge the finding</h2>
 ${r.challenged||r.history.length?`<p>${r.challenged?'One challenge used.':'Review already recorded.'} Start another run for a different question.</p>`:`<p>Ask one question per run. The local model selects a check. Keep personal data out of the question.</p>
 <div class="flex wrap">${['Could rounding explain this?','Compare similar invoices','What if this invoice were removed?','Does this prove fraud?'].map(x=>btn('prompt',x,'','mini',x)).join('')}</div>
 <textarea id="question" maxlength="220" placeholder="What evidence should I request next?" aria-label="Question"></textarea>${btn('ask','Run challenge','spark','primary')}`}</section>`:''}</div>
 <div class="stack"><section class="card pad stack"><h2>Invoice scope</h2>
 ${kv('Members',group.members.length)}${kv('Incident invoices',num(group.count))}${kv('Incident net','CNY '+money(group.net))}
 ${kv('Internal directed density',r.summary.density_ppm===null?'Undefined':(r.summary.density_ppm/10000).toFixed(2)+'%')}
 ${table(['Direction','Links','Invoices','Net CNY'],Object.entries(r.summary.parts).map(([k,x])=>[btn('scope',k,'','link',k),x.edges,x.count,money(x.net)]))}
 <p>Boundary invoices also appear in the other group. Adding group totals would double count those records.</p>
 <details><summary>Group identity and members</summary><code>${group.id}</code><div class="wrap flex">${group.members.map(k=>btn('firm',k.slice(-4),'','mini',k)).join('')}</div></details></section>
 ${a?.peers.length?`<section class="card pad stack"><h2>Nearest comparison invoices</h2>
 <p>Three nearest records, when available, at the same illustrative VAT rate. The comparison uses the entire window.</p>
 ${table(['Invoice','Issue date','Net CNY'],a.peers.map(k=>{let x=g.rows.find(q=>q.id===k);return [btn('invoice',k,'','link',k),x.date,money(x.net)]}))}
 <p>Distance adds the net difference in CNY 10,000 units to the date gap in 30-day units. Peers do not change group selection.</p></section>`:''}</div></div>`
}
function evidence(){
 const docs=r.snapshot?.evidence.records||[];
 return `<section class="card pad stack"><div class="between"><h2>Current record evidence</h2>${badge(docs.length+' linked','mint')}</div>
 ${docs.length?docs.map(x=>`<div class="reason neutral"><b>${x.source} / ${x.locator}</b><p>${x.excerpt}</p>${btn('invoice',x.id,'file','link',x.id)}</div>`).join(''):'<p>No supporting document was retrieved for the current selection.</p>'}
 <div class="notice warning">${ico('info')}<div><b>Legal context withheld</b><p>The approved passage file is empty. These 32 references are for manual inspection only. The agent has cited none of them.</p></div></div></section>
 <section class="card pad stack"><div class="between"><h2>Reference register</h2><div class="flex wrap">
 <label class="search">${ico('zoom',16)}<input id="refquery" type="search" aria-label="Find source" placeholder="Title, ID or issuer"></label>
 <select id="jurisdiction" aria-label="Jurisdiction"><option value="">All jurisdictions</option>${[...new Set(catalog.map(x=>x.jurisdiction))].sort().map(k=>`<option>${esc(k)}</option>`).join('')}</select>
 <select id="sourceType" aria-label="Source type"><option value="">All source types</option>${[...new Set(catalog.map(x=>x.source_type))].sort().map(k=>`<option>${esc(k)}</option>`).join('')}</select></div></div><div id="references"></div></section>`
}
function filterCatalog(){
 const q=$('refquery').value.toLowerCase(),j=$('jurisdiction').value,t=$('sourceType').value;
 const matches=catalog.filter(x=>(!j||j===x.jurisdiction)&&(!t||x.source_type===t)&&[x.title,x.issuer,x.source_id].join(' ').toLowerCase().includes(q));
 $('references').innerHTML=`<p>${matches.length} matching entries. Original links open in a separate tab and require internet access.</p><div class="sources">${matches.map(x=>`<article class="stack"><div class="between"><strong>${esc(x.source_id)}</strong>${badge('Not admitted')}</div><h3>${esc(x.title)}</h3><p>${esc(x.issuer)} · ${esc(x.version)}</p><small>${esc(x.source_type)} · ${esc(x.jurisdiction)}</small>${/^https:\/\//.test(x.authoritative_url)?`<a href="${esc(x.authoritative_url)}" rel="noreferrer noopener" target="_blank">Original source ${ico('out',14)}</a>`:''}</article>`).join('')}</div>`
}
function activity(){
 return `<section class="card pad stack"><div class="between"><h2>Run ${r.id.slice(0,8)}</h2>${badge(r.stage.replaceAll('_',' '),'mint')}</div><code>${r.id}</code>
 <div class="inlineStats"><div><small>Tool calls</small><b>${r.calls} / 16</b></div><div><small>Run time left</small><b id="timeLeft">—</b></div><div><small>External API calls</small><b>0</b></div><div><small>Analysis mode</small><b>${r.mode==='DEGRADED'?'Degraded':'Local ML'}</b></div></div>
 <details><summary>Configuration and provenance</summary>${kv('Model',r.snapshot?.claim.model||'No model used')}${kv('Grouping',r.config.grouping)}${kv('Partition / layout seed','42 / 43')}${kv('Tool timeout / retries','15 seconds / 0')}${kv('Build',r.config.version)}<small>Analysis key</small><code>${g?.key||'Pending'}</code><small>Snapshot hash</small><code>${r.snapshot_hash||'No snapshot'}</code></details></section>
 <section class="card"><div class="sectionHead"><h2>Execution log</h2>${badge(r.events.length+' events')}</div>
 ${table(['#','UTC time','Operation','Stage','Status','Time (ms)','References'],r.events.map(e=>[e.seq,e.timestamp.slice(11,23),btn('event',e.name,'','link',e.seq),e.stage.replaceAll('_',' '),badge(e.status,e.status==='SUCCEEDED'?'mint':''),e.elapsed_us?(e.elapsed_us/1000).toFixed(3):'—',e.source_ids.join(', ')||'—']))}
 <p class="pad">Only executed operations are logged. Select a step to see its event and operation IDs. Navigation and camera changes do not call the agent.</p></section>`
}
function review(){
 if(!r.snapshot)return `<section class="card empty"><h2>No candidate selected</h2><p>Review is available only for a group with an accepted warning.</p>${btn('nav','Inspect groups','network','primary',2)}</section>`;
 const x=r.history.at(-1);
 return `<div class="split"><section class="card pad stack"><div class="between"><h2>Review group ${pad(group.number)}</h2>${badge(statusLabel(),'gold')}</div>
 <p>${r.snapshot.claim.observation}</p>${btn('nav','Revisit the evidence','file','link',2)}
 <label>Decision<select id="decision"><option value="">Choose a decision</option><option value="REQUEST_MORE_EVIDENCE">Request more evidence</option><option value="CLOSE_REVIEW">Close review</option></select></label>
 <label>Rationale<textarea id="rationale" maxlength="4096" rows="5" placeholder="State what you checked and why you chose this action."></textarea></label>
 <p>Keep the note fictional and free of personal data. A request stays in this session. It sends no message.</p>
 <label class="ack"><input type="checkbox" id="ack">I understand the evidence gaps. This decision concerns synthetic records only.</label>
 ${btn('save',x?'Save revised decision':'Save decision','check','primary')}</section>
 <div class="stack"><section class="card pad stack"><h2>Review packet</h2><p>${r.eligible?'Download a paired HTML and JSON dossier with the invoice lineage, current decision, prior versions and checksums.':r.mode==='DEGRADED'?'Record evidence is unavailable in this profile. A new local model run is required.':'Close the current review with a rationale to enable the synthetic packet.'}</p>
 ${r.eligible?btn('download',r.stage==='EXPORTED'?'Download again':'Download review ZIP','download','primary'):'<button disabled class="btn">Download review ZIP</button>'}
 <div class="notice">Synthetic record review only. Formal legal dossiers and external submissions are disabled.</div></section>
 <section class="card pad stack"><h2>Decision history</h2>${r.history.length?r.history.slice().reverse().map(x=>`<div class="history"><b>Version ${x.version} · ${x.action==='CLOSE_REVIEW'?'Closed':'Evidence requested'}</b><p>${esc(x.rationale)}</p><small>${x.at}</small></div>`).join(''):'<p>No decision has been saved.</p>'}</section></div></div>`
}

function newAnalysis(){
 const o=r?.options||initial;
 openModal('New analysis',`<p>Only the two packaged synthetic files can be loaded. Starting a run replaces the current view and its review history.</p>
 <label>Dataset<select id="fixture"><option value="mixed">Mixed invoices · Validation and review</option><option value="clean">Clean invoices · Comparison</option></select></label>
 <div class="range"><label>From<input id="start" type="date" min="2026-01-01" max="2026-12-31" value="${o.start}"></label><label>Through<input type="date" id="end" min="2026-01-01" max="2026-12-31" value="${o.end}"></label></div>
 <div class="flex wrap">${btn('preset','Full year','','mini','year')}${btn('preset','October','','mini','oct')}${btn('preset','Warning date','','mini','day')}</div>
 <label>Agent profile<select id="profile"><option value="local">Local model + record evidence</option><option value="records">Records only · Degraded mode</option></select></label>
 <small>Both profiles run offline. Legal citations remain unavailable.</small>
 <div class="between">${btn('load','Validate only','data')}${btn('run','Run analysis','play','primary')}</div>`);
 $('fixture').value=o.fixture;$('profile').value=o.profile;
}
async function start(o,compute){
 await act('load',o);
 if(compute){try{await act('analyze')}catch(e){go(0);throw e}}
 view='3D';go(compute?1:0)
}
function selectGroup(id){
 if(group?.id===id)return;
 openModal('Analyze another group?',`<p>A fresh run will use the same dates and fixture. The current review, questions and download will leave this workspace. Download any closed review before changing groups.</p><div class="between">${btn('close','Cancel')}${btn('switch','Analyze group','network','primary',id)}</div>`)
}
function leave(p){
 if($('rationale')?.value.trim()||$('question')?.value.trim()||$('decision')?.value){
   openModal('Leave this draft?',`<p>Your unsaved text will be discarded.</p><div class="between">${btn('close','Stay')}${btn('leave','Discard draft','','primary',p)}</div>`);return
 }
 go(p)
}
document.addEventListener('click',ev=>{
 const el=ev.target.closest('[data-a]');if(!el||busy)return;
 const a=el.dataset.a,v=el.dataset.v;
 switch(a){
 case 'nav':leave(+v);break;
 case 'leave':go(+v);break;
 case 'reload':location.reload();break;
 case 'menu':$('sidebar').classList.toggle('open');break;
 case 'close':modal.close();break;
 case 'help':openModal('Quick guide',`<p>Every first visit runs the mixed fixture locally. Select New analysis for dates, a clean comparison or a validation-only run.</p>
 <h3>1. Inspect the network</h3><p>Rotate by dragging. Shift and drag to pan, scroll to zoom or press 0 to reset. Open a node or link for supporting invoices. Table provides the same links without a 3D view.</p>
 <h3>2. Test the explanation</h3><p>Open Candidate details. Inspect the marked invoice and ask one question. The agent uses a local intent classifier and nearest-invoice comparison. It cannot make a legal finding.</p>
 <h3>3. Record a decision</h3><p>In Human review, close with a rationale and acknowledgment. Download the synthetic review ZIP before changing groups or restarting. Each run accepts changes for ten minutes.</p>
 ${btn('clear','Clear this session','reset')}`);break;
 case 'clear':openModal('Clear local review?',`<p>This clears the active in-memory run. Files already downloaded stay on your computer.</p>${btn('confirmclear','Clear and restart','reset','primary')}`);break;
 case 'confirmclear':perform(async()=>{await act('clear');location.reload()});break;
 case 'new':newAnalysis();break;
 case 'preset':$('start').value=v==='year'?'2026-01-01':v==='day'?'2026-10-20':'2026-10-01';$('end').value=v==='year'?'2026-12-31':v==='day'?'2026-10-20':'2026-10-31';break;
 case 'run':case 'load':perform(()=>start(Object.fromEntries(['fixture','profile','start','end'].map(k=>[k,$(k).value])),a==='run'));break;
 case 'analyze':perform(async()=>{await act('analyze');go(1)});break;
 case 'view':{const big=$('scene').classList.contains('expanded');view=v;render();if(big)$('scene').classList.add('expanded');break}
 case 'expand':$('scene').classList.toggle('expanded');break;
 case 'in':camera?.magnify(1.2);break;case 'out':camera?.magnify(.83);break;case 'reset':camera?.reset();break;
 case 'link':inspect(g.edges[+v]);break;
 case 'invoice':invoice(v);break;
 case 'firm':inspect(v);break;
 case 'select':selectGroup(v);break;
 case 'switch':perform(async()=>{await act('select',{id:v});go(page===2?2:1)});break;
 case 'meaning':openModal('How to read this network',`<p>Each node is one fictional company. Equal-size nodes appear smaller with distance. Arrows run from issuer to buyer. Positions are algorithmic and have no geographic meaning.</p><p>Groups maximize local modularity using the combined invoice count in both directions. Line width can represent invoice count or net value.</p><p>Teal indicates the selected group. Amber endpoints share a one-cent discrepancy. A group needs at least two firms and one incident warning to qualify. This rule measures record consistency only.</p>${btn('nav','Read validation results','data','',0)}`);break;
 case 'next':case 'prev':index+=a==='next'?1:-1;mountRows();$('ledger').scrollIntoView({block:'start'});break;
 case 'scope':go(1);scope=v;$('scope').value=v;mountRows();$('ledger').scrollIntoView();break;
 case 'prompt':$('question').value=v;$('question').focus();break;
 case 'ask':perform(async()=>{await act('challenge',{question:$('question').value});go(2);notify('Challenge checked. See the response above.')});break;
 case 'save':perform(async()=>{await act('review',{action:$('decision').value,text:$('rationale').value,ack:$('ack').checked});go(5);notify('Decision saved for this run.')});break;
 case 'download':perform(async()=>{
    if(r.stage!=='EXPORTED'){await act('export');go(5)}
    const res=await post('download',{}),url=URL.createObjectURL(await res.blob()),a=document.createElement('a');
    a.href=url;a.download='VATNet_'+r.id.slice(0,8)+'_v'+r.history.length+'.zip';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),15000)
 });break;
 case 'event':{const e=r.events[+v-1];openModal('Event '+e.seq,kv('Step',e.name)+kv('Time',e.timestamp)+kv('Status',e.status)+kv('Duration',e.elapsed_us?e.elapsed_us+' µs':'—')+`<small>Event ID</small><code>${e.event_id}</code><small>Operation ID</small><code>${e.operation_id}</code><small>Output SHA-256</small><code>${e.output_hash||'No payload'}</code>`);break}
 }
});
document.addEventListener('change',e=>{
 let el=e.target;
 if(el.id==='metric'){metric=el.value;mountGraph()}
 if(el.id==='groups'){const v=el.value;el.value=group.id;selectGroup(v)}
 if(el.id==='scope'){scope=el.value;index=0;mountRows()}
 if(['sourceType','jurisdiction'].includes(el.id))filterCatalog()
});
document.addEventListener('input',e=>{
 if(e.target.id==='query'){query=e.target.value;index=0;mountRows()}
 if(e.target.id==='refquery')filterCatalog()
});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!modal.open){$('scene')?.classList.remove('expanded');$('sidebar')?.classList.remove('open')}
});
modal.addEventListener('click',e=>{if(e.target===modal)modal.close()});
perform(async()=>{
 const resp=await fetch('/api/view'),data=await resp.json();
 if(!resp.ok)throw Error(data.error);
 token=data.csrf;catalog=data.catalog;apply(data);
 if(!r)await start(initial,true);else go(g?1:0)
});
