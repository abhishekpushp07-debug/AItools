const {chromium,firefox}=require('playwright-core');const D=require('./dev28-cases.json');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const slug of ['exif-viewer','exif-remover']){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'images/'+slug+'.html');await pg.waitForFunction('window.__exif');
  const r=await pg.evaluate(C=>C.cases.map(c=>{const u=Uint8Array.from(c.bytes);return{p:window.__exif.parse(u),s:Array.from(window.__exif.strip(u))}}),D);
  D.cases.forEach((c,i)=>{ck(slug+' tags '+c.file,r[i].p.tags,c.tags);ck(slug+' found',r[i].p.found,true);ck(slug+' strip '+c.file,r[i].s,c.stripped)});
  const e=await pg.evaluate(C=>{const u=Uint8Array.from(C.noexif);const o=[];try{window.__exif.parse(new Uint8Array([1,2,3,4,5]))}catch(e){o.push(e.message)}return{found:window.__exif.parse(u).found,same:Array.from(window.__exif.strip(u)).join()===C.noexif.join(),bad:o}},D);
  ck(slug+' noexif found',e.found,false);ck(slug+' noexif strip',e.same,true);ck(slug+' non-jpeg',e.bad,['This is not a JPEG file']);
  const c=D.cases[0];
  if(slug==='exif-viewer'){await pg.setInputFiles('#f',c.file);await pg.waitForFunction("/tags found/.test(document.getElementById('st').textContent)");
   const rows=await pg.$$eval('#res tr',t=>t.map(r=>[r.children[0].textContent,r.children[1].textContent]));ck('viewer ui rows',rows,Object.entries(c.tags));
   await pg.setInputFiles('#f','/tmp/pw/src/noexif.jpg');await pg.waitForFunction("/No EXIF/.test(document.getElementById('st').textContent)");
   await pg.setInputFiles('#f','/tmp/pw/src/plain.png');await pg.waitForFunction("/^Error/.test(document.getElementById('st').textContent)")}
  else{await pg.setInputFiles('#f',c.file);await pg.waitForFunction("/Removed/.test(document.getElementById('st').textContent)");
   const out=await pg.evaluate(async()=>{const a=document.getElementById('dl');const bb=new Uint8Array(await (await fetch(a.href)).arrayBuffer());return{b:Array.from(bb),name:a.download}});
   ck('remover ui bytes',out.b,c.stripped);ck('remover name',out.name.endsWith('-clean.jpg'),true);
   await pg.setInputFiles('#f','/tmp/pw/src/noexif.jpg');await pg.waitForFunction("/unchanged/.test(document.getElementById('st').textContent)");
   await pg.setInputFiles('#f','/tmp/pw/src/plain.png');await pg.waitForFunction("/^Error/.test(document.getElementById('st').textContent)")}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
