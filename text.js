const fs=require('fs');let src=fs.readFileSync('site/thcrap-bake.js','utf8').replace('applyEnglish, toGameText,','applyEnglish, toGameText, fitLines, linePixels,');fs.writeFileSync('b.js',src);const B=require('./b.js');
const dirs={now:'now',old:'site/thcrap/repos/thpatch/lang_en/th06'};
for(const[w,d]of Object.entries(dirs)){let boxes=0,re=0,wide=[],odd=[],left=[],n3=0,end=0,endmax=0;
 for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.jdiff'))){const walk=(n,p)=>{for(const[k,v]of Object.entries(n)){if(v&&v.lines){const L=v.lines.filter(x=>typeof x==='string');const st=B.newStats();const g=L.map(l=>B.toGameText(l,st));
  if(st.replacedChars)odd.push(f+p+k+' '+JSON.stringify(g));if(g.some(t=>/[<>$]/.test(t)))left.push(f+p+k+' '+JSON.stringify(g));
  if(f.startsWith('msg')){boxes++;if(/_h1/.test(k))continue;if(L.length>2)n3++;const s=B.newStats();const r=B.fitLines(v.lines,s);if(s.linesFitted)re++;const px=r.map(t=>B.linePixels(B.toGameText(t,B.newStats())));if(Math.max(...px)>512)wide.push(f+p+k+' '+px+' '+JSON.stringify(r.map(t=>B.toGameText(t,B.newStats()))))}
  else{end++;for(const t of g)endmax=Math.max(endmax,B.linePixels(t))}
 }else if(v&&typeof v==='object')walk(v,p+k+'/')}};walk(JSON.parse(fs.readFileSync(d+'/'+f,'utf8').replace(/^\ufeff/,'')),' ')}
 console.log('##',w,{boxes,redivided:re,threeLines:n3,endBoxes:end,endWidest:endmax});console.log('too wide',wide.length,wide.join('\n'));console.log('odd',odd.join('\n'));console.log('markup left',left.length,left.slice(0,6).join('\n'));}
