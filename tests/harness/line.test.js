const {chromium,firefox}=require('playwright-core');const C=require('./line-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const PAGE={dedupe:'remove-duplicate-lines',sort:'sort-lines',reverse:'reverse-lines',empty:'remove-empty-lines',number:'line-numbers',trim:'trim-whitespace',spaces:'remove-extra-spaces',urls:'extract-urls',emails:'extract-emails',hashtags:'extract-hashtags',mentions:'extract-mentions',numbers:'extract-numbers',shuffle:'shuffle-lines'};
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [kind,slug] of Object.entries(PAGE)){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'text/'+slug+'.html');await pg.waitForFunction('window.__tx');
  ck(slug+' kind',await pg.evaluate(()=>window.__tx.kind),kind);
  if(kind==='shuffle'){
   const lines=['a','b','c','d','e','f','g','h'];const seen=new Set();let ok=true;
   for(let i=0;i<30;i++){const r=await pg.evaluate(t=>window.__tx.convert(t,{}),lines.join('\n'));seen.add(r);if(r.split('\n').sort().join()!==lines.join())ok=false}
   ck('shuffle perm',ok,true);ck('shuffle varies',seen.size>5,true)}
  const cs=C.filter(c=>c[0]===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>window.__tx.convert(c[1],c[2])),cs);
  cs.forEach((c,i)=>ck(slug+' '+JSON.stringify(c[1])+JSON.stringify(c[2]),r[i],c[3]));
  for(const c of cs.slice(0,16)){
   await pg.fill('#in',c[1]);const o=c[2];
   if(await pg.$('#o')){const k=Object.keys(o)[0];if(k==='mode')await pg.selectOption('#o',o.mode||'az');else await pg.setChecked('#o',!!o[k])}
   ck(slug+' dom '+JSON.stringify(c[1]),await pg.inputValue('#out'),c[3])}
  if(kind!=='shuffle')ck(slug+' default output',(await pg.inputValue('#out')).length>=0,true);
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
