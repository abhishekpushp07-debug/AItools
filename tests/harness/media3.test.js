const {chromium,firefox}=require('playwright-core');const fs=require('fs');const D=require('./media3-cases.json'),P=require('./media3-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
const close=(a,b)=>Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(b));
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [,slug,kind,names,nf] of P){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__audio');ck(slug+' kind',await pg.evaluate(()=>window.__audio.kind),kind);
  if(kind==='info'){
   const r=await pg.evaluate(async c=>{const o=[];for(const x of c)o.push(await window.__audio.run('info',[x.in],{}));return o},D.infos);
   D.infos.forEach((c,i)=>{for(const k of Object.keys(c.exp))ck(slug+' '+k,close(r[i][k],c.exp[k]),true)});
   for(const c of D.infos.slice(0,5)){fs.writeFileSync('/tmp/m3in.wav',Buffer.from(c.in,'base64'));await pg.setInputFiles('.fi','/tmp/m3in.wav');await pg.evaluate(()=>window.__audio.last=0);await pg.click('#go');await pg.waitForFunction(()=>window.__audio.last>0);
     const t=await pg.textContent('#res');ck(slug+' dom',t.includes(String(c.exp.frames))&&t.includes(c.exp.rate+' Hz'),true)}
  }else{
   const cs=D.cases.filter(c=>c.kind===kind);
   const r=await pg.evaluate(async cs=>{const o=[];for(const c of cs){try{o.push(await window.__audio.run(c.kind,c.in,c.p))}catch(e){o.push(null)}}return o},cs);
   cs.forEach((c,i)=>ck(slug+' '+i+JSON.stringify(c.p),r[i],c.exp));
   for(const c of cs.filter(c=>c.exp!==null).slice(0,6).concat(cs.filter(c=>c.exp===null).slice(0,2))){
    for(let i=0;i<nf;i++){fs.writeFileSync('/tmp/m3in'+i+'.wav',Buffer.from(c.in[i],'base64'))}
    await pg.setInputFiles('.fi',[]).catch(()=>{});
    const fis=await pg.$$('.fi');for(let i=0;i<nf;i++)await fis[i].setInputFiles('/tmp/m3in'+i+'.wav');
    for(const k of names)await pg.fill('.p[name='+k+']',c.p[k]);
    await pg.evaluate(()=>{window.__audio.last=0;document.getElementById('dl').hidden=true});await pg.click('#go');
    if(c.exp===null){await pg.waitForFunction(()=>/^Error/.test(document.getElementById('st').textContent));ck(slug+' dom err',await pg.evaluate(()=>document.getElementById('dl').hidden),true)}
    else{await pg.waitForFunction(()=>window.__audio.last>0);const got=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);const a=new Uint8Array(await r.arrayBuffer());let s='';for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode.apply(null,a.subarray(i,i+8192));return btoa(s)});ck(slug+' dom out',got,c.exp)}}
  }
  ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
