const B=require('./site/thcrap-bake.js'),R=require('./site/thcrap-repos.js'),S=require('./site/thcrap-stream.js'),fs=require('fs');
const log=[];const say=(x)=>log.push(x);
const mem={d:{},get:async k=>mem.d[k],put:async(k,v)=>{mem.d[k]=v}};
function mkMsg(p){const ents=Object.keys(p).filter(k=>/^\d+$/.test(k)).map(Number);const n=Math.max(...ents)+1;const cmds=[],off=[];let pos=4+n*4;
 const push=(t,ty,d)=>{const b=Buffer.alloc(4+d.length);b.writeUInt16LE(t,0);b[2]=ty;b[3]=d.length;d.copy(b,4);cmds.push(b);pos+=b.length};
 const line=(side,ln,len)=>{const d=Buffer.alloc(4+len*2+1);d.writeUInt16LE(side,0);d.writeUInt16LE(ln,2);for(let i=0;i<len;i++){d[4+i*2]=0x82;d[5+i*2]=0xa0}return d};
 for(let e=0;e<n;e++){off.push(pos);const x=p[e]||{};const ks=Object.keys(x).filter(k=>/^\d+(_h1)?_\d+$/.test(k)).map(k=>{const m=k.split('_');return{t:+m[0],h:m.length>2,i:+m.at(-1)}}).sort((a,b)=>a.t-b.t||a.i-b.i||a.h-b.h);
  push(0,1,Buffer.from([0,0,0,0]));for(const k of ks){if(k.h){push(k.t,8,line(1,0,8));push(k.t,8,line(1,1,8))}else{push(k.t,3,line(0,0,20));push(k.t,3,line(0,1,18));push(k.t,4,Buffer.from([100,0,0,0]))}}push(0,0,Buffer.alloc(0))}
 const h=Buffer.alloc(4+n*4);h.writeUInt32LE(n,0);off.forEach((o,i)=>h.writeUInt32LE(o,4+i*4));return new Uint8Array(Buffer.concat([h,...cmds]))}
function mkEnd(p){const nums=Object.keys(p).filter(k=>/^\d+$/.test(k)).map(Number).sort((a,b)=>a-b);const out=[];let lc=0;const L=(s)=>{out.push(Buffer.from(s,'latin1'),Buffer.from('\0\n'));lc++};const C=(s)=>{out.push(Buffer.from(s+'\n'));lc++};
 for(const k of nums){while(lc<k-1)C('@w10');if(lc<k){C('@c')}L('\x82\xa0'.repeat(16));}C('@z');return new Uint8Array(Buffer.concat(out))}
function mkAnm(list){const parts=[];list.forEach((e,i)=>{const nm=Buffer.from(e.name+'\0');const hd=64+e.sp.length*4,no=hd+e.sp.length*20,tx=no+nm.length+(4-nm.length%4)%4;const q={1:4,3:2,5:2}[e.fmt],sz=e.data?e.w*e.h*q:0;const b=Buffer.alloc(e.data?tx+16+sz:tx);b.writeUInt32LE(e.sp.length,0);b.writeUInt32LE(e.w,12);b.writeUInt32LE(e.h,16);b.writeUInt32LE(e.fmt,20);b.writeUInt32LE(no,28);b.writeUInt32LE(2,40);if(e.data){b.writeUInt32LE(tx,48);b.writeUInt32LE(1,52);b.write('THTX',tx,'latin1');b.writeUInt16LE(e.fmt,tx+6);b.writeUInt16LE(e.w,tx+8);b.writeUInt16LE(e.h,tx+10);b.writeUInt32LE(sz,tx+12);b.fill(0x5a,tx+16)}b.writeUInt32LE(i<list.length-1?b.length:0,56);
 e.sp.forEach((s,k)=>{b.writeUInt32LE(hd+k*20,64+k*4);b.writeUInt32LE(k,hd+k*20);s.forEach((v,j)=>b.writeFloatLE(v,hd+k*20+4+j*4))});nm.copy(b,no);parts.push(b)});return new Uint8Array(Buffer.concat(parts))}
