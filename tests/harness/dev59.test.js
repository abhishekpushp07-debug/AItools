const {chromium,firefox}=require('playwright-core');const D=require('./dev59-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,250),JSON.stringify(b).slice(0,250))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/svg-inspector.html');await pg.waitForFunction('window.__calc');
 const got=await pg.evaluate(A=>A.map(s=>window.__calc.compute('svginspect',{src:s})),D.cases.map(c=>c.src));
 D.cases.forEach((c,i)=>ck('case '+i,got[i],c.exp));
 ck('wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:'Unknown kind'});
 // UI
 await pg.fill('textarea[name=src]',D.cases[0].src);
 for(const k of ['width','height','viewbox','elements','tags','colors','script'])ck('ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),D.cases[0].exp[k]);
 await pg.fill('textarea[name=src]','<svg');ck('ui err',(await pg.textContent('#st')).trim(),'Not valid XML');
 await pg.fill('textarea[name=src]','');ck('ui empty',(await pg.textContent('#st')).trim(),'');
 await pg.setInputFiles('#f',{name:'a.svg',mimeType:'image/svg+xml',buffer:Buffer.from(D.cases[2].src)});
 await pg.waitForFunction('document.querySelector("dd[data-k=elements]")',{timeout:10000});
 ck('ui file',await pg.$eval('dd[data-k="elements"]',e=>e.textContent),D.cases[2].exp.elements);
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
