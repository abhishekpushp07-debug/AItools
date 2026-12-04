const {chromium,firefox}=require('playwright-core');const D=require('./dev40-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/halftone-generator.html');await pg.waitForFunction('window.__ht');
 const r=await pg.evaluate(A=>A.map(c=>Array.from(window.__ht.halftone(Uint8ClampedArray.from(c[0]),c[1],c[2],c[3],c[4]))),D.H);
 D.H.forEach((c,i)=>ck('ht '+c[1]+'x'+c[2]+' c'+c[3]+(c[4]?' inv':''),r[i],c[5]));
 for(const bad of [1,65,0,NaN])ck('ht bad '+bad,await pg.evaluate(v=>{try{window.__ht.halftone(new Uint8ClampedArray(4),1,1,v,false);return 'no'}catch(e){return 'err'}},bad),'err');
 await pg.setInputFiles('#f','/tmp/pw/src/noise37.png');
 await pg.waitForFunction(s=>document.getElementById('st').textContent===s,D.ui.w+' x '+D.ui.h+' px');
 await pg.fill('#b','8');await pg.waitForTimeout(300);
 const px=()=>pg.evaluate(()=>{const c=document.getElementById('out');return Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)});
 ck('ht ui exact',await px(),D.ui.exp);
 await pg.fill('#b','5');await pg.check('#inv');await pg.waitForTimeout(400);ck('ht ui inverted exact',await px(),D.ui.expi);
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(400);ck('ht bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 await pg.fill('#b','1');await pg.waitForTimeout(100);
 ck('ht title',(await pg.title()).includes('AItools'),true);ck('ht overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('ht errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
