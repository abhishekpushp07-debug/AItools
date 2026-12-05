const {chromium,firefox}=require('playwright-core');const D=require('./dev56-cases.json');
const {readFileSync}=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const ERRS=[['src/t.txt','That file is not a GIF'],['src/s.png','That file is not a GIF'],
 ['trunc20','No frames found in GIF'],['trunc-mid','Bad GIF (truncated image data)']];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'media/gif-frames.html');await pg.waitForFunction('window.__gf');
 // decode cases: full-file decode vs PIL oracle (independent), exact RGBA + delays + loop + dims
 for(const c of D.files){
  const bytes=Array.from(readFileSync('/tmp/pw/'+c.file.replace(/^/, 'src/')));
  const g=await pg.evaluate(bb=>window.__gf.decode(new Uint8Array(bb)),bytes);
  ck(c.file+' dims',[g.w,g.h],[c.w,c.h]);
  ck(c.file+' nfr',g.frames.length,c.frames.length);
  ck(c.file+' loop',g.loop===null?null:g.loop,c.loop===null?null:c.loop);
  ck(c.file+' delays',g.delays,c.delays.map(x=>x||0));
  ck(c.file+' disps',g.disps.slice(0,-1),c.disps.slice(0,-1));
  for(let fr=0;fr<c.frames.length;fr++){
   let badd=0;const got=g.frames[fr],exp=c.frames[fr].flat();
   for(let i=0;i<exp.length;i++)if(got[i]!==exp[i])badd++;
   ck(c.file+' f'+fr+' pixels',badd,0)}
 }
 // error cases
 for(const [src,msg] of ERRS){
  let bytes;
  if(src==='trunc20')bytes=Array.from(readFileSync('/tmp/pw/src/g_solid.gif').slice(0,20));
  else if(src==='trunc-mid'){const g=readFileSync('/tmp/pw/src/g_solid.gif');bytes=Array.from(g.slice(0,g.length-15))}
  else bytes=Array.from(readFileSync('/tmp/pw/'+src));
  const r=await pg.evaluate(bb=>window.__gf.decode(new Uint8Array(bb)),bytes);
  ck('err '+src,r.error||'NOERR',msg)}
 // UI: upload solid gif
 await pg.setInputFiles('#f','/tmp/pw/src/g_solid.gif');
 await pg.waitForFunction('document.querySelector("dd[data-k=frames]")',{timeout:15000});
 ck('ui frames',await pg.$eval('dd[data-k="frames"]',e=>e.textContent),'3');
 ck('ui dims',await pg.$eval('dd[data-k="dims"]',e=>e.textContent),'16 \u00d7 12');
 ck('ui loop',await pg.$eval('dd[data-k="loop"]',e=>e.textContent),'Forever');
 ck('ui total',await pg.$eval('dd[data-k="total"]',e=>e.textContent),'350 ms');
 ck('ui st',(await pg.textContent('#st')).trim(),'');
 ck('ui cards',await pg.$$eval('#frames .card',e=>e.length),3);
 ck('ui dl',await pg.$eval('#frames .card a',e=>e.href.startsWith('data:image/png')),true);
 // UI error: non-GIF upload
 await pg.setInputFiles('#f','/tmp/pw/src/t.txt');
 await pg.waitForTimeout(300);
 ck('ui err',(await pg.textContent('#st')).trim(),'That file is not a GIF');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
