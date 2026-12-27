import {order,papers,lengthLabel} from './model.mjs';
const ink='#311d40', orange='#be3426', snow='#fffaf0', lilac='#cfc3eb';
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const number=n=>Math.round(n*100)/100;
const linePath=points=>points.map(({x,y},i)=>(i?'L':'M')+number(x)+' '+number(y)).join('');
const rule=(a,b,c,d,style='')=>'<path d="M'+a+' '+b+'L'+c+' '+d+'" stroke="'+ink+'" '+style+'/>';
const dot=(p,r,fill)=>'<circle cx="'+number(p.x)+'" cy="'+number(p.y)+'" r="'+r+'" stroke="'+ink+'" stroke-width="1.8" fill="'+fill+'"/>';
function text(x,y,value,size=13,weight=700,color=ink,anchor='start',limit=252){
  // Measure with the same font used by the exported SVG. Long unbroken labels
  // also fit the physical cell, regardless of the preview width.
  const scale=Math.min(1,limit/Math.max(1,measure(value,size,weight)));
  return '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" font-family="Arial, sans-serif" font-size="'+number(size*scale)+'" font-weight="'+weight+'" fill="'+color+'">'+escape(value)+'</text>';
}
const context=document.createElement('canvas').getContext('2d');
function measure(value,size,weight) {
  context.font=weight+' '+size+'px Arial, sans-serif';
  return context.measureText(String(value)).width;
}
function wrap(value,size,width=246) {
  const lines=[];
  let line='';
  for(const word of value.trim().split(/\s+/)){
    if(measure((line+' '+word).trim(),size,500)>width && line){lines.push(line);line='';}
    for(const ch of word){
      if(measure(line+ch,size,500)>width && line){lines.push(line);line='';}
      line+=ch;
    }
    line+=' ';
  }
  if(line.trim())lines.push(line.trim());
  return lines;
}
function para(y,value,initial,height){
  let size=initial,lines=wrap(value,size);
  while(lines.length*size*1.23>height&&size>7){size-=.5;lines=wrap(value,size);}
  return lines.map((s,i)=>text(25,y+i*size*1.23,s,size,500)).join('');
}
function sketch(state,index){
  const {line,stops}=state.plot, pos=index>=0?stops[index]:null;
  const start=index>0?stops[index-1].metres:0;
  const thick=pos?line.filter(p=>p.metres>=start&&p.metres<=pos.metres):line;
  let str='<g stroke-linecap="round" stroke-linejoin="round">';
  for(let x=30;x<=270;x+=24)str+=rule(x,8,x,150,'opacity=".18"');
  for(let y=19;y<150;y+=24)str+=rule(25,y,275,y,'opacity=".18"');
  str+='<path fill="none" stroke="'+ink+'" stroke-width="3.2" d="'+linePath(line)+'"/>';
  str+='<path fill="none" stroke="'+(state.mono?ink:orange)+'" stroke-width="6" d="'+linePath(thick)+'"/>';
  str+=dot(line[0],6,snow);
  for(const p of stops)str+=dot(p,4,pos===p?orange:snow);
  if(pos){
    str+=dot(pos,13,state.mono?snow:ink)+text(number(pos.x),number(pos.y)+5,index+1,15,700,state.mono?ink:snow,'middle');
  }
  str+=text(263,9,'N',11,700,ink,'middle')+'<path d="M263 12l-6 15 6-4 6 4Z" fill="'+ink+'"/></g>';
  return str;
}
function profile(route) {
  const {stats}=route;
  if(!stats.elevationPoints)return text(25,123,'No recorded elevations',17)+text(25,148,'Use a GPX with heights for a profile.',13,500);
  const span=stats.maximum-stats.minimum;
  let str=rule(25,140,272,140);
  const step=Math.ceil(stats.elevationPoints/1000);
  let lastX=-Infinity;
  for(const part of stats.profile){
    // Very short GPX gaps still break the line, even at thumbnail scale.
    if(part[0][0]-lastX<route.metres/1800&&part.length===1)continue;
    lastX=part.at(-1)[0];
    const points=part.filter((_,i)=>i%step===0||i===part.length-1).map(([x,h])=>({x:25+245*x/route.metres,y:span?137-58*(h-stats.minimum)/span:110}));
    str+=points.length===1?dot(points[0],1.5,ink):'<path d="'+linePath(points)+'" fill="none" stroke="'+ink+'" stroke-width="2"/>';
  }
  return str+text(25,158,Math.round(stats.minimum)+' to '+Math.round(stats.maximum)+' m  /  elevation at '+stats.elevationPoints+' of '+stats.points+' points',13,500);
}
function mountains(mono){
  let art='<g stroke="'+ink+'" stroke-width="1.6"><circle cx="211" cy="123" r="35" fill="'+(mono?'none':'#f8784f')+'"/>';
  art+='<path d="M20 171L102 95L132 125L151 107L230 171Z" fill="'+(mono?snow:lilac)+'"/>';
  art+='<path d="M79 117L102 95L122 115L109 112L99 120L94 112Z" fill="'+snow+'"/>';
  for (const [x,h] of [[35,39],[59,58],[76,26],[222,35],[245,64],[263,40]]) {
    art+='<path d="M'+x+' 172v-10m0 '+(10-h)+'l-12 '+(h-9)+'h24Z" fill="'+(mono?snow:ink)+'"/>';
  }
  return art+'</g>';
}
function page(s,n,h) {
  const fontColor=s.mono?ink:orange;
  const bg=s.mono?'white':n===1?'#ffce61':n===8?lilac:snow;
  let content='<rect width="300" height="'+h+'" fill="'+bg+'"/>';
  content+=rule(24,47,276,47)+rule(24,h-49,276,h-49);
  const tag=s.test?'FOLDING TEST':n===1?'ROUTE FOLD    /    FIELD BOOK':n===8?'FIELD NOTES    /    ON THE WAY':'STOP    '+String(n-1).padStart(2,'0')+'    OF    06';
  content+=text(24,36,tag,13)+text(276,36,String(n).padStart(2,'0'),14,700,ink,'end');
  if(s.test){
    return content+text(150,92,'↑  TOP',20,700,ink,'middle')+text(150,h*.68,n,213,700,ink,'middle')
      +text(150,h-91,n===1?'Front cover':n===8?'Back cover':'Stop '+(n-1),22,700,ink,'middle')
      +text(150,h-26,'Check pages 1 to 8 in order',14,500,ink,'middle');
  }
  if(n===1) {
    content+=mountains(s.mono)+text(24,84,s.title,36)+text(25,197,s.subtitle,17)
      +'<g transform="translate(0 211)">'+sketch(s,-1)+'</g>'
      +text(25,h-26,lengthLabel(s.route.metres)+'    /    6 stops',16)+text(276,h-26,'Trailglass',14,700,ink,'end');
  }else if(n===8){
    content+=text(25,71,'Route profile',18)+profile(s.route)
      +text(25,190,'After the last stop',18)
      +text(25,213,s.route.metres-s.plot.stops.at(-1).metres<.01?'The last stop ends the walk.':lengthLabel(s.route.metres-s.plot.stops.at(-1).metres)+' left to the end of this line.',15,500)
      +para(244,s.credit,14,h-303)
      +text(25,h-26,'Keepsake only  /  Check local signs',14);
  }else{
    const stop=s.plot.stops[n-2],note=s.notes[n-2];
    content+=text(24,80,note[0]||'Stop '+(n-1),29)
      +'<g transform="translate(0 97)">'+sketch(s,n-2)+'</g>'
      +text(25,276,lengthLabel(stop.leg)+' this leg   /   '+lengthLabel(stop.metres)+' so far',16,700,fontColor)
      +para(303,note[1],17,h-343)
      +text(25,h-26,Number.isFinite(stop.elevation)?'Height ≈ '+Math.round(stop.elevation)+' m':s.hunt?'Look anywhere along this stretch':'Notes',13,700)
      +(s.hunt?'':rule(201,h-26,275,h-26));
  }
  return content;
}
export function sheet(s){
  const [width,height]=papers[s.paper];
  const h=600*height/width;
  const pages=Array.from({length:8},(_,i)=>page(s,i+1,h));
  const svg=(body,w,H,attr='')=>'<svg xmlns="http://www.w3.org/2000/svg" '+attr+' viewBox="0 0 '+w+' '+H+'">'+body+'</svg>';
  const cells=order.map((row,r)=>row.map((n,i)=>'<g transform="translate('+(i*300)+' '+(r*h)+')'+(r?'':' rotate(180 150 '+h/2+')')+'">'+pages[n-1]+'</g>').join('')).join('');
  const fold='stroke-dasharray="3 8" opacity=".6"';
  const guides=[300,600,900].map(x=>rule(x,0,x,2*h,fold)).join('')+rule(0,h,1200,h,fold)+rule(300,h,900,h,'stroke-width="2"')
    +text(600,h-5,'CUT BETWEEN DOTS',11,700,ink,'middle')+dot({x:300,y:h},4,ink)+dot({x:900,y:h},4,ink);
  return {svg:svg(cells+guides,1200,h*2,'width="'+width+'pt" height="'+height+'pt"'),pages:pages.map(p=>svg(p,300,h))};
}

