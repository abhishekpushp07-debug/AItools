const {chromium,firefox}=require('playwright-core');const D=require('./dev44-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const st of ['phone','laptop','browser']){const slug=st+'-mockup';
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/'+slug+'.html');await pg.waitForFunction('window.__mk');
 const r=await pg.evaluate(A=>A.map(c=>{try{return window.__mk.layout(c[0],c[1],c[2],c[3])}catch(e){return 'ERR'}}),D.L);
 D.L.forEach((c,i)=>ck(slug+' case '+i,r[i],c[4]));
 for(const [img,file] of [['noise','noise37'],['wide','mk_wide']]){const U=D.ui[img+'_'+st];await pg.setInputFiles('#f','/tmp/pw/src/'+file+'.png');await pg.waitForFunction(s=>document.getElementById('st').textContent===s,U.w+' x '+U.h+' px');
  const got=await pg.evaluate(P=>{const c=document.getElementById('out');const x=c.getContext('2d');return P.map(p=>[p[0],p[1],Array.from(x.getImageData(p[0],p[1],1,1).data)])},U.probes);ck(slug+' '+img+' probes',got,U.probes)}
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(400);ck(slug+' bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
