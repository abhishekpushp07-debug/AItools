const {chromium,firefox}=require('playwright-core');const D=require('./dev60-cases.json');const {readFileSync}=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,250),JSON.stringify(b).slice(0,250))}}
const bytes=p=>readFileSync('/tmp/pw/src/'+p).toString('base64');
const FN=b64=>window.__font.inspect(Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer);
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'design/font-inspector.html');await pg.waitForFunction('window.__font');
 for(const c of D.cases){const r=await pg.evaluate(b64=>window.__font.inspect(Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer),bytes(c.file));ck(c.file,r,c.exp)}
 for(const c of D.errs){const r=await pg.evaluate(b64=>window.__font.inspect(Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer),bytes(c.file));ck(c.file,r.error||'NOERR',c.err)}
 await pg.setInputFiles('#f','/tmp/pw/src/'+D.cases[0].file);await pg.waitForFunction('document.querySelector("dd[data-k=family]")',{timeout:10000});
 for(const k of ['format','family','glyphs','upem','weight','tables','taglist'])ck('ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),D.cases[0].exp[k]);
 await pg.setInputFiles('#f','/tmp/pw/src/'+D.errs[0].file);await pg.waitForFunction('document.getElementById("st").textContent.length>0',{timeout:10000});
 ck('ui err',(await pg.textContent('#st')).trim(),'That file is not a font');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
