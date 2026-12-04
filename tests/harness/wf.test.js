const {chromium,firefox}=require('playwright-core');const C=require('./wf-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'text/word-frequency.html');await pg.waitForFunction('window.__wf');
 const r=await pg.evaluate(cs=>cs.map(c=>{const r=window.__wf.count(c[0],c[1],c[2]);return [r.total,r.unique,r.rows]}),C);
 C.forEach((c,i)=>{ck('total '+i,r[i][0],c[4]);ck('unique '+i,r[i][1],c[5]);const rows=c[3]>0?r[i][2].slice(0,c[3]):r[i][2];ck('rows '+i,rows,c[6])});
 // DOM for a sample
 for(const i of [0,1,2,3,4,5]){const c=C[i];await pg.fill('#in',c[0]);await pg.setChecked('#lc',c[1]);await pg.fill('#min',String(c[2]));await pg.fill('#top',String(c[3]));
  ck('dom sum '+i,await pg.textContent('#sum'),c[4]+' word'+(c[4]===1?'':'s')+', '+c[5]+' unique');
  ck('dom rows '+i,await pg.evaluate(()=>[...document.querySelectorAll('#tb tr')].map(tr=>[tr.children[0].textContent,+tr.children[1].textContent])),c[6]);
  if(c[4])ck('dom pct '+i,await pg.evaluate(()=>document.querySelector('#tb tr td:nth-child(3)')?.textContent),(c[6][0][1]*100/c[4]).toFixed(1)+'%')}
 await pg.fill('#in','<b>&x</b> x');await pg.setChecked('#lc',true);await pg.fill('#min',"1");await pg.fill('#top',"0");
 ck('escape/no injection',await pg.evaluate(()=>document.querySelectorAll('#tb b').length),0);
 ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
