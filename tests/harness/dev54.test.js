const {chromium,firefox}=require('playwright-core');const D=require('./dev54-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 // ---- add-caption ----
 {const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'images/add-caption.html');await pg.waitForFunction('window.__calc');
  const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.acc.map(c=>({kind:c.kind,vals:c.vals})));
  D.acc.forEach((c,i)=>ck('ac case '+i,got[i],c.exp));
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.ace.map(c=>({kind:c.kind,vals:c.vals})));
  D.ace.forEach((c,i)=>ck('ac err '+i,egot[i],c.errmsg));
  ck('ac wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
  await pg.setInputFiles('#f','/tmp/pw/src/cap_bg.png');
  await pg.waitForFunction('window.__calc.vals().width>0',{timeout:10000});
  await pg.fill('.f[name="text"]','A quiet morning by the lake.');
  await pg.selectOption('.f[name="size"]','18');await pg.selectOption('.f[name="bar"]','white');await pg.selectOption('.f[name="fg"]','auto');
  await pg.waitForTimeout(200);
  for(const k of ['width','height','bar','lines'])ck('ac ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),String(D.uic[k]));
  ck('ac ui st',(await pg.textContent('#st')).trim(),'');
  const px=await pg.evaluate(()=>{const g=document.getElementById('cv').getContext('2d');const c=g.canvas;
   const at=(x,y)=>Array.from(g.getImageData(x,y,1,1).data.slice(0,3));
   let text=0;for(let y=121;y<c.height-1;y+=2)for(let x=1;x<c.width-1;x+=2){const p=at(x,y);if(p[0]+p[1]+p[2]<720)text++}
   return{w:c.width,h:c.height,imgcorner:at(2,2),barcorner:at(c.width-2,c.height-2),text}});
  ck('ac canvas wh',[px.w,px.h],[D.uic.width,D.uic.height]);
  ck('ac img corner',px.imgcorner,[190,196,204]);
  ck('ac bar corner',px.barcorner,[255,255,255]);
  ck('ac bar text',px.text>5,true);
  ck('ac dl',await pg.$eval('#dl',e=>e.href.startsWith('data:image/png')),true);
  await pg.fill('.f[name="text"]','   ');await pg.waitForTimeout(150);
  ck('ac ui err',(await pg.textContent('#st')).trim(),'Write a caption first');
  ck('ac title',(await pg.title()).includes('AItools'),true);
  ck('ac overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('ac errors',errs,[]);await pg.close()}
 // ---- add-text-to-image ----
 {const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+'images/add-text-to-image.html');await pg.waitForFunction('window.__calc');
  const got=await pg.evaluate(A=>A.map(c=>window.__calc.compute(c.kind,c.vals)),D.atc.map(c=>({kind:c.kind,vals:c.vals})));
  D.atc.forEach((c,i)=>ck('at case '+i,got[i],c.exp));
  const egot=await pg.evaluate(A=>A.map(c=>{const r=window.__calc.compute(c.kind,c.vals);return r.error||'NOERR'}),D.ate.map(c=>({kind:c.kind,vals:c.vals})));
  D.ate.forEach((c,i)=>ck('at err '+i,egot[i],c.errmsg));
  ck('at wrong-kind',await pg.evaluate(()=>window.__calc.compute('bogus',{})),{error:"Unknown kind"});
  await pg.setInputFiles('#f','/tmp/pw/src/cap_bg.png');
  await pg.waitForFunction('window.__calc.vals().width>0',{timeout:10000});
  await pg.fill('.f[name="text"]','Hi');
  await pg.selectOption('.f[name="size"]','24');await pg.selectOption('.f[name="pos"]','c');await pg.selectOption('.f[name="color"]','#ffffff');
  await pg.waitForTimeout(200);
  for(const k of ['width','height','x','y'])ck('at ui '+k,await pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent),String(D.uio[k]));
  ck('at ui st',(await pg.textContent('#st')).trim(),'');
  const px=await pg.evaluate(B=>{const g=document.getElementById('cv').getContext('2d');const c=g.canvas;
   const at=(x,y)=>Array.from(g.getImageData(x,y,1,1).data.slice(0,3));
   const diff=(p,q)=>Math.abs(p[0]-q[0])+Math.abs(p[1]-q[1])+Math.abs(p[2]-q[2]);
   let cornerSame=diff(at(1,1),B)<=3&&diff(at(c.width-2,1),B)<=3&&diff(at(1,c.height-2),B)<=3&&diff(at(c.width-2,c.height-2),B)<=3;
   let centerDiff=diff(at(Math.round(c.width/2),Math.round(c.height/2)),B)>3||diff(at(Math.round(c.width/2)+5,Math.round(c.height/2)),B)>3||diff(at(Math.round(c.width/2)-5,Math.round(c.height/2)),B)>3;
   return{w:c.width,h:c.height,cornerSame,centerDiff}},[190,196,204]);
  ck('at canvas wh',[px.w,px.h],[D.uio.width,D.uio.height]);
  ck('at corners unchanged',px.cornerSame,true);
  ck('at center text',px.centerDiff,true);
  ck('at dl',await pg.$eval('#dl',e=>e.href.startsWith('data:image/png')),true);
  await pg.fill('.f[name="text"]','');await pg.waitForTimeout(150);
  ck('at ui err',(await pg.textContent('#st')).trim(),'Write some text first');
  ck('at title',(await pg.title()).includes('AItools'),true);
  ck('at overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  ck('at errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
