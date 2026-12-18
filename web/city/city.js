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
warn:'M12 3L2 21h20ZM12 10v4m0 3v.25',play:'M6 3v18l15-9Z',table:'M3 4h18v16H3ZM3 9h18M3 14h18M10 9v11',
up:'M12 19V5m-6 6 6-6 6 6',print:'M6 9V3h12v6M6 18H3v-8h18v8h-3M6 14h12v7H6Z',chat:'M4 5h16v11H9l-5 4Z'
};
const ico=(n,s=18)=>`<svg aria-hidden="true" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[n]}"/></svg>`;
const LOGO=s=>`<svg aria-hidden="true" width="${s}" height="${s}" viewBox="0 0 60 60"><circle cx="30" cy="30" r="29" fill="#1A56A8"/><circle cx="30" cy="30" r="24.5" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.2" stroke-dasharray="2 2.4"/><path d="M30 11.5l13.5 5.2v10.4c0 10.2-6.1 17.2-13.5 20.4-7.4-3.2-13.5-10.2-13.5-20.4V16.7z" fill="#C40311" stroke="#fff" stroke-width="1.6"/><path d="M23.5 23.5h13L30 35z" fill="none" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/><circle cx="23.5" cy="23.5" r="2.7" fill="#fff"/><circle cx="36.5" cy="23.5" r="2.7" fill="#fff"/><circle cx="30" cy="35" r="2.7" fill="#fff"/></svg>`;
const HERO='<svg aria-hidden="true" viewBox="0 0 1440 400" preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="hsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F84D6"/><stop offset=".55" stop-color="#A3CBF2"/><stop offset="1" stop-color="#E8F3FD"/></linearGradient><radialGradient id="hsun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><linearGradient id="hgr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5B8ED0"/><stop offset="1" stop-color="#3E6FB5"/></linearGradient></defs><rect width="1440" height="400" fill="url(#hsky)"/><circle cx="720" cy="150" r="300" fill="url(#hsun)"/><path d="M908 55Q930 58 952 97M908 55Q859 31 809 42M255 90Q250 80 246 107M255 90Q251 98 247 142M1041 99Q996 80 952 97M1041 99Q1092 101 1143 139M809 42Q859 31 908 55M809 42Q756 26 702 45M140 92Q112 93 83 129M140 92Q102 96 65 136M947 175Q949 118 952 97M947 175Q994 119 1041 99M952 97Q930 58 908 55M952 97Q949 118 947 175M742 131Q698 97 655 99M742 131Q709 79 676 63M676 63Q689 36 702 45M676 63Q664 60 653 92M1240 79Q1279 54 1318 66M1240 79Q1235 110 1231 177M1351 223Q1291 182 1231 177M1351 223Q1334 126 1318 66M83 129Q74 115 65 136M83 129Q112 93 140 92M1142 229Q1142 166 1143 139M1142 229Q1186 185 1231 177M653 92Q654 78 655 99M653 92Q664 60 676 63M337 224Q351 202 365 215M337 224Q338 171 338 153M338 153Q352 166 365 215M338 153Q338 171 337 224M247 142Q246 107 246 107M247 142Q251 98 255 90M1318 66Q1279 54 1240 79M1318 66Q1274 104 1231 177M1143 139Q1142 166 1142 229M1143 139Q1187 140 1231 177M1231 177Q1187 140 1143 139M1231 177Q1235 110 1240 79M365 215Q351 202 337 224M365 215Q352 166 338 153M702 45Q689 36 676 63M702 45Q677 51 653 92M65 136Q74 115 83 129M65 136Q102 96 140 92M655 99Q654 78 653 92M655 99Q665 63 676 63M246 107Q250 80 255 90M246 107Q246 107 247 142M477 204Q421 191 365 215M477 204Q407 196 337 224" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.2"/><circle cx="908" cy="55" r="4.2" fill="#E25563" fill-opacity=".9"/><circle cx="255" cy="90" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1041" cy="99" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="809" cy="42" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="140" cy="92" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="947" cy="175" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="952" cy="97" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="742" cy="131" r="4.2" fill="#E25563" fill-opacity=".9"/><circle cx="676" cy="63" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1240" cy="79" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1351" cy="223" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="83" cy="129" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1142" cy="229" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="653" cy="92" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="337" cy="224" r="4.2" fill="#E25563" fill-opacity=".9"/><circle cx="338" cy="153" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="247" cy="142" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1318" cy="66" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1143" cy="139" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="1231" cy="177" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="365" cy="215" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="702" cy="45" r="4.2" fill="#E25563" fill-opacity=".9"/><circle cx="65" cy="136" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="655" cy="99" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="246" cy="107" r="3.2" fill="#fff" fill-opacity=".9"/><circle cx="477" cy="204" r="3.2" fill="#fff" fill-opacity=".9"/><path d="M-20 280h38V400h-38ZM19 263h46V400h-46ZM40 245h3v18h-3ZM68 257h27V400h-27ZM80 239h3v18h-3ZM95 226h42V400h-42ZM139 216h50V400h-50ZM191 288h63V400h-63ZM255 283h31V400h-31ZM291 245h33V400h-33ZM325 287h47V400h-47ZM347 269h3v18h-3ZM373 258h52V400h-52ZM428 268h43V400h-43ZM475 285h35V400h-35ZM514 297h54V400h-54ZM569 277h42V400h-42ZM613 281h27V400h-27ZM643 296h59V400h-59ZM706 290h48V400h-48ZM758 281h44V400h-44ZM779 263h3v18h-3ZM806 266h51V400h-51ZM858 281h41V400h-41ZM877 263h3v18h-3ZM901 305h32V400h-32ZM916 287h3v18h-3ZM937 299h31V400h-31ZM972 290h29V400h-29ZM1006 223h57V400h-57ZM1065 221h40V400h-40ZM1105 273h33V400h-33ZM1141 271h48V400h-48ZM1163 253h3v18h-3ZM1191 247h40V400h-40ZM1235 243h46V400h-46ZM1280 230h60V400h-60ZM1345 260h41V400h-41ZM1364 242h3v18h-3ZM1389 287h28V400h-28ZM1418 288h39V400h-39ZM1436 270h3v18h-3ZM1457 263h30V400h-30ZM1471 245h3v18h-3Z" fill="#C3DBF3"/><path d="M-20 319h40V400h-40ZM21 321h32V400h-32ZM58 295h35V400h-35ZM74 277h3v18h-3ZM93 311h31V400h-31ZM125 262h21V400h-21ZM147 328h37V400h-37ZM189 280h48V400h-48ZM238 274h25V400h-25ZM268 314h31V400h-31ZM303 272h47V400h-47ZM354 293h27V400h-27ZM382 310h21V400h-21ZM406 298h51V400h-51ZM461 304h51V400h-51ZM513 315h26V400h-26ZM544 295h47V400h-47ZM595 282h23V400h-23ZM621 296h44V400h-44ZM669 272h31V400h-31ZM702 262h33V400h-33ZM736 319h24V400h-24ZM764 270h25V400h-25ZM792 290h31V400h-31ZM823 283h51V400h-51ZM879 267h34V400h-34ZM914 309h28V400h-28ZM945 300h28V400h-28ZM978 297h31V400h-31ZM1013 264h33V400h-33ZM1050 329h37V400h-37ZM1087 272h20V400h-20ZM1110 290h43V400h-43ZM1155 274h38V400h-38ZM1173 256h3v18h-3ZM1196 310h28V400h-28ZM1227 275h38V400h-38ZM1267 294h40V400h-40ZM1310 292h34V400h-34ZM1349 267h42V400h-42ZM1393 262h38V400h-38ZM1431 298h24V400h-24ZM1442 280h3v18h-3ZM1456 282h22V400h-22Z" fill="#9DC0E8"/><path d="M-20 325h22V400h-22ZM3 312h41V400h-41ZM48 337h28V400h-28ZM81 340h22V400h-22ZM105 345h23V400h-23ZM128 339h32V400h-32ZM143 321h3v18h-3ZM162 335h34V400h-34ZM178 317h3v18h-3ZM201 311h38V400h-38ZM219 293h3v18h-3ZM241 321h19V400h-19ZM261 315h29V400h-29ZM291 314h22V400h-22ZM316 359h20V400h-20ZM339 313h20V400h-20ZM363 317h20V400h-20ZM371 299h3v18h-3ZM387 344h30V400h-30ZM422 355h25V400h-25ZM448 354h21V400h-21ZM457 336h3v18h-3ZM470 346h26V400h-26ZM497 353h31V400h-31ZM528 361h25V400h-25ZM556 337h23V400h-23ZM579 340h39V400h-39ZM623 336h28V400h-28ZM656 319h27V400h-27ZM686 344h29V400h-29ZM699 326h3v18h-3ZM715 323h20V400h-20ZM736 318h20V400h-20ZM759 349h25V400h-25ZM787 339h22V400h-22ZM814 334h43V400h-43ZM862 343h26V400h-26ZM873 325h3v18h-3ZM890 336h30V400h-30ZM923 348h18V400h-18ZM930 330h3v18h-3ZM943 361h19V400h-19ZM963 334h33V400h-33ZM999 316h37V400h-37ZM1038 354h44V400h-44ZM1085 319h19V400h-19ZM1107 320h37V400h-37ZM1147 319h31V400h-31ZM1182 316h33V400h-33ZM1218 360h24V400h-24ZM1244 319h21V400h-21ZM1268 327h34V400h-34ZM1302 323h39V400h-39ZM1344 359h35V400h-35ZM1380 348h20V400h-20ZM1401 311h37V400h-37ZM1440 326h30V400h-30Z" fill="#7BA6DA"/><rect y="384" width="1440" height="16" fill="url(#hgr)"/></svg>';
const BANNER='<svg aria-hidden="true" viewBox="0 0 1156 124" preserveAspectRatio="none"><path d="M0 96C220 40 420 130 640 70S980 20 1156 64" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="22"/><path d="M0 116C260 70 520 140 760 96S1020 60 1156 92" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="12"/></svg>';
const BAND='<svg aria-hidden="true" viewBox="0 0 1440 150" preserveAspectRatio="none"><path d="M0 120L180 40 360 100 540 30 720 90 900 20 1080 80 1260 30 1440 100" fill="none" stroke="#fff" stroke-opacity=".07" stroke-width="2"/><path d="M0 60L240 110 480 50 720 120 960 40 1200 100 1440 50" fill="none" stroke="#fff" stroke-opacity=".06" stroke-width="2"/></svg>';
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num=v=>v.toLocaleString('en-US'), money=v=>(v/100).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}), pad=v=>String(v).padStart(2,'0');
const date=s=>new Date(s+'T12:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});
const badge=(s,c='')=>`<span class="badge ${c}">${esc(s)}</span>`;
const btn=(a,t,i='',c='',v='')=>`<button class="btn ${c}" data-a="${a}" data-v="${esc(v)}">${i?ico(i,16):''}${esc(t)}</button>`;
const iconBtn=(a,i,title)=>`<button title="${title}" aria-label="${title}" class="icon" data-a="${a}">${ico(i)}</button>`;
const kv=(a,b)=>`<div class="kv"><span>${esc(a)}</span><b>${esc(b)}</b></div>`;
const table=(head,rows,empty='No rows match the current filter.')=>`<div class="scroll"><table><thead><tr>${head.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${rows.length?rows.map(c=>'<tr>'+c.map(v=>`<td>${v}</td>`).join('')+'</tr>').join(''):`<tr><td colspan="${head.length}">${empty}</td></tr>`}</tbody></table></div>`;
function stats(list){return '<div class="stats">'+list.map(([i,name,v,sub],j)=>`<div class="stat"><div class="symbol k${j}">${ico(i,21)}</div><div><span>${name}</span><strong>${v}</strong><small>${sub}</small></div></div>`).join('')+'</div>'}
function notify(msg){clearTimeout(tipTimer);$('toast').textContent=msg;$('toast').classList.add('show');tipTimer=setTimeout(()=>$('toast').classList.remove('show'),5400)}
function openModal(title,inner,wide=false){
  modal.className=wide?'wide':'';
  modal.innerHTML=`<div class="modalHead"><h2>${esc(title)}</h2>${iconBtn('close','close','Close dialog')}</div><div class="modalBody stack">${inner}</div>`;
  if(!modal.open)modal.showModal();
}

const nav=[['home','Home'],['network','Network explorer'],['layers','Review queue'],['table','Invoice ledger'],['spark','Agent findings'],['book','Evidence library'],['review','Human review'],['pulse','Run activity'],['shield','Guided review']];
let token,revision,r=null,man,preview,cat,camera,busy=false,tipTimer,tab=0,metric='count',view='3D',macro=false,macroData=null;
let limits=null,scope='group',page=0,search='',edge=null,only=true,groupPage=0,groupText='',staged=false,requestID=0;
const fval=(x)=>x==null?'—':money(x);
const dataLabel=()=>r?.meta.kind==='Imported CSV'?'Imported CSV':'Synthetic data';
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function resetPage(){companyPage=0;companyText='';page=0;groupPage=0;search=groupText='';edge=null;only=true;scope=r?.selected?'group':'all';macroData=null;macro=false}
function setState(s){
 if(s.revision)revision=s.revision;
 if(Object.hasOwn(s,'run'))r=s.run;
}
async function read(response){
 if(!response.ok){let e=await response.json().catch(()=>({}));throw Error(e.error||'Connection interrupted. Reload the workspace.')}
 return response.json()
}
async function send(action,payload={}){
 const res=await fetch('/city/action',{method:'POST',headers:{'Content-Type':'application/json','X-Sentinel':token},body:JSON.stringify({action,payload,revision})});
 if(action==='download'&&res.ok)return res;
 return read(res)
}
function fail(e){
 const m=e.message==='Failed to fetch'?'Server unreachable. Check the launch terminal, then reload.':e.message;
 if(modal.open){const p=modal.querySelector('.err')||document.createElement('div');p.className='err notice warning';p.textContent=m;p.setAttribute('role','alert');modal.querySelector('.modalBody').prepend(p)}
 else if(!$('main'))root.innerHTML=`<div class="loading">${esc(m)}${btn('reload','Reload','reset')}</div>`;
 else notify(m)
}
async function work(fn){
 if(busy)return;busy=true;document.body.classList.add('busy');
 try{await fn()}catch(e){fail(e)}
 finally{busy=false;document.body.classList.remove('busy')}
}
function jobBox(title,txt,pct){
 if(!$('bar')||!modal.open)openModal(title,'<div class="progress"><i></i></div><h3 id="jobstep"></h3><progress id="bar" max="100"></progress><p>Keep this tab and the local server open. The previous analysis remains available if validation fails.</p>');
 $('bar').value=pct;$('jobstep').textContent=txt+' · '+pct+'%';
 const close=modal.querySelector('[data-a=close]');if(close)close.hidden=true
}
async function poll(job,op){
 while(job.status==='running'){
  jobBox(op==='export'?'Preparing the packet':'Building the network',job.step,job.pct);
  await wait(550);const s=await send('poll');job=s.job;if(!job)throw Error('Job expired. Refresh the page.');revision=s.revision
 }
 const state=await send('state');setState(state);modal.close();resetPage();
 if(job.status==='error'){go(0);openModal('Analysis stopped',`<p>${esc(job.step)}</p>${btn('close','Return to workspace','reset')}`);return}
 if(op==='export'){go(6);await download()}
 else{go(op==='demo'||(op==='import'&&r?.summary?.guide?.kind!=='cent'&&r?.focus)?8:1);notify('Analysis completed in '+job.seconds+' s '+(limits?'on the demo server.':'on this computer.'))}
}
async function start(op,args={}){
 const s=await send(op,args);revision=s.revision;staged=false;await poll(s.job,op)
}
async function download(){
 const res=await send('download'),url=URL.createObjectURL(await res.blob()),link=document.createElement('a');
 link.download='VATNet_'+r.id.slice(0,8)+'_'+r.selected+'_'+r.focus+'_v'+r.history.length+'.zip';link.href=url;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)
}
function shell(body){
 const order=[0,8,1,2,3,4,5,6],off=i=>!r&&i!==0&&i!==5;
 const hot=r?[['nav','Guided review',8],['signals','Browse signals',''],['firms','Company directory',''],['dates','Analysis dates','']]:[['demo','Try guided demo',''],['metro','Metro 2026',''],['help','How it works','']];
 const files=[['/walkthrough/invoices.csv','Guided invoices CSV'],['/walkthrough/companies.csv','Guided companies CSV'],['/examples/invoices.csv','Basic invoices CSV'],['/examples/alternate_headers.csv','Alternative headers CSV']];
 return `<div class="util"><div class="wrapx"><span>${(limits?'Online demo':'Local session')+' · '+(r?esc(r.meta.kind)+' · Run '+r.id.slice(0,8):limits?'Files are processed on the demo server':'No cloud processing')}</span><span class="flex"><button data-a="help">Quick guide</button><span class="sep">|</span>${r?'<button data-a="nav" data-v="7">Run activity</button><span class="sep">|</span>':''}<a href="/classic">Classic lab ↗</a><span class="sep">|</span><span>Version 3.0</span></span></div></div>
 <header class="masthead"><div class="wrapx"><button class="brand" data-a="nav" data-v="0" aria-label="VATNet Sentinel home">${LOGO(60)}<span><b>VATNet Sentinel</b><small>增值税发票网络审查平台 · VAT invoice network review</small></span></button><span class="dsbadge">${r?esc(dataLabel()):limits?'Online demo':'Local only'}</span>
 <div class="seek"><div class="searchbox"><input id="hq" type="search" maxlength="64" aria-label="Search an invoice, company, lot or example ID" placeholder="${r?'Invoice, company or lot ID':'Load a dataset to search'}" ${r?'':'disabled'}><button data-a="hsearch" ${r?'':'disabled'}>${ico('zoom',16)}Search</button><button class="imp" data-a="import">${ico('plus',16)}Import CSV</button></div>
 <div class="hot"><span>Quick links:</span>${hot.map(([a,t,v])=>`<button data-a="${a}" data-v="${v}">${t}</button>`).join('')}</div></div></div></header>
 <nav class="mainnav" aria-label="Main"><div class="wrapx"><button class="navtoggle" data-a="menu" aria-controls="navlist">${ico('menu')}${nav[tab][1]}</button><div id="navlist">${order.map(i=>`<button data-a="nav" data-v="${i}" ${i===tab?'aria-current="page"':''} ${off(i)?'disabled':''}>${nav[i][1]}${i===2&&r?`<em>${num(r.stats.candidates)}</em>`:''}</button>`).join('')}</div></div></nav>
 <main id="main" tabindex="-1" class="${tab===0?'portal':'page'}">${tab===0?body:`<div class="wrapx">${crumbs()}${body}</div>`}</main>
 <footer class="site"><div class="wrapx"><div class="flinks"><button data-a="help">Quick guide</button><span class="sep">|</span><button data-a="explain">Network rules</button><span class="sep">|</span><button data-a="nav" data-v="5">Evidence library</button><span class="sep">|</span><a href="/classic">Classic lab</a>${r?'<span class="sep">|</span><button data-a="clear">Clear workspace</button>':''}</div>
 <div class="fgroups">${files.map(([h,t])=>`<a href="${h}" download>${t}${ico('download',15)}</a>`).join('')}</div>
 <div class="fbody">${LOGO(52)}<div><p>VATNet Sentinel 3.0 · ${limits?'Online demo of the local record review app.':'Local record review on this computer.'} Invoices alone do not establish settlement, intent or market conduct.</p><p>${limits?'Online demo copy · Use the local app for private files · Sessions are temporary':'No cloud processing · Use synthetic or de-identified data · Decisions and review packets stay on this device'}</p></div></div></div></footer>
 <div class="dock" aria-label="Tools">${[['help','info','Quick guide',''],['nav','chat','Ask the agent',4],['nav','review','Human review',6],['nav','pulse','Run activity',7]].map(([a,i,t,v])=>`<button data-a="${a}" data-v="${v}" ${a==='nav'&&!r?'disabled':''}>${ico(i,22)}${t}</button>`).join('')}<button data-a="top">${ico('up',22)}Top</button><button class="hide" data-a="dock" aria-label="Hide tools">Hide</button></div><button class="docktab" data-a="dock">Tools</button>`
}
function crumbs(){
 const here=tab===8&&r?.summary?.guide?`<button data-a="nav" data-v="8">${nav[8][1]}</button>${ico('arrow',12)}<b>${esc(r.selected)} · ${esc(r.summary.guide.key)}</b>`:`<b>${nav[tab][1]}</b>`;
 return `<div class="crumbs">${ico('home',14)}<span>You are here:</span><button data-a="nav" data-v="0">Home</button>${ico('arrow',12)}${here}</div>`
}
const compact=v=>{const x=+String(v).replaceAll(',','');return !isFinite(x)?String(v):x>=1e9?(x/1e9).toFixed(2)+' bn':x>=1e6?(x/1e6).toFixed(2)+' m':String(v)};
const stitle=(t,sub='')=>`<div class="stitle wrapx"><div><span></span><h2>${t}</h2><span></span></div>${sub?`<p>${sub}</p>`:''}</div>`;
const CHECKS={loop:['A lot returns to its first seller','Lot, item and quantity'],repeat:['The same sale appears twice','Lot, item and quantity'],price:['The billed price differs from the contract','Quantity and contract unit price'],relay:['The middle company changes','Lot, item and quantity'],new:['A new seller issues many invoices','Registration date and dates in scope'],short:['Receipt quantities fall short','Quantity and acknowledged units'],cent:['The total differs by one cent','VAT and recorded gross']};
function hero(title,sub,svc){
 return `<section class="hero">${HERO}<div class="herotext"><h1>${title}</h1><p>${sub}</p></div><div class="services wrapx">${svc.map(([a,i,t,v,href])=>href?`<a href="${href}" ${href.endsWith('.csv')?'download':''}>${ico(i,26)}${t}</a>`:`<button data-a="${a}" data-v="${v??''}">${ico(i,26)}${t}</button>`).join('')}</div></section>`
}
function checkCards(){
 const m=r?.guide_info,keys=m?.order||Object.keys(CHECKS);
 return keys.map((k,i)=>{
  const title=m?.titles[k]||CHECKS[k][0],needs=m?.needs[k]||CHECKS[k][1],live=m&&m.coverage[k];
  return `<button class="ccard" data-a="${r?'kind':'demo'}" data-v="${k}"><div class="art c${i%7}">${purpose(k)}${live?`<span class="tag">${num(m.counts[k]||0)}</span>`:''}</div><span class="cap">${esc(title)}</span><small class="${live?'ok':''}">${r?(live?num(m.counts[k]||0)+' signals · '+num(m.coverage[k])+(k==='new'?' firms':' invoices')+' usable':'Unavailable · needs: '+esc(needs)):'Needs: '+esc(needs)}</small></button>`
 }).join('')+`<button class="ccard" data-a="import"><div class="art more">${ico('plus',22)}Map more columns</div><span class="cap">Import your own CSV</span><small>Lot, quantity, prices and registry dates unlock more checks</small></button>`
}
function netPanel(label,note,legend){
 return `<div id="viewport"><canvas id="graph" tabindex="0" aria-label="${label}"></canvas><div hidden id="tip"></div>${note?`<div class="mapnote">${note}</div>`:''}<div class="maptools">${iconBtn('in','plus','Zoom in')}${iconBtn('out','minus','Zoom out')}${iconBtn('reset','reset','Reset view')}</div></div>
 <div class="legendrow"><span><i class="k1"></i>${legend}</span><span><i class="k2"></i>Neighbouring firm</span><span><i class="k3"></i>Flagged record</span><span><span class="solid"></span>Invoice, seller → buyer</span></div>`
}
async function homeGroups(){
 const id=requestID;let v=null;
 try{v=await send('groups',{page:0,query:'',only:!!r.stats.candidates})}catch(e){v=null}
 if(id!==requestID||!$('hotgrid'))return;
 const items=(v?.items||[]).slice(0,8);
 $('hotgrid').innerHTML=items.map(x=>{const n=Object.values(x.signals||{}).reduce((a,b)=>a+b,0);return `<button data-a="select" data-v="${esc(x.id)}"><b>${esc(x.id)}${x.id===r.selected?'<span class="tag blue">Selected</span>':x.candidate?'<span class="tag">Candidate</span>':''}</b><span>${num(x.size)} firms · ${num(x.count)} invoices${n?' · '+num(n)+' signals':''}</span></button>`}).join('')||`<p>${v?'No groups in this window.':'The review queue is unavailable right now.'} ${btn('nav','Open the review queue','layers','link',2)}</p>`
}
function heading(subtitle,button=''){
 return `<div class="heading"><div><h1>${nav[tab][1]}</h1><p>${subtitle}</p></div>${button}</div>`
}
function dates(){return btn('dates',date(r.stats.start)+' – '+date(r.stats.end),'calendar','date')}
function go(i){
 tab=i;requestID++;modal.close();camera?.destroy();camera=null;
 root.innerHTML=shell([home,explorer,groups,ledger,finding,sources,human,activity,guided][i]());
 window.scrollTo(0,0);
 if(i===0&&!r&&preview)mount(preview.graph,true);
 if(i===0&&r){if(r.summary?.group&&r.graph)mount(r.graph);homeGroups()}
 if(i===1)showGraph().catch(fail);
 if(i===2)listGroups().catch(fail);
 if(i===3)listRows().catch(fail);
 if(i===5)referenceList().catch(fail)
}
function home(){
 const actions=`<div class="flex wrap">${btn('demo',r?'Load guided demo':'Try guided demo','play','primary')}${btn('metro',r?'Rebuild Metro 2026':'Analyze Metro 2026','network')}${btn('import','Import my CSV','plus')}</div>`;
 const examples=`<section class="card pad stack"><div class="between"><h2>Try the CSV templates</h2>${badge('UTF-8')}</div><p>For all seven checks, import the guided pair together. Use a copy to prepare a new CSV.</p><div class="flex wrap"><a class="btn" href="/walkthrough/invoices.csv" download>Guided invoices</a><a class="btn" href="/walkthrough/companies.csv" download>Guided companies</a></div><small>Basic import and alternative headers</small><div class="flex wrap">
 <a class="btn" href="/examples/invoices.csv" download>${ico('download',15)}invoices.csv</a><a class="btn" href="/examples/companies.csv" download>${ico('download',15)}companies.csv</a>
 <a href="/examples/alternate_headers.csv" download>Alternative headers ${ico('download',15)}</a></div></section>`;
 const band=sub=>`<div class="band">${BAND}<h2>Network explorer</h2><p>${sub}</p></div>`;
 if(!r){
  const p=preview?.stats||{},pg=preview?.group||{};
  return hero('VAT invoice network review','Follow the invoice trail · seven document checks · runs on this computer',[['demo','play','Try guided demo'],['metro','network','Analyze Metro 2026'],['import','plus','Import my CSV'],['','download','CSV templates','','/walkthrough/invoices.csv'],['nav','book','Evidence library',5],['','layers','Classic lab','','/classic'],['help','info','Quick guide']])+
  `<div class="wrapx"><div class="hotblock"><div class="hotlead"><span>Document checks</span><b>7</b><small>run on this computer</small></div><div class="hotgrid">
  <button data-a="demo"><b>Try guided demo<span class="tag">Start here</span></b><span>52 invoices · a four-company loop</span></button>
  <button data-a="metro"><b>Analyze Metro 2026</b><span>3,000,000 invoices · 20,000 companies</span></button>
  <button data-a="import"><b>Import my CSV</b><span>UTF-8 · ${limits?'up to '+mb(limits.bytes)+' online':'no size limit on this computer'}</span></button>
  <button data-a="help"><b>How it works</b><span>Quick guide to the workspace</span></button>
  <a href="/walkthrough/invoices.csv" download><b>Guided invoices<span class="tag grey">CSV</span></b><span>All seven checks · pair with companies</span></a>
  <a href="/walkthrough/companies.csv" download><b>Guided companies<span class="tag grey">CSV</span></b><span>Registry for the guided pair</span></a>
  <a href="/examples/invoices.csv" download><b>invoices.csv<span class="tag grey">CSV</span></b><span>Basic import template</span></a>
  <a href="/examples/alternate_headers.csv" download><b>Alternative headers<span class="tag grey">CSV</span></b><span>Shows how columns are matched</span></a></div></div></div>`+
  stitle('Metro 2026 at a glance','A synthetic city of 20,000 companies'+(p.start?' · '+date(p.start)+' – '+date(p.end):''))+
  `<div class="wrapx kpis"><div><span>Active companies</span><b>${num(p.active||0)}</b><small>${num(p.isolates||0)} isolated</small></div><div><span>Accepted invoices</span><b>${num(p.count||0)}</b><small>of 3,000,000 input rows</small></div><div><span>Review groups</span><b class="red">${num(p.candidates||0)}</b><small>of ${num(p.groups||0)} communities</small></div><div><span>One-cent warnings</span><b>${num(p.warnings||0)}</b><small>Gross vs net + VAT</small></div><div><span>Net amount (CNY)</span><b>${compact(p.net||0)}</b><small>${esc(p.net||'')}</small></div></div>`+
  stitle('Seven document checks','Each check names the records it needs. A match is a reason to look again, not a finding.')+
  `<div class="wrapx checkpanel"><button class="banner" data-a="demo">${BANNER}<span><b>Guided review</b><small>Start with a four-company loop</small></span></button><div class="cards">${checkCards()}</div></div>`+
  band('Arrows follow invoices from seller to buyer. Drag to rotate, Shift and drag to pan, scroll to zoom.')+
  `<div class="wrapx locrow"><div>${ico('network',18)}<span>Showing</span><span class="red">Metro 2026 · group ${esc(pg.id||'')}</span><span>· preview from the synthetic city</span></div><button data-a="metro">Analyze the full city ${ico('right',16)}</button></div>
  <div class="wrapx netcols"><div class="netleft"><h2 class="bar">Group ${esc(pg.id||'')} preview<span>${num(pg.size||0)} firms · ${num(pg.links||0)} links</span></h2>${netPanel('Preview of synthetic group '+esc(pg.id||''),'Metro 2026 · '+esc(pg.id||'')+' preview','Group member')}</div>
  <aside class="netright"><h2 class="bar">Group ${esc(pg.id||'')}</h2><div>${badge(pg.candidate?'Candidate for review':'Descriptive group',pg.candidate?'gold':'mint')}</div><dl class="facts4"><div><dt>Companies</dt><dd>${num(pg.size||0)}</dd></div><div><dt>Invoices</dt><dd>${num(pg.count||0)}</dd></div><div><dt>Links</dt><dd>${num(pg.links||0)}</dd></div><div><dt>Flags</dt><dd>${num(pg.flags||0)}</dd></div></dl>${kv('Net amount','CNY '+(pg.net||'—'))}
  <div class="redbox">This preview comes from the synthetic Metro 2026 city. Analyze it to open the group, its ledger and the guided checks.</div>${btn('metro','Analyze Metro 2026','network','primary')}<div class="rule"></div><small>Locations are algorithmic. Colour shows group membership, not risk.</small></aside></div>`+
  stitle('What happens to the data?')+`<div class="wrapx split"><section class="card pad stack"><h2>It stays on this computer</h2><p>Only the local server reads the CSV. The app uses temporary files for indexing. Select Clear workspace after review. Download packets stay on your device.</p><div class="flex wrap">${btn('help','How it works','info','link')}<a href="/classic">Open the 200-company lab ↗</a></div></section>${examples}</div>`;
 }
 const m=r.meta,s=r.stats,g=r.summary?.group;
 return hero('VAT invoice network review',`${esc(m.kind)} · ${num(m.accepted)} accepted invoices · ${date(s.start)} – ${date(s.end)}`,[['nav','shield','Guided review',8],['nav','network','Network explorer',1],['nav','layers','Review queue',2],['nav','table','Invoice ledger',3],['nav','chat','Agent findings',4],['nav','book','Evidence library',5],['nav','review','Human review',6]])+
 `<div class="wrapx"><div class="hotblock"><div class="hotlead"><span>Needs review</span><b>${num(s.candidates)}</b><small>candidate groups</small></div><div class="hotgrid" id="hotgrid"><p>Loading review groups…</p></div></div></div>`+
 stitle('Dataset overview','Validation covers the full file. Dates limit the network, signals and review evidence.')+`<div class="wrapx center" style="margin:-8px auto 18px">${dates()}</div>`+
 `<div class="wrapx kpis"><div><span>Companies</span><b>${num(m.companies)}</b><small>${m.registry?'Registry supplied':'From accepted records'}</small></div><div><span>Accepted invoices</span><b>${num(m.accepted)}</b><small>of ${num(m.count)} input rows</small></div><div><span>Review groups</span><b class="red">${num(s.candidates)}</b><small>of ${num(s.groups)} communities</small></div><div><span>Document signals</span><b>${num(signalCount())}</b><small>${num(m.warnings)} one-cent warnings</small></div><div><span>Net amount (${esc(m.currency)})</span><b>${compact(s.net)}</b><small>In this window</small></div></div>`+
 stitle('Seven document checks','Select a check to browse its saved examples. Unavailable checks need more columns.')+
 `<div class="wrapx checkpanel"><button class="banner" data-a="nav" data-v="8">${BANNER}<span><b>Guided review</b><small>${r.summary?.guide?esc(r.selected+' · '+r.summary.guide.title):'Read the evidence and plan the next check'}</small></span></button><div class="cards">${checkCards()}</div></div>`+
 band('Arrows follow invoices from seller to buyer. Select a firm to open it, or a line to see its invoices.')+
 `<div class="wrapx locrow"><div>${ico('network',18)}<span>Showing</span><span class="red">${g?'Group '+esc(g.id):'No active group'}</span><span>· ${date(s.start)} – ${date(s.end)}</span></div><button data-a="nav" data-v="1">Open the network explorer ${ico('right',16)}</button></div>
 <div class="wrapx netcols"><div class="netleft"><h2 class="bar">${g?'Group '+esc(g.id)+' and its neighbours':'Network'}<span>${g?num(r.graph?.shownMembers||0)+' / '+num(r.graph?.total||0)+' members shown':''}</span></h2>${g?netPanel('Group '+esc(g.id)+'. Drag to rotate. Shift and drag to pan.','','Selected group'):'<div id="viewport"><div class="noEdges">No accepted activity in this period.</div></div>'}</div>
 <aside class="netright">${g?`<h2 class="bar">Group ${esc(g.id)}</h2><div>${badge(g.candidate?'Candidate for review':'Descriptive group',g.candidate?'gold':'mint')}</div><dl class="facts4"><div><dt>Companies</dt><dd>${num(g.size)}</dd></div><div><dt>Incident invoices</dt><dd>${num(g.count)}</dd></div><div><dt>Links</dt><dd>${g.links==null?'—':num(g.links)}</dd></div><div><dt>Flags</dt><dd>${g.flags==null?'—':num(g.flags)}</dd></div></dl>${kv('Net amount',m.currency+' '+g.net)}
 <div class="redbox">${esc(r.summary.observation)}</div><div class="flex wrap">${btn('nav','Guided review','shield','primary',8)}${btn('nav','Switch group','layers','',2)}</div>`:`<h2 class="bar">Network</h2><p>No group is active in these dates. Choose different dates or open the review queue.</p>${btn('dates','Choose different dates','calendar')}`}<div class="rule"></div><small>Locations are algorithmic. Colour shows group membership, not risk.</small></aside></div>`+
 stitle('Data and provenance')+`<div class="wrapx workspace"><div class="split"><section class="card pad stack"><div class="between"><h2>${esc(m.kind)}</h2>${badge('Indexed','mint')}</div>
 ${kv('Record dates',m.first+' to '+m.last)}${kv('Net invoiced',m.currency+' '+m.net)}${kv('Gross checks',num(m.checked)+' of '+num(m.accepted))}
 ${kv('Invoice reference',Object.hasOwn(m.mapping,'invoice_id')?'Input ID':'Generated from row number')}<details><summary>Provenance and mapped columns</summary><p>Input SHA-256</p><code>${m.invoice_sha256}</code>${m.registry?'<p>Registry SHA-256</p><code>'+m.registry_sha256+'</code>':''}<p>Dataset identity</p><code>${m.identity}</code>${Object.entries(m.mapping).map(([k,v])=>kv(k,'Column '+(v+1))).join('')}</details>
 <div class='flex wrap'>${btn('nav','Guided review','shield','primary',8)}${btn('nav','Explore network','network','',1)}${btn('firms','Company directory','home')}</div></section>
 <section class="card pad stack"><h2>Exclusions</h2>${Object.entries(m.reasons).map(([k,n])=>kv(k.replaceAll('_',' '),num(n))).join('')||'<p>All records passed the available checks.</p>'}
 ${m.excluded?btn('scope','Inspect excluded rows','table','','excluded'):''}
 <p>Amounts use two decimal places. A one-cent difference remains in the network. Larger differences are excluded. When both VAT and the rate are supplied, VAT must match the half-up calculation.</p>
 ${!m.checked?'<div class="notice warning">VAT and gross columns are both needed to check the invoice total. Other document checks may still be available.</div>':''}</section></div>
 <section class="card pad between"><div><h2>Change dataset</h2><p>Save review packets first. A successful replacement clears the active results.</p></div>${actions}${btn('clear','Clear workspace','close')}</section>${examples}</div>`
}
const mb=n=>(n/1e6).toFixed(n<1e7?1:0)+' MB';
const localNote=()=>`<div class="notice warning" id="sizewarn">${ico('shield',17)}<div><b>Need a larger file?</b> Run VATNet Sentinel on your computer. Files of any size stay on your machine.<ol class="steps"><li>Install Python 3.10 or later.</li><li><a href="${esc(limits.download)}" target="_blank" rel="noopener noreferrer">Download the ZIP</a> and extract it.</li><li>Open <code>Start_Windows.bat</code> on Windows or <code>Start_macOS_Linux.command</code> on macOS and Linux.</li></ol><a href="${esc(limits.repo)}" target="_blank" rel="noopener noreferrer">Source and instructions on GitHub</a></div></div>`;
function picker(){
 openModal('Import a local CSV',`${r?'<div class="notice warning">A successful import replaces the active analysis and clears decisions. Download closed reviews first.</div>':''}<p>Use authorized, de-identified company data or synthetic records. Remove personal identifiers, bank details and free-text notes before importing.</p>
 <label>Invoice CSV · required<input type="file" id="infile" accept=".csv,text/csv"></label>
 <label>Company registry · optional<input type="file" id="regfile" accept=".csv,text/csv"></label>
 <small>UTF-8 with a header. Comma, semicolon, tab or vertical bar. ${limits?'Up to '+mb(limits.bytes)+' per file on this online copy.':'No size, row or company limit on this computer. Keep free disk space of about three times the file size.'} The optional registry requires company_id.</small>
 ${limits?localNote():''}
 <label class="ack"><input type="checkbox" id="consent">I am authorized to analyze these de-identified or synthetic records on this machine.</label>
 <div id="filebar" hidden><progress id="fileprogress" max="100"></progress><p id="filelabel"></p></div>
 ${btn('stage','Check headers','arrow','primary')}`);
}
async function upload(part,file){
 const resp=await fetch('/city/upload/'+part,{method:'POST',headers:{'Content-Type':'application/octet-stream','X-Sentinel':token,'X-Revision':revision,'X-Deidentified':'yes'},body:file});
 const data=await read(resp);revision=data.revision;staged=true;return data.info
}
async function stage(){
 const f=$('infile').files[0],reg=$('regfile').files[0];
 if(!f||!$('consent').checked)throw Error('Select the invoice CSV and confirm the data boundary.');
 if(limits&&(f.size>limits.bytes||reg?.size>limits.bytes)){$('sizewarn')?.classList.add('error');throw Error('This online copy accepts files up to '+mb(limits.bytes)+'. Run VATNet Sentinel on your computer to import larger files without a limit.')}
 $('filebar').hidden=false;$('filelabel').textContent='Staging the local files and checking headers…';
 let info=await upload('invoices',f);if(reg)await upload('companies',reg);
 mapDialog(info,!!reg)
}
function mapDialog(info,reg){
 const menus=info.fields.map(field=>`<label>${field.replaceAll('_',' ')} ${info.required.includes(field)?'*':''}<select class="mapping" data-field="${field}">
 <option value="">${field==='invoice_id'?'Use row numbers':info.required.includes(field)?'Choose a column':'Skip column'}</option>${info.names.map((name,j)=>`<option value="${j}" ${info.mapping[field]===j?'selected':''}>${esc(name)}</option>`).join('')}</select></label>`).join('');
 openModal('Match the invoice columns',`<p>Verify the suggested matches. Fields marked * are required. VAT and gross enable arithmetic checks. Map lot, item and quantity to follow a batch. Add contract price and acknowledged units for pricing and receipt checks.</p><div class="mapgrid">${menus}
 <label>Date format<select id="fmt"><option value="ISO">YYYY-MM-DD</option><option value="DMY">DD/MM/YYYY</option></select></label>
 <label>Currency<input maxlength="3" value="CNY" id="ccy" aria-label="Currency code"></label></div>
 <p>Use decimal points and no thousands separators. Currency must match the chosen code. Only ACTIVE records are accepted when status is mapped. ${reg?'The registry will be checked.':'Firm IDs will come from accepted records.'}</p>
 <div class="between">${btn('close','Discard files')}${btn('process','Validate and analyze','play','primary')}</div>`,true)
}
function settings(){
 openModal('Analysis dates',`<p>Both endpoints are included. Rebuilding the window clears all group decisions in this run. Download closed reviews first.</p>
 <div class="range"><label>From<input type="date" id="lo" value="${r.stats.start}"></label><label>Through<input type="date" id="hi" value="${r.stats.end}"></label></div>
 <div class="between">${btn('year','Full file')}${btn('window','Apply dates','calendar','primary')}</div>`)
}
function metricBar(){
 const s=r.stats;return stats([['home','Active companies',num(s.active),num(s.isolates)+' isolated'],['file','Invoices',num(s.count),r.meta.currency+' '+s.net+' net'],['network','Directed links',num(s.links),num(s.groups)+' communities'],['layers','Review groups',num(s.candidates),num(signalCount())+' signals across checks']])
}
function explorer(){
 const g=r.summary?.group,d=r.graph,s=r.stats;
 return heading('Inspect a group or switch to the network of communities.',dates())+metricBar()+
 `<div class="workbench"><section id="scene" class="scene"><div class="graphTop"><div class="switch">${btn('near','Group','',macro?'':'on')}${btn('far','City','',macro?'on':'')}</div>
 <div class="flex"><div class="switch">${['3D','2D','Table'].map(k=>btn('view',k,'',k===view?'on':'',k)).join('')}</div>${iconBtn('expand','expand','Toggle expanded view')}</div></div>
 <div id="viewport">${view==='Table'?'<div id="connections"></div>':`<canvas id="graph" tabindex="0" aria-label="Drag to rotate. Shift and drag to pan. Use the arrow keys, plus, minus or 0."></canvas><div class="legend"><span><i></i>Selection</span><span><i></i>${macro?'Community':'Nearby firm'}</span><span><i></i>${macro?'Review group':'Selected evidence'}</span></div><div id="tip" hidden></div><div class="maptools">${iconBtn('in','plus','Zoom in')}${iconBtn('out','minus','Zoom out')}${iconBtn('reset','reset','Reset view')}</div>${!g?'<div class="noEdges">No accepted activity in this period.</div>':''}`}</div>
 <div class="graphFoot"><span id="displaycount"></span>${view==='Table'?'<span>All directed pairs</span>':`<label>Line width<select id="metric"><option value="count">Invoice count</option><option value="net" ${metric==='net'?'selected':''}>Net amount</option></select></label>`}</div></section>
 <section class="card inspector stack"><div class="between"><h2>${g?'Group '+g.id:'No active group'}</h2>${iconBtn('explain','info','View rules')}</div>
 ${g?`<div class="between">${badge(g.candidate?'Candidate for review':'Descriptive group',g.candidate?'gold':'mint')}${btn('nav','Switch group','layers','link',2)}</div>
 <div class="groupStats"><div><small>Companies</small><b>${num(g.size)}</b></div><div><small>Incident invoices</small><b>${num(g.count)}</b></div></div>
 ${kv('Net amount',r.meta.currency+' '+g.net)}
 <div class="reason ${g.candidate?'':'neutral'}"><span>${ico('spark',16)}Record check</span><p>${esc(r.summary.observation)}</p>
 ${g.candidate?refLine(r.summary.guide.trace[0]):''}</div>
 ${btn('nav','Guided review','right','primary fill',8)}`:btn('dates','Choose different dates','calendar')}</section></div>
 <section class="card between pad"><div><h2>Full ledger</h2><p>${num(s.count)} invoices in this window. The drawing uses a limited set of visible links.</p></div><div class="flex wrap">${btn('scope','All invoices','table','','all')}${btn('signals','Browse signals','zoom')}${btn('scope','Rounding','warn','','warnings')}${btn('nav','Review queue','layers','primary',2)}</div></section>
 <section class="card pad stack"><div class="between"><h2>Window totals · ${r.meta.currency}</h2>${btn('firms','Company directory','home')}</div>
 <div class="totals">${[['Net invoiced',s.net],['VAT',s.vat],['Recorded gross',s.gross],['Gross − net − VAT',s.difference]].map(([label,val])=>`<div><small>${label}</small><b>${val??'Unavailable'}</b></div>`).join('')}</div>
 <p>${num(s.checked)} gross checks. Positive and negative differences can cancel out. Inspect individual warnings even when the difference totals zero.</p></section>
 ${s.projected<s.links?`<div class="notice warning">Grouping used ${num(s.projected)} of ${num(s.links)} links to bound memory. Financial totals include every accepted invoice in the window.</div>`:''}`
}
function mount(graph,isPreview=false){
 if(!$('graph'))return;
 graph.city=true;graph.currency=r?.meta.currency||'CNY';
 try{camera=drawNetwork($('graph'),graph,graph.groups[0]||null,view==='Table'?'3D':view,metric,item=>{
  if(isPreview){notify('Select Analyze Metro 2026 to inspect the live records.');return}
  if(macro){
   if(typeof item==='string')switchGroup(item);
   else openModal('Community relationship',kv('Issuer group',item.s)+kv('Recipient group',item.b)+kv('Invoices',num(item.count))+kv('Net',graph.currency+' '+money(item.net))+btn('select','Open '+item.s,'network','primary',item.s)+btn('select','Open '+item.b,'network','',item.b))
  }else if(typeof item==='string')work(()=>firm(item));else showEdge(item.s,item.b)
 })}catch(e){$('viewport').innerHTML='<div class="noEdges">Drawing unavailable. Use Table.</div>'}
}
async function showGraph(){
 const turn=requestID;
 if(view==='Table'){page=0;search='';await linkList();return}
 if(macro&&!macroData)macroData=await send('overview');
 if(turn!==requestID)return;
 const model=macro?macroData:r.graph;
 $('displaycount').textContent=macro?num(model.nodes)+' / '+num(model.total)+' groups · '+num(model.edges.length)+' / '+num(model.links)+' links':
   (model.shownMembers||0)+' / '+model.total+' members · '+num(model.edges.length)+' / '+num(model.links)+' links';
 mount(model)
}
function pager(n,more,action){
 return `<div class="pager">${n?btn(action,'Previous','','mini',-1):''}<span>Page ${n+1}</span>${more?btn(action,'Next','','mini',1):''}</div>`
}
async function linkList(){
 const turn=requestID;const m=await send('links',{page,query:search});if(turn!==requestID)return;
 $('displaycount').textContent='Firm links · page '+(page+1);
 $('connections').innerHTML=`<div class="sectionHead"><input id="linkq" placeholder="Exact company ID" value="${esc(search)}"><button class="btn" data-a="linksearch">Search</button></div>`+table(['Seller','Buyer','Invoices','Net '+r.meta.currency],m.rows.map(x=>[btn('edge',x.s,'','link',x.s+'|'+x.b),x.b,num(x.count),x.net]))+pager(page,m.more,'linkpage')
}

