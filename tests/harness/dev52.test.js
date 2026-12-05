const {chromium,firefox}=require('playwright-core');const D=require('./dev52-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 // ---- image-viewer ----
 {const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'images/image-viewer.html');await pg.waitForFunction('window.__calc');
  const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.ivc.map(c=>({kind:c.kind,vals:c.vals})));
  D.ivc.forEach((c,i)=>ck('iv case '+i,got[i],c.exp));
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.ive.map(c=>({kind:c.kind,vals:c.vals})));
  D.ive.forEach((c,i)=>ck('iv err '+i,egot[i],c.errmsg));
  ck('iv wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
  for(const u of D.ui){
   await pg.setInputFiles('#f','/tmp/pw/src/'+u.file);
   await pg.waitForFunction('document.querySelector("dd[data-k=dims]")&&document.querySelector("dd[data-k=dims]").textContent.length>0');
  for(const k of Object.keys(u.exp))ck('iv ui '+u.file+' '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),u.exp[k]);
   ck('iv ui st',(await pg.textContent('#st')).trim(),'');
   // zoom: 200% doubles displayed width
   await pg.selectOption('#z','200');await pg.waitForTimeout(100);
   const nat=await pg.$eval('#im',e=>e.naturalWidth),cw=await pg.$eval('#im',e=>e.clientWidth);
   ck('iv zoom '+u.file,cw,nat*2);
   await pg.selectOption('#z','fit');await pg.waitForTimeout(100);
   ck('iv fit '+u.file,await pg.$eval('#im',e=>e.clientWidth<=e.parentElement.clientWidth+1),true);
  }
  await pg.setInputFiles('#f','/tmp/pw/src/fx_nonimage.txt').catch(()=>pg.setInputFiles('#f','/tmp/pw/src/t.txt'));
  await pg.waitForTimeout(300);
  ck('iv nonimage',(await pg.textContent('#st')).trim(),'That file is not an image, or it could not be decoded');
  ck('iv title',(await pg.title()).includes('AItools'),true);
  ck('iv overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('iv errors',errs,[]);await pg.close()}
 // ---- batch-rename ----
 {const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'files/batch-rename.html');await pg.waitForFunction('window.__calc');
  const got=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);if(r.error)return r;return{plan:r.plan,count:r.count,pairs:r.pairs}}),D.brc.map(c=>({kind:c.kind,vals:c.vals})));
  D.brc.forEach((c,i)=>ck('br case '+i,got[i],c.exp));
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.bre.map(c=>({kind:c.kind,vals:c.vals})));
  D.bre.forEach((c,i)=>ck('br err '+i,egot[i],c.errmsg));
  ck('br wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
  // UI with fixtures
  await pg.setInputFiles('#f',['/tmp/pw/src/t.txt','/tmp/pw/src/j.json','/tmp/pw/src/s.png']);
  const u=D.brui;
  for(const [k,v] of Object.entries(u.vals)){const sel='.f[name="'+k+'"]';if(await pg.$eval(sel,e=>e.tagName)==='SELECT')await pg.selectOption(sel,v);else await pg.fill(sel,v)}
  await pg.waitForTimeout(150);
  for(let i=0;i<u.pairs.length;i++){
   ck('br ui to '+i,await pg.$eval('dd[data-k="p'+i+'"] a',e=>e.textContent),u.pairs[i].to);
   ck('br ui row '+i,await pg.$eval('dd[data-k="p'+i+'"]',e=>e.textContent),u.pairs[i].to+' \u2190 '+u.pairs[i].from);
  }
  ck('br ui count',await pg.$eval('dd[data-k="count"]',e=>e.textContent),'3');
  ck('br ui st',(await pg.textContent('#st')).trim(),'');
  // UI error: blanking the name
  await pg.fill('.f[name="start"]','x');
  await pg.waitForTimeout(150);
  ck('br ui err',(await pg.textContent('#st')).trim(),'Start must be a whole number');
  ck('br title',(await pg.title()).includes('AItools'),true);
  ck('br overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('br errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
