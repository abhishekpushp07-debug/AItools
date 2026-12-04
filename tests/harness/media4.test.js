const {chromium,firefox}=require('playwright-core');const fs=require('fs');const D=require('./media4-cases.json'),P=require('./media4-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<14)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const near=(a,b,t)=>a.every((x,i)=>Math.abs(x-b[i])<=t);const TOL=30;
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [,slug,kind,names] of P){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__vid');ck(slug+' kind',await pg.evaluate(()=>window.__vid.kind),kind);
  const run=(c,p)=>pg.evaluate(async([k,i,p])=>{try{return await window.__vid.run(k,i,p)}catch(e){return {__err:e.message}}},[kind,c.in,p]);
  if(kind==='info'){for(const c of D.info){const r=await run(c,{});ck(slug+' dur '+c.f,Math.abs(r.duration-c.exp.duration)<0.05,true);for(const k of ['width','height','aspect'])ck(slug+' '+k+c.f,r[k],c.exp[k]);ck(slug+' size',r.size,c.size)}
   const r=await pg.evaluate(async b=>{try{return await window.__vid.run('info',b,{})}catch(e){return {__err:e.message}}},D.bad);ck(slug+' bad file',!!r.__err,true)
   fs.writeFileSync('/tmp/m4a.webm',Buffer.from(D.info[0].in,'base64'));await pg.setInputFiles('#file','/tmp/m4a.webm');await pg.evaluate(()=>window.__vid.last=0);await pg.click('#go');await pg.waitForFunction(()=>window.__vid.last>0);const t=await pg.textContent('#res');ck(slug+' dom',t.includes('320 px')&&t.includes('16:9')&&t.includes('6.0'),true)}
  if(kind==='frames'){for(const c of D.frames){const r=await run(c,{times:c.times});if(c.exp===null){ck(slug+' err '+c.times.slice(0,20),!!r.__err,true);continue}
    ck(slug+' count',r.length,c.exp.length);if(r.length!==c.exp.length)continue;r.forEach((x,i)=>{const e=c.exp[i];ck(slug+' t',x.t,e.t);ck(slug+' wh '+c.f,[x.w,x.h],[e.w,e.h]);ck(slug+' rgb '+c.f+' @'+e.t+' '+x.rgb+' vs '+e.rgb,near(x.rgb,e.rgb,TOL),true);ck(slug+' png',[x.png.sig,x.png.w,x.png.h,x.png.len>50],[true,e.w,e.h,true])})}
   fs.writeFileSync('/tmp/m4b.webm',Buffer.from(D.info[1].in,'base64'));await pg.setInputFiles('#file','/tmp/m4b.webm');await pg.fill('.p[name=times]','0.1,1.1');await pg.evaluate(()=>window.__vid.last=0);await pg.click('#go');await pg.waitForFunction(()=>window.__vid.last>0);
   ck(slug+' dom imgs',await pg.$$eval('#res img',e=>e.length),2);ck(slug+' dom links',await pg.$$eval('#res a.dl',e=>e.map(a=>a.download)),['frame-0_1s.png','frame-1_1s.png']);
   const sz=await pg.$$eval('#res a.dl',async a=>{const o=[];for(const x of a){const b=await (await fetch(x.href)).arrayBuffer();o.push(b.byteLength>50)}return o});ck(slug+' dl bytes',sz,[true,true]);
   await pg.fill('.p[name=times]','99');await pg.evaluate(()=>window.__vid.last=0);await pg.click('#go');await pg.waitForFunction(()=>/^Error/.test(document.getElementById('st').textContent));ck(slug+' dom err',await pg.$$eval('#res img',e=>e.length),0)}
  if(kind==='thumbs'){for(const c of D.thumbs){const r=await run(c,c.p);if(c.exp===null){ck(slug+' err '+JSON.stringify(c.p),!!r.__err,true);continue}const e=c.exp;
    ck(slug+' dims '+c.f+JSON.stringify(c.p),[r.w,r.h,r.rows,r.cols,r.count],[e.w,e.h,e.rows,e.cols,e.count]);ck(slug+' png',[r.png.sig,r.png.w,r.png.h],[true,e.w,e.h]);
    e.cells.forEach((x,i)=>{if(x)ck(slug+' cell '+c.f+JSON.stringify(c.p)+' #'+i+' '+r.cells[i]+' vs '+x,near(r.cells[i],x,TOL),true)});ck(slug+' times',r.times.every((t,i)=>Math.abs(t-e.times[i])<1e-6),true)}
   fs.writeFileSync('/tmp/m4a.webm',Buffer.from(D.thumbs[0].in,'base64'));await pg.setInputFiles('#file','/tmp/m4a.webm');await pg.evaluate(()=>window.__vid.last=0);await pg.click('#go');await pg.waitForFunction(()=>window.__vid.last>0);ck(slug+' dom',[await pg.$$eval('#res img',e=>e.length),await pg.$$eval('#res a.dl',e=>e[0].download),await pg.textContent('#st')],[1,'contact-sheet.png','6 thumbnails, 480 x 180 px'])}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
