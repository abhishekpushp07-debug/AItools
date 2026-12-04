const {chromium,firefox}=require('playwright-core');const D=require('./dev41-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/sprite-sheet-generator.html');await pg.waitForFunction('window.__sp');
 const r=await pg.evaluate(A=>A.map(c=>{try{return window.__sp.layout(c[0],c[1],c[2])}catch(e){return 'ERR'}}),D.L);
 D.L.forEach((c,i)=>ck('sp case '+i,r[i],c[3]));
 await pg.setInputFiles('#f',['sp_red','sp_green','sp_blue'].map(x=>'/tmp/pw/src/'+x+'.png'));
 await pg.fill('#cols','2');await pg.fill('#pad','3');
 await pg.waitForFunction(s=>document.getElementById('st').textContent===s,D.ui.lay.w+' x '+D.ui.lay.h+' px, 3 images');
 const px=await pg.evaluate(()=>{const c=document.getElementById('out');return Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)});
 ck('sp ui pixels exact',px,D.ui.px);
 const j=JSON.parse(await pg.inputValue('#json'));ck('sp json size',[j.width,j.height],[D.ui.lay.w,D.ui.lay.h]);
 ck('sp json frames',j.frames,D.ui.lay.items.map((it,i)=>({name:D.ui.names[i],x:it.x,y:it.y,w:it.w,h:it.h})));
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(500);ck('sp bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 ck('sp title',(await pg.title()).includes('AItools'),true);ck('sp overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('sp errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
