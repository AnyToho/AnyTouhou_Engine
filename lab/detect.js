// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (c) 2026 ToFo (GitHub: AnyToho)
// Blind: reads only the tracker's raw recording. Knows when the slots are, not what is in them (or whether anything is).
const fs=require('fs'),T=require(process.env.TRK||'/home/claude/w/site/anytouhou-tracker.js');
const START=30000,LEN=4000,N=48,{Z}=T;
const raw=T.readRaw(new Uint8Array(fs.readFileSync(process.argv[2]))),x=raw.names;T.calibrate(x,raw.moments);const view=T.survey(x,raw.record);
const frames=[...T.records(raw.record)].filter(r=>r.type===1);
const t0=frames[0].start+frames[0].ms;
const S=Array.from({length:N},()=>({n:0,ms:0,work:0,zt:new Float64Array(Z.MAX),zc:new Float64Array(Z.MAX),g:new Float64Array(x.groups.length),max:new Float64Array(Z.MAX),pics:[],near:[],own:[]}));
// what is left of a picture's emulated time after the known costs of the functions that ran
const left=r=>{let t=0;for(let k=0;k<r.zones.length;k+=3)if(r.zones[k]>=Z.THREAD&&r.zones[k]<Z.COUNTER)t+=r.zones[k+1];for(let k=0;k<r.groups.length;k+=2)t-=r.groups[k+1]*x.groups[r.groups[k]].each;return t};
for(const r of frames){const a=r.start-t0-START;if(a<-900)continue;const s=Math.floor(a/LEN),i=a-s*LEN;
 // the pause right before and right after a slot is its nearest comparison (the lab machine gets slower and faster by itself)
 if(i>LEN-700){if(s>=0&&s<N)S[s].near.push(left(r));if(s+1>=0&&s+1<N)S[s+1].near.push(left(r))}else if(i<200){if(s>=0&&s<N)S[s].near.push(left(r));if(s>0&&s<=N)S[s-1].near.push(left(r))}
 if(a<0)continue;if(s>=N||i<300||i+r.ms>LEN-750)continue;
 const q=S[s];q.n++;q.ms+=r.ms;q.pics.push(r);for(let k=0;k<r.zones.length;k+=3){const z=r.zones[k],t=r.zones[k+1];q.zt[z]+=t;q.zc[z]+=r.zones[k+2];if(z>=3)q.work+=t;if(t>q.max[z])q.max[z]=t}q.own.push(left(r));for(let k=0;k<r.groups.length;k+=2)q.g[r.groups[k]]+=r.groups[k+1]}
