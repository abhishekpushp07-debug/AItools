const pw=require('playwright');const C=require('./dev74-cases.json');
const base=process.argv[2]||'http://localhost:8077/',eng=process.argv[3]||'chromium',step=+process.argv[4]||1;
let pass=0,fail=0;const ck=(c,m)=>{c?pass++:(fail++,fail<200&&console.log('FAIL',m))};
(async()=>{const b=await pw[eng].launch();
for(const l of ['en','hi','es','fr','de','pt','ar']){
 const ctx=await b.newContext({locale:'en-US'});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.addInitScript(l=>{try{localStorage.setItem('aitools.lang',JSON.stringify(l))}catch(e){}},l);
 for(let i=0;i<C.length;i+=step){const c=C[i];
  await pg.goto(base+c.p,{waitUntil:'load'});
  if(l!=='en')await pg.waitForFunction(l=>document.documentElement.lang===l,l,{timeout:5000}).catch(()=>{});
  const r=await pg.evaluate(()=>({h1:document.querySelector('h1')?.textContent.trim(),title:document.title,back:[...document.querySelectorAll('a[href$="index.html"],a[href="../"]')].filter(a=>!a.closest('footer')).map(a=>a.textContent.trim()),dir:document.documentElement.dir,lang:document.documentElement.lang,nodes:(()=>{const o=[],w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentNode.nodeName;if(['SCRIPT','STYLE','TEXTAREA','OPTION'].includes(p))continue;const x=n.nodeValue.trim();if(x)o.push(x)}return o})(),foot:[...document.querySelectorAll('footer p a')].map(a=>a.textContent.trim())}));
  const e=l==='en'?{h1:c.h1,title:c.title,foot:c.foot}:c.exp[l];
  ck(r.h1===e.h1,l+' '+c.p+' h1 '+r.h1+' vs '+e.h1);
  ck(r.title===e.title,l+' '+c.p+' title '+r.title);
  ck(JSON.stringify(r.foot)===JSON.stringify(e.foot),l+' '+c.p+' foot '+JSON.stringify(r.foot));
  if(c.back){ck(r.back.includes(l==='en'?c.back:e.back),l+' '+c.p+' back '+JSON.stringify(r.back))}
  if(l!=='en'){const cnt={};r.nodes.forEach(x=>cnt[x]=(cnt[x]||0)+1);const need={};e.nodes.forEach(x=>need[x]=(need[x]||0)+1);ck(Object.keys(need).every(k=>(cnt[k]||0)>=need[k]),l+' '+c.p+' static strings '+JSON.stringify(e.nodes.filter(k=>!cnt[k])))}
  ck(r.dir===(l==='ar'?'rtl':''),l+' '+c.p+' dir '+r.dir);
  ck(r.lang===(l==='en'?'en':l),l+' '+c.p+' lang');
 }
 ck(errs.length===0,l+' pageerrors '+errs.slice(0,2));
 await ctx.close()}
await b.close();console.log(eng,'step',step,'pass',pass,'fail',fail);process.exit(fail?1:0)})();
