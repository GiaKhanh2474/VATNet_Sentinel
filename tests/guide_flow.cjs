/* View and drawing unit tests using an in-memory DOM stub, no browser or packages. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const states=[];
let frame,paths=[],ui={},hook={},svg=[],shape='';
const color=c=>{
 if(typeof c!='string')return 'fill="none"';
 if(c.length===9)return 'fill="'+c.slice(0,7)+'" fill-opacity="'+(parseInt(c.slice(-2),16)/255)+'"';
 return 'fill="'+c+'"'
};
const draw={
 setTransform(){},clearRect(){svg=[]},beginPath(){shape=''},moveTo(x,y){shape='M'+x+' '+y},lineTo(x,y){shape+=' L'+x+' '+y},closePath(){shape+='Z'},
 arc(x,y,r){shape='M'+(x-r)+' '+y+' a'+r+' '+r+' 0 1 0 '+2*r+' 0 a'+r+' '+r+' 0 1 0 '+(-2*r)+' 0';paths.push([x,y,r])},
 roundRect(x,y,w,h){shape='M'+x+' '+y+'h'+w+'v'+h+'h'+(-w)+'Z'},
 stroke(){svg.push('<path d="'+shape+'" fill="none" '+color(this.strokeStyle).replaceAll('fill','stroke')+' stroke-width="'+this.lineWidth+'"/>')},
 fill(){if(typeof this.fillStyle==='string')svg.push('<path d="'+shape+'" '+color(this.fillStyle)+'/>')},
 fillText(label,x,y){svg.push('<text x="'+(x-label.length*3.1)+'" y="'+y+'" font-family="Helvetica" font-size="11" fill="'+this.fillStyle+'">'+label+'</text>')},
 createRadialGradient(){return {addColorStop(){}}}
};
function element(id){
 return ui[id]??=( {innerHTML:'',textContent:'',value:'',hidden:true,classList:{add(){},remove(){},contains(){return false}},
 querySelector:()=>({}),clientWidth:810,clientHeight:400,style:{},getContext:()=>draw,parentElement:{},
 addEventListener(){},showModal(){this.open=true},close(){this.open=false},setPointerCapture(){},focus(){},scrollIntoView(){}});
}
const doc={getElementById:element,body:element('body'),addEventListener:(k,h)=>hook[k]=h};
const context=vm.createContext({document:doc,window:{scrollTo(){}},devicePixelRatio:1,
 requestAnimationFrame:f=>{frame=f;return 1},cancelAnimationFrame:()=>{frame=null},
 ResizeObserver:class{observe(){}disconnect(){}},setInterval(){},clearTimeout(){},setTimeout(){},
 assert,states,console});

const py=require('node:child_process').spawn(process.argv[2]||'python3',['-B','-S','app.py','--no-browser','--port','0'],{stdio:['ignore','pipe','inherit']});
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function exercise(){
 const origin=await new Promise((resolve,reject)=>{let o='';py.stdout.on('data',buf=>{o+=buf;if(o.includes('Keep this'))resolve(o.match(/Open (http:\/\/[^/]+)/)[1])});py.on('error',reject)});
 let cookie='';
 context.fetch=async (path,options={})=>{
    let res=await fetch(origin+path,{...options,headers:{Origin:origin,Cookie:cookie,...options.headers}});
    if(res.headers.has('set-cookie'))cookie=res.headers.get('set-cookie').split(';')[0];
    return res
 };
 context.setTimeout=(f,ms)=>setTimeout(f,Math.min(ms,40));
 context.document.querySelector=()=>null;
 context.document.createElement=()=>({click(){},remove(){}});
 context.document.body.append=()=>{};
 let downloaded=null;
 context.URL={createObjectURL:b=>{downloaded=b;return 'blob:mock'},revokeObjectURL(){}};
 const run=code=>vm.runInContext(code,context);
 const ready=async()=>{for(let i=0;i<1500;i++){if(!run('busy'))return;await sleep(20)}throw Error('Busy timeout')};
 const click=async(a,v='')=>{hook.click({target:{closest:()=>({dataset:{a,v}})}});await ready()};
 run(fs.readFileSync('web/graph.js','utf8')+'\n'+fs.readFileSync('web/city/city.js','utf8'));
 await ready();frame();
 assert(element('root').innerHTML.includes('Analyze Metro'));
 await click('import');
 element('infile').files=[new Blob([fs.readFileSync('data/examples/invoices.csv')])];
 element('regfile').files=[new Blob([fs.readFileSync('data/examples/companies.csv')])];
 element('consent').checked=true;
 await click('stage');
 assert(element('modal').innerHTML.includes('Match the invoice columns'));
 const cols=fs.readFileSync('data/examples/invoices.csv','utf8').split('\n')[0].split(',');
 element('modal').querySelectorAll=()=>cols.map((field,i)=>({dataset:{field},value:''+i}));
 element('fmt').value='ISO';element('ccy').value='CNY';
 await click('process');assert.equal(run('r.stats.count'),6);frame();
 await click('firms');assert(element('modal').innerHTML.includes('FOXTROT'));await click('close');
 await click('nav','4');element('question').value='Compare similar invoices';await click('ask');
 assert.equal(run('r.challenges[0].intent'),'peers');
 element('question').value='';await click('nav','6');
 element('decision').value='CLOSE_REVIEW';element('ack').checked=true;element('note').value='Checked the invoice and gross difference.';
 await click('save');assert(run('r.eligible'));
 await click('export');assert(downloaded.size>1200);
 console.log('PASS local server + JavaScript: staged files, mapped, imported, rendered, looked up firm, challenged, reviewed and downloaded',downloaded.size,'bytes');
 element('decision').value='';element('note').value='';
 await click('nav','0');await click('demo');await click('confirmdemo');
 const has=(id,txt)=>assert(element(id).innerHTML.includes(txt),'missing '+txt);
 assert.equal(run('tab'),8);
 has('root','LOT-104');has('root','Circular invoicing');has('root','Supervisor brief');
 await click('brief');has('modal','Verified observation');await click('close');
 await click('request');has('modal','INV-1004');await click('close');
 await click('nav','1');frame();
 assert(paths.flat().every(Number.isFinite));
 if(process.argv[3])fs.writeFileSync(process.argv[3],'<svg xmlns="http://www.w3.org/2000/svg" width="810" height="400"><rect width="810" height="400" fill="#101f31"/>'+svg.join('')+'</svg>');
 await click('nav','8');
 await click('kind','loop');has('modal','LOT-104');await click('close');
 const change=async(i,value)=>{
   hook.change({target:{id:'step'+i,dataset:{step:''+i},classList:{contains:n=>n==='resultPicker'},value}});
   await ready();
 };
 await change(0,'matched');await change(1,'missing');await change(2,'conflict');has('root','3 of 3 checked');
 await click('brief');has('modal','Still inconsistent');await click('close');
 await click('nav','4');element('question').value='What documents are missing?';await click('ask');
 assert.equal(run('r.challenges[0].intent'),'documents');element('question').value='';
 await click('nav','6');element('decision').value='CLOSE_REVIEW';element('note').value='Completed a training exercise. Additional evidence remains missing.';element('ack').checked=true;
 await click('save');element('note').value='';element('decision').value='';assert(run('r.eligible'));await click('export');
 assert(downloaded.size>1200);
 await click('nav','8');await change(1,'matched');assert(!run('r.eligible'));
 await click('nav','3');await sleep(110);has('rows','INV-1001');
 await click('invoice','INV-1001');has('modal','LOT-104');await click('lookup','INV-1001');has('modal','A lot returns');
 await click('close');await click('signals');has('modal','8 saved examples');
 const key=await run("send('signals',{kind:'price'}).then(r=>r.items[0])");
 await click('focus',key.group+'|'+key.key);
 has('root','90.0%');has('root','BROOK');has('root','8,400.00');
 console.log('PASS guided demo, evidence path, checklist, document request, supervisor, local packet, revision, search and new signal.');

}
exercise().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>py.kill('SIGINT'));

