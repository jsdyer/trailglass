import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {crop, indexLine, layout, order, papers} from '../web/route-fold/model.mjs';
import {mappedTrack} from '../web/track.mjs';
import {onTreeWalk} from '../web/walk.mjs';

const sample=JSON.parse(readFileSync(new URL('../web/route-fold/sample.json',import.meta.url)));
const line=indexLine(mappedTrack(sample.feature,sample.source).segments[0]);
const stops=Array.from({length:6},(_,i)=>(i+1)/6);

test('the preserved municipal edition has the reviewed bends, six clues and six 50 m legs',()=>{
  assert.equal(sample.feature.properties.id,'305');
  assert.equal(onTreeWalk('langley',sample.feature),true);
  assert.equal(onTreeWalk('langley',{...sample.feature,properties:{...sample.feature.properties,id:'400'}}),true);
  assert.equal(onTreeWalk('langley',{...sample.feature,properties:{...sample.feature.properties,name:'Telegraph Trail',id:'362'}}),false);
  assert.equal(sample.prompts.length,6);
  assert.equal(Math.round(line.metres),300);
  const view=layout(crop(line,0,0),stops);
  assert.ok(view.stops.every(p=>Math.round(p.leg)===50));
  assert.equal(view.stops.at(-1).metres,line.metres);
  assert.ok(view.line[0].x>=40 && view.line[0].x<view.line.at(-1).x);
});
test('crop new endpoints without retaining the old ones, reverse before trimming, avoid elevation gaps',()=>{
  const track=indexLine([{lat:0,lon:0,elevation:10},{lat:0,lon:.01,elevation:110},{lat:0,lon:.02,elevation:null}]);
  const half=track.metres/4;
  const trimmed=crop(track,half,half);
  assert.equal(trimmed.line.length,3);
  assert.ok(Math.abs(trimmed.line[0].elevation-60)<.001);
  assert.ok(Math.abs(trimmed.metres-2*half)<.001);
  assert.equal(trimmed.line.at(-1).elevation,null);
  assert.equal(trimmed.stats.elevationPoints,2);
  assert.ok(Math.abs(crop(track,half,0,true).line[0].lon-.015)<.000001);
  assert.ok(Math.abs(crop(track,half,0,true).line.at(-1).lon)<.000001);
  assert.equal(track.line[0].lon,0);
  assert.equal(track.line.at(-1).lon,.02);
  for(const bad of [-1,NaN,Infinity,track.metres])assert.throws(()=>crop(track,bad,0));
  assert.throws(()=>layout(trimmed,[.2,.2,.4]));
});
test('date line, duplicate points, and a long track have finite sketches with exact stop positions',()=>{
  const wrap=indexLine([{lat:30,lon:179.99},{lat:30,lon:-179.99}]);
  const view=layout(crop(wrap,0,0),stops);
  assert.ok(view.stops[0].x<view.stops.at(-1).x);
  const length=22000;
  const points=Array.from({length},(_,i)=>({lon:1,lat:Math.floor(i/2)/100000}));
  const long=layout(crop(indexLine(points),0,0),stops);
  assert.ok(long.line.length<1300);
  for(const p of long.stops)assert.ok(long.line.some(q=>q.x===p.x&&q.y===p.y));
});
test('eight pages, cover and back share the free panel beside the slit',()=>{
  assert.deepEqual(order,[[5,4,3,2],[6,7,8,1]]);
  assert.deepEqual(order.flat().sort(),[1,2,3,4,5,6,7,8]);
  assert.deepEqual(papers.letter,[792,612]);
  assert.ok(Math.abs(papers.a4[0]/papers.a4[1]-Math.SQRT2)<.002);
});
