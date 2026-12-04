const {chromium,firefox}=require('playwright-core');const C=require('./date-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const WD=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'util/date-calculator.html');await pg.waitForFunction('window.__dc');
 const dr=await pg.evaluate(cs=>cs.map(c=>{const r=window.__dc.diff(window.__dc.parse(c[0]),window.__dc.parse(c[1]));return {sign:r.sign,days:r.days,years:r.years,months:r.months,rem:r.rem,weeks:r.weeks,wdays:r.wdays,weekdays:r.weekdays}}),C.d);
 C.d.forEach((c,i)=>ck('diff '+c[0]+' '+c[1],dr[i],c[2]));
 const ar=await pg.evaluate(cs=>cs.map(c=>{const t=window.__dc.addTo(window.__dc.parse(c[0]),c[1],c[2],c[3]);return [window.__dc.iso(t),["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"][new Date(t).getUTCDay()]]}),C.a);
 C.a.forEach((c,i)=>ck('add '+c.slice(0,4).join(' '),ar[i],[c[4],c[5]]));
 // parse validation
 const pv=await pg.evaluate(()=>['2024-02-30','2023-02-29','2024-13-01','abc','','2024-2-1','2024-02-29'].map(s=>window.__dc.parse(s)));
 ck('parse invalid',pv,[null,null,null,null,null,null,[2024,2,29]]);
 // UI strings
 await pg.fill('#d1','2024-01-31');await pg.fill('#d2','2024-03-01');
 ck('ui diff',await pg.textContent('#diff'),'0 years, 1 month, 1 day | 30 days total (4 weeks, 2 days) | 22 weekdays (Mon-Fri, From included, To excluded)');
 await pg.fill('#d2','2023-12-25');ck('ui reversed prefix',(await pg.textContent('#diff')).startsWith('To is before From. '),true);
 await pg.fill('#d1','');ck('ui empty',await pg.textContent('#diff'),'Enter two valid dates.');
 await pg.fill('#d3','2024-01-31');await pg.fill('#n','1');await pg.selectOption('#u','m');await pg.selectOption('#op','1');
 ck('ui add',await pg.textContent('#add'),'2024-02-29 (Thursday)');
 await pg.fill('#n','');ck('ui bad n',await pg.textContent('#add'),'Enter a valid date and a whole number.');
 ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
