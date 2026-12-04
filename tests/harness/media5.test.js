const {chromium,firefox}=require('playwright-core');const fs=require('fs');const D=require('./media5-cases.json'),P=require('./media5-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0,exact=0,tot=0,maxd=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<14)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
function cmp(m,got,exp){const a=Buffer.from(got,'base64'),b=Buffer.from(exp,'base64');ck(m+' hdr',a.subarray(0,44).toString('hex'),b.subarray(0,44).toString('hex'));ck(m+' len',a.length,b.length);if(a.length!==b.length)return;
 let bad=0,mx=0,ex=0;for(let i=44;i<a.length;i+=2){const d=Math.abs(a.readInt16LE(i)-b.readInt16LE(i));if(d===0)ex++;if(d>1)bad++;if(d>mx)mx=d}exact+=ex;tot+=(a.length-44)/2;maxd=Math.max(maxd,mx);ck(m+' samples within 1 LSB (max diff '+mx+')',bad,0)}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [,slug,kind,names] of P){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__synth');ck(slug+' kind',await pg.evaluate(()=>window.__synth.kind),kind);
  const cs=D.cases.filter(c=>c.kind===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>{try{return window.__synth.run(c.kind,c.p)}catch(e){return null}}),cs);
  cs.forEach((c,i)=>{if(c.exp===null)ck(slug+' err '+JSON.stringify(c.p),r[i],null);else{ck(slug+' ok '+JSON.stringify(c.p),r[i]!==null,true);if(r[i])cmp(slug+' '+JSON.stringify(c.p).slice(0,60),r[i],c.exp)}});
  const okc=[];for(const c of cs){let ok=true;for(const k of names){const v=await pg.$eval(`.p[name=${k}]`,(e,v)=>e.tagName!=='SELECT'||[...e.options].some(o=>o.value===v),c.p[k]);if(!v)ok=false}if(ok)okc.push(c)}
  for(const c of okc.filter(c=>c.exp!==null).slice(0,3).concat(okc.filter(c=>c.exp===null).slice(0,2))){
   for(const k of names){const sel=`.p[name=${k}]`;const tag=await pg.$eval(sel,e=>e.tagName);if(tag==='SELECT')await pg.selectOption(sel,c.p[k]);else await pg.fill(sel,c.p[k])}
   await pg.evaluate(()=>{window.__synth.last=0;document.getElementById('dl').hidden=true});await pg.click('#go');
   if(c.exp===null){await pg.waitForFunction(()=>/^Error/.test(document.getElementById('st').textContent));ck(slug+' dom err',await pg.evaluate(()=>document.getElementById('dl').hidden),true)}
   else{await pg.waitForFunction(()=>window.__synth.last>0);const got=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);const a=new Uint8Array(await r.arrayBuffer());let s='';for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode.apply(null,a.subarray(i,i+8192));return btoa(s)});cmp(slug+' dom',got,c.exp);ck(slug+' preview',await pg.evaluate(()=>!document.getElementById('pv').hidden&&document.getElementById('pv').src.startsWith('blob:')),true)}}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f,'samples exact',exact,'/',tot,'max diff',maxd);process.exit(f?1:0)})();
