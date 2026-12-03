const {chromium,firefox,devices}=require('playwright-core');
const cases=require('./ts-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const URL=BASE+'util/timestamp-converter.html';
let fails=0,checks=0;
function ck(n,a,b){checks++;if(String(a)!==String(b)){fails++;if(fails<15)console.log('FAIL',n,'got',a,'exp',b)}}
(async()=>{
 const engines=[['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],
  ['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true,isMobile:true}],
  ['firefox',()=>firefox.launch(),{}]];
 for(const [name,launch,ctxo] of engines){
  const f0=fails,c0=checks;const b=await launch();const ctx=await b.newContext(ctxo);const pg=await ctx.newPage();
  const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(URL);await pg.waitForFunction('window.__ts');
  const r=await pg.evaluate(({cases,walls,units,iso})=>{
   const T=window.__ts,out={c:[],w:[],u:[],i:[]};
   for(const c of cases){const d=T.describe(c.ms,c.tz);out.c.push([d.local,d.doy,d.week,d.weekday,d.iso])}
   for(const w of walls){const p=T.parse(w.s,w.tz);out.w.push(p&&p.ms)}
   for(const u of units){const p=T.parse(u.s,'UTC');out.u.push(p&&p.ms)}
   for(const i of iso){const p=T.parse(i.s,i.tz||'UTC');out.i.push(p&&p.ms)}
   return out},cases);
  cases.cases.forEach((c,i)=>{const g=r.c[i];ck('local '+c.ms+c.tz,g[0],c.local);ck('doy',g[1],c.doy);ck('week '+c.ms+c.tz,g[2],c.week);ck('wd',g[3],c.wd);ck('iso',g[4],c.iso)});
  cases.walls.forEach((w,i)=>ck('wall '+w.s+w.tz,r.w[i],w.ms));
  cases.units.forEach((u,i)=>ck('unit '+u.s,r.u[i],u.ms));
  cases.iso.forEach((u,i)=>ck('iso '+u.s,u.bad?r.i[i]:r.i[i],u.bad?null:u.ms));
  // UI
  await pg.selectOption('#tz','Asia/Kolkata');await pg.fill('#in','1700000000');
  const txt=await pg.innerText('#out');ck('ui local',/2023-11-15 03:43:20\.000 \+05:30/.test(txt),true);ck('ui unit',/seconds/.test(await pg.innerText('#st')),true);
  await pg.fill('#in','1700000000123');ck('ui ms',/milliseconds/.test(await pg.innerText('#st')),true);
  await pg.fill('#in','garbage');ck('ui bad',/Could not/.test(await pg.innerText('#st')),true);
  await pg.click('#now');ck('now filled',/^\d{13}$/.test(await pg.inputValue('#in')),true);
  ck('no page errors',errs.length,0);
  const ov=await pg.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1);ck('no h-scroll',ov,true);
  console.log(name,'checks',checks-c0,'fails',fails-f0);await b.close()}
 console.log('TOTAL',checks,'fails',fails);process.exit(fails?1:0)})();
