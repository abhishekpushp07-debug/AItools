const {chromium,firefox}=require('playwright-core');const A=require('./dev39-alias.json');const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(a!==b){f++;if(f<12)console.log('FAIL',m,a,b)}}
(async()=>{for(const [nm,L] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']})],['firefox',()=>firefox.launch()]]){const b=await L();const pg=await b.newPage();
for(const [slug,t] of A){const r=await pg.goto(BASE+'a/'+slug+'.html',{waitUntil:'load'}).catch(e=>null);await pg.waitForURL(u=>u.href.endsWith(t+'.html'),{timeout:8000}).catch(()=>{});ck(nm+' '+slug,pg.url().replace(BASE,''),t+'.html');ck(nm+' '+slug+' h1',await pg.evaluate(()=>!!document.querySelector('h1')),true)}
await b.close();console.log(nm,'done')}console.log('TOTAL',n,'FAIL',f)})();
