const {chromium,firefox}=require('playwright-core');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const rb=n=>{const b=Buffer.alloc(n);let x=12345;for(let i=0;i<n;i++){x=(x*1103515245+12345)>>>0;b[i]=x>>>24}return b};
const FILES=[['s.png','image/png',fs.readFileSync('/tmp/pw/src/s.png')],['s.jpg','image/jpeg',fs.readFileSync('/tmp/pw/src/s.jpg')],['a"b<c>&d.webp','image/webp',rb(1)],['x.gif','image/gif',rb(2)],['y.bmp','image/bmp',rb(3)],['big.png','image/png',rb(300001)],['e.png','image/png',Buffer.alloc(0)]];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/image-to-base64.html');await pg.waitForFunction('window.__b64');
 for(const [nm,mt,buf] of FILES){const b64=buf.toString('base64'),uri='data:'+mt+';base64,'+b64;
  const alt=nm.replace(/\.[^.]+$/,'').replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
  const exp={uri,base64:b64,css:"background-image: url('"+uri+"');",html:'<img src="'+uri+'" alt="'+alt+'">'};
  await pg.setInputFiles('#f',{name:nm,mimeType:mt,buffer:buf});
  for(const fmt of ['uri','base64','css','html']){await pg.selectOption('#fmt',fmt);await pg.waitForTimeout(buf.length>100000?400:60);ck(nm+' '+fmt,await pg.inputValue('#out'),exp[fmt])}
  const api=await pg.evaluate(async h=>window.__b64.b64(Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16))),buf.toString('hex'));ck(nm+' api',api,b64)}
 await pg.setInputFiles('#f',{name:'t.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(100);
 ck('non-image',[await pg.textContent('#st'),await pg.inputValue('#out')],['Error: That file is not an image','']);
 ck('title',(await pg.title()).includes('AItools'),true);ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
