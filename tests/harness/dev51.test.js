const {chromium,firefox}=require('playwright-core');const D=require('./dev51-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'util/random-name.html');await pg.waitForFunction('window.__calc');
 const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.cases.map(c=>c));
 D.cases.forEach((c,i)=>ck('case '+i,got[i],c.exp));
 const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.errs.map(c=>c));
 D.errs.forEach((c,i)=>ck('err '+i,egot[i],c.errmsg));
 ck('wrong-kind '+name,await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
 // UI: fill a seeded case, check rendered dl
 const c0=D.cases[0];
 await pg.selectOption('.f[name="gender"]',c0.vals.gender);
 await pg.fill('.f[name="count"]',c0.vals.count);
 await pg.selectOption('.f[name="surname"]',c0.vals.surname);
 await pg.fill('.f[name="seed"]',c0.vals.seed);
 await pg.waitForTimeout(150);
 for(const k of Object.keys(c0.exp))ck('ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),String(c0.exp[k]));
 ck('ui st',(await pg.textContent('#st')).trim(),'');
 // UI error case
 const e0=D.errs[0];
 await pg.fill('.f[name="count"]',e0.vals.count);
 await pg.waitForTimeout(150);
 ck('ui err',(await pg.textContent('#st')).trim(),e0.errmsg);
 ck('ui err-res',await pg.$eval('#res',e=>e.innerHTML),'');
 // unseeded: request 12 names, expect 12 newline-separated names, all from pools, format "First Last"
 await pg.fill('.f[name="seed"]','');await pg.fill('.f[name="count"]','12');await pg.selectOption('.f[name="surname"]','yes');
 await pg.waitForTimeout(150);
 const un=await pg.$eval('dd[data-k="names"]',e=>e.textContent).then(t=>t.split('\n'));
 ck('unseeded count',un.length,12);
 ck('unseeded shape',un.every(x=>/^[A-Z][a-z]+ [A-Z][a-z]+$/.test(x)),true);
 // name lists present on page
 const lists=await pg.evaluate(()=>{const s=[...document.querySelectorAll('script')].map(x=>x.textContent).join('');return [s.includes('"James"'),s.includes('"Mary"'),s.includes('"Smith"'),(s.match(/const MALE=\[/g)||[]).length]});
 ck('lists',lists,[true,true,true,1]);
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
