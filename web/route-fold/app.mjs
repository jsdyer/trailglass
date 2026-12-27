import {readGpx,mappedTrack} from '../track.mjs';
import {onTreeWalk} from '../walk.mjs';
import {crop,indexLine,layout,lengthLabel,defaults} from './model.mjs';
import {sheet,pdf} from './art.mjs';

const $=id=>document.getElementById(id);
const regionKeys=['langley','toronto','halifax','saanich','surrey','kitchener','waterloo','hamilton','vancouver'];
const buttons=[];
let stops,raw,track,region,notes,selected=0,layoutMode='read',hunt=false,output,sample;
let ticket=0,saving=false;

function link(label,url){
  const a=document.createElement('a');
  a.href=url;a.textContent=label;return a;
}
function paragraph(...content){
  const p=document.createElement('p');
  p.append(...content);return p;
}
function sources(){
  const src=track.source;
  if(!src){
    $('record').replaceChildren(paragraph('Local GPX · No map tiles or external lookups. File names and private coordinates stay out of the URL and printed text.'));
    return;
  }
  const params=new URLSearchParams({region,segment:track.recordId,name:track.name});
  $('record').replaceChildren(
    paragraph(link(track.name,'../?'+params+'#map-title'),' · ',src.publisher+' · record '+track.recordId+' · snapshot '+src.retrieved.slice(0,10)+'. ',link('Source',src.link),' · ',link(src.license,src.license_link),'.'));
  if(track.suggested||track.status)$('record').append(paragraph([track.suggested?'Suggested route':'',track.status].filter(Boolean).join(' · ')));
  if(hunt)$('record').prepend(paragraph('The ',link('Canopy Census tree hunt',sample.canopy.link),
    ' found 47 inventory records within 30 m of this entire section on '+sample.canopy.checked+'. Look anywhere along the signed public trail. Each stop is a prompt, not a tree location.'));
}

function download(blob,name){
  const href=URL.createObjectURL(blob),a=link('',href);
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(href),30000);
}

