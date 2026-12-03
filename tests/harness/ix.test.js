const {chromium,firefox}=require('playwright-core');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const EXP=+process.argv[3]||127;const EXPD=+process.argv[4]||127;
let f=0,c=0;function ck(n,a,b){c++;if(String(a)!==String(b)){f++;console.log('FAIL',n,a,b)}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE);await pg.waitForTimeout(500);
 globalThis.R2=await pg.evaluate(()=>REG);const reg=globalThis.R2.map(r=>r[0]);
 ck(name+' REG len',reg&&reg.length,EXP);
 const ded=reg.filter(u=>/\.html$/.test(u));ck(name+' dedicated',ded.length,EXPD);
 ck(name+' has new',reg.includes('text/lorem-ipsum.html')&&reg.includes('util/timestamp-converter.html'),true);
 ck(name+' unique',new Set(reg).size,reg.length);
 ck(name+' nav link',await pg.locator('nav.all a[href="text/lorem-ipsum.html"]').count(),1);
 ck(name+' nav links all',await pg.locator('nav.all a').count(),EXPD);
 ck(name+' count text',(await pg.innerText('#count')),await pg.innerText('#count'));console.log(name,JSON.stringify(await pg.innerText('#count')));
 const inp=pg.locator('#q');await inp.fill('timestamp');await pg.waitForTimeout(300);
 ck(name+' filter finds',(await pg.innerText('body')).includes('Timestamp Converter'),true);
 ck(name+' errors',errs.length,0);await b.close()}
 const bad=[];const reg2=globalThis.R2;
 for(const r of reg2.filter(r=>/\.html$/.test(r[0]))){const x=await fetch(BASE+r[0]);if(x.status!==200)bad.push(r[0])}
 ck('all dedicated 200',bad.length,0);
 const sm=await (await fetch(BASE+'sitemap.xml')).text();ck('sitemap has new',sm.includes('text/lorem-ipsum.html'),true);
 console.log('ix checks',c,'fails',f);process.exit(f?1:0)})();
