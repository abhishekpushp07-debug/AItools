const {chromium,firefox}=require('playwright-core');const C=require('./case-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const PAGE={camel:'camel-case',pascal:'pascal-case',snake:'snake-case',kebab:'kebab-case',constant:'constant-case',dot:'dot-case',path:'path-case',lower:'lowercase',upper:'uppercase',title:'title-case',sentence:'sentence-case'};
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [mode,slug] of Object.entries(PAGE)){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'text/'+slug+'.html');await pg.waitForFunction('window.__case');
  ck(slug+' mode',await pg.evaluate(()=>window.__case.mode),mode);
  const cs=C.filter(c=>c[1]===mode);
  const r=await pg.evaluate(cs=>cs.map(c=>window.__case.convert(c[0],c[1])),cs);
  cs.forEach((c,i)=>ck(slug+' '+JSON.stringify(c[0]),r[i],c[2]));
  // DOM path on a sample
  for(const c of cs.slice(0,25)){await pg.fill('#in',c[0]);ck(slug+' dom '+JSON.stringify(c[0]),await pg.inputValue('#out'),c[2])}
  ck(slug+' default output',(await pg.inputValue('#out')).length>0,true);
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
