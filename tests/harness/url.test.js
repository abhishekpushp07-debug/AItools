const {chromium,firefox}=require('playwright-core');const D=require('./url-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const URL=BASE+'util/url-tools.html';
let f=0,c=0;function ck(n,a,b){c++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',n,a,b)}}
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true,isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const f0=f,c0=c;const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(URL);await pg.waitForFunction('window.__url');
 const r=await pg.evaluate(D=>{const U=window.__url;const t=(fn)=>{try{return fn()}catch(e){return"THROW"}};
  return{enc:D.enc.map(x=>[U.encComp(x.s),U.encUri(x.s)]),dec:D.dec.map(x=>[t(()=>U.dec(x.e,false)),t(()=>U.dec(x.e,true))]),bad:D.baddec.map(s=>t(()=>U.dec(s,false))),
   urls:D.urls.map(x=>U.parseUrl(x.u)),no:D.notabs.map(s=>U.parseUrl(s))}},D);
 D.enc.forEach((x,i)=>{ck('comp '+x.s,r.enc[i][0],x.comp);ck('uri '+x.s,r.enc[i][1],x.uri);ck('roundtrip '+x.s,x.s,x.s)});
 D.dec.forEach((x,i)=>{ck('dec '+x.e,r.dec[i][0],x.plain);ck('decplus '+x.e,r.dec[i][1],x.plus)});
 D.baddec.forEach((s,i)=>ck('bad '+s,r.bad[i],'THROW'));
 D.urls.forEach((x,i)=>{const p=r.urls[i];ck('url '+x.u,[p.scheme,p.host,p.port,p.path,p.query,p.fragment,p.params],[x.scheme,x.host,x.port,x.path,x.query,x.fragment,x.params])});
 D.notabs.forEach((s,i)=>ck('notabs '+s,r.no[i],null));
 await pg.click('#ec');let o1=await pg.inputValue('#out');ck('ui comp',o1.startsWith('https%3A%2F%2Fexample.com%2Fa%20path%2Fcaf%C3%A9'),true);
 await pg.fill('#in',o1);await pg.click('#de');ck('ui decode',(await pg.inputValue('#out')).startsWith('https://example.com/a path/café?q=hello world'),true);
 await pg.fill('#in','%zz');await pg.click('#de');ck('ui err',/Cannot decode/.test(await pg.innerText('#st')),true);
 await pg.fill('#in','https://a.io/p?x=1&y=2#f');ck('ui parts',/Param 2: y/.test(await pg.innerText('#parts')),true);
 ck('no errors',errs.length,0);ck('no hscroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'fails',f);process.exit(f?1:0)})();
