const {chromium,firefox}=require('playwright-core');const fs=require('fs');const {execFileSync}=require('child_process');const D=require('./dev66-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
const CA=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{permissions:['microphone','camera']}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{viewport:{width:375,height:700},isMobile:true,permissions:['microphone','camera']}],['firefox',()=>firefox.launch({firefoxUserPrefs:{'media.navigator.streams.fake':true,'media.navigator.permission.disabled':true}}),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];const meta={};
 // --- pure functions
 let pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'images/webcam-photo.html');await pg.waitForFunction('window.__wc');
 for(const c of D.flip){const r=await pg.evaluate(c=>window.__wc.flip(c.w,c.h,c.px),c);ck('flip '+c.w+'x'+c.h,r.out,c.out)}
 for(const c of D.ferr)ck('ferr '+c.err,(await pg.evaluate(c=>window.__wc.flip(c.w,c.h,c.px),c)).error,c.err);
 for(const [k,v] of Object.entries(D.map.cam))ck('cam err '+k,await pg.evaluate(k=>window.__wc.err(k),k),v);
 // mocked rejection through the UI
 for(const [k,v] of Object.entries(D.map.cam)){await pg.addInitScript(()=>{});await pg.evaluate(k=>{navigator.mediaDevices.getUserMedia=()=>Promise.reject({name:k})},k);await pg.click('#start');await pg.waitForFunction(m=>!/Waiting/.test(document.getElementById('st').textContent),null,{timeout:5000});ck('ui cam err '+k,(await pg.textContent('#st')).trim(),v)}
 // --- real fake camera (fresh load)
 await pg.reload();await pg.waitForFunction('window.__wc');
 await pg.click('#start');await pg.waitForFunction('document.getElementById("vd").videoWidth>0',{timeout:15000});
 ck('cam buttons',await pg.evaluate(()=>[document.getElementById('start').disabled,document.getElementById('snap').disabled,document.getElementById('stop').disabled]),[true,false,false]);
 for(const k of ['photo','photo_mirror']){ if(k==='photo_mirror')await pg.check('#mir');
  await pg.click('#snap');await pg.waitForFunction('document.getElementById("dlp").style.display===""&&document.getElementById("st").textContent==="Photo ready"',{timeout:8000});
  const sz=await pg.$eval('dd[data-k="0"]',e=>e.textContent).then(s=>s.split(' x ').map(Number));meta[k+'_size']=sz;
  const bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});fs.writeFileSync(`/tmp/pw/out/${name}_${k}.png`,Buffer.from(bytes));
  await pg.evaluate(()=>{document.getElementById('st').textContent=''})}
 await pg.click('#stop');ck('cam stopped',await pg.evaluate(()=>[document.getElementById('vd').style.display,document.getElementById('snap').disabled]),['none',true]);
 // --- voice recorder
 pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/voice-recorder.html');await pg.waitForFunction('window.__vr');
 for(const [k,v] of Object.entries(D.map.mic))ck('mic err '+k,await pg.evaluate(k=>window.__vr.err(k),k),v);
 ck('ext',await pg.evaluate(()=>[window.__vr.ext('audio/webm;codecs=opus'),window.__vr.ext('audio/ogg;codecs=opus'),window.__vr.ext('audio/mp4')]),['webm','ogg','m4a']);
 for(const [k,v] of Object.entries(D.map.mic)){await pg.evaluate(k=>{navigator.mediaDevices.getUserMedia=()=>Promise.reject({name:k})},k);await pg.click('#start');await pg.waitForFunction(()=>!/Waiting/.test(document.getElementById('st').textContent),null,{timeout:5000});ck('ui mic err '+k,(await pg.textContent('#st')).trim(),v)}
 await pg.reload();await pg.waitForFunction('window.__vr');
 await pg.click('#start');await pg.waitForFunction('document.getElementById("st").textContent==="Recording..."',{timeout:15000});
 ck('rec buttons',await pg.evaluate(()=>[document.getElementById('start').disabled,document.getElementById('stop').disabled]),[true,false]);
 await pg.waitForTimeout(1500);await pg.click('#stop');await pg.waitForFunction('document.getElementById("st").textContent==="Recording ready"',{timeout:10000});
 ck('rec buttons after',await pg.evaluate(()=>[document.getElementById('start').disabled,document.getElementById('stop').disabled]),[false,true]);
 meta.shown_secs=parseFloat(await pg.$eval('dd[data-k="0"]',e=>e.textContent));meta.rec_size=parseInt(await pg.$eval('dd[data-k="1"]',e=>e.textContent));
 const fmt=await pg.$eval('dd[data-k="2"]',e=>e.textContent);ck('fmt audio',/^audio\//.test(fmt),true);ck('dl name',await pg.$eval('#dl',e=>e.download),'recording.'+(/ogg/.test(fmt)?'ogg':/mp4/.test(fmt)?'m4a':'webm'));
 const bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});fs.writeFileSync(`/tmp/pw/out/${name}_rec.bin`,Buffer.from(bytes));
 fs.writeFileSync(`/tmp/pw/out/${name}_meta.json`,JSON.stringify(meta));
 const res=JSON.parse(execFileSync('python3',['/tmp/pw/dev66_check.py',name]).toString());for(const [m,ok] of res)ck(name+' '+m,ok,true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',pe,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
