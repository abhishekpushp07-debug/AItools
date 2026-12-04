const {chromium,firefox,webkit}=require('playwright-core');const D=require('./i3-cases.json');const I=require('./i18n.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';
let f=0,c=0;function ck(n,a,b){c++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',n,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const S={hi:/[\u0900-\u097F]/,ar:/[\u0600-\u06FF]/};
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:447,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]].filter(x=>!process.env.ENG||process.env.ENG.split(',').includes(x[0]))){
 const f0=f,c0=c;const b=await L();const ctx=await b.newContext({...o,locale:'en-US'});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE);await pg.waitForFunction('window.__i18n');
 ck('default en',await pg.evaluate(()=>document.documentElement.lang),'en');
 ck('en count',await pg.textContent('#count'),'447 of 447 tools');
 for(const l of ['hi','es','fr','de','pt','ar']){
  await pg.selectOption('#langsel',l);
  ck(l+' html lang',await pg.evaluate(()=>document.documentElement.lang),l);
  ck(l+' dir',await pg.evaluate(()=>document.documentElement.dir),l==='ar'?'rtl':'ltr');
  ck(l+' stored',await pg.evaluate(()=>JSON.parse(localStorage.getItem('aitools.lang'))),l);
  ck(l+' count',await pg.textContent('#count'),I.ui[l].count.replace('{n}','447').replace('{m}','447'));
  ck(l+' placeholder',await pg.getAttribute('#q','placeholder'),I.ui[l].ph);
  ck(l+' sub',await pg.textContent('header p.s'),I.ui[l].sub);
  ck(l+' theme btn',await pg.textContent('#themebtn'),I.ui[l].light);
  ck(l+' All chip',(await pg.textContent('#cats button[data-c="All"]')).trim().replace(/\s*\d+$/,''),I.ui[l].all);
  const names=await pg.evaluate(()=>[...document.querySelectorAll('#grid .card b')].map(x=>x.textContent));
  const exp=D.tools.map(t=>(I.names[l][t.name]||t.name));ck(l+' all card names',names,exp);
  const cats=await pg.evaluate(()=>[...document.querySelectorAll('#cats button[data-c]')].map(x=>x.dataset.c));
  ck(l+' data-c english',cats.includes('PDF')&&cats[0]==='All',true);
  if(S[l])ck(l+' script used',names.filter(n=>S[l].test(n)).length>100,true);
  ck(l+' no horizontal scroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  // search by translated name
  const qs=Object.keys(D.cases[l]);const step=name==='firefox'?4:2;
  for(let i=0;i<qs.length;i+=step){const q=qs[i];await pg.fill('#q',q);const ids=await pg.evaluate(()=>[...document.querySelectorAll('#grid .card')].map(x=>x.dataset.id));ck(l+' search '+q,ids,D.cases[l][q])}
  await pg.fill('#q','');
  // palette translated
  const q=qs[0];await pg.keyboard.press('Control+k');await pg.fill('#pali',q);
  const pl=await pg.evaluate(()=>[...document.querySelectorAll('#pall li[data-i]')].length);ck(l+' palette count',pl,D.cases[l][q].length);
  const first=await pg.evaluate(()=>document.querySelector('#pall li span').textContent);ck(l+' palette name translated',first,I.names[l][D.tools.find(t=>t.id===D.cases[l][q][0]).name]||first);
  ck(l+' palette ph',await pg.getAttribute('#pali','placeholder'),I.ui[l].palph);
  await pg.keyboard.press('Escape');
  // category filter still works
  await pg.click('#cats button[data-c="PDF"]');ck(l+' cat filter',await pg.evaluate(()=>[...document.querySelectorAll('#grid .card')].every(x=>x.dataset.id.startsWith('pdf/'))),true);
  await pg.click('#cats button[data-c="All"]');
  // fav aria + chips
  await pg.click('#grid .card .fav');ck(l+' fav aria',(await pg.getAttribute('#grid .card .fav','aria-label')).startsWith(I.ui[l].favrem),true);
  ck(l+' fav chip label',await pg.textContent('#sc .chips b'),I.ui[l].fav);
  await pg.click('#grid .card .fav');
  if(l==='ar'&&name==='chrome-desktop')await pg.screenshot({path:'/downloads/ix-ar.png'});
  if(l==='hi'&&name==='chrome-desktop')await pg.screenshot({path:'/downloads/ix-hi.png'});
 }
 // persistence
 await pg.selectOption('#langsel','de');await pg.reload();await pg.waitForFunction('window.__i18n');ck('persist de',await pg.evaluate(()=>window.__i18n.lang()),'de');
 ck('persisted count',await pg.textContent('#count'),'156 von 156 Tools'.length?I.ui.de.count.replace('{n}','447').replace('{m}','447'):'');
 await pg.selectOption('#langsel','en');ck('back en',await pg.textContent('#count'),'447 of 447 tools');ck('back en names',await pg.evaluate(()=>[...document.querySelectorAll('#grid .card b')].map(x=>x.textContent)),D.tools.map(t=>t.name));
 ck(name+' no page errors',errs,[]);
 // browser locale default
 const c2=await b.newContext({...o,locale:'fr-FR'});const p2=await c2.newPage();await p2.goto(BASE);await p2.waitForFunction('window.__i18n');ck('fr locale default',await p2.evaluate(()=>document.documentElement.lang),'fr');
 const c3=await b.newContext({...o,locale:'ja-JP'});const p3=await c3.newPage();await p3.goto(BASE);await p3.waitForFunction('window.__i18n');ck('unsupported->en',await p3.evaluate(()=>document.documentElement.lang),'en');
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'FAIL',f);process.exit(f?1:0)})();