(async()=>{const out={};for(const game of ['th06','th07']){
 const s=await S.create({game,crc32:R.crc32,store:mem,log:say});const t=Date.now();const f=await R.load({fetchBytes:s.fetchBytes,game,log:say});await s.finish();
 const o=out[game]={ms:Date.now()-t,texts:Object.keys(f.patches),pics:Object.keys(f.images).length,scripts:f.scripts,count:s.count};
 // text facts
 let long=0,pct=0,odd={},three=0,boxes=0,over=0;const hist={};const W=(n,k)=>{const v=n&&n.lines;if(Array.isArray(v)){boxes++;if(v.length>2)three++;for(const l of v)if(typeof l==='string'){const st=B.newStats();const g=B.toGameText(l,st);long=Math.max(long,g.length);if(g.length>63)over++;if(g.includes('%'))pct++;if(st.replacedChars)for(const c of l)if(B.toGameText(c,B.newStats())==='?'&&c!=='?')odd[c]=(odd[c]||0)+1}}else if(n&&typeof n==='object')for(const [a,b] of Object.entries(n))W(b,a)};
 const m={},e={};for(const [k,v] of Object.entries(f.patches))(/end/.test(k)?e:m)[k]=v;W(m);o.dialogue={boxes,three,long,over,pct,odd};long=pct=three=boxes=over=0;odd={};W(e);o.endings={boxes,three,long,over63:over,pct,odd};
 if(game!=='th07')continue;
 o.h1=Object.values(m).flatMap(x=>Object.values(x)).flatMap(x=>x&&typeof x==='object'?Object.keys(x).filter(k=>/[a-z]/.test(k)):[]).length;
 o.picsizes={};const files=[];
 for(const [k,v] of Object.entries(f.patches))files.push([k,/end/.test(k)?mkEnd(v):mkMsg(v)]);
 let group=[];for(const [k,v] of Object.entries(f.images)){if(!/\.png$/.test(k)){o.picsizes[k]=v.length;if(/jpg$/.test(k))files.push([k,new Uint8Array(500)]);continue}let p;try{p=B.decodePng(v)}catch(x){o.picsizes[k]='UNREADABLE '+x.message;continue}o.picsizes[k]=p.width+'x'+p.height;if(k.includes('/'))group.push({name:k,w:p.width,h:p.height,fmt:[1,5,3][group.length%3],data:1,sp:[[0,0,p.width/2,p.height],[p.width/2,0,p.width/2,p.height]]});if(group.length===3){files.push(['g'+files.length+'.anm',mkAnm(group)]);group=[]}}
 if(group.length)files.push(['g.anm',mkAnm(group)]);files.push(['text.anm',mkAnm([{name:'@',w:512,h:256,fmt:5,sp:[[0,0,288,17],[0,18,288,17],[0,36,384,17]]}])]);
 const bigb=new Uint8Array(6e6);for(let i=0;i<bigb.length;i++)bigb[i]=(i*2654435761)>>>13;for(let i=0;i<4;i++)files.push(['stg'+i+'bg.anm',mkAnm([{name:'data/bg/x'+i+'.png',w:1024,h:1024,fmt:1,data:1,sp:[]}])]);files.push(['noise.std',bigb]);
 const dat=B.buildPBG4(files.map(([name,d])=>({name,size:d.length,extra:0,z:B.lzss(d,8)})));fs.writeFileSync('th07.dat',dat);
 const said=[];const t2=Date.now();const r=B.applyEnglish({'th07.dat':dat},f.patches,x=>said.push(x),f.images);o.bake={ms:Date.now()-t2,mb:dat.length/1e6,arch:r.report.archives,missingText:r.report.missing,missingPics:r.report.imagesMissing,failed:r.report.imagesFailed,skipped:r.report.imagesSkipped,said};
 }console.log(JSON.stringify(out,null,1));console.log(log.join('\n'))})();
;(async()=>{const mem={get:async()=>null,put:async()=>{}};const s=await S.create({game:'th07',crc32:R.crc32,store:mem});const f=await R.load({fetchBytes:s.fetchBytes,game:'th07'});for(const px of [448,480,512,544,576,616,640]){const st=B.newStats();for(const [k,v] of Object.entries(f.patches))if(/msg/.test(k))for(const e of Object.values(v))if(e&&typeof e==='object')for(const [q,b] of Object.entries(e))if(b&&b.lines&&!/h1/.test(q))B.fitLines(b.lines,st,{pixels:px,fontHeight:28});console.log('WIDTH',px,'re-divided',st.linesFitted,'too wide',st.linesTooWide)}})();
