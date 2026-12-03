const {chromium,firefox}=require('playwright-core');const D=require('./base-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const URL=BASE+'util/base-converter.html';
let f=0,c=0;function ck(n,a,b){c++;if(String(a)!==String(b)){f++;if(f<15)console.log('FAIL',n,a,b)}}
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true,isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const f0=f,c0=c;const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(URL);await pg.waitForFunction('window.__base');
 const r=await pg.evaluate(D=>{const B=window.__base;return{cs:D.cs.map(x=>{const v=B.parse(x.s,x.fb);return v===null?null:{v:v.toString(),o:Object.keys(x.out).map(b=>B.toBase(v,+b))}}),
  pre:D.pre.map(p=>{const v=B.parse(p[0],p[1]);return v===null?null:v.toString()}),bad:D.bad.map(p=>B.parse(p[0],p[1]))}},D);
 D.cs.forEach((x,i)=>{ck('parse '+x.s+' b'+x.fb,r.cs[i]&&r.cs[i].v,x.v);Object.values(x.out).forEach((e,k)=>ck('out '+x.v+' '+k,r.cs[i]&&r.cs[i].o[k],e))});
 D.pre.forEach((p,i)=>ck('pre '+p[0]+' b'+p[1],r.pre[i],String(p[2])));D.bad.forEach((p,i)=>ck('bad '+p[0],r.bad[i],null));
 await pg.fill('#in','ff');await pg.fill('#fb','16');let t=await pg.innerText('#out');ck('ui bin',/1111 1111/.test(t),true);ck('ui dec',/Decimal \(10\)\s+255/.test(t),true);
 await pg.fill('#in','zz');ck('ui err',/not a valid/.test(await pg.innerText('#st')),true);
 await pg.fill('#fb','36');t=await pg.innerText('#out');ck('ui 1295',/1295/.test(t),true);
 ck('no errors',errs.length,0);ck('no hscroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'fails',f);process.exit(f?1:0)})();
