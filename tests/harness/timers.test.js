const {chromium,firefox}=require('playwright-core');const fs=require('fs');const D=require('./timers-cases.json'),CA=D.ca,P=require('./timers-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]].filter(x=>!process.env.ENG||process.env.ENG.split(',').includes(x[0]))){
 const b=await L();const ctx=await b.newContext(o);
 for(const p of P.filter(p=>p[0]==='ca')){const [,slug,kind,names]=p;
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__calc');ck(slug+' kind',await pg.evaluate(()=>window.__calc.kind),kind);
  const cs=CA.filter(c=>c[0]===kind);const r=await pg.evaluate(cs=>cs.map(c=>window.__calc.compute(c[0],c[1])),cs);
  cs.forEach((c,i)=>{n++;const got=r[i],exp=c[2];if(exp==='ERR'){if(!(got&&got.error)){f++;if(f<12)console.log('FAIL',slug,'expected error',JSON.stringify(c[1]),JSON.stringify(got))}return}
   for(const k of Object.keys(exp)){if(got[k]!==exp[k]){f++;if(f<12)console.log('FAIL',slug,k,JSON.stringify(c[1]),got[k],exp[k]);return}}});
  for(const c of cs.filter(c=>c[2]!=='ERR').slice(0,6).concat(cs.filter(c=>c[2]==='ERR').slice(0,3))){
   for(const k of names){const sel=`.f[name=${k}]`;await pg.fill(sel,c[1][k])}
   await pg.evaluate(()=>document.querySelector('.f').dispatchEvent(new Event('input',{bubbles:true})));
   if(c[2]==='ERR')ck(slug+' dom err',(await pg.textContent('#st')).length>0&&(await pg.$$('#res dd')).length===0,true);
   else for(const k of Object.keys(c[2]))ck(slug+' dom '+k,await pg.textContent(`#res dd[data-k=${k}]`),String(c[2][k]))}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 for(const p of P.filter(p=>p[0]==='st')){const [,slug,kind,names]=p;
  const pg0=await ctx.newPage();const errs=[];pg0.on('pageerror',e=>errs.push(e.message));
  for(const sc of D.scripts.filter(s=>s.kind===kind).slice(0,+(process.env.SCR||999))){
   const pg=await ctx.newPage();pg.on('pageerror',e=>errs.push(e.message));const T0=1700000000000;await pg.clock.install({time:T0});await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__clk');await pg.clock.pauseAt(T0+5000);
   for(const [k,v] of Object.entries(sc.set))await pg.fill(`.p[name=${k}]`,String(v));
   let i=0;for(const [act,ms] of sc.steps){
    if(act==='start')await pg.click('#start');else if(act==='lap')await pg.click('#lap');else if(act==='reset')await pg.click('#reset');
    if(ms>0)await pg.clock.runFor(ms);await pg.evaluate(()=>window.__clk.render());
    const ex=sc.exp[i++];const got={};for(const k of Object.keys(ex)){if(k==='laps')got.laps=await pg.$$eval('#laps li',e=>e.map(x=>x.textContent));else if(k==='start')got.start=await pg.textContent('#start');else if(k==='disp')got.disp=await pg.textContent('#disp');else got[k]=await pg.textContent('#'+k)}
    ck(slug+' '+JSON.stringify(sc.set)+' step '+i+' '+act,got,ex)}
   await pg.close()}
  ck(slug+' title',(await pg0.goto(BASE+slug+'.html'),(await pg0.title()).includes('AItools')),true);ck(slug+' overflow',await pg0.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg0.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
