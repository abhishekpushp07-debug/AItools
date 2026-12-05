// dev75: description translation. Args: BASE STEP BROWSER
const {chromium,firefox}=require('playwright');const fs=require('fs');
const BASE=process.argv[2]||'http://localhost:8077/',STEP=+process.argv[3]||3,BR=process.argv[4]||'chromium';
const C=JSON.parse(fs.readFileSync('/tmp/pw/dev75-cases.json','utf8'));const L=['hi','es','fr','de','pt','ar'];
let ok=0,bad=[];const ck=(c,m)=>{if(c)ok++;else{bad.push(m);if(bad.length<15)console.log('FAIL',m)}};
(async()=>{const b=await (BR==='firefox'?firefox:chromium).launch();const keys=Object.keys(C);
// en no-op
{const ctx=await b.newContext();const p=await ctx.newPage();await p.addInitScript(()=>localStorage.setItem('aitools.lang','"en"'));
 for(let i=0;i<keys.length;i+=STEP*2){const k=keys[i],c=C[k];await p.goto(BASE+k);await p.waitForTimeout(150);
  const r=await p.evaluate(()=>[document.querySelector('p.mu')&&document.querySelector('p.mu').textContent,document.querySelector('meta[name=description]').content,!!window.I18N_DESC]);
  ck(r[0]===null||r[0].trim()===c.mu0.trim()||r[0].startsWith(c.mu0.trim()),'en mu '+k);ck(r[1]===c.meta,'en meta '+k);ck(r[2]===false,'en loaded desc '+k)}
 await ctx.close()}
for(const lg of L){const ctx=await b.newContext();const p=await ctx.newPage();await p.addInitScript(l=>localStorage.setItem('aitools.lang',JSON.stringify(l)),lg);
 for(let i=0;i<keys.length;i+=STEP){const k=keys[i],c=C[k],T=c.tr[lg];await p.goto(BASE+k);await p.waitForFunction(()=>document.documentElement.lang&&document.documentElement.lang!=='en',null,{timeout:8000}).catch(()=>{});await p.waitForTimeout(120);
  const r=await p.evaluate(()=>{const m=document.querySelector('p.mu');return [m&&m.firstChild&&m.firstChild.nodeValue,document.querySelector('meta[name=description]').content]});
  if(c.muStarts)ck(r[0]&&r[0].startsWith(T),`${lg} mu ${k}`);else ck(r[0]===null||!r[0]||!r[0].includes(c.en),`${lg} mu-unrelated ${k}`);
  if(c.metaStarts)ck(r[1].startsWith(T),`${lg} meta ${k}`)}
 // index cards, all tools
 await p.goto(BASE+'index.html');await p.waitForTimeout(900);
 const cards=await p.evaluate(()=>[...document.querySelectorAll('#grid .card')].map(c=>[c.getAttribute('href'),c.querySelectorAll('small')[1]&&c.querySelectorAll('small')[1].textContent]));
 ck(cards.length>=567,`${lg} cards ${cards.length}`);
 const map={};cards.forEach(x=>map[x[0]]=x[1]);
 for(const k of keys)ck(map[k]===C[k].tr[lg],`${lg} card ${k}`);
 // search contract unchanged: translated description words must NOT widen results (names-only, as before)
 const k0=keys[0];const w=C[k0].tr[lg].split(/\s+/).filter(x=>x.length>3)[3]||'';
 await p.fill('#q',w+' zzqx');await p.waitForTimeout(60);
 const n0=await p.evaluate(()=>document.querySelectorAll('#grid .card').length);ck(n0===0,`${lg} search junk ${n0}`)
 await ctx.close()}
await b.close();console.log(BR,BASE,'STEP',STEP,'checks',ok,'fails',bad.length);process.exit(bad.length?1:0)})()
