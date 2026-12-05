const {chromium,firefox}=require('playwright-core');const D=require('./dev64-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<10)console.log('FAIL',m,JSON.stringify(a).slice(0,250),JSON.stringify(b).slice(0,250))}}
const norm=l=>l.map(([lv,m])=>[lv,lv==='error'&&/^[A-Za-z]*Error: /.test(m)?m.split(':')[0]:m]);
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];
 // JS playground
 let pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'dev/javascript-playground.html');await pg.waitForFunction('window.__jsp');
 for(const c of D.js){const r=await pg.evaluate(code=>window.__jsp.run(code),c.code);ck('js '+c.code.slice(0,40)+' ok',r.error,undefined);ck('js '+c.code.slice(0,40),norm(r.lines||[]),norm(c.lines))}
 for(const code of D.jsbad){const t=Date.now();const r=await pg.evaluate(c=>window.__jsp.run(c),code);ck('loop '+code,r.error,'Timed out after 3 seconds');ck('loop time',Date.now()-t<6000,true)}
 ck('empty',(await pg.evaluate(()=>window.__jsp.run('  '))).error,'Write some code first');
 ck('after loop works',(await pg.evaluate(()=>window.__jsp.run('console.log(1)'))).lines,[['log','1']]);
 ck('worker isolation',(await pg.evaluate(()=>window.__jsp.run('console.log(typeof document, typeof localStorage, typeof window)'))).lines,[['log','undefined undefined undefined']]);
 await pg.fill('#code','console.log("ui",5);console.error("bad")');await pg.click('#run');await pg.waitForFunction('document.getElementById("out").textContent.length>0',{timeout:5000});
 ck('ui out',await pg.textContent('#out'),'ui 5\nerror: bad');ck('ui st',(await pg.textContent('#st')).trim(),'');
 await pg.fill('#code','');await pg.click('#run');await pg.waitForTimeout(150);ck('ui empty',(await pg.textContent('#st')).trim(),'Write some code first');
 await pg.fill('#code','var x=1');await pg.click('#run');await pg.waitForFunction('document.getElementById("st").textContent==="No output"',{timeout:5000});ck('ui no output',(await pg.textContent('#st')).trim(),'No output');
 ck('js overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 // HTML playground
 pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'dev/html-playground.html');await pg.waitForFunction('window.__htmlp');
 for(const c of D.html){await pg.fill('#code',c.h);await pg.waitForFunction(()=>true);await pg.waitForTimeout(120);
  const fr=pg.frames().find(x=>x!==pg.mainFrame());const t=await fr.evaluate(()=>{const c=document.cloneNode(true);c.querySelectorAll('script,style,title').forEach(e=>e.remove());return (c.body?c.body.textContent:'').split(/\s+/).filter(Boolean).join(' ')});
  ck('html '+c.h.slice(0,30),t,c.text)}
 await pg.fill('#code','<script>document.title="pwn";window.top.x=1</script><p id="p">kept</p>');await pg.waitForTimeout(150);
 const fr2=pg.frames().find(x=>x!==pg.mainFrame());ck('script blocked',await fr2.evaluate(()=>document.title),'');ck('no top pwn',await pg.evaluate(()=>window.x),undefined);
 ck('build',(await pg.evaluate(()=>window.__htmlp.build('<b>x</b>'))).doc.endsWith('<b>x</b>'),true);
 ck('build big',(await pg.evaluate(()=>window.__htmlp.build('a'.repeat(500001)))).error,'HTML must be at most 500,000 characters');
 ck('html overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 // CSS playground
 pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'dev/css-playground.html');await pg.waitForFunction('window.__cssp');
 for(const c of D.css){await pg.fill('#h',c.h);await pg.fill('#c',c.c);await pg.waitForTimeout(100);
  const fr=pg.frames().find(x=>x!==pg.mainFrame());const v=await fr.evaluate(([s,p])=>getComputedStyle(document.querySelector(s)).getPropertyValue(p),[c.sel,c.prop]);
  ck('css '+c.c+' '+c.prop,v,c.exp)}
 for(const c of D.cerr)ck('cerr',(await pg.evaluate(([h,c])=>window.__cssp.build(h,c),[c.h,c.c])).error,c.err);
 await pg.fill('#c','a{}</style>');await pg.waitForTimeout(100);ck('ui cerr',(await pg.textContent('#st')).trim(),'CSS cannot contain a closing style tag');
 ck('css overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',pe,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
