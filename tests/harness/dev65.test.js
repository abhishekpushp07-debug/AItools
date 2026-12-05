const {chromium,firefox}=require('playwright-core');const D=require('./dev65-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
function cmpPx(m,got,exp){n++;let bad=got.length!==exp.length;if(!bad)for(let i=0;i<exp.length;i+=4){if(got[i+3]!==exp[i+3]){bad=true;break}if(exp[i+3]>=128)for(let k=0;k<3;k++)if(Math.abs(got[i+k]-exp[i+k])>1){bad=true}}if(bad){f++;if(f<8)console.log('FAIL',m)}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const pe=[];pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'images/remove-white-background.html');await pg.waitForFunction('window.__rwb');
 for(const [i,c] of D.cases.entries()){const r=await pg.evaluate(c=>window.__rwb.run(c.w,c.h,c.px,c.t),c);ck('c'+i+' ok',r.error,undefined);ck('c'+i+' out',r.out,c.out);ck('c'+i+' n',r.removed,c.removed)}
 for(const c of D.errs)ck('err '+c.err+c.t,(await pg.evaluate(c=>window.__rwb.run(c.w,c.h,c.px,c.t),c)).error,c.err);
 await pg.setInputFiles('#f','/tmp/pw/src/rwb_in.png');await pg.waitForFunction('document.querySelector("dd[data-k=\\"0\\"]")',{timeout:15000});
 ck('ui size',await pg.$eval('dd[data-k="0"]',e=>e.textContent),'12 x 9');ck('ui removed',await pg.$eval('dd[data-k="1"]',e=>e.textContent),String(D.ui['10'].removed));
 ck('ui share',await pg.$eval('dd[data-k="2"]',e=>e.textContent),(D.ui['10'].removed/108*100).toFixed(1)+'%');
 for(const t of ['10','60']){await pg.fill('[name=tol]',t);await pg.waitForTimeout(250);
  const px=await pg.evaluate(()=>{const c=document.getElementById('cv');return Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)});cmpPx('ui px '+t,px,D.ui[t].out);
  ck('ui removed '+t,await pg.$eval('dd[data-k="1"]',e=>e.textContent),String(D.ui[t].removed))}
 await pg.waitForFunction('document.getElementById("dlp").style.display===""');
 const png=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);const b=new Uint8Array(await r.arrayBuffer());return [b[0],b[1],b[2],b[3],b.length>50]});ck('ui png',png,[137,80,78,71,true]);
 await pg.fill('[name=tol]','500');await pg.waitForTimeout(200);ck('ui err',(await pg.textContent('#st')).trim(),'Tolerance must be a whole number from 0 to 100');
 await pg.fill('[name=tol]','10');await pg.setInputFiles('#f',{name:'x.png',mimeType:'image/png',buffer:Buffer.from('not an image')});await pg.waitForFunction('document.getElementById("st").textContent==="Could not read that image"',{timeout:8000});
 ck('ui bad',(await pg.textContent('#st')).trim(),'Could not read that image');
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',pe,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
