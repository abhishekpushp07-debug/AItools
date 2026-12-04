const {chromium,firefox}=require('playwright-core');const TJ=require('./tools.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const MAP={json:'dev/json-studio.html',jsonmin:'dev/json-studio.html',b64e:'dev/encode-hash.html',b64d:'dev/encode-hash.html',hash:'dev/encode-hash.html',urle:'util/url-tools.html',urld:'util/url-tools.html',uuid:'util/uuid-generator.html',ts:'util/timestamp-converter.html',regex:'dev/regex-tester.html',diff:'text/text-diff.html',wc:'text/text-tools.html',upper:'text/text-tools.html',lower:'text/text-tools.html',title:'text/text-tools.html',dedupe:'text/text-tools.html',sort:'text/text-tools.html',rev:'text/text-tools.html',slug:'text/slug-generator.html',csvjson:'data/csv-studio.html',jsoncsv:'data/csv-studio.html',hex2rgb:'design/color-converter.html',pw:'util/password-generator.html'};
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE);await pg.waitForFunction('window.__ix');
 const ids=TJ.map(t=>t.id);
 ck('no duplicate names',new Set(TJ.map(t=>t.name)).size,TJ.length);ck('ids unique',new Set(ids).size,ids.length);
 ck('removed ids gone',Object.keys(MAP).filter(k=>ids.includes(k)),[]);
 ck('every mapped target exists',[...new Set(Object.values(MAP))].filter(v=>!ids.includes(v)),[]);
 ck('only clean inline',TJ.filter(t=>!t.href).map(t=>t.id),['clean']);
 // each old id migrates in fav and recent
 for(const [old,nw] of Object.entries(MAP)){
  await pg.evaluate(([o])=>{localStorage.setItem('aitools.fav',JSON.stringify([o]));localStorage.setItem('aitools.recent',JSON.stringify([o]))},[old]);
  await pg.reload();await pg.waitForFunction('window.__ix');
  ck('fav '+old,await pg.evaluate(()=>window.__ix.getFav()),[nw]);ck('rec '+old,await pg.evaluate(()=>window.__ix.getRecent()),[nw]);
  ck('persisted '+old,await pg.evaluate(()=>JSON.parse(localStorage.getItem('aitools.fav'))),[nw])}
 // dedupe + order + unknown ids + kept ids
 await pg.evaluate(()=>{localStorage.setItem('aitools.recent','[]');localStorage.setItem('aitools.fav',JSON.stringify(['json','pdf/merge-pdf.html','jsonmin','clean','nonexistent','json']))});
 await pg.reload();await pg.waitForFunction('window.__ix');
 ck('mixed fav',await pg.evaluate(()=>window.__ix.getFav()),['dev/json-studio.html','pdf/merge-pdf.html','clean','nonexistent']);
 ck('chips only existing',await pg.evaluate(()=>[...document.querySelectorAll('#sc [data-chip]')].map(x=>x.dataset.chip)).then(a=>a.filter(x=>x!=='x')),['dev/json-studio.html','pdf/merge-pdf.html','clean']);
 // malformed storage
 for(const bad of ['not json','{"a":1}','null','123']){await pg.evaluate(v=>{localStorage.setItem('aitools.fav',v);localStorage.setItem('aitools.recent',v)},bad);await pg.reload();await pg.waitForFunction('window.__ix');
  ck('malformed '+bad,await pg.evaluate(()=>[window.__ix.getFav(),window.__ix.getRecent()]),[[],[]])}
 // old id open() redirects to dedicated page
 await pg.goto(BASE);await pg.waitForFunction('window.__ix');
 await Promise.all([pg.waitForURL(/uuid-generator/),pg.evaluate(()=>open('uuid'))]);ck('open old id redirects',pg.url().endsWith('util/uuid-generator.html'),true);
 await pg.goto(BASE);await pg.evaluate(()=>open('does-not-exist'));ck('open unknown no crash',pg.url(),BASE);
 ck('no page errors',errs,[]);console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
