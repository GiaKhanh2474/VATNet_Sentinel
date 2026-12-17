/* View and drawing unit tests using an in-memory DOM stub, no browser or packages. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const states=JSON.parse(execFileSync(process.argv[2]||'python3',['-B','-c',`
from src.vatnet.evidence.retrieval import catalog
from src.vatnet.orchestration import Run
import json
def build(key='mixed',profile='local',day=None,action=None):
    r=Run(key,profile,day or '2026-01-01',day or '2026-12-31')
    if action!='load': r.analyze()
    if action=='review':
        r.challenge('Could rounding explain this?')
        r.review('CLOSE_REVIEW','Checked the source and rounding detail.',True)
    return {'run':r.view(),'revision':'test-version'}
print(json.dumps([catalog(),build(),build('clean'),build(profile='records'),build(day='2026-02-02'),build(action='load'),build(action='review')]))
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
const code=fs.readFileSync('web/ui.js','utf8');
vm.runInContext(fs.readFileSync('web/graph.js','utf8')+'\n'+code.slice(0,code.lastIndexOf('perform(async()=>{')),context);
function perform(s){return vm.runInContext(s,context)}
perform('catalog=states[0];apply(states[1]);go(1)');
const has=(id,s)=>assert(element(id).innerHTML.includes(s),'Missing '+s);
has('root','1,942');has('root','1,980');has('rows','INV-DEMO-001477');
frame();assert(paths.length>=200);assert(paths.flat().every(Number.isFinite));
if(process.argv[3])fs.writeFileSync(process.argv[3],'<svg xmlns="http://www.w3.org/2000/svg" width="810" height="400"><rect width="810" height="400" fill="#101f31"/>'+svg.join('')+'</svg>');
let before=JSON.stringify(paths);paths=[];
const c=element('graph');c.onkeydown({key:'ArrowLeft',preventDefault(){}});frame();
assert.notEqual(JSON.stringify(paths),before);
perform("view='2D';render()");frame();
perform("view='Table';render()");has('connections','FIRM-DEMO-0143');
perform("invoice('INV-DEMO-001477')");has('modal','22,977.84');
perform("inspect('FIRM-DEMO-0143')");has('modal','Group 02');
perform("newAnalysis()");has('modal','Run analysis');
perform("query='001477';mountRows()");assert(element('rowCount').textContent.includes('22,977.83'));
perform("go(2)");has('root','Compare similar invoices');
perform("go(3)");has('references','C05');has('root','Legal context withheld');
perform("go(4)");has('root','verify_explanation');
perform("go(5)");has('root','Save decision');has('root','disabled');
perform("view='3D';apply(states[2]);go(1)");has('root','No review trigger');
perform("apply(states[3]);go(5)");has('root','Degraded mode');
perform("apply(states[4]);go(1)");has('root','All firms are isolated');
perform("apply(states[5]);go(0)");has('root','Run analysis');
perform("apply(states[6]);go(5)");has('root','Save revised decision');has('root','data-a="download"');
console.log('PASS: six views, fixtures, record drill-down, search, drawing, rotation, table, dialogs and review states (DOM stub).');
