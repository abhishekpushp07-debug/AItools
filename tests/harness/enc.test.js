const {chromium,firefox}=require('playwright-core');const C=require('./enc-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const PAGE={base64:'base64',base64d:'base64-decode',urlenc:'url-encoder',urldec:'url-decoder',htmlenc:'html-entities',htmldec:'html-decode',hexenc:'hex-encoder',hexdec:'hex-decoder',binary:'binary-converter',ascii:'ascii-converter',octal:'octal-converter',base32:'base32-encoder',rot13:'rot13',morse:'morse-code',unicode:'unicode-converter',codepoint:'code-point-converter'};
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [kind,slug] of Object.entries(PAGE)){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'dev/'+slug+'.html');await pg.waitForFunction('window.__enc');
  ck(slug+' kind',await pg.evaluate(()=>window.__enc.kind),kind);
  const cs=C.filter(c=>c[0]===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>{try{return window.__enc.convert(c[1],c[2])}catch(e){return null}}),cs);
  cs.forEach((c,i)=>ck(slug+' '+JSON.stringify(c[1])+JSON.stringify(c[2]),r[i],c[3]));
  for(const c of cs.slice(0,20)){
   await pg.fill('#in',c[1]);await pg.evaluate(()=>document.querySelectorAll('.opt').forEach(e=>{if(e.type==='checkbox')e.checked=false;else e.selectedIndex=0}));
   for(const [k,v] of Object.entries(c[2])){const sel=`.opt[name=${k}]`;if(typeof v==='boolean')await pg.setChecked(sel,v);else await pg.selectOption(sel,v)}
   await pg.evaluate(()=>document.getElementById('in').dispatchEvent(new Event('input')));const out=await pg.inputValue('#out'),st=await pg.textContent('#st');
   if(c[3]===null){ck(slug+' dom err',out===''&&st.startsWith('Error'),true)}else ck(slug+' dom '+JSON.stringify(c[1]),out,c[3])}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
