const {chromium,firefox}=require('playwright-core');const C=require('./jwt-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,160),JSON.stringify(b).slice(0,160))}}
(async()=>{(async()=>{})();
for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);await ctx.grantPermissions([]).catch(()=>{});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'dev/jwt-decoder.html');await pg.waitForFunction('window.__jwt');
 for(let i=0;i<C.length;i++){const c=C[i];
  await pg.fill('#sec',c.sec);await pg.setChecked('#b64',c.b64);await pg.fill('#t',c.tok);
  await pg.waitForFunction(s=>document.getElementById('sum').textContent===s,c.sum,{timeout:3000}).catch(()=>{});
  const g=await pg.evaluate(()=>({sum:document.getElementById('sum').textContent,h:document.getElementById('h').textContent,p:document.getElementById('p').textContent,times:document.getElementById('times').textContent}));
  ck(i+' sum',g.sum,c.sum);ck(i+' h',g.h,c.h);ck(i+' p',g.p,c.p);ck(i+' times',g.times,c.times)}
 ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
