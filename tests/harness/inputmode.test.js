const {chromium,firefox}=require('playwright-core');const files=require('./inputmode-changed.json');const BASE=process.argv[2]||'http://127.0.0.1:8077/';
const all=require('child_process').execSync("cd /downloads/AItools && find . -name '*.html' | sed 's#^./##'").toString().trim().split('\n');
let n=0,f=0;function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',m,JSON.stringify(a).slice(0,200))}}
(async()=>{for(const [nm,L] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']})],['firefox',()=>firefox.launch()]]){const b=await L();const ctx=await b.newContext();
 for(const fl of files){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.goto(BASE+fl,{waitUntil:'load'});await pg.waitForTimeout(150);
  const bad=await pg.evaluate(()=>[...document.querySelectorAll('input[inputmode="decimal"]')].filter(e=>e.value!==''?!/^-?\d+\.?\d*$/.test(e.value):false).map(e=>e.name||e.id));
  ck(fl+' no text field with decimal keypad',bad,[]);ck(fl+' errors',errs,[]);
  if(changedHas(fl)){const r=await pg.evaluate(()=>[...document.querySelectorAll('input.f,input.opt')].length);ck(fl+' has inputs',r>0,true)}
  await pg.close()}
 console.log(nm,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
function changedHas(fl){return files.includes(fl)}