for(const q of S){for(const a of[q.zt,q.zc,q.g])for(let i=0;i<a.length;i++)a[i]/=q.n||1;q.ms/=q.n||1;q.work/=q.n||1}
const med=a=>{const b=[...a].sort((p,q)=>p-q);return b[b.length>>1]};
const stat=f=>{const v=S.map(f),m=med(v);return{m,s:1.4826*med(v.map(y=>Math.abs(y-m)))}};
const zoneSet=[];for(let z=0;z<Z.MAX;z++)if(S.some(q=>q.zt[z]||q.zc[z]))zoneSet.push(z);
const isThread=z=>z>=Z.THREAD&&z<Z.COUNTER,isCount=z=>z>=Z.COUNTER&&z<Z.SYSCALL;
const zt={},zc={},zm={};for(const z of zoneSet){zt[z]=stat(q=>q.zt[z]);zc[z]=stat(q=>q.zc[z]);zm[z]=stat(q=>q.max[z])}
const gs=x.groups.map((g,i)=>S.some(q=>q.g[i]*g.each>0.003)?stat(q=>q.g[i]):null);
const work=stat(q=>q.work),len=stat(q=>q.ms);
const threadAll=q=>{let t=0;for(const z of zoneSet)if(isThread(z))t+=q.zt[z];return t},th=stat(threadAll);
const sum=q=>{let e=0;for(let i=0;i<q.g.length;i++)e+=q.g[i]*x.groups[i].each;return e},lo=q=>med(q.own)-med(q.near),rs=stat(lo),noisy=med(S.map(q=>{const m=med(q.own);return 1.4826*med(q.own.map(v=>Math.abs(v-m)))}));
const out=S.map((q,s)=>{const F=[];const add=(name,ms,kind,extra)=>F.push({name,ms,kind,total:kind==='spike'?ms:ms*q.n,...extra});
 let above=0;for(const z of zoneSet)if(z>=3&&!isCount(z))above+=q.zt[z]-zt[z].m;
 // slower everywhere?
 const big=zoneSet.filter(z=>!isCount(z)&&z>4&&zt[z].m>0.01);const ratio=med(big.map(z=>q.zt[z]/zt[z].m));
 const pr=q=>{const v=[];for(const r of q.pics)for(let i=0;i<r.zones.length;i+=3)if(r.zones[i]===120)v.push(r.zones[i+2]);return v.length?med(v):0};const speed=pr(q)/med(S.map(pr));
 if(ratio>1.3||speed>1.4)add('EVERYTHING-SLOWER',q.work-work.m,'slower',{ratio,speed});
 let waitUp=0;
 for(const z of zoneSet){if(isCount(z)||isThread(z))continue;const name=T.zoneName(x,z),e=q.zt[z]-zt[z].m;
  if(z<3){waitUp+=e;continue}
  const flag=e>Math.max(6*zt[z].s,0.012);
  if(flag)add(z===3?'UNNAMED':name,e,'time');
  const m=q.max[z]-zm[z].m;if(m>Math.max(8*zm[z].s,3)&&(!flag||e*q.n<1.6*m*3)){const lim=zm[z].m+0.5*m;let sum=0,k=0;for(const r of q.pics)for(let i=0;i<r.zones.length;i+=3)if(r.zones[i]===z&&r.zones[i+1]>lim){sum+=r.zones[i+1]-zt[z].m;k++}
    if(k<=4){if(flag)F.pop();add(name,sum,'spike',{pictures:k})}}
  const c=q.zc[z]-zc[z].m;if(c>Math.max(6*zc[z].s,5,0.3*zc[z].m)&&!flag||c>30&&c>6*zc[z].s)add(name,Math.max(e,0),'count',{calls:c});}
 if(q.ms-len.m>Math.max(6*len.s,0.5)&&q.ms-len.m>1.5*(q.work-work.m))add('waiting longer',q.ms-len.m,'time');
 // emulated code: which functions ran more, and is there time that more runs do not explain?
 let explained=0;const te=threadAll(q)-th.m;
 x.groups.forEach((g,i)=>{const b=gs[i];if(!b)return;const e=q.g[i]-b.m;explained+=e*g.each;if(e*g.each>0.006&&e>Math.max(8*b.s,0.25*b.m))add(g.name,e*g.each,'code',{runs:e})});
 const rest=lo(q)-rs.m;if(rest>Math.max(4*rs.s,0.02)&&rest>0.3*explained)add('EMULATED-HELPER',rest,'time');
 {const m=med(q.own),high=q.own.filter(v=>v-m>Math.max(3,12*noisy));if(high.length&&high.length<=4)add('EMULATED-HELPER',high.reduce((p,v)=>p+v-m,0),'spike',{pictures:high.length})}
 // irregular problems (every so many pictures) do not move the middle: compare the averages too
 {const mean=a=>a.reduce((p,v)=>p+v,0)/a.length,cut=a=>{const m=med(a);return a.filter(v=>Math.abs(v-m)<25)};const e=mean(cut(q.own))-mean(cut(q.near));if(rest<=Math.max(4*rs.s,0.02)&&!F.some(f=>f.name==='EMULATED-HELPER')){const all=stat(p=>mean(cut(p.own))-mean(cut(p.near)));if(e-all.m>Math.max(4*all.s,0.05)&&e-all.m>0.3*explained)add('EMULATED-HELPER',e-all.m,'time')}}
 F.sort((a,b)=>b.total-a.total);
 return{slot:s,pictures:q.n,length:q.ms,work:above,trackerExtra:q.zt[4]-zt[4].m,threadExtra:te,waitUp,findings:F.slice(0,12)}});
fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1));