function groups(){
 return heading('A boundary invoice can contribute to two review groups. Network totals count it once.',dates())+
 `<section class="card"><div class="sectionHead"><div><h2 id="groupTotal">Communities</h2><p>Ordered by check type and number of signals. A decision applies to one example.</p></div>
 <div class="flex wrap"><select id="filter" aria-label="Filter groups"><option value="flags" ${only?'selected':''}>Review candidates</option><option value="all" ${!only?'selected':''}>All groups</option></select><label class="search">${ico('zoom')}<input type="search" id="groupq" aria-label="Group or firm" value="${esc(groupText)}" placeholder="Group or exact firm ID"></label>${btn('gosearch','Find')}</div></div><div id="groups"></div></section>`
}
async function listGroups(){
 const id=requestID,v=await send('groups',{page:groupPage,query:groupText,only});if(id!==requestID)return;
 $('groupTotal').textContent=num(v.total)+' matching groups';
 const actions={};for(const a of r.decisions)actions[a.group]=(actions[a.group]||0)+1;
 $('groups').innerHTML=table(['Group','Firms','Invoices','Links','Net '+r.meta.currency,'Signals','Example reviews'],v.items.map(x=>[
 btn('select',x.id,'network','link',x.id),num(x.size),num(x.count),num(x.links),x.net,btn('relatedgroup',num(Object.values(x.signals).reduce((a,b)=>a+b,0)),'','link',x.id),
 actions[x.id]?badge(actions[x.id]+' reviewed','mint'):x.candidate?'Pending':'—'
 ]),'No groups match. Switch to All groups or clear the search.')+pager(groupPage,(groupPage+1)*25<v.total,'gpage')
}
function ledger(){
 return heading('Search with a complete, case-sensitive invoice or company ID. Exclusions cover the full file.',dates())+
 `<section class="card"><div class="sectionHead"><div><h2>${scope==='edge'?esc(edge.join(' → ')):scope==='excluded'?'Excluded rows':scope==='all'?'All invoices':scope==='warnings'?'Rounding warnings':r.selected?'Selected group '+r.selected:'Window ledger'}</h2><p>Amounts in ${r.meta.currency}. Rows are ordered by source position.</p></div>
 <div class="flex filters"><select id="scope" aria-label="Scope">${[['all','All invoices'],['group','Selected group'],['warnings','All rounding warnings'],['flags','Group rounding warnings'],['internal','Internal'],['inbound','Inbound'],['outbound','Outbound'],['excluded','Excluded records'],...(edge?[['edge','Selected link']]:[])].map(([k,t])=>`<option value="${k}" ${scope===k?'selected':''}>${t}</option>`).join('')}</select>
 <label class="search">${ico('zoom',16)}<input id="search" type="search" placeholder="Exact ID" value="${esc(search)}" maxlength="64" aria-label="Exact invoice or firm ID"></label>${btn('search','Search')}</div></div>
 <div id="rows"><p class="pad">Loading records…</p></div></section>
 ${!r.stats.checked?'<div class="notice warning">No accepted records in this window have both VAT and gross available. No discrepancy check was performed.</div>':''}`
}
async function listRows(){
 const id=requestID;const v=await send('page',{scope,query:search,page,edge});if(id!==requestID)return;
 $('rows').innerHTML=(scope==='excluded'?table(['Source row','Reference','Exclusion reason'],v.rows.map(x=>[num(x.row),esc(x.id||'Invalid ID'),esc(x.reason.replaceAll('_',' '))])):
 table(['Invoice','Date','Seller','Buyer','Net','VAT','Gross','Difference','Examples'],v.rows.map(x=>[
 btn('invoice',x.id,'','link',x.id),x.date,btn('firm',x.s,'','link dark',x.s),btn('firm',x.b,'','link dark',x.b),money(x.net),fval(x.vat),fval(x.gross),
 x.delta===null?badge('Not checked'):x.delta?badge(money(x.delta),'gold'):badge('Exact','mint'),x.signal_count?btn('lookup',num(x.signal_count)+' linked','shield','link',x.id):'—'
 ])))+pager(page,v.more,'rowpage')
}
function openLedger(k,q='',pair=null){scope=k;search=q;edge=pair;page=0;go(3)}
function showEdge(s,b){openLedger('edge','',[s,b])}
let companyPage=0,companyText='';
async function directory(){
 const data=await send('firms',{page:companyPage,query:companyText});
 openModal('Company directory',`<p>Counts cover the current date range. Select a company to inspect its invoices and net amounts.</p>
 <div class="flex"><input id="companyquery" maxlength="64" aria-label="Search company code or sector" value="${esc(companyText)}" placeholder="Company ID or sector · case-sensitive">${btn('findcompany','Search','zoom')}</div>
 ${table(['Company','Sector','Group','Issued','Received'],data.rows.map(x=>[btn('firm',x.id,'','link',x.id),esc(x.sector),x.group||'Isolate',num(x.sent),num(x.received)]))}
 ${pager(companyPage,data.more,'cpage')}`,true);
 modal.scrollTop=0
}
async function firm(id){
 let f=await send('firm',{code:id});
 openModal(f.id,kv('Sector',f.sector)+kv('Community',f.group||'Isolate')+kv('Invoices issued',num(f.sent))+kv('Invoices received',num(f.received))+kv('Issued net',r.meta.currency+' '+f.issued_net)+kv('Received net',r.meta.currency+' '+f.received_net)+kv('Directed links',num(f.links))+kv('Incident net',r.meta.currency+' '+f.net)+btn('firmrows','Inspect invoices','table','primary',f.id)+(f.group?btn('select','Open '+f.group,'network','',f.group):'')+btn('lookup','Find related signals','shield','',f.id)+btn('backdir','Company directory','home'))
 modal.scrollTop=0
}
async function invoice(id){
 const x=await send('invoice',{ident:id});
 openModal(id,`<div class="between">${badge(x.delta===null?'Not checked':x.delta?'Accepted with warning':'Gross matches',x.delta?'gold':'mint')}<small>Source row ${num(x.row)}</small></div>
 ${kv('Issue date',x.date)}${kv('Seller',x.s)}${kv('Buyer',x.b)}${kv('Currency',r.meta.currency)}${kv('Net',money(x.net))}
 ${kv('VAT rate',x.rate==null?'Unreported':x.rate/100+'%')}${kv('VAT amount',fval(x.vat))}${kv('Recorded gross',fval(x.gross))}
 ${kv('Net + VAT',x.vat==null?'Unavailable':money(x.net+x.vat))}
 ${x.item!=null||x.qty!=null||x.lot!=null||x.ack!=null||x.unit!=null?`<h3>Supporting details</h3>${kv('Lot reference',x.lot||'Unknown')}${kv('Item',x.item||'Unknown')}${kv('Quantity',x.qty??'Unknown')}${kv('Units acknowledged',x.ack??'Unknown')}${kv('Contract unit net',fval(x.unit))}`:''}
 ${x.registered?kv('Seller registered',x.registered):''}${x.area?kv('Seller area',x.area):''}
 <div class="notice ${x.delta?'warning':''}">${x.delta===null?'VAT and gross are both required to check a discrepancy.':'Recorded gross minus net and VAT equals '+money(x.delta)+'.'}</div>
 <div class="flex">${btn('firm','Inspect seller','home','',x.s)}${btn('firm','Inspect buyer','home','',x.b)}</div>${btn('lookup','Find related signals','shield','primary',x.id)}`);modal.scrollTop=0
}
function noReview(){
 return `<section class="card empty"><h2>No active review candidate</h2><p>${r.stats.checked?'Choose a candidate group or adjust the dates.':'Both VAT and gross data are needed for the one-cent review test.'}</p>${btn('nav','View groups','layers','primary',2)}</section>`
}
function finding(){
 if(!r.summary)return noReview();
 const f=r.summary,g=f.group,review=g.candidate;
 const examples=(f.guide?.trace||[]).map(x=>btn('invoice',x.id,'file','mini',x.id)).join('');
 return heading('Review the trigger and test an alternative explanation.',btn('nav','Review queue','layers','',2))+
 `<div class="split detail"><div class="stack"><section class="card pad stack">
 <div class="between"><h2>${g.id} · ${num(g.size)} firms</h2>${badge(review?'Candidate for review':'Descriptive only',review?'gold':'mint')}</div>
 <p class="lead">${esc(f.observation)}</p>
 ${review?`<div class="flex wrap">${examples}</div><p>${esc(f.guide.trace_label)} · ${esc(f.guide.key)}</p>
 ${btn('nav','See explanation and checklist','shield','link',8)}<h3>Alternative explanation</h3><p>${f.alternative}</p>`:''}
 <div class="notice">${ico('shield',17)}${f.limitations}</div>${review?btn('nav','Continue to review','right','primary',6):''}</section>
 ${review?`<section class="card pad stack"><div class="between"><h2>Challenge the finding</h2>${badge(r.challenges.length+' / 6')}</div>
 ${r.challenges.slice().reverse().map(a=>`<div class="reason neutral"><strong>${esc(a.intent.toUpperCase())}</strong><p>${esc(a.answer)}</p><div class="flex wrap">${a.peers.map(x=>btn('invoice',x.id,'file','link',x.id)).join('')}</div></div>`).join('')}
 ${r.history.length||r.challenges.length>=6?'<p>Questions for this example are locked. Rebuild the window for a fresh review.</p>':`<p>Ask about the selected signal. The local intent model routes English questions to bounded checks. Do not enter identifying information.</p><div class="flex wrap">${['What documents are missing?','What else could explain this?','Compare similar invoices','Would the group still qualify without this warning?','Does this prove fraud?'].map(q=>btn('prompt',q,'','mini',q)).join('')}</div>
 <textarea id="question" maxlength="220" placeholder="What documents are missing?" aria-label="Ask the agent"></textarea>${btn('ask','Run challenge','spark','primary')}`}</section>`:''}</div>
 <div class="stack"><section class="card pad stack"><h2>Group totals</h2>${kv('Incident invoices',num(g.count))}${kv('Net',r.meta.currency+' '+g.net)}
 ${table(['Direction','Invoices','Net '+r.meta.currency,'Warnings'],Object.entries(f.parts).map(([k,x])=>[btn('scope',k,'','link',k),num(x.count),x.net,num(x.flags)]))}
 <p>Inbound and outbound invoices also appear in another group. Use the window total for the complete network.</p>
 ${btn('scope','Inspect group ledger','table','','group')}</section>
 <section class="card pad stack"><h2>How selection works</h2><p>${esc(f.guide?.basis||'There is no selected document signal for this group.')}</p>
 <p>For a comparison, the agent retrieves up to three nearest invoices at the same reported rate or with the rate missing. A 30-day gap has the same weight as 10,000 currency units.</p>${btn('nav','Check source status','book','link',5)}</section></div></div>`
}
function sources(){
 return heading('Browse sources separately from the record checks.')+
 `<section class="card pad stack"><h2>Linked data</h2>
 ${r?.summary?.guide?.trace.length?`<div class="flex wrap">${r.summary.guide.trace.map(x=>btn('invoice',x.id+' · Row '+num(x.row),'file','',x.id)).join('')}</div>`:'<p>No linked examples for this selection.</p>'}
 <div class="notice warning">No external legal passages are admitted. The 32 catalog entries are for manual inspection only. External links require internet access.</div>
 <details><summary>Background reading for Guided review</summary><p>The rules use local demonstration thresholds. These sources describe general patterns and do not establish facts about any selected firm.</p>
 <p><a href="https://www.fatf-gafi.org/content/dam/fatf-gafi/reports/Trade-Based-Money-Laundering-Risk-Indicators.pdf" rel="noreferrer noopener" target="_blank">FATF / Egmont Group · Trade-based money laundering risk indicators (2021), pp. 4–5 ↗</a></p>
 <p><a href="https://taxation-customs.ec.europa.eu/taxation/vat/fight-against-vat-fraud/vat-carousel-fraud_en" rel="noreferrer noopener" target="_blank">European Commission · VAT carousel fraud in the EU ↗</a></p></details></section>
 <section class="card pad stack"><div class="between"><h2>Reference register</h2><label class="search">${ico('zoom',15)}<input type="search" id="qref" aria-label="Filter references" placeholder="Title or jurisdiction"></label></div><div id="refs" class="sources"></div></section>`
}
async function referenceList(){
 if(!cat)cat=(await send('catalog')).items;
 if(!$('refs'))return;
 const term=$('qref').value.toLowerCase();
 $('refs').innerHTML=cat.filter(x=>Object.values(x).join(' ').toLowerCase().includes(term)).map(x=>`<article class="stack"><div class="between"><strong>${esc(x.source_id)}</strong>${badge('Not admitted')}</div><h3>${esc(x.title)}</h3><p>${esc(x.issuer)} · ${esc(x.version)}</p><small>${esc(x.source_type)} · ${esc(x.jurisdiction)}</small>${/^https:\/\//.test(x.authoritative_url)?`<a href="${esc(x.authoritative_url)}" target="_blank" rel="noopener noreferrer">Original source ${ico('out',14)}</a>`:''}</article>`).join('')||'<p>No matches.</p>'
}
function human(){
 if(!r.summary?.group.candidate)return noReview();
 return heading('Group '+r.selected+' · '+r.focus+' · Decisions stay on this computer.',btn('nav','Agent findings','spark','',4))+
 `<div class="split"><section class="card pad stack"><h2>Record a decision</h2><p>${esc(r.summary.observation)}</p>
 <div class="stepHint"><b>${stepSummary()} · ${r.checks.filter(x=>x!=='matched').length} unresolved</b><p>${esc(r.next_action)}</p>${btn('nav','Review checklist','shield','link',8)}</div>
 <small>A decision applies to this example. Closing records your assessment. It does not resolve unchecked items or establish wrongdoing.</small>
 <label>Decision<select id="decision"><option value="">Choose a decision</option><option value="REQUEST_MORE_EVIDENCE">Request more evidence</option><option value="CLOSE_REVIEW">Close review</option></select></label>
 <label>Rationale<textarea id="note" rows="6" maxlength="4096" placeholder="What did you check? What remains uncertain?"></textarea></label>
 <p>Use English. Keep out personal data, accusations and confidential details. No request or referral is sent.</p>
 <label class="ack"><input type="checkbox" id="ack">I understand the limits of the available evidence.</label>
 ${btn('save',r.history.length?'Save revision':'Save decision','check','primary')}</section>
 <div class="stack"><section class="card pad stack"><h2>Review packet</h2><p>${r.eligible?'Includes trace.csv, an HTML report, JSON, checksums and all '+num(r.summary.group.count)+' incident records in lineage.csv. Store this file securely.':'Close the review with a rationale to enable export.'}</p>
 ${r.eligible?btn('export',r.ready?'Download again':'Download review ZIP','download','primary'):'<button class="btn" disabled>Download review ZIP</button>'}
 <small>Use the packet for local documentation only. Formal legal findings are disabled.</small></section>
 <section class="card pad stack"><h2>Decision history</h2>${r.history.slice().reverse().map(x=>`<div class="history"><b>Version ${x.version} · ${x.action==='CLOSE_REVIEW'?'Closed':'Evidence requested'}</b><p>${esc(x.rationale)}</p><small>${x.at}</small></div>`).join('')||'<p>Awaiting review.</p>'}</section></div></div>`
}
function activity(){
 return heading('Execution history and provenance for this analysis window.')+`<section class="card pad stack"><h2>Run identifiers</h2>
 ${kv('Run ID',r.id)}${kv('Period',r.stats.start+' to '+r.stats.end)}${kv('Projection',num(r.stats.projected)+' of '+num(r.stats.links)+' links')}
 ${kv('Grouping','Weighted Louvain · Seed 42')}${kv('Provider','Local classifier · 0 external API calls')}
 <small>Review snapshot SHA-256</small><code>${r.snapshot}</code></section>
 <section class="card"><div class="sectionHead"><h2>Recent events</h2>${badge('Latest 100')}</div>
 ${table(['#','UTC time','Step','Time (ms)','Result'],r.events.slice().reverse().map(e=>[e.seq,e.utc.slice(11,23),btn('event',e.tool,'','link',e.seq),num(e.ms),esc(e.result)]))}</section>`
}

