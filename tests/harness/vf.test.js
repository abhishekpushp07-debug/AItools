const {chromium,firefox}=require('playwright-core');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const FRAMES=[0,1,2,5,9,14,15,16,22,29,7,3,28,11];
fs.writeFileSync('/tmp/pw/vf-frames.json',JSON.stringify(FRAMES));
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--autoplay-policy=no-user-gesture-required']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'media/video-frame.html');await pg.waitForFunction('window.__vf');
 fs.writeFileSync('/tmp/pw/fx/bad.webm','not a video');await pg.setInputFiles('#f','/tmp/pw/fx/bad.webm');await pg.waitForFunction(()=>/could not play/.test(document.getElementById('info').textContent),null,{timeout:8000});n++;
 ck('go disabled after bad',await pg.evaluate(()=>document.getElementById('go').disabled),true);
 await pg.setInputFiles('#f','/tmp/pw/fx/v.webm');await pg.waitForFunction(()=>!document.getElementById('go').disabled,null,{timeout:10000});
 ck('info',await pg.textContent('#info'),'v.webm: 320 x 240, 3.000 s');
 for(const k of FRAMES){const t=(k+0.5)/10;
  const r=await pg.evaluate(async t=>{const r=await window.__vf.capture(t,'image/png');const bm=await createImageBitmap(r.blob);const c=document.createElement('canvas');c.width=bm.width;c.height=bm.height;const x=c.getContext('2d');x.drawImage(bm,0,0);
    const px=(X,Y)=>[...x.getImageData(X,Y,1,1).data].slice(0,3);return {w:r.width,h:r.height,type:r.blob.type,c:[px(160,120),px(10,10),px(310,230)]}},t);
  fs.writeFileSync('/tmp/pw/out/vf-'+name+'-'+k+'.json',JSON.stringify(r));n++;}
 // UI capture formats
 for(const [fmt,ext,mime] of [['image/png','png','image/png'],['image/jpeg','jpg','image/jpeg'],['image/webp','webp','image/webp']]){
  await pg.fill('#t','1.25');await pg.selectOption('#fmt',fmt);await pg.click('#go');await pg.waitForFunction(()=>/ at /.test(document.getElementById('msg').textContent),null,{timeout:8000});
  const dl=await pg.evaluate(()=>({href:document.getElementById('dl').download,msg:document.getElementById('msg').textContent}));
  ck('ui '+fmt+' name',dl.href.startsWith('v-')&&dl.href.endsWith('.'+ext),true);ck('ui '+fmt+' msg',/^320 x 240 at 1\.2\d\d s$/.test(dl.msg),true);
  const ty=await pg.evaluate(async()=>(await (await fetch(document.getElementById('dl').href)).blob()).type);ck('ui '+fmt+' mime',ty,mime);
  await pg.evaluate(()=>{document.getElementById('msg').textContent=''})}
 // step buttons
 await pg.fill('#st','0.1');await pg.evaluate(()=>window.__vf.seek(1.0));await pg.click('#next');await pg.waitForTimeout(300);
 ck('step forward',Math.abs(await pg.evaluate(()=>window.__vf.video.currentTime)-1.1)<0.02,true);
 await pg.click('#prev');await pg.click('#prev');await pg.waitForTimeout(300);ck('step back',Math.abs(await pg.evaluate(()=>window.__vf.video.currentTime)-0.9)<0.02,true);
 ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('driver checks',n,'fails',f);process.exit(f?1:0)})();
