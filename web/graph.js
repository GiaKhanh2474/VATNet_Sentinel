'use strict';
// Perspective projection with 3-axis coordinates. Camera state never changes analytical state.
function drawNetwork(canvas,g,selected,view,metric,onInspect) {
  const ctx=canvas.getContext('2d');
  if(!ctx) throw Error('Switch to Table to inspect the relationships.');
  const tip=document.getElementById('tip'), stage=canvas.parentElement;
  const palette=['#889ffa','#82aade','#92ace2','#b99dec','#7eabdd','#7892d4','#77bdcd'];
  const membership=Object.create(null), degree=Object.create(null), incident=Object.create(null);
  for(const group of g.groups)for(const k of group.members)membership[k]=group.number;
  const active=selected?.number||-1,marked=new Set(),warningEdges=new Set();
  for(const r of g.rows)if(r.delta||r.marked){marked.add(r.s);marked.add(r.b);warningEdges.add(r.s+"|"+r.b)}
  for(const e of g.edges)for(const k of [e.s,e.b]){
    degree[k]=(degree[k]||0)+1;incident[k]=(incident[k]||0)+e.count;
  }
  const ids=Object.keys(g.positions), projection=Object.create(null), hits=[];
  let w,h,scale,az=0,el=0,zoom=1,panX=0,panY=0,drag=null,hover=null,frame=0,alive=true;
  const clamp=(a,b,c)=>Math.max(a,Math.min(b,c));
  function request(){if(!frame&&alive)frame=requestAnimationFrame(paint)}
  function reset(){az=0;el=0;zoom=1;panX=panY=0;request()}
  function resize(){
    const dpr=Math.min(devicePixelRatio||1,2);
    w=canvas.clientWidth; h=canvas.clientHeight;
    canvas.width=w*dpr;canvas.height=h*dpr;
    ctx.setTransform(dpr,0,0,dpr,0,0);request();
  }
  function line(x,y,u,v,color,width=1){
    ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();
  }
  function dot(x,y,r,fill,stroke,weight=1){
    ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);
    if(fill){ctx.fillStyle=fill;ctx.fill()}
    if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=weight;ctx.stroke()}
  }
  function halo(x,y,r,rgb){
    let gradient=ctx.createRadialGradient(x,y,0,x,y,r);
    gradient.addColorStop(0,rgb+'38');gradient.addColorStop(1,rgb+'00');dot(x,y,r,gradient);
  }
  function paint(){
    frame=0;if(!alive||!w||!h)return;
    ctx.clearRect(0,0,w,h); hits.length=0;
    let sx=Math.min((w-65)/1.95,(h-32)*.91)*zoom, sy=Math.min(sx*.86,(h-36)*.525*zoom);
    const c=Math.cos(az),s=Math.sin(az),t=Math.cos(el),u=Math.sin(el);
    for(const k of ids){
      const [a,b,z]=g.positions[k],x=a*c-z*s,f=a*s+z*c,y=b*t+f*u;
      const depth=view==='3D'?f*t-b*u:0;
      scale=3.8/(3.8-depth*.86);
      let X=w/2+panX+sx*x*scale,Y=h/2+panY+sy*y*scale;
      projection[k]={x:X,y:Y,z:depth,r:3.65*scale,group:membership[k],on:membership[k]===active};
    }
    if(selected){
      let xx=0,yy=0;
      selected.members.forEach(k=>{xx+=projection[k].x;yy+=projection[k].y});
      halo(xx/selected.members.length,yy/selected.members.length,Math.max(sx,sy)*.52,'#15988a')
    }
    const sorted=ids.slice().sort((a,b)=>projection[a].z-projection[b].z);
    const max=Math.max(1,...g.edges.map(e=>e[metric]));
    const foreground=[];
    for(const item of g.edges){
      const a=projection[item.s],b=projection[item.b],inner=a.group===b.group;
      const focus=inner&&a.on,hot=warningEdges.has(item.s+"|"+item.b),lit=hover&&(hover===item.s||hover===item.b);
      const color=hot?'#ffbf55':lit?'#b3f9ffcc':focus?'#50e7ce75':inner?'#8caef054':(a.on||b.on)?'#55b8cc25':'#7795c419';
      const width=hot?2.6:(lit?1.5:focus?.57:.29)+item[metric]/max*(inner?1.1:.7);
      if(hot)foreground.push([a,b]);
      line(a.x,a.y,b.x,b.y,color,width);
      const len=Math.hypot(a.x-b.x,a.y-b.y);
      if(len>19&&(hot||lit||inner)){
        const dx=(b.x-a.x)/len,dy=(b.y-a.y)/len,r=(hot||lit)?6:3.6;
        const x=b.x-dx*(b.r+2),y=b.y-dy*(b.r+2);
        ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(x,y);
        ctx.lineTo(x-dx*r+dy*r*.55,y-dy*r-dx*r*.55);ctx.lineTo(x-dx*r-dy*r*.55,y-dy*r+dx*r*.55);
        ctx.closePath();ctx.fill()
      }
      hits.push([a,b,item]);
    }
    for(const [a,b] of foreground){
      line(a.x,a.y,b.x,b.y,'#92662155',7);
      line(a.x,a.y,b.x,b.y,'#ffca73',2.3);
      const theta=Math.atan2(b.y-a.y,b.x-a.x);
      for (let off of [-.49,.49]) line(b.x-10*Math.cos(theta),b.y-10*Math.sin(theta),b.x-10*Math.cos(theta)-10*Math.cos(theta+off),b.y-10*Math.sin(theta)-10*Math.sin(theta+off),'#ffcf82',2.5);
    }
    for(const k of sorted){
      const p=projection[k],hot=marked.has(k)||g.flags?.includes(k),col=hot?'#ffbe59':p.on?'#46e5c1':p.group?palette[(p.group-1)%palette.length]:'#64798e';
      if(p.on||hot||hover===k)halo(p.x,p.y,p.r*(hot?6:3.8),col);
      if(hot||hover===k)dot(p.x,p.y,p.r+5,null,hot?'#ffc86d':'#f7ffff',1.5);
      dot(p.x,p.y,p.r,col,hot?'#fff1b8':p.on?'#beffed':'#b5cdf088',p.on?1:.7);
    }
    let tags=[];
    for(const k of marked){
      const p=projection[k], label=k.startsWith('FIRM-DEMO-')?'FIRM '+k.slice(-4):k.length>11?k.slice(0,9)+'…':k;
      let x=p.x-38,y=g.city&&ids.length<=12&&p.y>h/2+30&&p.y<h-45?p.y+17:p.y-39;
      if(tags.some(a=>Math.abs(a.x-x)<83&&Math.abs(a.y-y)<28)) y=p.y+17;
      tags.push({x,y});
      if(x<2||x>w-78||y<1||y>h-26)continue;
      line(p.x,p.y+(y<p.y?-10:10),x+38,y+(y<p.y?22:0),'#ffca78');
      ctx.fillStyle='#272825';ctx.strokeStyle='#dfb570';ctx.lineWidth=1;
      ctx.beginPath();if(ctx.roundRect)ctx.roundRect(x,y,76,22,5);else ctx.rect(x,y,76,22);ctx.fill();ctx.stroke();
      ctx.font='600 11px Arial';ctx.fillStyle='#ffe5b8';ctx.textAlign='center';ctx.fillText(label,x+38,y+15);
    }
    if(view==='3D'){
      for(const [x,y,label,col] of [[c,-s*u,'X','#7adfcf'],[0,-t,'Y','#b1aaff'],[-s,t*.49+u,'Z','#88beff']]){
        let xx=36+x*19,yy=h-40+y*19;
        line(36,h-40,xx,yy,col,1.25);dot(xx,yy,2.2,col);
        ctx.fillStyle=col;ctx.font='10px Arial';ctx.textAlign='center';ctx.fillText(label,xx+x*9,yy+y*9+3);
      }
    }
  }
  function hit(px,py){
    let nearest=13,result=null;
    for(const k of ids){
      const p=projection[k];if(!p)continue;
      const d=Math.hypot(p.x-px,p.y-py);if(d<nearest){result=k;nearest=d}
    }
    if(result)return result;
    nearest=2.1;
    for(const [a,b,e] of hits){
      const dx=b.x-a.x,dy=b.y-a.y;
      const q=((px-a.x)*dx+(py-a.y)*dy)/(dx*dx+dy*dy);
      if(q<0||q>1)continue;
      const d=Math.hypot(a.x+dx*q-px,a.y+dy*q-py);if(d<nearest){nearest=d;result=e}
    }
    return result;
  }
  function hide(){hover=null;tip.hidden=true;request()}
  canvas.onpointerdown=e=>{
    drag={x:e.clientX,y:e.clientY,az,el,panX,panY,panning:e.shiftKey||view==='2D'||e.button===2};
    canvas.setPointerCapture(e.pointerId);hide()
  };
  canvas.onpointermove=e=>{
    if(drag){
      const a=e.clientX-drag.x,b=e.clientY-drag.y;
      if(drag.panning){panX=drag.panX+a;panY=drag.panY+b}
      else{az=drag.az+a*.009;el=drag.el+b*.009}
      request();return;
    }
    const k=hit(e.offsetX,e.offsetY);
    if(!k){hide();return}
    hover=typeof k==='string'?k:null;
    tip.textContent=hover?(g.macro?k+' · '+g.metrics[k].size+' firms'+'\n'+g.metrics[k].count+' invoices · '+g.metrics[k].flags+' flags':k+' · '+(g.city?(membership[k]===1?'Selected':'Neighbour'):(membership[k]?'Group '+String(membership[k]).padStart(2,'0'):'Isolate'))+'\n'+(degree[k]||0)+' displayed links · '+(incident[k]||0)+' invoices'):
      k.s.slice(-9)+' → '+k.b.slice(-9)+' · '+k.count+' invoice(s)\nNet '+(g.currency||'CNY')+' '+(k.net/100).toFixed(2);
    tip.hidden=false;tip.style.left=clamp(4,e.offsetX+14,w-237)+'px';tip.style.top=clamp(4,e.offsetY+14,h-68)+'px';request()
  };
  canvas.onpointerup=e=>{
    if(!drag)return;
    const click=Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<5;
    drag=null;hide();
    if(click){const obj=hit(e.offsetX,e.offsetY);if(obj)onInspect(obj)}
  };
  canvas.onpointercancel=()=>{drag=null;hide()};
  canvas.onpointerleave=hide;canvas.oncontextmenu=e=>e.preventDefault();
  const magnify=k=>{zoom=clamp(.5,zoom*k,5);request()};
  canvas.onwheel=e=>{e.preventDefault();magnify(e.deltaY<0?1.12:1/1.12)};
  canvas.onkeydown=e=>{
    const k=e.key;if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','=','0'].includes(k))return;
    e.preventDefault();
    if(k==='0')reset();else if(k==='-'||k==='+'||k==='=')magnify(k==='-'?.85:1.18);
    else{
      const x=+(k==='ArrowRight')-+(k==='ArrowLeft'),y=+(k==='ArrowDown')-+(k==='ArrowUp');
      if(view==='2D'||e.shiftKey){panX+=x*20;panY+=y*20}else{az+=x*.12;el+=y*.12}request()
    }
  };
  const ro=new ResizeObserver(resize);ro.observe(stage);resize();
  return {reset,magnify,destroy(){alive=false;ro.disconnect();cancelAnimationFrame(frame)}}
}
