const {chromium,firefox}=require('playwright-core');const D=require('./dev48-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'dev/keyboard-tester.html');await pg.waitForFunction('window.__kb');
 for(const [i,c] of D.cases.entries()){
  const got=await pg.evaluate(ev=>window.__kb.describe(new KeyboardEvent('keydown',ev)),c.ev);
  ck('describe '+i,got,c.exp);
 }
 // UI: dispatch into the zone, check rendered fields
 await pg.click('#zone');
 const c0=D.cases[0];
 await pg.evaluate(ev=>document.getElementById('zone').dispatchEvent(new KeyboardEvent('keydown',ev)),c0.ev);
 ck('ui key',await pg.textContent('#key'),c0.exp.key);
 ck('ui code',await pg.textContent('#code'),c0.exp.code);
 ck('ui which',await pg.textContent('#which'),String(c0.exp.which));
 ck('ui loc',await pg.textContent('#loc'),c0.exp.loc);
 ck('ui mods',await pg.textContent('#mods'),c0.exp.mods);
 // history cap
 await pg.evaluate(seq=>{const z=document.getElementById('zone');for(const ev of seq)z.dispatchEvent(new KeyboardEvent('keydown',ev))},D.histseq);
 ck('ui hist',(await pg.textContent('#hist')).trim(),D.histexp);
 await pg.click('#clr');ck('ui clr',(await pg.textContent('#hist')).trim(),'None yet');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);await pg.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
