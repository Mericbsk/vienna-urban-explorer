'use strict';
const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg';
const map=$('map');
let base, result, candidate=null, view, initial, selectedCell=null, sequence=0, lastSignature=null, drag=null, dragged=false;
const cellById=new Map(), siteById=new Map(), rowById=new Map();
function svg(tag,attrs={},title=''){
  const e=document.createElementNS(NS,tag);
  Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,String(v)));
  if(title){const t=document.createElementNS(NS,'title');t.textContent=title;e.append(t)}
  return e;
}
function setView(){map.setAttribute('viewBox',view.join(' '))}
function screenPoint(x,y){
  const p=new DOMPoint(x,y).matrixTransform(map.getScreenCTM().inverse());
  return [p.x,p.y];
}
function zoom(f,center=null){
  const [x,y,w,h]=view, [cx,cy]=center||[x+w/2,y+h/2];
  const nw=Math.max(initial[2]/12,Math.min(initial[2]*2,w*f)), nh=nw*h/w;
  view=[cx-(cx-x)*nw/w,cy-(cy-y)*nh/h,nw,nh];setView();
}
function reset(){view=[...initial];setView()}
function path(rings){
  return rings.filter(r=>r.length>=3).map(r=>'M'+r.map(([x,y])=>x.toFixed(1)+','+(-y).toFixed(1)).join('L')+'Z').join('');
}
function draw(){
  if(!base||!result)return;
  map.replaceChildren();
  const districts=svg('g');
  base.districts.forEach(d=>districts.append(svg('path',{d:path(d.rings),class:'district','fill-rule':'evenodd'},d.name)));
  map.append(districts);
  const grid=svg('g'), size=base.cell_size;
  base.cells.forEach(c=>{
    const row=rowById.get(c.id);
    const covered=row?row.covered:false, changed=row&&row.delta!==null&&row.delta!==0;
    grid.append(svg('rect',{x:c.x-size/2+5,y:-c.y-size/2+5,width:size-10,height:size-10,
      rx:30,fill:covered?'#35ad98':'#e4925e',class:'cell','data-cell':c.id,
      stroke:changed?'#be9aff':'none','stroke-width':changed?38:0},
      'District '+c.district+' · '+(row?.distance??'N/A')+' m to nearest play space'));
  });
  map.append(grid);
  const layers=[['playgrounds','playLayer','#d7f6ec',38],['water','waterLayer','#65baff',32],['transit','transitLayer','#f5d274',32]];
  layers.forEach(([key,control,color,radius])=>{
    if(!$(control).checked)return;
    const g=svg('g');
    base.points[key].forEach(p=>{
      const attrs={cx:p.x,cy:-p.y,r:radius,fill:color,class:'poi'};
      if(key==='playgrounds')attrs['data-site']=p.id;
      g.append(svg('circle',attrs,p.name));
    });map.append(g);
  });
  if($('mode').value==='closure'){
    const p=siteById.get($('site').value);
    if(p)map.append(svg('circle',{cx:p.x,cy:-p.y,r:120,fill:'none',stroke:'#ff7790','stroke-width':55},'Selected closure'));
  }
  if(candidate)map.append(svg('circle',{cx:candidate[0],cy:-candidate[1],r:105,fill:'#be9aff',stroke:'#111e2a','stroke-width':35},'Proposed site'));
  if(selectedCell&&cellById.has(selectedCell)){
    const c=cellById.get(selectedCell);
    map.append(svg('rect',{x:c.x-size/2,y:-c.y-size/2,width:size,height:size,fill:'none',stroke:'#fff','stroke-width':35,'pointer-events':'none'}));
  }
}
function detail(id){
  selectedCell=id;const c=cellById.get(id),r=rowById.get(id);
  if(!c||!r)return;
  const site=siteById.get(c.play[0][1]);
  $('detail').textContent='District '+c.district+' · Cell '+c.id+' · Baseline play space '+(site?.name||'unknown')+
    ' at '+(c.play[0][0]??'N/A')+' m · Scenario '+(r.distance??'N/A')+' m · Water '+(c.water??'N/A')+' m · Transit '+(c.transit??'N/A')+' m.';
}
function updateMetrics(){
  $('before').textContent=result.baseline_covered.toLocaleString();
  $('after').textContent=result.scenario_covered.toLocaleString();
  const diff=result.scenario_covered-result.baseline_covered;
  $('difference').textContent=(diff>0?'+':'')+diff+' cells vs baseline';
  $('changed').textContent=result.changed_cells.toLocaleString();
}
function signature(){return JSON.stringify([$ ('mode').value,$('threshold').value,$('site').value,candidate])}
async function run(){
  const seq=++sequence,mode=$('mode').value,threshold=Number($('threshold').value);
  $('thresholdValue').textContent=threshold+' m';
  const sig=signature(), requestMode=mode==='addition'&&!candidate?'baseline':mode;
  $('status').textContent='Calculating scenario…';
  try{
    const r=await fetch('/api/scenario',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({mode:requestMode,threshold,site:$('site').value,xy:candidate})});
    const d=await r.json();if(!r.ok)throw Error(d.error);
    if(seq!==sequence)return;
    result=d;lastSignature=sig;rowById.clear();d.cells.forEach(x=>rowById.set(x.id,x));
    updateMetrics();if(selectedCell)detail(selectedCell);draw();
    $('status').textContent=mode==='addition'&&!candidate?'Click a location inside Vienna to place the proposed site.':'Showing '+d.total_cells.toLocaleString()+' grid centres · '+mode+' scenario.';
  }catch(e){if(seq===sequence)$('status').textContent=e.message}
}
function modeChanged(){
  candidate=null;selectedCell=null;
  const mode=$('mode').value;
  $('sitebox').hidden=mode!=='closure';
  $('hint').textContent=mode==='addition'?'Click the map inside Vienna to place a proposed site.':
    mode==='closure'?'Select a site here or click a play-space marker.':'Choose a scenario to explore its effect.';
  run();
}
map.addEventListener('pointerdown',e=>{if(!view)return;drag={x:e.clientX,y:e.clientY,view:[...view]};dragged=false});
window.addEventListener('pointermove',e=>{
  if(!drag||!view)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  if(Math.hypot(dx,dy)>6)dragged=true;
  if(!dragged)return;
  const rect=map.getBoundingClientRect(),scale=Math.max(drag.view[2]/rect.width,drag.view[3]/rect.height);
  view=[drag.view[0]-dx*scale,drag.view[1]-dy*scale,drag.view[2],drag.view[3]];setView();
});
window.addEventListener('pointerup',()=>{drag=null});
map.addEventListener('click',e=>{
  if(dragged||!base)return;
  const mode=$('mode').value, site=e.target.closest('[data-site]')?.getAttribute('data-site');
  if(mode==='closure'&&site){$('site').value=site;run();return}
  if(mode==='addition'){
    const [x,y]=screenPoint(e.clientX,e.clientY);candidate=[x,-y];run();return;
  }
  const id=e.target.closest('[data-cell]')?.getAttribute('data-cell');
  if(id){detail(id);draw()}
});
map.addEventListener('wheel',e=>{if(!view)return;e.preventDefault();zoom(e.deltaY>0?1.18:1/1.18,screenPoint(e.clientX,e.clientY))},{passive:false});
$('zoomIn').onclick=()=>zoom(.75);$('zoomOut').onclick=()=>zoom(1/.75);$('reset').onclick=reset;
$('mode').onchange=modeChanged;$('site').onchange=run;
let timer;
$('threshold').oninput=()=>{$('thresholdValue').textContent=$('threshold').value+' m';clearTimeout(timer);timer=setTimeout(run,180)};
['playLayer','waterLayer','transitLayer'].forEach(id=>$(id).onchange=draw);
$('export').onclick=()=>{
  if(!result||lastSignature!==signature()||($('mode').value==='addition'&&!candidate)||result.mode!==$('mode').value){$('status').textContent='Calculate a scenario before exporting.';return}
  const blob=new Blob([JSON.stringify({method:'Projected straight-line distances, 500 m grid',metadata:base.metadata,scenario:result},null,2)],{type:'application/json'});
  const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='vienna-scenario.json';a.click();URL.revokeObjectURL(url);
};
async function init(){
  try{
    const r=await fetch('/api/base');if(!r.ok)throw Error('Could not load snapshot.');base=await r.json();
    base.cells.forEach(c=>cellById.set(c.id,c));
    const sites=[...base.points.playgrounds].sort((a,b)=>a.name.localeCompare(b.name));
    sites.forEach(p=>{siteById.set(p.id,p);const o=document.createElement('option');o.value=p.id;o.textContent=p.name+' · '+p.id.split('.').pop();$('site').append(o)});
    const counts=new Map();base.cells.forEach(c=>counts.set(c.play[0][1],(counts.get(c.play[0][1])||0)+1));
    const most=[...counts].sort((a,b)=>b[1]-a[1])[0];if(most)$('site').value=most[0];
    const [l,b,rgt,t]=base.bounds,pad=650;initial=[l-pad,-t-pad,rgt-l+pad*2,t-b+pad*2];reset();
    $('captured').textContent='Snapshot '+base.metadata.captured_utc.slice(0,10)+' UTC';
    await run();
  }catch(e){$('status').textContent=e.message}
}
init();
