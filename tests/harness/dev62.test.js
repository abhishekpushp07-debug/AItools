const {chromium,firefox}=require('playwright-core');const D=require('./dev62-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const pe=[];pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'design/font-pairing.html');await pg.waitForFunction('window.__fp');
 ck('count',await pg.evaluate(()=>window.__fp.count),D.n);
 for(const c of D.cases){const r=await pg.evaluate(v=>window.__fp.find(v),c.v);if(c.err)ck('err '+JSON.stringify(c.v),r.error,c.err);else ck('ids '+JSON.stringify(c.v),r.ids,c.ids)}
 for(const c of D.css){const r=await pg.evaluate(i=>window.__fp.css(i),c.i);ck('css'+c.i,[r.url,r.rules,r.title],[c.url,c.rules,c.title])}
 ck('css bad',(await pg.evaluate(()=>window.__fp.css(999))).error,'Unknown pair');
 ck('ui all',await pg.$$eval('#list .card',e=>e.length),D.n);
 await pg.selectOption('[name=mood]','playful');ck('ui playful',await pg.$$eval('#list .card',e=>e.length),D.cases.find(c=>c.v.style===''&&c.v.mood==='playful'&&c.v.q==='').ids.length);
 await pg.fill('[name=q]','zzzz');ck('ui none',(await pg.textContent('#st')).trim(),'No pairs match');
 await pg.fill('[name=q]','');await pg.selectOption('[name=mood]','');await pg.fill('[name=q]','playfair');
 ck('ui pre',(await pg.textContent('#list .card pre')).includes('family=Playfair+Display:wght@700&family=Source+Sans+3:wght@400;700&display=swap'),true);
 ck('ui h3',await pg.textContent('#list .card h3'),'Playfair Display + Source Sans 3');
 ck('no external',await pg.evaluate(()=>[...document.querySelectorAll('link[rel=stylesheet]')].every(l=>l.href.startsWith(location.origin))),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',pe,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
