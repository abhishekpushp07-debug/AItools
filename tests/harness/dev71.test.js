const {chromium,firefox}=require('playwright-core');const fs=require('fs');const {execFileSync}=require('child_process');const D=require('./dev71-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<10)console.log('FAIL',m,JSON.stringify(a).slice(0,160),JSON.stringify(b).slice(0,160))}}
const CA=['--no-sandbox','--autoplay-policy=no-user-gesture-required'];
const SRC=fs.statSync('/tmp/pw/src/v69.webm').size;
const GT=[0.5,0.7,0.9,1.1,1.3,1.5,1.7,1.9,2.1,2.3];
const RUNS=[['video-compress','comp',async pg=>{await pg.fill('#p','50');await pg.fill('#b','60')},{w:160,h:120,dur:4,maxbytes:Math.floor(SRC*0.6)},'webm'],
 ['video-converter','vp8',async pg=>{await pg.selectOption('#fm','webm-vp8')},{w:320,h:240,dur:4,codec:'vp8',fmt:'webm'},'webm'],
 ['video-converter','vp9',async pg=>{await pg.selectOption('#fm','webm-vp9')},{w:320,h:240,dur:4,codec:'vp9',fmt:'webm'},'webm'],
 ['video-converter','mp4',async pg=>{await pg.selectOption('#fm','mp4')},{w:320,h:240,dur:4,codec:['h264','vp9','av1'],fmt:'mp4'},'mp4']];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch({firefoxUserPrefs:{'media.autoplay.default':0,'media.autoplay.blocking_policy':0}}),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];
 let pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'media/video-to-gif.html');await pg.waitForFunction('window.__vt');
 for(const c of D.comp){const r=await pg.evaluate(c=>{try{return window.__vt.compressPlan(...c.a)}catch(e){return{error:e.message}}},c);ck('comp '+JSON.stringify(c.a),r,c.out)}
 for(const c of D.gif){const r=await pg.evaluate(c=>{try{return window.__vt.gifPlan(...c.a)}catch(e){return{error:e.message}}},c);ck('gif '+JSON.stringify(c.a),r,c.out)}
 const sup=await pg.evaluate(()=>window.__vt.formats());ck(name+' vp8 supported',sup.includes('webm-vp8'),true);
 // UI errors
 await pg.click('#go');ck('no file',await pg.textContent('#st'),'Choose a video file first');
 fs.writeFileSync('/tmp/pw/src/notvideo.webm','hello world');await pg.setInputFiles('#f','/tmp/pw/src/notvideo.webm');await pg.click('#go');
 await pg.waitForFunction(()=>/could not be read|Could not/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('bad file',await pg.textContent('#st'),'This file could not be read as a video');
 await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await pg.fill('#s','3.5');await pg.click('#go');
 await pg.waitForFunction(()=>/past the end/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('gif range',await pg.textContent('#st'),'The range goes past the end of the video');
 // real GIF
 await pg.fill('#s','0.5');await pg.fill('#d','2');await pg.fill('#fps','5');await pg.fill('#w','160');await pg.click('#go');
 await pg.waitForFunction(()=>/^Done$|past|Could not/.test(document.getElementById('st').textContent),null,{timeout:60000});ck('gif status',await pg.textContent('#st'),'Done');
 let bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});fs.writeFileSync(`/tmp/pw/out/${name}_71.gif`,Buffer.from(bytes));
 let res=JSON.parse(execFileSync('python3',['/tmp/pw/dev71_check.py','gif',`/tmp/pw/out/${name}_71.gif`,JSON.stringify({n:10,w:160,h:120,dcs:20,times:GT})]).toString());for(const [m,ok] of res)ck(name+' gif '+m,ok,true);
 if(res.some(r=>!r[1]))console.log('detail',name,JSON.stringify(res));
 ck(name+' gif dl',await pg.$eval('#dl',e=>e.download),'v69.gif');
 // compress UI error + runs
 pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/video-compress.html');await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await pg.fill('#b','5');await pg.click('#go');
 await pg.waitForFunction(()=>/Bitrate must/.test(document.getElementById('st').textContent),null,{timeout:10000});ck('comp err',await pg.textContent('#st'),'Bitrate must be a whole number from 30 to 20000 kbps');
 for(const [slug,k,setup,exp,ext] of RUNS){
  pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/'+slug+'.html');
  if(k==='vp9'||k==='mp4'){const ok=await pg.evaluate(k=>window.__vt.formats().includes(k==='vp9'?'webm-vp9':'mp4'),k);ck(name+' '+k+' option disabled iff unsupported',await pg.$eval(`#fm option[value="${k==='vp9'?'webm-vp9':'mp4'}"]`,e=>e.disabled),!ok);if(!ok){await pg.close();continue}}
  await pg.setInputFiles('#f','/tmp/pw/src/v69.webm');await setup(pg);
  await pg.click('#go');await pg.waitForFunction(()=>/^Done$|failed|empty|cannot|could not|not supported/i.test(document.getElementById('st').textContent),null,{timeout:60000});
  ck(slug+' '+k+' status',await pg.textContent('#st'),'Done');
  ck(slug+' '+k+' dl ext',(await pg.$eval('#dl',e=>e.download)).endsWith('.'+ext),true);
  const bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});const out=`/tmp/pw/out/${name}_71_${k}.${ext}`;fs.writeFileSync(out,Buffer.from(bytes));
  const res=JSON.parse(execFileSync('python3',['/tmp/pw/dev71_check.py','vid',out,JSON.stringify(exp)]).toString());for(const [m,ok] of res)ck(name+' '+k+' '+m.replace(/[0-9]+$/,''),ok,true);
  if(res.some(r=>!r[1]))console.log('detail',name,k,JSON.stringify(res));
  ck(name+' '+k+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close()}

 // regression: gif-maker LZW width fix (noisy frames, several sizes) + same encoder in video-to-gif
 for(const [pgn,hook] of [['media/gif-maker.html','__gif'],['media/video-to-gif.html','__vt']]){const pgr=await ctx.newPage();await pgr.goto(BASE+pgn);await pgr.waitForFunction('window.'+hook);
  for(const [w,h] of [[64,64],[100,37],[200,150]]){const px=await pgr.evaluate(([hk,w,h])=>{const p=new Uint8ClampedArray(w*h*4);let s=7;for(let i=0;i<p.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;p[i]=s>>8&255;p[i+1]=s>>16&255;p[i+2]=s>>4&255;p[i+3]=255}const e=window[hk].encode||window[hk].encodeGif;return{px:Array.from(p),gif:Array.from(e([p],w,h,5,true))}},[hook,w,h]);
   fs.writeFileSync('/tmp/pw/out/reg.gif',Buffer.from(px.gif));fs.writeFileSync('/tmp/pw/out/reg.json',JSON.stringify(px.px));
   const r=JSON.parse(execFileSync('python3',['/tmp/pw/dev71_reg.py','/tmp/pw/out/reg.gif',String(w),String(h),'/tmp/pw/out/reg.json']).toString());ck(name+' reg '+hook+' '+w+'x'+h,r,[true,0])}
  await pgr.close()}
 ck(name+' errors',pe,[]);await b.close();console.log(name,'done')}
 console.log('TOTAL',n,'FAIL',f)})();
