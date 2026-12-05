const {chromium,firefox}=require('playwright-core');const D=require('./dev53-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 // ---- code-to-image ----
 {const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'dev/code-to-image.html');await pg.waitForFunction('window.__calc');
  const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.cic.map(c=>({kind:c.kind,vals:c.vals})));
  D.cic.forEach((c,i)=>ck('ci case '+i,got[i],c.exp));
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.cie.map(c=>({kind:c.kind,vals:c.vals})));
  D.cie.forEach((c,i)=>ck('ci err '+i,egot[i],c.errmsg));
  ck('ci wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
  // UI: fill case 0, check rendered + canvas
  const c0=D.cic[0];
  await pg.fill('.f[name="code"]',c0.vals.code);
  await pg.selectOption('.f[name="size"]',String(c0.vals.size));
  await pg.selectOption('.f[name="theme"]',c0.vals.theme);
  await pg.selectOption('.f[name="ln"]',c0.vals.ln);
  await pg.waitForTimeout(200);
  for(const k of ['lines','maxchars','width','height'])ck('ci ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),String(c0.exp[k]));
  ck('ci ui st',(await pg.textContent('#st')).trim(),'');
  ck('ci canvas wh',await pg.evaluate(()=>{const c=document.getElementById('cv');return[c.width,c.height]}),[c0.exp.width,c0.exp.height]);
  const bg=c0.vals.theme==='dark'?[30,36,48]:[245,245,245];
  const px=await pg.evaluate(BG=>{const g=document.getElementById('cv').getContext('2d');const c=g.canvas;
   const at=(x,y)=>Array.from(g.getImageData(x,y,1,1).data.slice(0,3));
   let nonbg=0;for(let y=0;y<c.height;y+=3)for(let x=0;x<c.width;x+=3){const p=at(x,y);if(Math.abs(p[0]-BG[0])+Math.abs(p[1]-BG[1])+Math.abs(p[2]-BG[2])>9)nonbg++}
   return{corner:at(2,2),nonbg,w:c.width,h:c.height}},bg);
  ck('ci corner',px.corner,bg);ck('ci text-pixels',px.nonbg>20,true);
  const dl=await pg.$eval('#dl',e=>e.href);
  ck('ci dl-png',dl.startsWith('data:image/png'),true);ck('ci dl-size',dl.length>200,true);
  // UI error: blank code
  await pg.fill('.f[name="code"]','   ');await pg.waitForTimeout(150);
  ck('ci ui err',(await pg.textContent('#st')).trim(),'Paste some code first');
  ck('ci ui err-hidden',await pg.$eval('#vw',e=>e.style.display),'none');
  ck('ci title',(await pg.title()).includes('AItools'),true);
  ck('ci overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('ci errors',errs,[]);await pg.close()}
 // ---- folder-inspector ----
 {const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'files/folder-inspector.html');await pg.waitForFunction('window.__calc');
  const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.fic.map(c=>({kind:c.kind,vals:c.vals})));
  D.fic.forEach((c,i)=>ck('fi case '+i,got[i],c.exp));
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.fie.map(c=>({kind:c.kind,vals:c.vals})));
  D.fie.forEach((c,i)=>ck('fi err '+i,egot[i],c.errmsg));
  ck('fi wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
  if(name!=='mobile'){
   await pg.setInputFiles('#f','/tmp/pw/src/fld1');
   await pg.waitForFunction('document.querySelector("dd[data-k=count]")',{timeout:10000});
   for(const k of Object.keys(D.fiui.exp))ck('fi ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),String(D.fiui.exp[k]));
  }else{ck('fi ui mobile-skip',true,true)}
  ck('fi ui st',(await pg.textContent('#st')).trim(),'');
  ck('fi title',(await pg.title()).includes('AItools'),true);
  ck('fi overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('fi errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
