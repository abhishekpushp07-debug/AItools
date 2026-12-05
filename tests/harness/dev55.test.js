const {chromium,firefox}=require('playwright-core');const D=require('./dev55-cases.json');
const {writeFileSync}=require('fs');const {execFileSync}=require('child_process');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'media/gif-maker.html');await pg.waitForFunction('window.__calc&&window.__gif');
 const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.cases.map(c=>({kind:c.kind,vals:c.vals})));
 D.cases.forEach((c,i)=>ck('case '+i,got[i],c.exp));
 const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.errs.map(c=>({kind:c.kind,vals:c.vals})));
 D.errs.forEach((c,i)=>ck('err '+i,egot[i],c.errmsg));
 ck('wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
 // encode cases: encode in page, decode with PIL (independent oracle)
 for(let i=0;i<D.enc.length;i++){
  const bytes=await pg.evaluate(c=>window.__gif.encode(c.frames.map(f=>new Uint8Array(f)),c.w,c.h,c.dcs,c.loop),D.enc[i]);
  writeFileSync('/tmp/gifcase.bin',Buffer.from(bytes));
  const res=JSON.parse(execFileSync('python3',['/tmp/pw/dev55_gifcheck.py','/tmp/gifcase.bin','/tmp/pw/dev55-cases.json',String(i)]).toString());
  ck('enc '+i+' ok',res.ok,true);
  ck('enc '+i+' meta',[res.nfr,res.size],[D.enc[i].frames.length,[D.enc[i].w,D.enc[i].h]]);
  ck('enc '+i+' dur',res.dur0,D.enc[i].dcs*10);
 }
 // UI: upload two same-size fixtures, check plan + GIF blob decodes
 await pg.setInputFiles('#f',['/tmp/pw/src/cap_bg.png','/tmp/pw/src/cap_bg.png']);
 await pg.fill('.f[name="delay"]','500');
 await pg.waitForFunction('document.querySelector("dd[data-k=frames]")',{timeout:15000});
 ck('ui frames',await pg.$eval('dd[data-k="frames"]',e=>e.textContent),'2');
 ck('ui dims',await pg.$eval('dd[data-k="dims"]',e=>e.textContent),'200 \u00d7 120');
 ck('ui delay',await pg.$eval('dd[data-k="delay"]',e=>e.textContent),'50');
 ck('ui loop',await pg.$eval('dd[data-k="loop"]',e=>e.textContent),'Forever');
 ck('ui st',(await pg.textContent('#st')).trim(),'');
 const href=await pg.$eval('#dl',e=>e.href);
 ck('ui dl-blob',href.startsWith('blob:'),true);
 // browser-decode the produced GIF via blob URL fetch
 const dec=await pg.evaluate(async u=>{const r=await fetch(u);const b=await r.blob();const i=new Image();
  await new Promise((res,rej)=>{i.onload=res;i.onerror=rej;i.src=URL.createObjectURL(b)});
  const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;c.getContext('2d').drawImage(i,0,0);
  const d=c.getContext('2d').getImageData(2,2,1,1).data;return[i.naturalWidth,i.naturalHeight,Array.from(d.slice(0,3))]},href);
 ck('ui gif-dims',[dec[0],dec[1]],[200,120]);
 ck('ui gif-px',dec[2],[204,204,204]);
 // UI error: mixed sizes
 await pg.setInputFiles('#f',['/tmp/pw/src/cap_bg.png','/tmp/pw/src/s.png']);
 await pg.waitForTimeout(400);
 ck('ui mixed',(await pg.textContent('#st')).trim(),'All frames must be the same size');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
