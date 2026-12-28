// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (c) 2026 ToFo (GitHub: AnyToho)
// Compares the blind findings with the key. Rules fixed 2026-12-28 before the first run:
//  place: with n bugs in a slot, each bug's place must be among the n biggest findings (several findings of the same place count once)
//  size : within 20% or 0.03 ms per picture of the true amount kept by the hiding code (calls: 20%; spikes: 20% of the summed ms)
//  empty slot: no finding at all
const fs=require('fs');const [,,dir,...runs]=process.argv;const tot={};const rows=[];
for(const r of runs){const key=JSON.parse(fs.readFileSync(`${dir}/key${r}.json`)),found=JSON.parse(fs.readFileSync(`${dir}/found${r}.json`)),truth=JSON.parse(fs.readFileSync(`${dir}/truth${r}.json`));
 for(const s of key){const f=found[s.slot],L=s.level,t=tot[L]||(tot[L]={n:0,place:0,size:0,both:0,false:0});t.n++;
  if(!L){if(f.findings.length){t.false++;rows.push(`run ${r} slot ${s.slot} EMPTY but reported: ${f.findings.slice(0,3).map(q=>`${q.name} ${q.ms.toFixed(3)} ${q.kind}`).join(' | ')}`)}continue}
  const expects=s.bugs.map(b=>new RegExp(b.expect));const groups=[];// merge findings that belong to the same planted place
  for(const q of f.findings){const e=expects.findIndex(p=>p.test(q.name));const k=e>=0?'b'+e:'o'+q.name;let g=groups.find(h=>h.k===k);if(!g)groups.push(g={k,e,ms:0,total:0,calls:0,names:[],kinds:new Set()});g.ms+=q.kind==='count'&&g.kinds.size?0:q.ms;g.total+=q.total;g.calls=Math.max(g.calls,q.calls||0);g.names.push(q.name);g.kinds.add(q.kind)}
  groups.sort((a,b)=>b.total-a.total);let place=1,size=1;const notes=[];f.active=Math.max(1,f.pictures*3000/2950);
  s.bugs.forEach((b,i)=>{const tr=b.gid!==undefined?truth.guest[b.gid]:truth.js[b.id];const per=b.spike?tr.ms:tr.ms/f.active;let rank=groups.findIndex(g=>g.e===i);if(b.count){const c=groups.filter(g=>g.calls).sort((p,q)=>q.calls-p.calls);rank=c.findIndex(g=>g.e===i)}
   const g=groups.find(h=>h.e===i);const okp=rank>=0&&rank<s.bugs.length;let oks=false;
   if(g){let got=g.ms;/* the game program's own clock also sees what counting its pieces costs; the tracker books that under itself */if(b.gid!==undefined&&!s.bugs.some(q=>/tracker/.test(q.expect))){const tz=f.findings.find(q=>/^the tracker/.test(q.name));got+=Math.max(0,f.trackerExtra||0)*(per/s.bugs.reduce((p,q,j)=>p+(q.gid!==undefined?truth.guest[q.gid].ms/f.active:0),0)||1)}if(b.nosize)oks=true;else if(b.count)oks=Math.abs(g.calls-b.calls)<=0.2*b.calls;else oks=Math.abs(got-per)<=Math.max(0.2*per,b.spike?1:0.03);
     notes[i]=`${b.name||b.site||'game '+b.guest} [${b.expect.slice(0,40)}] true ${b.count?b.calls+' calls':per.toFixed(3)} found ${b.count?g.calls.toFixed(0):got.toFixed(3)} rank ${rank+1}`}
   else notes[i]=`${b.name||b.site||'game '+b.guest} [${b.expect.slice(0,40)}] true ${b.count?b.calls+' calls':per.toFixed(3)} NOT FOUND`;
   if(!okp)place=0;if(!oks)size=0});
  t.place+=place;t.size+=size;t.both+=place&&size;
  if(!(place&&size))rows.push(`run ${r} slot ${s.slot} level ${L} ${place?'place ok':'PLACE WRONG'} ${size?'size ok':'SIZE WRONG'}: ${notes.join(' + ')} || top: ${f.findings.slice(0,4).map(q=>`${q.name} ${q.ms.toFixed(3)} ${q.kind}${q.calls?' +'+q.calls.toFixed(0):''}`).join(' | ')}`)}}
console.log(rows.join('\n'));for(const L of[1,2,3,4])if(tot[L])console.log(`level ${L}: ${tot[L].n} bugs, place ${tot[L].place}, size ${tot[L].size}, both ${tot[L].both}`);console.log(`empty slots ${tot[0].n}, false alarms ${tot[0].false}`);
