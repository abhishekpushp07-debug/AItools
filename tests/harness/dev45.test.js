const {chromium,firefox}=require('playwright-core');const D=require('./dev45-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const CANON=`function c(v){if(v===null||typeof v!=="object")return v;if(Array.isArray(v))return v.map(c);const o={};for(const k of Object.keys(v).sort())o[k]=c(v[k]);return o}`;
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'dev/yaml-formatter.html');await pg.waitForFunction('window.__yaml');
 const inputs=D.cases.map(c=>c.in);
 const got=await pg.evaluate('(A=>A.map(s=>{try{const v=window.__yaml.parse(s);'+CANON+';return JSON.stringify(c(v))}catch(e){return "ERR"}}))('+JSON.stringify(inputs)+')');
 D.cases.forEach((c,i)=>ck('parse '+i,got[i],c.exp));
 const got2=await pg.evaluate('(A=>A.map(s=>{try{return window.__yaml.dump(window.__yaml.parse(s))}catch(e){return "ERR"}}))('+JSON.stringify(inputs)+')');
 D.cases.forEach((c,i)=>ck('dump '+i,got2[i],c.dump));
 const got3=await pg.evaluate('(A=>A.map(s=>{try{window.__yaml.parse(s);return "NOERR"}catch(e){return "ERR"}}))('+JSON.stringify(D.errs)+')');
 D.errs.forEach((s,i)=>ck('err '+i,got3[i],'ERR'));
 for(const [j,u] of D.ui.entries()){
  await pg.fill('#in',u.in);await pg.click('#fmt');
  ck('ui fmt '+j,await pg.$eval('#out',e=>e.value),u.fmt);
  ck('ui fmt status '+j,(await pg.textContent('#status')).startsWith('Valid'),true);
  await pg.click('#jsn');
  const jc=await pg.evaluate('(()=>{'+CANON+';return JSON.stringify(c(JSON.parse(document.getElementById("out").value)))})()');
  ck('ui json '+j,jc,u.jcanon);
 }
 await pg.fill('#in',D.errs[0]);await pg.click('#fmt');
 ck('ui err status',(await pg.textContent('#status')).startsWith('Error'),true);
 ck('ui err out',await pg.$eval('#out',e=>e.value),'');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);await pg.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
