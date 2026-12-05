const pw=require('playwright');
const base=process.argv[2]||'http://localhost:8077/';
const I18N=(()=>{const s=require('fs').readFileSync('/downloads/AItools/lib/i18n.js','utf8');return JSON.parse(s.slice(s.indexOf('window.I18N=')+12,s.lastIndexOf('};')+1))})();
let pass=0,fail=0;const ck=(c,m)=>{c?pass++:(fail++,console.log('FAIL',m))};
(async()=>{
for(const [en,eng] of [['chromium',pw.chromium],['firefox',pw.firefox]]){
 const b=await eng.launch();
 for(const l of ['hi','es','fr','de','pt','ar']){
  const ctx=await b.newContext();const p=await ctx.newPage();
  await p.addInitScript(l=>localStorage.setItem('aitools.lang',JSON.stringify(l)),l);
  await p.goto(base,{waitUntil:'load'});
  const r=await p.evaluate(()=>({names:tools.map(t=>[t.en,window.__l10.name(t)]),dir:document.documentElement.dir,lang:document.documentElement.lang,cat:[...document.querySelectorAll('#cats button[data-c]')].map(b=>[b.dataset.c,b.textContent.trim()])}));
  const N=I18N.names[l];
  ck(r.names.length>=568,en+l+' count '+r.names.length);
  ck(r.names.every(([e,t])=>t===N[e]),en+l+' every name translated, not English fallback');
  ck(r.dir===(l==='ar'?'rtl':'ltr'),en+l+' dir');ck(r.lang===l,en+l+' lang');
  const C=I18N.cats[l];ck(r.cat.every(([c,t])=>c==='All'||t.startsWith(C[c])),en+l+' category buttons '+JSON.stringify(r.cat.filter(([c,t])=>c!=='All'&&!t.startsWith(C[c]))));
  // search by translated name (a name that was previously missing)
  const probe=['Business Card QR','Mortgage / EMI Calculator','Compare PDFs'].find(x=>N[x])||'Compare PDFs';
  await p.fill('#q',N[probe]);await p.waitForTimeout(300);
  const titles=await p.$$eval('#grid .card b',e=>e.map(x=>x.textContent));
  ck(titles.includes(N[probe]),en+l+' search by translated name finds '+probe+' got '+titles.slice(0,3));
  await ctx.close();
 }
 await b.close();
}
console.log('dev73 pass',pass,'fail',fail);process.exit(fail?1:0)})();