// A single JPEG XObject preserves non-Latin notes rendered by the browser
// without shipping fonts. The companion SVG keeps vector lines and text.
export async function pdf(svg,paper){
  const [w,h]=papers[paper];
  const img=new Image(),url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
  const canvas=document.createElement('canvas');
  canvas.width=Math.round(w/72*240);canvas.height=Math.round(h/72*240);
  try{img.src=url;await img.decode();canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height);}
  finally{URL.revokeObjectURL(url);}
  const jpeg=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',.97));
  if(!jpeg)throw Error('Could not make a PDF. Save the SVG instead.');
  const draw='q '+w+' 0 0 '+h+' 0 0 cm /Sheet Do Q\n';
  const objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 '+w+' '+h+'] /Resources << /XObject << /Sheet 4 0 R >> >> /Contents 5 0 R >>',
    new Blob(['<< /Type /XObject /Subtype /Image /Width '+canvas.width+' /Height '+canvas.height+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+jpeg.size+' >>\nstream\n',jpeg,'\nendstream']),
    '<< /Length '+draw.length+' >>\nstream\n'+draw+'endstream'];
  const chunks=['%PDF-1.4\n'],positions=[];
  for(const [i,body] of objects.entries()){
    positions.push(new Blob(chunks).size);
    chunks.push((i+1)+' 0 obj\n',body,'\nendobj\n');
  }
  const offset=new Blob(chunks).size;
  chunks.push('xref\n0 6\n0000000000 65535 f \n',...positions.map(p=>String(p).padStart(10,'0')+' 00000 n \n'),
    'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+offset+'\n%%EOF\n');
  return new Blob(chunks,{type:'application/pdf'});
}
