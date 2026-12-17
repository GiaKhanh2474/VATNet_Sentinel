/* View and drawing unit tests using an in-memory DOM stub, no browser or packages. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const states=JSON.parse(execFileSync(process.argv[2]||'python3',['-B','-c',`
from src.vatnet.city.desk import Desk
from src.vatnet.city.ingest import *
from src.vatnet.evidence.retrieval import catalog
import tempfile
with tempfile.TemporaryDirectory() as tmp:
    d=Desk(Path(tmp)/'test')
    inv=ROOT/'data/examples/invoices.csv'
    with inv.open('rb') as z:info=d.upload(d.revision,'invoices',z,inv.stat().st_size)['info']
    d.request('import',dict(mapping=info['mapping'],confirm=True),d.revision);d.task.join()
    a=d.state();w=d.win
    replies=dict(firms=w.firms(),groups=w.groups_page(),page=w.page(),invoice=w.invoice('ROW-101'),firm=w.firm('ALPHA'),links=w.links_page(),
                 overview=w.overview_graph(),catalog=dict(items=catalog()))
    b=d.request('challenge',dict(question='Compare similar invoices'),d.revision)
    c=d.request('review',dict(action='CLOSE_REVIEW',text='Checked the synthetic rounding.',ack=True),d.revision)
    d.request('window',dict(start='2025-03-01',end='2025-03-31'),d.revision);d.task.join()
    print(json.dumps([json.loads((ROOT/'web/city/preview.json').read_text()),a,b,c,info,replies,d.state()]))
`],{maxBuffer:10000000}));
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
const code=fs.readFileSync('web/city/city.js','utf8');
vm.runInContext(fs.readFileSync('web/graph.js','utf8')+'\n'+code.slice(0,code.lastIndexOf('work(async()=>{')),context);
function perform(s){return vm.runInContext(s,context)}
perform('send=async (op)=>states[5][op];preview=states[0];go(0)');
const has=(id,s)=>assert(element(id).innerHTML.includes(s),'Missing '+s);
has('root','3,000,000');has('root','Analyze Metro 2026');
frame();assert(paths.length>=130);assert(paths.flat().every(Number.isFinite));
if(process.argv[3])fs.writeFileSync(process.argv[3],'<svg xmlns="http://www.w3.org/2000/svg" width="810" height="400"><rect width="810" height="400" fill="#101f31"/>'+svg.join('')+'</svg>');
const step=()=>new Promise(resolve=>setImmediate(resolve));
(async()=>{
 perform('picker()');has('modal','Check headers');
 perform('mapDialog(states[4],true)');has('modal','Validate and analyze');has('modal','invoice_id');
 perform('setState(states[1]);resetPage();go(0)');has('root','12,880.00');
 perform('go(1)');frame();has('root','ROW-101');
 perform('macro=true;go(1)');await step();frame();assert(paths.flat().every(Number.isFinite));
 perform("view='Table';go(1)");await step();has('connections','BRAVO');
 perform('go(2)');await step();has('groups','Pending');
 perform("openLedger('group')");await step();has('rows','ROW-101');
 await perform("invoice('ROW-101')");has('modal','1,650.01');
 await perform('directory()');has('modal','ALPHA');
 await perform("firm('ALPHA')");has('modal','Invoices issued');
 perform('setState(states[2]);go(4)');has('root','PEERS');
 perform('go(5)');await step();has('refs','Not admitted');
 perform('setState(states[3]);go(6)');has('root','Version 1');has('root','Download review ZIP');
 perform('go(7)');has('root','human_review');
 perform("view='2D';macro=false;setState(states[6]);resetPage();go(1)");has('root','No active group');
 perform('go(4);go(6);settings()');has('modal','Apply dates');
 console.log('PASS - eight city views, invoice and company panels, mapping, graph, tables, Q&A, decision and empty window (DOM stub).');
})().catch(e=>{console.error(e);process.exitCode=1});

