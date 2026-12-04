const {chromium,firefox}=require('playwright-core');const {execFileSync}=require('child_process');const fs=require('fs');
const P=require('./dev14-pages.json');const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',m,JSON.stringify(a).slice(0,300),JSON.stringify(b).slice(0,200))}}
function oracle(d){fs.writeFileSync('/tmp/o.json',JSON.stringify(d));return JSON.parse(execFileSync('python3',['/tmp/pw/dev14_oracle.py','/tmp/o.json']).toString())}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [slug,kind,types] of P){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'security/'+slug+'.html');await pg.waitForFunction('window.__keys');
  ck(slug+' kind',await pg.evaluate(()=>window.__keys.kind),kind);
  await pg.waitForFunction(()=>document.getElementById('st').textContent==='Done.',null,{timeout:60000});
  for(const t of types){
   if(t==='rsa-4096'&&name!=='chrome')continue;
   const comment=kind==='ssh'?'test '+t+'@host':'';
   // API path
   const r=await pg.evaluate(async([t,c])=>window.__keys.make(t,c),[t,comment]);
   ck(slug+' '+t+' api',oracle({kind,type:t,priv:r.priv,pub:kind==='ssh'?r.pub:r.pub,line:r.line,fp:r.fp,comment}),[]);
   // UI path
   await pg.selectOption('#type',t);if(kind==='ssh')await pg.fill('#cmt',comment);
   await pg.click('#go');await pg.waitForFunction(()=>document.getElementById('st').textContent==='Done.',null,{timeout:90000}).catch(()=>{});
   const ui={kind,type:t,priv:await pg.inputValue('#priv'),pub:await pg.inputValue('#pub'),comment};
   if(kind==='ssh'){ui.line=ui.pub;ui.fp=await pg.inputValue('#fp');ui.pub=''}
   ck(slug+' '+t+' ui',oracle(ui),[]);
   if(t==='rsa-2048'){const r2=await pg.evaluate(async t=>window.__keys.make(t,''),t);ck(slug+' keys differ',r2.priv!==r.priv,true)}
  }
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
