const {chromium,firefox}=require('playwright-core');const D=require('./lorem-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const URL=BASE+'text/lorem-ipsum.html';
let f=0,c=0;function ck(n,a,b){c++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<10)console.log('FAIL',n,JSON.stringify(a).slice(0,160),JSON.stringify(b).slice(0,160))}}
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true,isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const f0=f,c0=c;const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(URL);await pg.waitForFunction('window.__lorem');
 const r=await pg.evaluate(D=>D.cases.map(x=>window.__lorem.generate(x.u,x.n,x.cl,x.sd)),D);
 D.cases.forEach((x,i)=>{ck('exact '+x.u+x.n+' seed'+x.sd,r[i],x.exp);
  const t=r[i];const words=t.split(/\s+/).filter(Boolean);
  if(x.u==='w')ck('wordcount',words.length,x.n);
  if(x.u==='s')ck('sentcount',(t.match(/\./g)||[]).length,x.n);
  if(x.u==='p')ck('paracount',t.split('\n\n').length,x.n);
  ck('vocab',words.every(w=>D.W.includes(w.toLowerCase().replace(/[.,]$/,''))),true);
  ck('starts',x.cl?t.startsWith(x.u==='w'&&x.n<8?'Lorem':'Lorem ipsum'):true,true)});
 await pg.fill('#sd','42');await pg.selectOption('#u','s');await pg.fill('#n','4');await pg.click('#go');const t1=await pg.inputValue('#out');await pg.click('#go');ck('seed repeatable',await pg.inputValue('#out'),t1);
 ck('ui matches python oracle',t1,D.ui);
 await pg.fill('#sd','');await pg.click('#go');const a1=await pg.inputValue('#out');await pg.click('#go');ck('random differs',a1!==await pg.inputValue('#out'),true);
 await pg.fill('#n','5000');await pg.click('#go');ck('clamped',await pg.inputValue('#n'),'1000');
 ck('no errors',errs.length,0);ck('no hscroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'fails',f);process.exit(f?1:0)})();
