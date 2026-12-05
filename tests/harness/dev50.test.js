const {chromium,firefox}=require('playwright-core');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const KEYS=["ua","platform","vendor","lang","langs","cookies","online","dnt","cores","memory","touch","screen","avail","depth","ratio","viewport","tz","conn"];
const NA_OK=new Set(["dnt","memory","conn","cores","touch","platform","vendor"]);
const EXPECT=()=>{const n=navigator,s=screen,c=n.connection||n.mozConnection||n.webkitConnection;
 const S=x=>(x===undefined||x===null||x==="")?null:String(x);
 return{ua:S(n.userAgent)||'n/a',platform:S(n.platform)||'n/a',vendor:S(n.vendor)||'n/a',lang:S(n.language)||'n/a',langs:n.languages?Array.from(n.languages).join(", "):(S(n.language)||'n/a'),cookies:n.cookieEnabled?"Yes":"No",online:n.onLine?"Yes":"No",dnt:S(n.doNotTrack)||'n/a',cores:typeof n.hardwareConcurrency==="number"?String(n.hardwareConcurrency):'n/a',memory:typeof n.deviceMemory==="number"?String(n.deviceMemory):'n/a',touch:typeof n.maxTouchPoints==="number"?String(n.maxTouchPoints):'n/a',screen:s.width+" \u00d7 "+s.height,avail:s.availWidth+" \u00d7 "+s.availHeight,depth:String(s.colorDepth)+"-bit",ratio:String(window.devicePixelRatio),viewport:window.innerWidth+" \u00d7 "+window.innerHeight,tz:S(Intl.DateTimeFormat().resolvedOptions().timeZone)||'n/a',conn:c?(S(c.effectiveType||c.type)||'n/a'):'n/a'}};
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'dev/browser-info.html');await pg.waitForFunction('window.__calc');
 const exp=await pg.evaluate(EXPECT);
 for(const k of KEYS){
  const el=await pg.$('dd[data-k="'+k+'"]');ck('row '+name+' '+k,!!el,true);
  if(!el)continue;
  const t=await el.evaluate(e=>e.textContent);
  ck('val '+name+' '+k,t,exp[k]);
  ck('notbad '+name+' '+k,/undefined|NaN|\[object/.test(t),false);
  if(t==='n/a')ck('na-ok '+name+' '+k,NA_OK.has(k),true);
 }
 ck('ua-real '+name,exp.ua.length>20,true);
 ck('tz-real '+name,/^[A-Za-z_]+\/[A-Za-z_]+/.test(exp.tz)||exp.tz==='UTC',true);
 // __calc agrees with rendered page
 const viaCalc=await pg.evaluate(()=>window.__calc.compute('info',{}));
 ck('calc-ua '+name,viaCalc.ua,exp.ua==='n/a'?null:exp.ua);
 ck('calc-kind '+name,await pg.evaluate(()=>window.__calc.kind),'info');
 // resize updates viewport row
 const vp0=await pg.$eval('dd[data-k="viewport"]',e=>e.textContent);
 await pg.setViewportSize({width:500,height:400});await pg.waitForTimeout(200);
 const vp1=await pg.$eval('dd[data-k="viewport"]',e=>e.textContent);
 ck('resize '+name,[vp0!==vp1,vp1],[true,"500 \u00d7 400"]);
 ck('wrong-kind '+name,await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
 ck('title '+name,(await pg.title()).includes('AItools'),true);
 ck('overflow '+name,await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors '+name,errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
