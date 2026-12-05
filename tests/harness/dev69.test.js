const {chromium,firefox}=require('playwright-core');const fs=require('fs');const {execFileSync}=require('child_process');const D=require('./dev69-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<10)console.log('FAIL',m,JSON.stringify(a).slice(0,160),JSON.stringify(b).slice(0,160))}}
const CA=['--no-sandbox','--autoplay-policy=no-user-gesture-required'];
const RUNS=[['video-trim','trim',async pg=>{await pg.fill('#s','1');await pg.fill('#e','3')},{video:1,audio:1,w:320,h:240,dur:2}],
 ['video-resize','rs1',async pg=>{await pg.fill('#w','160')},{video:1,audio:1,w:160,h:120,dur:4}],
 ['video-resize','rs2',async pg=>{await pg.fill('#w','100');await pg.fill('#h','50');await pg.uncheck('#k')},{video:1,audio:1,w:100,h:50,dur:4}],
 ['mute-video','mute',async pg=>{},{video:1,audio:0,w:320,h:240,dur:4}],
 ['extract-audio','aud',async pg=>{},{video:0,audio:1,dur:4}]];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch({firefoxUserPrefs:{'media.autoplay.default':0,'media.autoplay.blocking_policy':0}}),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];
 let pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'media/video-resize.html');await pg.waitForFunction('window.__vt');
 for(const c of D.dims){const r=await pg.evaluate(c=>{try{return window.__vt.dims(c.sw,c.sh,c.w,c.h,c.k)}catch(e){return{error:e.message}}},c);ck('dims '+JSON.stringify(c),r,c.out)}
 for(const c of D.range){const r=await pg.evaluate(c=>{try{return{v:window.__vt.range(c.dur,c.s,c.e)}}catch(e){return{error:e.message}}},c);ck('range '+JSON.stringify(c),r,c.out)}
 // UI errors
 await pg.click('#go');ck('no file',await pg.textContent('#st'),'Choose a video file first');
 fs.writeFileSync('/tmp/pw/src/notvideo.webm','hello world');await pg.setInputFiles('#f','/tmp/pw/src/notvideo.webm');await pg.click('#go');
 await pg.waitForFunction(()=>/could not be read/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('bad file',await pg.textContent('#st'),'This file could not be read as a video');
 await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await pg.fill('#w','5');await pg.click('#go');
 await pg.waitForFunction(()=>/Width must/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('bad width',await pg.textContent('#st'),'Width must be a whole number from 16 to 4096');
 pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/video-trim.html');await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await pg.fill('#e','9');await pg.click('#go');
 await pg.waitForFunction(()=>/End is after/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('trim end',await pg.textContent('#st'),'End is after the end of the video');
 for(const [slug,k,setup,exp] of RUNS){
  pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/'+slug+'.html');await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await setup(pg);
  await pg.click('#go');await pg.waitForFunction(()=>/^Done$|failed|empty|cannot|could not/i.test(document.getElementById('st').textContent),null,{timeout:40000});
  ck(slug+' '+k+' status',await pg.textContent('#st'),'Done');
  ck(slug+' '+k+' ui',await pg.evaluate(()=>[document.getElementById('go').disabled,document.getElementById('dlp').style.display,document.getElementById('dl').download]),[false,'',await pg.evaluate(()=>document.getElementById('dl').download)]);
  const bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});fs.writeFileSync(`/tmp/pw/out/${name}_69_${k}.webm`,Buffer.from(bytes));
  const res=JSON.parse(execFileSync('python3',['/tmp/pw/dev69_check.py',name,k,JSON.stringify(exp)]).toString());for(const [m,ok] of res)ck(name+' '+k+' '+m.replace(/[0-9.]+$/,''),ok,true);
  if(res.some(r=>!r[1]))console.log('detail',name,k,JSON.stringify(res));
  ck(name+' '+k+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close()}
 ck(name+' errors',pe,[]);await b.close();console.log(name,'done')}
 console.log('TOTAL',n,'FAIL',f)})();
