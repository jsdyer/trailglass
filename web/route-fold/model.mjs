// The route is indexed once per part. All crops are remeasured along that
// original line so repeated edits do not lose a little more at every stop.
import {distance, analyze} from '../track.mjs';
export const order = [[5,4,3,2], [6,7,8,1]];
export const papers = {letter:[792,612], a4:[841.89,595.28]};
export const defaults = {maxBytes:16*1024*1024, maxDrawnPoints:1200};
const shortDelta = (a,b) => ((b-a+540)%360)-180;
export function indexLine(points) {
  let metres=0;
  const line=[];
  for (const point of points) {
    if (line.length) metres+=distance(line.at(-1),point);
    line.push({...point,metres});
  }
  return {line,metres};
}

function at(route,metres) {
  const points=route.line;
  let lo=0,hi=points.length-1;
  while(lo<hi){
    const mid=Math.floor((lo+hi)/2);
    if(points[mid].metres<metres)lo=mid+1;
    else hi=mid;
  }
  const b=points[lo];
  if(lo===0||b.metres===metres)return {...b,metres};
  const a=points[lo-1],f=(metres-a.metres)/(b.metres-a.metres);
  return {lat:a.lat+(b.lat-a.lat)*f,lon:((a.lon+shortDelta(a.lon,b.lon)*f+540)%360)-180,
    elevation:Number.isFinite(a.elevation)&&Number.isFinite(b.elevation)?a.elevation+(b.elevation-a.elevation)*f:null,metres};
}

export const lengthLabel = metres => metres>=1000?(metres/1000).toFixed(2)+' km':(metres<10?metres.toFixed(1):Math.round(metres))+' m';

export function crop(route,front,back,reverse=false) {
  if (![front,back].every(v=>Number.isFinite(v)&&v>=0) || route.metres-front-back<1)
    throw Error('Use non-negative trims and leave at least one metre of route.');
  const start=reverse?back:front,end=route.metres-(reverse?front:back);
  const points=[at(route,start),...route.line.filter(p=>p.metres>start&&p.metres<end),at(route,end)];
  if(reverse)points.reverse();
  const clipped=indexLine(points);
  return {...clipped,stats:analyze([clipped.line])};
}

// North-up local equirectangular sketch. Unwrap longitude before plotting to
// avoid a spurious line round the globe on small tracks near the dateline.
export function layout(route,fractions) {
  if(!fractions.every((v,i)=>Number.isFinite(v)&&v>0&&v<=1&&(!i||v>fractions[i-1])))
    throw Error('Each stop must come after the previous one.');
  const stops=fractions.map(f=>at(route,f*route.metres));
  const points=[...route.line,...stops].sort((a,b)=>a.metres-b.metres);
  let prev=points[0].lon, x=0, left=0,right=0,min=Infinity,max=-Infinity;
  const projected=points.map(p=>{
    x+=shortDelta(prev,p.lon);
    prev=p.lon;
    left=Math.min(left,x);right=Math.max(right,x);
    min=Math.min(min,p.lat);max=Math.max(max,p.lat);
    return {x,y:p.lat,metres:p.metres};
  });
  const longScale=Math.cos((max+min)*Math.PI/360);
  const scale=Math.min(220/Math.max(1e-10,(right-left)*longScale),124/Math.max(1e-10,max-min));
  const step=Math.ceil(projected.length/defaults.maxDrawnPoints);
  const markers=new Set([0,...stops.map(p=>p.metres),route.metres]);
  const line=projected.filter((p,i)=>i%step===0||markers.has(p.metres)).map(p=>({
    x:150+(p.x-(left+right)/2)*scale*longScale,
    y:79-(p.y-(min+max)/2)*scale,metres:p.metres
  }));
  return {line, stops:stops.map((p,i)=>({...line.find(q=>q.metres===p.metres),elevation:p.elevation,
    leg:p.metres-(i?stops[i-1].metres:0)}))};
}
