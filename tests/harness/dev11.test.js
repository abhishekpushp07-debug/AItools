const {chromium,firefox}=require('playwright-core');const D=require('./dev11-cases.json'),C=D.tx,CA=D.ca,P=require('./dev11-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const PAGE=Object.fromEntries(P.filter(p=>p[0]==='tx').map(p=>[p[2],p[1]]));const close=(a,b)=>typeof b==='number'?(typeof a==='number'&&Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(b))):a===b;
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [kind,slug] of Object.entries(PAGE)){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__enc');
  ck(slug+' kind',await pg.evaluate(()=>window.__enc.kind),kind);
  const cs=C.filter(c=>c[0]===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>{try{return window.__enc.convert(c[1],c[2])}catch(e){return null}}),cs);
  cs.forEach((c,i)=>{if(c[3]==='INVALID')ck(slug+' inv '+JSON.stringify(c[1]),String(r[i]).startsWith('Invalid JSON'),true);else ck(slug+' '+JSON.stringify(c[1]).slice(0,80)+JSON.stringify(c[2]),r[i],c[3])});
  for(const c of cs.slice(0,20)){
   await pg.fill('#in',c[1]);await pg.evaluate(()=>document.querySelectorAll('.opt').forEach(e=>{if(e.type==='checkbox')e.checked=false;else if(e.tagName==='INPUT')e.value='';else e.selectedIndex=0}));
   for(const [k,v] of Object.entries(c[2])){const sel=`.opt[name=${k}]`;if(typeof v==='boolean')await pg.setChecked(sel,v);else if((await pg.$eval(sel,e=>e.tagName))==='INPUT')await pg.fill(sel,v);else await pg.selectOption(sel,v)}
   await pg.evaluate(()=>document.getElementById('in').dispatchEvent(new Event('input')));const out=await pg.inputValue('#out'),st=await pg.textContent('#st');
   if(c[3]==='INVALID'||kind==='jvalid'){ck(slug+' dom valid',out.startsWith(c[3]==='INVALID'?'Invalid':'Valid'),true)}else if(c[3]===null){ck(slug+' dom err',out===''&&st.startsWith('Error'),true)}else ck(slug+' dom '+JSON.stringify(c[1]),out,c[3])}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}

 for(const p of P.filter(p=>p[0]==='ca')){const [,slug,kind,names]=p;
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__calc');
  ck(slug+' kind',await pg.evaluate(()=>window.__calc.kind),kind);
  const cs=CA.filter(c=>c[0]===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>window.__calc.compute(c[0],c[1])),cs);
  cs.forEach((c,i)=>{n++;const got=r[i],exp=c[2];if(exp==='ERR'){if(!(got&&got.error)){f++;if(f<12)console.log('FAIL',slug,'expected error',JSON.stringify(c[1]),JSON.stringify(got))}return}
   for(const k of Object.keys(exp)){if(!close(got[k],exp[k])){f++;if(f<12)console.log('FAIL',slug,k,JSON.stringify(c[1]),got[k],exp[k]);return}}});
  for(const c of cs.slice(0,12).concat(cs.slice(-3))){
   let skip=false;for(const k of names){const sel=`.f[name=${k}]`;const tag=await pg.$eval(sel,e=>e.tagName);if(tag==='SELECT'){const ok=await pg.$eval(sel,(e,v)=>[...e.options].some(o=>o.value===v),c[1][k]);if(!ok){skip=true;continue}await pg.selectOption(sel,c[1][k])}else await pg.fill(sel,c[1][k])}
   if(skip)continue;
   await pg.evaluate(()=>document.querySelector('.f').dispatchEvent(new Event('input',{bubbles:true})));const exp=c[2];
   if(exp==='ERR'){ck(slug+' dom err',(await pg.textContent('#st')).length>0&&(await pg.$$('#res dd')).length===0,true)}
   else for(const k of Object.keys(exp)){if(!await pg.$(`#res dd[data-k=${k}]`))continue;const t=await pg.textContent(`#res dd[data-k=${k}]`);
     if(exp[k]===null)ck(slug+' dom '+k,t,'n/a');else if(typeof exp[k]==='number')ck(slug+' dom '+k+JSON.stringify(c[1]),close(parseFloat(t),exp[k]),true);else ck(slug+' dom '+k,t,exp[k].replace(/\r\n?/g,'\n'))}}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
