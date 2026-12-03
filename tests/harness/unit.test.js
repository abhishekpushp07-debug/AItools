const {chromium,firefox}=require('playwright-core');const C=require('./unit-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a),JSON.stringify(b))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'util/unit-converter.html');await pg.waitForFunction('window.__uc');
 const got=await pg.evaluate(cs=>cs.map(c=>window.__uc.convert(c[0],c[1],c[2],c[3])),C);
 C.forEach((c,i)=>{const e=c[4],g=got[i];const ok=Math.abs(g-e)<=1e-12*Math.max(1,Math.abs(e));ck('conv '+c.slice(0,4).join(' '),ok,true);if(!ok&&f<12)console.log(' got',g,'exp',e)});
 // UI
 async function ui(cat,a,bb,v){await pg.selectOption('#cat',cat);await pg.selectOption('#a',a);await pg.selectOption('#b',bb);await pg.fill('#v',v);return pg.textContent('#res')}
 ck('in->cm',await ui('Length','in','cm','1'),'1 in = 2.54 cm');
 ck('C->F',await ui('Temperature','C','F','100'),'100 C = 212 F');
 ck('-40',await ui('Temperature','C','F','-40'),'-40 C = -40 F');
 ck('mi->km',await ui('Length','mi','km','1'),'1 mi = 1.609344 km');
 ck('GiB->MB',await ui('Data','GiB','MB','1'),'1 GiB = 1073.741824 MB');
 ck('comma',await ui('Length','km','m','1,234.5'),'1234.5 km = 1234500 m');
 ck('exp input',await ui('Length','m','nm','1e-3'),'0.001 m = 1000000 nm');
 ck('invalid',await ui('Length','m','km','abc'),'Enter a number.');
 ck('invalid empty table',await pg.locator('#tb tr').count(),0);
 await pg.fill('#v','5');await pg.selectOption('#a','ft');await pg.selectOption('#b','in');await pg.click('#sw');
 ck('swap',[await pg.inputValue('#a'),await pg.inputValue('#b')],['in','ft']);
 await pg.selectOption('#cat','Mass');ck('cat resets units',await pg.locator('#a option').count(),8);
 ck('table rows',await pg.locator('#tb tr').count(),8);
 ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('no errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
