const {chromium,firefox}=require('playwright-core');const D=require('./dev49-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,160),JSON.stringify(b).slice(0,160))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const slug of ['expense-report','packing-slip']){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'business/'+slug+'.html');await pg.waitForFunction('window.__calc');
  const kind=slug==='expense-report'?'expense':'packing';
  const sub=D.cases.map((c,i)=>[i,c]).filter(([i,c])=>c.kind===kind);
  const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),sub.map(([i,c])=>c));
  sub.forEach(([i,c],j)=>ck('case '+i,got[j],c.exp));
  const esub=D.errs.map((c,i)=>[i,c]).filter(([i,c])=>c.kind===kind);
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),esub.map(([i,c])=>c));
  esub.forEach(([i,c],j)=>ck('err '+i,egot[j],c.errmsg));
  // UI: fill a case, check rendered dl
  const c0=sub[0][1];
  for(const [k,v] of Object.entries(c0.vals)){const sel='.f[name="'+k+'"]';if(await pg.$eval(sel,e=>e.tagName)==='SELECT')await pg.selectOption(sel,v);else await pg.fill(sel,v)}
  await pg.waitForTimeout(150);
  for(const k of Object.keys(c0.exp))ck('ui '+slug+' '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),String(c0.exp[k]));
  ck('ui '+slug+' st',(await pg.textContent('#st')).trim(),'');
  const e0=esub[0][1];
  await pg.fill('.f[name="'+(kind==='expense'?'exp':'items')+'"]',e0.vals[kind==='expense'?'exp':'items']);
  await pg.waitForTimeout(150);
  ck('ui '+slug+' err',(await pg.textContent('#st')).trim(),e0.errmsg);
  ck('title '+slug,(await pg.title()).includes('AItools'),true);
  ck('overflow '+slug,await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('errors '+slug,errs,[]);await pg.close();
 }
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