const statusLabels={open:'Not checked',matched:'Consistent',missing:'Unavailable',conflict:'Still inconsistent'};
const signalCount=()=>Object.values(r.guide_info.counts).reduce((t,n)=>t+n,0);
const stepSummary=()=>r.checks.filter(x=>x!=='open').length+' of 3 checked';
const refLine=x=>btn('invoice',x.id,'file','link',x.id);
const purpose=k=>({loop:'Lot returns',repeat:'Repeat bills',price:'Price gaps',relay:'Intermediaries',new:'New sellers',short:'Receipt gaps',cent:'Rounding'})[k];
let pat='',terms='',guidePage=0,groupOnly=false,fsz='m';
function areaStats(){
 const m=r.guide_info;
 return `<div class="guideCounts">${m.order.map(k=>`<button class="kindOpt ${k===r.summary?.guide?.kind?'current':''}" data-a="kind" data-v="${k}" title="${esc(m.titles[k])}"><span>${purpose(k)}</span><b>${m.coverage[k]?num(m.counts[k]||0):'—'}</b></button>`).join('')}</div>`
}
function coverage(){
 let m=r.guide_info;
 return `<section class="card pad stack"><div class="between"><h2>What the file can tell us</h2>${badge(Object.values(m.coverage).filter(x=>x>0).length+' of 7 checks available')}</div>
 ${table(['Check','Inputs needed','Usable records','Signals','Saved examples'],m.order.map(k=>[btn('kind',purpose(k),'','link',k),esc(m.needs[k]),m.coverage[k]?num(m.coverage[k])+(k==='new'?' firms':' invoices'):badge('Unavailable','gold'),m.coverage[k]?num(m.counts[k]||0):'—',num(m.stored[k]||0)]))}
 <p>Counts cover the full date range selected. One invoice can support several signals. A dash means a check could not run. Missing quantities stay unknown. The app does not estimate guilt, loss or a probability of fraud.</p>
 ${m.skipped?`<div class="notice warning">${num(m.skipped)} lot groups had over 64 records. The three route and repetition checks skipped them.</div>`:''}
 ${m.relay_limit?'<div class="notice warning">The intermediary index reached its capacity. Its results are partial.</div>':''}
 <small>A signal is counted once per check and example. The browser lists up to ${num(m.limit)} examples per check plus the first example for any remaining group. A repeated lot, item and quantity are needed to follow records across companies.</small>
 ${Object.keys(r.meta.unusable_fields||{}).length?'<div><b>Unusable optional values in the full file</b>'+Object.entries(r.meta.unusable_fields).map(([k,v])=>kv(k,num(v))).join('')+'</div>':''}
 <details><summary>Terms in plain English</summary><p><b>Net</b> is the amount before VAT. <b>Gross</b> includes VAT. A <b>lot</b> is a batch reference supplied by the file. An arrow runs from invoice seller to buyer. A <b>group</b> is a set of companies linked by repeated business. A <b>signal</b> is a reason to check records. An invoice alone cannot prove delivery, payment, ownership or intent.</p></details></section>`
}
function pathView(g){
 if(!['loop','relay'].includes(g.kind))return '';
 const legs=g.kind==='relay'?[g.trace.slice(0,2),g.trace.slice(2,4),g.trace.slice(4,6)]:[g.trace];
 return legs.map((nodes,i)=>`<div class="trailbox"><div class="route">${[nodes[0].s,...nodes.map(x=>x.b)].map((k,j)=>`${j?`<button class="arrowline" data-a="invoice" data-v="${esc(nodes[j-1].id)}" title="Open ${esc(nodes[j-1].id)}" aria-label="Invoice ${esc(nodes[j-1].id)}">${ico('right',22)}</button>`:''}<button class="hop ${j===0||(j===nodes.length&&g.kind==='loop')?'origin':''}" data-a="firm" data-v="${esc(k)}">${esc(k)}</button>`).join('')}</div>${g.kind==='relay'?`<small>Lot ${esc(nodes[0].lot)} · ${num(g.context.counts[i])} matching routes through this intermediary</small>`:''}</div>`).join('')
}
function compareView(g){
 let x=g.trace[0],p=g.kind==='price';
 if(!p&&g.kind!=='short'&&g.kind!=='cent')return '';
 const pairs=p?[['Contract',x.qty*x.unit],['Billed',x.net]]:g.kind==='short'?[['Invoiced',x.qty],['Acknowledged',x.ack]]:[['Net + VAT',x.net+x.vat],['Gross',x.gross]];
 const top=Math.max(1,...pairs.map(a=>a[1]));
 return '<div class="numberbars">'+pairs.map(([label,v],i)=>`<div><span>${label}</span><div class="meter"><i style="width:${100*v/top}%"></i></div><b>${g.kind==='short'?num(v):money(v)}</b></div>`).join('')+'</div>'
}
function evidenceTable(g){
 return `<section class="card pad stack"><div class="between"><h2>${esc(g.trace_label)}</h2>${btn('nav','See network','network','link',1)}</div>
 ${pathView(g)}${compareView(g)}
 ${table(['Date','Source invoice','Seller → Buyer','Net '+r.meta.currency,'Acknowledged / billed'],g.trace.map(x=>[
 x.date,refLine(x),esc(x.s)+' → '+esc(x.b),money(x.net),x.qty==null?'—':(x.ack==null?'Unknown':num(x.ack))+' / '+num(x.qty)]))}
 ${g.limits.map(s=>'<div class="notice warning">'+esc(s)+'</div>').join('')}
 <small>Select an invoice for its source row and arithmetic. Arrows follow invoices. Delivery and payment require independent records.</small>
 <details><summary>Why this check matched</summary><p>${esc(g.basis)} These are demonstration rules. They carry no legal threshold.</p></details></section>`
}
function guided(){
 const g=r.summary?.guide,m=r.guide_info,tot=signalCount();
 if(!g)return heading('Read the evidence, test an explanation and plan the next check.',`<div class="flex wrap">${dates()}${btn('signals','Browse signals','zoom','primary')}</div>`)+areaStats()+`<section class="card pad stack"><h2>${r.stats.count?'No matching signal for this selection':'No accepted invoices in these dates'}</h2>
 <p>${tot?'Use Browse signals to inspect another group.':'Check the date range and optional fields below. No match does not establish that every transaction is valid.'}</p><div class="flex wrap">${btn('nav','Review file','data','',0)}${btn('demo','Try guided demo','play')}</div></section>`+coverage();
 const done=r.checks.filter(x=>x!=='open').length,grp=r.summary.group,fig=pathView(g)+compareView(g);
 return areaStats()+`<article class="paper"><header class="paperHead"><span class="tagline">${badge(purpose(g.kind),'gold')}<span>${esc(r.selected)} / ${esc(g.key)}</span></span>
 <h1>${esc(r.selected)} · ${esc(g.title)}</h1>
 <div class="meta"><span>Window: ${date(r.stats.start)} – ${date(r.stats.end)}</span><span>Source: ${esc(r.meta.kind)}</span><span class="fs">Text size:${[['l','Large'],['m','Medium'],['s','Small']].map(([k,t])=>`<button data-a="fs" data-v="${k}" aria-pressed="${fsz===k}">${t}</button>`).join('')}</span><button data-a="print">${ico('print',14)}Print</button><button data-a="brief">${ico('book',14)}Supervisor brief</button><button data-a="related">${ico('layers',14)}In this group</button></div></header>
 <div class="article" id="article" data-fs="${fsz}">
 <section class="stack"><h2 class="bar">1 · What the file shows</h2><p class="indent">${esc(g.observation)}</p><div class="factgrid">${g.facts.map(([k,v])=>`<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join('')}</div></section>
 <section class="stack"><div class="between"><h2 class="bar">2 · ${esc(g.trace_label)}</h2>${btn('nav','See network','network','link',1)}</div>
 ${fig?`<figure class="figure">${fig}<figcaption class="figcap">Figure 1 · Arrows follow invoices from seller to buyer. Select a company or an arrow.</figcaption></figure>`:''}
 ${table(['Date','Source invoice','Seller → Buyer','Net '+r.meta.currency,'Acknowledged / billed'],g.trace.map(x=>[
 x.date,refLine(x),esc(x.s)+' → '+esc(x.b),money(x.net),x.qty==null?'—':(x.ack==null?'Unknown':num(x.ack))+' / '+num(x.qty)]))}
 ${g.limits.map(s=>'<div class="notice warning">'+esc(s)+'</div>').join('')}
 <small>Select an invoice for its source row and arithmetic. Arrows follow invoices. Delivery and payment require independent records.</small>
 <details><summary>Why this check matched</summary><p>${esc(g.basis)} These are demonstration rules. They carry no legal threshold.</p></details></section>
 <section class="stack"><h2 class="bar">3 · Pattern and alternative</h2><div class="twobox"><div><span class="eyebrow">Possible pattern</span><h3>${esc(g.motif)}</h3><p>${esc(g.meaning)}</p></div><div><span class="eyebrow">Another explanation</span><p>${esc(g.alternative)}</p></div></div>
 <div class="flex wrap">${btn('nav','Ask the agent','spark','',4)}${btn('brief','Supervisor brief','book')}</div></section>
 <section class="stack"><div class="between"><h2 class="bar">4 · What to check next</h2>${badge(stepSummary(),'mint')}</div>
 <div class="track" aria-label="${stepSummary()}"><i style="width:${100*done/3}%"></i></div>
 <div class="checklist">${g.steps.map((v,i)=>`<div class="todo"><span>${i+1}</span><div><label for="step${i}">${esc(v)}</label><select class="resultPicker" id="step${i}" data-step="${i}" aria-label="Check ${i+1} outcome">${Object.entries(statusLabels).map(([code,label])=>`<option value="${code}" ${r.checks[i]===code?'selected':''}>${label}</option>`).join('')}</select></div></div>`).join('')}</div>
 <small>Use the documents you are authorized to review. Changes save in this session and reopen a closed example for revision.</small>
 <div class="stepHint"><b>${done<3?'Next action':'Follow-up'}</b><p>${esc(r.next_action)}</p></div></section>
 <div class="actions">${btn('nav','Record a decision','review','primary',6)}${btn('request','Prepare document request','file')}</div>
 <section class="stack"><h2 class="bar">Decision guidance</h2><p class="indent">${esc(g.next)}</p><small>This is a local review aid. A person decides whether to seek more evidence or close the example. No automatic referral is made.</small></section></div>
 <aside class="aside"><section class="box"><h2>Selected group</h2><div><span class="big">${esc(r.selected)}</span><div>${badge(grp.candidate?'Candidate for review':'Descriptive group',grp.candidate?'gold':'mint')}</div>${kv('Companies',num(grp.size))}${kv('Incident invoices',num(grp.count))}${kv('Net',r.meta.currency+' '+grp.net)}${btn('nav','Open in network','network','',1)}</div></section>
 <section class="stack"><h2 class="bar">Checks in this file</h2><ol class="numlist">${m.order.map((k,i)=>`<li class="${m.coverage[k]&&m.counts[k]?'':'off'}"><button data-a="kind" data-v="${k}"><span>${i+1}</span><span><b>${esc(m.titles[k])}</b><small>${m.coverage[k]?num(m.counts[k]||0)+' signals':'Unavailable · needs: '+esc(m.needs[k])}</small></span></button></li>`).join('')}</ol>${btn('signals','Browse signals','zoom','primary')}</section>
 <div class="graybox"><b>About this review</b><span>${esc(r.summary.limitations)}</span><div>${dates()}</div></div></aside></article>`+coverage()
}
function summaryDialog(action){
 const g=r.summary.guide;
 const refs=g.trace.map(x=>x.id+' ('+x.date+')').join(', ');
 if(action==='request'){
    const text='Document request for review · '+r.selected+' / '+g.key+'\n\nPlease help reconcile the following records for '+r.stats.start+' to '+r.stats.end+'.\n'+refs+'\n\n'+g.request+'\n\nPlease use the approved secure channel and limit the response to the listed records. If a document is unavailable, identify the gap or the expected availability date.';
    openModal('Draft document request',`<p>Edit this local draft before using it. Follow your organization’s access and approval procedures. Nothing is sent or saved from this dialog.</p><textarea rows="11" id="draft" aria-label="Request draft">${esc(text)}</textarea>${btn('markdraft','Select text','file','primary')}`);
 }else{
    const current=r.decisions.find(d=>d.key===g.key&&d.group===r.selected);
    openModal('Supervisor brief',`<div class="between"><h2>${esc(g.title)}</h2>${badge(r.selected+' / '+g.key)}</div>
    ${kv('Window',r.stats.start+' to '+r.stats.end)+kv('Review',current?current.action==='CLOSE_REVIEW'?'Closed':current.action==='REVISED'?'Updated after decision':'Evidence requested':'Pending')}
    <p><strong>Verified observation</strong><br>${esc(g.observation)}</p><p><strong>Alternative to test</strong><br>${esc(g.alternative)}</p>
    <div>${g.steps.map((v,i)=>kv(v,statusLabels[r.checks[i]])).join('')}</div>
    <section class="stepHint"><b>Recommended next check</b><p>${esc(r.next_action)}</p></section><p>${esc(g.next)}</p>
    <small>Sources · ${esc(refs)}</small><small>${esc(r.summary.limitations)}</small>
    ${r.history.length?'<p>Last rationale · '+esc(r.history.at(-1).rationale)+'</p>':''}${btn('nav','Review decision','review','primary',6)}`,true)
 }
}
async function browseSignals(){
 const m=r.guide_info;
 const res=await send('signals',{kind:pat,query:terms,page:guidePage,group:groupOnly||''});
 const statuses=Object.fromEntries(r.decisions.map(x=>[x.group+'|'+x.key,x.action]));
 openModal('Browse signals',`<div class="between"><p>${num(res.total)} saved examples · ${groupOnly?'Group '+groupOnly:'All groups'}</p>${btn('signalreset','Reset filters','reset','link')}</div>
 <div class="searchsignals"><select id="sigkind" aria-label="Signal type"><option value="">All checks</option>${m.order.map(k=>`<option value="${k}" ${pat===k?'selected':''}>${purpose(k)} (${num(m.counts[k]||0)})</option>`).join('')}</select>
 <input id="sq" maxlength="64" value="${esc(terms)}" placeholder="Invoice, company, lot or example ID" aria-label="Exact ID">${btn('findsignal','Find','zoom','primary')}</div>
 <small>Use a complete ID. For a summary, search its displayed source examples. Selecting a row opens the guide for that signal.</small>
 ${pat&&!m.coverage[pat]?'<div class="notice warning">Unavailable here. Check the file for '+esc(m.needs[pat].toLowerCase())+'.</div>':''}
 <div class="choices">${res.items.map(x=>`<button class="pick" data-a="focus" data-v="${x.group}|${x.key}"><div><b>${esc(m.titles[x.kind])}</b><span>${x.date} · ${esc(x.ref)} · ${esc(x.firm)}</span></div>
 <div><b>${x.group} · ${x.key}</b><span>${({CLOSE_REVIEW:'Closed',REQUEST_MORE_EVIDENCE:'Evidence requested',REVISED:'Review again'})[statuses[x.group+'|'+x.key]]||'Open example'} →</span></div></button>`).join('')||'<p>No saved example matches these filters.</p>'}</div>${pager(guidePage,(guidePage+1)*15<res.total,'sigpage')}`,true);
 modal.scrollTop=0
}


function switchGroup(k){work(async()=>{setState(await send('select',{group:k}));resetPage();go(1)})}
function message(kind){
 const data={
 help:['Quick guide','Start with Try guided demo for seven document checks. Use Guided review to inspect the evidence, compare explanations and record next steps. Alternatively, choose Analyze Metro 2026 or import a de-identified CSV. Use City for relationships between groups, Group to see firms, and Table for the full list of directed pairs. Drag to rotate, Shift and drag to pan, scroll to zoom, and press 0 to reset. Review queue lets you switch groups. Use Agent findings before saving a decision. Close a review to download its packet. A window or dataset change clears all saved group decisions.'],
 explain:['What the network represents','City displays up to 220 communities and 1,400 links between them. Group displays up to 150 members, 36 neighbors and 1,250 links. This display limit never changes ledger totals. The analytical projection preserves up to '+(r?.stats.cap||16)+' high-count outgoing links per seller plus links needed for coverage. The full ledger determines group totals and warnings. Arrows follow the invoice issuer to the buyer. Locations are algorithmic.'],
 clear:['Clear local workspace?','Remove the local staged files, ledger, run and saved decisions from this workspace. Downloaded files remain on disk.'],
 demo:['Start the guided demo?','The demo replaces the current analysis and clears decisions. Save any closed review first.'],
 metro:['Build the Metro network?','This will replace the current dataset and all decisions when indexing succeeds. Download any review packets you need first.']
 }[kind];
 openModal(data[0],'<p>'+data[1]+'</p>'+(['metro','clear','demo'].includes(kind)?btn('confirm'+kind,'Continue','check','primary'):''))
}


function refreshView(){
 const expanded=$('scene')?.classList.contains('expanded');
 const pos=window.scrollY;go(1);if(expanded)$('scene').classList.add('expanded');window.scrollTo(0,pos)
}
function closeDialog(){
 if(busy)return;
 if(staged)work(async()=>{const s=await send('discard');revision=s.revision;staged=false;modal.close()});
 else modal.close()
}
document.addEventListener('click',ev=>{
 const el=ev.target.closest('[data-a]');if(!el||busy)return;
 const a=el.dataset.a,v=el.dataset.v;
 switch(a){
 case 'menu':$('navlist').classList.toggle('open');break;
 case 'dock':document.body.classList.toggle('nodock');break;
 case 'top':window.scrollTo({top:0,behavior:'smooth'});break;
 case 'print':window.print();break;
 case 'fs':fsz=v;if($('article'))$('article').dataset.fs=v;for(const b of document.querySelectorAll('.fs button'))b.setAttribute('aria-pressed',String(b.dataset.v===v));break;
 case 'hsearch':terms=$('hq').value.trim();pat='';groupOnly='';guidePage=0;work(browseSignals);break;
 case 'reload':location.reload();break;
 case 'close':closeDialog();break;
 case 'help':case 'explain':case 'clear':message(a);break;
 case 'confirmclear':work(async()=>{setState(await send('clear'));resetPage();go(0)});break;
 case 'nav':
  if(($('note')?.value.trim()||$('question')?.value.trim()||$('decision')?.value)&&!confirm('Leave this screen and discard the unsaved draft?'))break;
  if(+v===1&&tab===8){macro=false;if(view==='Table')view='3D'}
  if(+v===2){only=!!r.stats.candidates;groupPage=0;groupText=''}
  if(+v===3){openLedger('all');break}
  go(+v);break;
 case 'demo':r?message('demo'):work(()=>start('demo'));break;
 case 'confirmdemo':work(()=>start('demo'));break;
 case 'request':case 'brief':summaryDialog(a);break;
 case 'markdraft':$('draft').focus();$('draft').select();break;
 case 'lookup':terms=v;pat='';groupOnly='';guidePage=0;work(browseSignals);break;
 case 'signals':case 'signalreset':case 'kind':case 'related':case 'relatedgroup':
    pat=a==='kind'?v:'';terms='';guidePage=0;groupOnly=a==='related'?r.selected:a==='relatedgroup'?v:'';work(browseSignals);break;
 case 'sigpage':guidePage+=+v;work(browseSignals);break;
 case 'findsignal':pat=$('sigkind').value;terms=$('sq').value.trim();guidePage=0;work(browseSignals);break;
 case 'focus':work(async()=>{const [group,key]=v.split('|');setState(await send('select',{group,key}));resetPage();go(8)});break;
 case 'metro':r?message('metro'):work(()=>start('metro'));break;
 case 'confirmmetro':work(()=>start('metro'));break;
 case 'import':picker();break;
 case 'stage':work(stage);break;
 case 'process':work(async()=>{
    const mapping={},cols=new Set();
    for(const sel of modal.querySelectorAll('.mapping')){
      if(sel.value==='')continue;
      if(cols.has(sel.value))throw Error('A source column can be used only once.');
      cols.add(sel.value);mapping[sel.dataset.field]=+sel.value;
    }
    if(['seller_id','buyer_id','issue_date','net_amount'].some(k=>!(k in mapping)))throw Error('Match all four required columns.');
    const currency=$('ccy').value.trim().toUpperCase();
    if(!/^[A-Z]{3}$/.test(currency))throw Error('Choose one three-letter currency code.');
    await start('import',{mapping,currency,fmt:$('fmt').value,confirm:true})
 });break;
 case 'dates':settings();break;
 case 'year':$('lo').value=r.meta.first;$('hi').value=r.meta.last;break;
 case 'window':work(()=>start('window',{start:$('lo').value,end:$('hi').value}));break;
 case 'in':camera?.magnify(1.2);break;case 'out':camera?.magnify(.82);break;case 'reset':camera?.reset();break;
 case 'expand':$('scene').classList.toggle('expanded');break;
 case 'near':case 'far':macro=a==='far';if(view==='Table')view='3D';refreshView();break;
 case 'view':view=v;refreshView();break;
 case 'linksearch':search=$('linkq').value.trim();page=0;work(linkList);break;
 case 'linkpage':page+=+v;work(linkList);break;
 case 'scope':openLedger(v);break;
 case 'search':search=$('search').value.trim();page=0;work(listRows);break;
 case 'rowpage':page+=+v;work(async()=>{await listRows();window.scrollTo(0,0)});break;
 case 'gosearch':groupText=$('groupq').value.trim();groupPage=0;work(listGroups);break;
 case 'gpage':groupPage+=+v;work(async()=>{await listGroups();window.scrollTo(0,0)});break;
 case 'select':switchGroup(v);break;
 case 'firms':companyPage=0;companyText='';work(directory);break;
 case 'backdir':work(directory);break;
 case 'findcompany':companyPage=0;companyText=$('companyquery').value.trim();work(directory);break;
 case 'cpage':companyPage+=+v;work(directory);break;
 case 'firm':work(()=>firm(v));break;case 'firmrows':openLedger('all',v);break;
 case 'invoice':work(()=>invoice(v));break;
 case 'edge':showEdge(...v.split('|'));break;
 case 'prompt':$('question').value=v;$('question').focus();break;
 case 'ask':work(async()=>{setState(await send('challenge',{question:$('question').value}));go(4);document.querySelector('.reason')?.scrollIntoView({block:'center'})});break;
 case 'save':work(async()=>{setState(await send('review',{action:$('decision').value,text:$('note').value,ack:$('ack').checked}));go(6);notify('Decision saved in this local session.')});break;
 case 'export':work(()=>r.ready?download():start('export'));break;
 case 'event':{const e=r.events.find(x=>x.seq===+v);openModal('Event '+v,kv('Operation',e.tool)+kv('Time',e.utc)+kv('Duration',e.ms+' ms')+'<p>'+esc(e.result)+'</p><code>'+esc(e.references.join(', ')||'No attached references')+'</code>');break}
 }
});
document.addEventListener('change',e=>{
 const el=e.target;
 if(el.id==='sigkind'){pat=el.value;terms=$('sq').value.trim();guidePage=0;work(browseSignals)}
 if(el.classList?.contains('resultPicker')){
    if(busy){el.value=r.checks[+el.dataset.step];return}
    const j=+el.dataset.step;
    work(async()=>{
      const values=r.checks.slice();values[j]=el.value;
      const pos=window.scrollY;
      try{setState(await send('checklist',{values}));go(8);window.scrollTo(0,pos);$('step'+j)?.focus({preventScroll:true});notify('Checklist updated in this session.')}
      catch(err){el.value=r.checks[j];throw err}
    })
 }
 if(el.id==='filter'){only=el.value==='flags';groupPage=0;work(listGroups)}
 if(el.id==='scope')openLedger(el.value,'',edge);
 if(el.id==='metric'){metric=el.value;refreshView()}
});
document.addEventListener('input',e=>{if(e.target.id==='qref')referenceList().catch(fail)});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!modal.open){$('navlist')?.classList.remove('open');$('scene')?.classList.remove('expanded')}
 if(e.key==='Enter'){const act={hq:'hsearch',sq:'findsignal',search:'search',linkq:'linksearch',groupq:'gosearch',companyquery:'findcompany'}[e.target.id];if(act)document.querySelector('[data-a="'+act+'"]').click()}
});
modal.addEventListener('cancel',e=>{e.preventDefault();closeDialog()});
modal.addEventListener('click',e=>{if(e.target===modal)closeDialog()});
work(async()=>{
 const [state,sample]=await Promise.all([fetch('/city/bootstrap').then(read),fetch('/preview.json').then(read)]);
 token=state.csrf;man=state.manifest;limits=state.limits||null;preview=sample;setState(state);resetPage();
 if(state.job?.status==='running'){await poll(state.job,state.job.op);return}
 go(r?(r.focus&&r.meta.kind==='Guided demo'?8:1):0)
});

