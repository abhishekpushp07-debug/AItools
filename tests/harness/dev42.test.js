const {chromium,firefox}=require('playwright-core');const D=require('./dev42-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/meme-generator.html');await pg.waitForFunction('window.__meme');
 const r=await pg.evaluate(A=>A.map(c=>{try{return window.__meme.layout(c[0],c[1],c[2],c[3])}catch(e){return 'ERR'}}),D.L);
 D.L.forEach((c,i)=>ck('meme case '+i,r[i],c[4]));
 await pg.setInputFiles('#f','/tmp/pw/src/meme_bg.png');await pg.waitForFunction(()=>document.getElementById('st').textContent==='200 x 120 px');
 const band=(y0,y1)=>pg.evaluate(([a,b])=>{const c=document.getElementById('out');const d=c.getContext('2d').getImageData(0,a,c.width,b-a).data;let w=0,k=0;for(let i=0;i<d.length;i+=4){if(d[i]>230&&d[i+1]>230&&d[i+2]>230)w++;if(d[i]<20&&d[i+1]<20&&d[i+2]<20)k++}return [w,k]},[y0,y1]);
 const px=()=>pg.evaluate(()=>{const c=document.getElementById('out');return Array.from(c.getContext('2d').getImageData(100,60,1,1).data)});
 ck('meme blank untouched band',await band(0,120),[0,0]);ck('meme blank center',await px(),[40,90,160,255]);
 await pg.fill('#top','HI THERE');await pg.waitForTimeout(300);let t=await band(0,40),m=await band(45,75),bo=await band(80,120);
 ck('meme top has white',t[0]>20,true);ck('meme top has outline',t[1]>10,true);ck('meme middle untouched',await px(),[40,90,160,255]);ck('meme bottom blank',bo,[0,0]);
 await pg.fill('#top','');await pg.fill('#bot','LOW TEXT');await pg.waitForTimeout(300);t=await band(0,40);bo=await band(80,120);ck('meme top now blank',t,[0,0]);ck('meme bottom has white',bo[0]>20,true);
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(500);ck('meme bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 ck('meme title',(await pg.title()).includes('AItools'),true);ck('meme overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('meme errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
