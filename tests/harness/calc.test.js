const {chromium,firefox}=require('playwright-core');const C=require('./calc-cases.json');const P=require('./calc-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const close=(a,b,t)=>typeof b==='number'?(typeof a==='number'&&Math.abs(a-b)<=t*Math.max(1,Math.abs(b))):a===b;
function cmp(m,got,exp,t){n++;if(exp==='ERR'){if(!(got&&got.error)){f++;if(f<12)console.log('FAIL',m,'expected error',JSON.stringify(got))}return}
 for(const k of Object.keys(exp)){if(!close(got[k],exp[k],t)){f++;if(f<12)console.log('FAIL',m,k,got[k],exp[k]);return}}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [slug,kind,names] of P){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'util/'+slug+'.html');await pg.waitForFunction('window.__calc');
  ck(slug+' kind',await pg.evaluate(()=>window.__calc.kind),kind);
  const cs=C.filter(c=>c[0]===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>window.__calc.compute(c[0],c[1])),cs);
  cs.forEach((c,i)=>cmp(slug+' '+JSON.stringify(c[1]),r[i],c[2],1e-9));
  for(const c of cs.slice(0,12).concat(cs.slice(-3))){
   for(const k of names){await pg.fill?0:0;const sel=`.f[name=${k}]`;const tag=await pg.$eval(sel,e=>e.tagName);if(tag==='SELECT')await pg.selectOption(sel,c[1][k]);else await pg.fill(sel,c[1][k])}
   await pg.evaluate(()=>document.querySelector('.f').dispatchEvent(new Event('input',{bubbles:true})));
   const exp=c[2];
   if(exp==='ERR'){ck(slug+' dom err',(await pg.textContent('#st')).length>0&&(await pg.$$('#res dd')).length===0,true)}
   else for(const k of Object.keys(exp)){const t=await pg.textContent(`#res dd[data-k=${k}]`);
     if(exp[k]===null)ck(slug+' dom '+k,t,'n/a');else if(typeof exp[k]==='number')ck(slug+' dom '+k+' '+JSON.stringify(c[1]),close(parseFloat(t),exp[k],1e-9),true);else ck(slug+' dom '+k,t,exp[k])}}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
