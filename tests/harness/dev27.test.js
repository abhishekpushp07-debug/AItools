const {chromium,firefox}=require('playwright-core');const D=require('./dev27-cases.json');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 let pg=await ctx.newPage();let errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/image-to-ascii.html');await pg.waitForFunction('window.__ascii');
 const r=await pg.evaluate(A=>A.map(c=>window.__ascii.map(Uint8ClampedArray.from(c[0]),c[1],c[2],c[3],c[4])),D.A);
 D.A.forEach((c,i)=>ck('ascii '+c[3]+c[4],r[i],c[5]));
 await pg.setInputFiles('#f','/tmp/pw/src/halves.png');await pg.fill('#cols','20');await pg.waitForFunction("document.getElementById('st').textContent==='Done.'");
 await pg.evaluate(()=>document.getElementById('cols').dispatchEvent(new Event('input')));await pg.waitForTimeout(300);
 let t=await pg.textContent('#out');let ls=t.split('\n');ck('ascii lines',ls.length,5);ck('ascii width',ls.every(l=>l.length===20),true);ck('ascii left',ls.every(l=>l[0]==='@'),true);ck('ascii right',ls.every(l=>l[19]===' '),true);
 await pg.check('#inv');await pg.waitForTimeout(400);t=await pg.textContent('#out');ls=t.split('\n');ck('ascii inv left',ls.every(l=>l[0]===' '),true);ck('ascii inv right',ls.every(l=>l[19]==='@'),true);
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(400);ck('ascii bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 ck('ascii title',(await pg.title()).includes('AItools'),true);ck('ascii overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('ascii errors',errs,[]);await pg.close();
 pg=await ctx.newPage();errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/pixel-art-maker.html');await pg.waitForFunction('window.__pix');
 const p=await pg.evaluate(P=>P.map(c=>Array.from(window.__pix.pixelate(Uint8ClampedArray.from(c[0]),c[1],c[2],c[3]))),D.P);
 D.P.forEach((c,i)=>ck('pix '+c[1]+'x'+c[2]+' b'+c[3],p[i],c[4]));
 ck('pix bad',await pg.evaluate(()=>{try{window.__pix.pixelate(new Uint8ClampedArray(4),1,1,0);return 'no'}catch(e){return 'err'}}),'err');
 await pg.setInputFiles('#f','/tmp/pw/src/noise37.png');await pg.waitForFunction("document.getElementById('st').textContent==='37 x 23 px'");
 await pg.fill('#b','8');await pg.waitForTimeout(300);
 const px=await pg.evaluate(()=>{const c=document.getElementById('out');return Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)});ck('pix ui exact',px,D.noise.exp);
 ck('pix title',(await pg.title()).includes('AItools'),true);ck('pix overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('pix errors',errs,[]);await pg.close();
 pg=await ctx.newPage();errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/text-favicon-generator.html');await pg.waitForFunction('window.__fav');
 const T=await pg.evaluate(()=>{const o=(t,r,s)=>{const c=window.__fav.render({text:t,bg:'#336699',fg:'#ffffff',size:s,radius:r});const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let fg=0;for(let i=0;i<d.length;i+=4)if(d[i]>200&&d[i+1]>200&&d[i+2]>200&&d[i+3]===255)fg++;return{w:c.width,h:c.height,c0:Array.from(d.slice(0,4)),c1:Array.from(d.slice((c.width*2+2)*4,(c.width*2+2)*4+4)),fg}};
  return{sq:o('A',0,64),rd:o('A',50,64),none:o('',0,32),big:o('ABC',20,512),emoji:o('😀',10,48)}});
 ck('fav size',[T.sq.w,T.sq.h,T.big.w],[64,64,512]);ck('fav sq corner',T.sq.c0,[51,102,153,255]);ck('fav round corner',T.rd.c0[3],0);ck('fav inner',T.sq.c1,[51,102,153,255]);ck('fav text drawn',T.sq.fg>20&&T.big.fg>100,true);ck('fav no text',T.none.fg,0);
 ck('fav bad',await pg.evaluate(()=>{try{window.__fav.render({text:'A',bg:'red',fg:'#fff',size:64,radius:0});return 'no'}catch(e){return 'err'}}),'err');
 await pg.fill('input[name=size]','9');await pg.waitForTimeout(100);ck('fav ui err',(await pg.textContent('#st')).startsWith('Error'),true);
 ck('fav title',(await pg.title()).includes('AItools'),true);ck('fav overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('fav errors',errs,[]);await pg.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