function active(){
  for(const [i,b] of buttons.entries())b.setAttribute('aria-pressed',String(i===selected));
  $('heading').value=notes[selected][0];
  $('words').value=notes[selected][1];
  const slider=$('position');
  slider.min=selected?stops[selected-1]+1:1;
  slider.max=selected===5?600:stops[selected+1]-1;
  slider.value=stops[selected];
  $('where').textContent='Stop '+(selected+1)+' distance';
}
function mode(name){
  layoutMode=name;
  for(const id of ['read','single','flat'])$(id).setAttribute('aria-pressed',String(name===id));
  preview();
}
function preview(){
  if(!output)return;
  const flat=layoutMode==='flat',both=layoutMode==='read';
  $('preview').className=flat?'flat':both?'spread':'single';
  // Book artwork only. All text, including visitor edits and source labels,
  // is XML-escaped in art.mjs before it reaches the inline SVG or downloads.
  $('preview').innerHTML=flat?output.svg:(both?output.pages[0]:'')+output.pages[selected+1];
  $('caption').textContent=flat?'Print this side only. Cut the solid centre line between the dots.':
    (both?'Cover + ':'')+'Page '+(selected+2)+' of 8'+($('test').checked?' · Numbered test':' · '+(hunt?'Look for clues anywhere along the trail.':'North up · Sketch only'));
}
function render(){
  $('problem').textContent='';
  try{
    const route=crop(raw,$('front').valueAsNumber,$('back').valueAsNumber,$('reverse').checked);
    const plot=layout(route,stops.map(n=>n/600));
    const src=track.source;
    const credit=src?[src.publisher+' · '+track.recordId+' · '+src.retrieved.slice(0,10),
      src.license,track.suggested?'Suggested route.':'',track.status,hunt?'Tree clues from Canopy Census, '+sample.canopy.checked+'. Look from the signed public trail only.':''].filter(Boolean).join(' · '):
      'Local GPX • Part '+(Number($('part').value)+1)+' • Sketch only. Distances use the recorded path. Heights can be incomplete. Check the route before heading out.';
    const paper=$('paper').value;
    const test=$('test').checked;
    output={...sheet({route,plot,credit,hunt,notes,title:$('title').value||'My walk',subtitle:$('subtitle').value,mono:$('mono').checked,paper,test}),paper,test};
    $('distance').textContent=lengthLabel(route.metres);
    $('location').textContent=lengthLabel(plot.stops[selected].metres);
    $('position').setAttribute('aria-valuetext',$('location').textContent);
    $('printHint').textContent=test?'Numbers only. Untick the test sheet to download your actual book.':
      'Print the PDF on one side in landscape at actual size. The SVG keeps editable text and vector lines.';
    preview();
  }catch(e){
    output=null;
    $('problem').textContent=e.message;
    $('preview').replaceChildren();$('distance').textContent='—';$('location').textContent='—';
    $('caption').textContent='Check the route settings.';
  }
  $('svg').disabled=!output;
  $('pdf').disabled=!output||saving;
}
function part(){
  raw=indexLine(track.segments[Number($('part').value)]);
  $('front').value=$('back').value='0';
  $('reverse').checked=false;
  stops=[100,200,300,400,500,600];
  selected=0;
  notes=hunt?sample.prompts.map(row=>[...row]):stops.map((_,i)=>['Stop '+(i+1),'']);
  $('status').textContent=(track.source?track.name:'Local GPX')+' · '+lengthLabel(raw.metres)+' before trims'+
    (track.segments.length>1?' · Each part makes its own book. Changing parts resets the stops.':'')+
    (track.suggested?' · Suggested route only.':'');
  active();render();
}
function start(data,area){
  const segments=data.segments.filter(segment=>segment.length>1&&indexLine(segment).metres>=1);
  if(!segments.length)throw Error('Choose a continuous track or route at least one metre long.');
  track={...data,segments};
  region=area;
  if(!area&&location.hash)history.replaceState(null,'',location.pathname);
  hunt=area==='langley'&&onTreeWalk(area,{properties:{name:track.name,id:track.recordId},geometry:{type:'LineString',coordinates:segments[0].map(p=>[p.lon,p.lat])}});
  $('part').replaceChildren(...segments.map((points,i)=>new Option('Part '+(i+1)+' · '+lengthLabel(indexLine(points).metres),i)));
  $('parts').hidden=segments.length<2;
  $('title').value=hunt?sample.title:area?track.name.slice(0,32):'My walk';
  $('subtitle').value=hunt?sample.subtitle:area?data.source.name.slice(0,50):'Six stops along the way';
  $('test').checked=false;
  $('desk').hidden=false;
  sources();part();mode('read');
}
function restore(){start(mappedTrack(sample.feature,sample.source),'langley');}
async function loadGPX(file){
  if(!file)return;
  const id=++ticket;
  $('status').textContent='Reading this file in your browser…';
  try{
    if(file.size>defaults.maxBytes)throw Error('Choose a GPX file of at most 16 MiB.');
    const text=await file.text();
    if(ticket===id)start(readGpx(text),null);
  }catch(e){
    if(ticket===id)$('status').textContent=e.message+(track?' The previous book is still shown.':'');
  }
}
for(let i=0;i<6;i++){
  const button=document.createElement('button');
  button.textContent=i+1;
  button.setAttribute('aria-label','Edit stop '+(i+1));
  button.onclick=()=>{selected=i;active();render();};
  $('stops').append(button);buttons.push(button);
}
for(const id of ['read','single','flat'])$(id).onclick=()=>mode(id);
for(const id of ['title','subtitle','paper','test','mono','reverse','front','back'])$(id).oninput=render;
$('position').oninput=()=>{stops[selected]=$('position').valueAsNumber;render();};
$('heading').oninput=$('words').oninput=()=>{notes[selected]=[$('heading').value,$('words').value];render();};
$('part').onchange=part;
$('gpx').onchange=e=>{loadGPX(e.target.files[0]);e.target.value='';};
document.addEventListener('dragover',e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault();});
document.addEventListener('drop',e=>{
  if(e.dataTransfer.files.length){e.preventDefault();loadGPX(e.dataTransfer.files[0]);}
});
$('svg').onclick=()=>{
  if(output)download(new Blob([output.svg],{type:'image/svg+xml'}),output.test?'fold-test.svg':'route-fold.svg');
};
$('pdf').onclick=async()=>{
  if(!output||saving)return;
  const current=output;
  saving=true;$('pdf').disabled=true;
  try{
    const blob=await pdf(current.svg,current.paper);
    if(output===current)download(blob,current.test?'fold-test.pdf':'route-fold.pdf');
    else $('problem').textContent='Settings changed while saving. Download the new version when ready.';
  }catch{$('problem').textContent='The PDF could not be rendered. Try the SVG instead.';}
  finally{saving=false;$('pdf').disabled=!output;}
};
$('sample').onclick=()=>{ticket++;history.replaceState(null,'',location.pathname);restore();};
async function data(url){
  const response=await fetch(url,{credentials:'omit'});
  if(!response.ok)throw Error('No snapshot available.');
  return response.json();
}
async function open(){
  const id=ticket;
  try{
    sample=await data('./sample.json');
    $('sample').disabled=false;
    if(id!==ticket)return;
    const params=new URLSearchParams(location.hash.slice(1));
    const area=params.get('region');
    if(!area)return restore();
    if(!regionKeys.includes(area))throw Error('Unknown municipal map.');
    const source=await data('../data/'+area+'.json');
    if(id!==ticket)return;
    const feature=source.features.find(f=>f.properties.id===params.get('segment')&&f.properties.name===params.get('name'));
    if(!feature)throw Error('The segment changed.');
    start(mappedTrack(feature,source.source),area);
  }catch{
    if(id!==ticket)return;
    if(sample)restore();
    $('status').textContent=sample?'The requested route is unavailable in this snapshot. Showing the saved tree hunt.':'Sample unavailable. You can still open a local GPX.';
  }
}
open();
