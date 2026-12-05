const {chromium,firefox}=require('playwright-core');const fs=require('fs');const {execFileSync}=require('child_process');const D=require('./dev70-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<10)console.log('FAIL',m,JSON.stringify(a).slice(0,160),JSON.stringify(b).slice(0,160))}}
const CA=['--no-sandbox','--autoplay-policy=no-user-gesture-required'];
const RUNS=[['video-crop','crop',async pg=>{await pg.fill('#x','40');await pg.fill('#y','30');await pg.fill('#w','160');await pg.fill('#h','120')},{audio:1,w:160,h:120,dur:4,ref:'crop=160:120:40:30',wrong:['crop=160:120:0:0','crop=160:120:160:120']}],
 ['video-rotate','r90',async pg=>{await pg.selectOption('#r','90')},{audio:1,w:240,h:320,dur:4,ref:'transpose=1',wrong:['transpose=2','hflip,vflip','']}],
 ['video-rotate','r180',async pg=>{await pg.selectOption('#r','180')},{audio:1,w:320,h:240,dur:4,ref:'hflip,vflip',wrong:['','hflip','vflip']}],
 ['video-rotate','r270',async pg=>{await pg.selectOption('#r','270')},{audio:1,w:240,h:320,dur:4,ref:'transpose=2',wrong:['transpose=1','hflip,vflip','']}],
 ['video-speed','fast',async pg=>{await pg.fill('#r','2')},{audio:1,w:320,h:240,dur:2}],
 ['video-speed','slow',async pg=>{await pg.fill('#r','0.5')},{audio:1,w:320,h:240,dur:8}]];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch({firefoxUserPrefs:{'media.autoplay.default':0,'media.autoplay.blocking_policy':0}}),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];
 let pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'media/video-crop.html');await pg.waitForFunction('window.__vt');
 for(const c of D.crop){const r=await pg.evaluate(c=>{try{return window.__vt.cropRect(...c.a)}catch(e){return{error:e.message}}},c);ck('crop '+JSON.stringify(c.a),r,c.out)}
 for(const c of D.rot){const r=await pg.evaluate(c=>{try{return window.__vt.rotDims(...c.a)}catch(e){return{error:e.message}}},c);ck('rot '+JSON.stringify(c.a),r,c.out)}
 for(const c of D.rate){const r=await pg.evaluate(c=>{try{return{v:window.__vt.rate(c.a)}}catch(e){return{error:e.message}}},c);ck('rate '+c.a,r,c.out)}
 pg.close();pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/video-crop.html');
 await pg.click('#go');ck('no file',await pg.textContent('#st'),'Choose a video file first');
 fs.writeFileSync('/tmp/pw/src/notvideo.webm','hello world');await pg.setInputFiles('#f','/tmp/pw/src/notvideo.webm');await pg.click('#go');
 await pg.waitForFunction(()=>/could not be read/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('bad file',await pg.textContent('#st'),'This file could not be read as a video');
 await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await pg.fill('#w','400');await pg.click('#go');
 await pg.waitForFunction(()=>/outside/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('crop outside',await pg.textContent('#st'),'The crop area is outside the video');
 pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/video-speed.html');await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await pg.fill('#r','9');await pg.click('#go');
 await pg.waitForFunction(()=>/Speed must/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('speed bad',await pg.textContent('#st'),'Speed must be from 0.25 to 4');
 for(const [slug,k,setup,exp] of RUNS){
  pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/'+slug+'.html');await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await setup(pg);
  await pg.click('#go');await pg.waitForFunction(()=>/^Done$|failed|empty|cannot|could not/i.test(document.getElementById('st').textContent),null,{timeout:60000});
  ck(slug+' '+k+' status',await pg.textContent('#st'),'Done');
  ck(slug+' '+k+' ui',await pg.evaluate(()=>[document.getElementById('go').disabled,document.getElementById('dlp').style.display,document.getElementById('dl').download]),[false,'',await pg.evaluate(()=>document.getElementById('dl').download)]);
  const bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});fs.writeFileSync(`/tmp/pw/out/${name}_70_${k}.webm`,Buffer.from(bytes));
  const res=JSON.parse(execFileSync('python3',['/tmp/pw/dev70_check.py',name,k,JSON.stringify(exp)]).toString());for(const [m,ok] of res)ck(name+' '+k+' '+m.replace(/[0-9.]+$/,''),ok,true);
  if(res.some(r=>!r[1]))console.log('detail',name,k,JSON.stringify(res));
  ck(name+' '+k+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close()}
 ck(name+' errors',pe,[]);await b.close();console.log(name,'done')}
 console.log('TOTAL',n,'FAIL',f)})();
