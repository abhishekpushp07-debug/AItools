const {chromium,firefox}=require('playwright-core');const fs=require('fs');const {execFileSync}=require('child_process');const D=require('./dev67-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
const CA=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'];
async function rec(pg,name,key,audio){
 if(audio)await pg.check('#aud');
 await pg.click('#start');await pg.waitForFunction('document.getElementById("st").textContent==="Recording..."',{timeout:15000});
 ck(key+' btns',await pg.evaluate(()=>[document.getElementById('start').disabled,document.getElementById('stop').disabled]),[true,false]);
 await pg.waitForTimeout(1800);await pg.click('#stop');await pg.waitForFunction('document.getElementById("st").textContent==="Recording ready"',{timeout:10000});
 const g=k=>pg.$eval('dd[data-k="'+k+'"]',e=>e.textContent);
 const meta={secs:parseFloat(await g(0)),size:parseInt(await g(1)),res:await g(3),audio};const fmt=await g(2);
 ck(key+' fmt',/^video\//.test(fmt),true);ck(key+' dl name',await pg.$eval('#dl',e=>e.download),(pg.url().includes('webcam')?'webcam-recorder':'screen-recorder')+'.'+(/mp4/.test(fmt)?'mp4':'webm'));
 ck(key+' video el',await pg.$eval('#pv',e=>e.style.display),'');
 const bytes=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return Array.from(new Uint8Array(await r.arrayBuffer()))});
 fs.writeFileSync(`/tmp/pw/out/${key}_rec.bin`,Buffer.from(bytes));fs.writeFileSync(`/tmp/pw/out/${key}_meta.json`,JSON.stringify(meta));
 for(const [m,ok] of JSON.parse(execFileSync('python3',['/tmp/pw/dev67_check.py',key]).toString()))ck(key+' '+m,ok,true)}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{permissions:['microphone','camera']}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:CA}),{viewport:{width:375,height:700},isMobile:true,permissions:['microphone','camera']}],['firefox',()=>firefox.launch({firefoxUserPrefs:{'media.navigator.streams.fake':true,'media.navigator.permission.disabled':true}}),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];
 for(const [slug,map,api,page] of [['webcam-recorder',D.cam,'getUserMedia','webcam'],['screen-recorder',D.scr,'getDisplayMedia','screen']]){
  const pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'media/'+slug+'.html');await pg.waitForFunction('window.__vrec');
  for(const [k,v] of Object.entries(map))ck(page+' err '+k,await pg.evaluate(k=>window.__vrec.err(k),k),v);
  for(const [m,e] of D.ext)ck('ext '+m,await pg.evaluate(m=>window.__vrec.ext(m),m),e);
  for(const [k,v] of Object.entries(map)){await pg.evaluate(([a,k])=>{navigator.mediaDevices[a]=()=>Promise.reject({name:k})},[api,k]);await pg.click('#start');await pg.waitForFunction(()=>!/Waiting/.test(document.getElementById('st').textContent),null,{timeout:5000});ck('ui '+page+' err '+k,(await pg.textContent('#st')).trim(),v)}
  await pg.evaluate(a=>{delete navigator.mediaDevices[a];Object.defineProperty(navigator.mediaDevices,a,{value:undefined,configurable:true})},api);await pg.click('#start');await pg.waitForTimeout(150);
  ck(page+' unsupported',(await pg.textContent('#st')).trim(),page==='webcam'?'This browser cannot record video':'This browser cannot record the screen');
  await pg.reload();await pg.waitForFunction('window.__vrec');
  if(page==='screen'){await pg.evaluate(()=>{const c=document.createElement('canvas');c.width=320;c.height=240;const g=c.getContext('2d');let i=0;setInterval(()=>{g.fillStyle='hsl('+(i*17%360)+',80%,50%)';g.fillRect(0,0,320,240);g.fillStyle='#fff';g.fillRect((i*9)%300,50,20,20);i++},40);navigator.mediaDevices.getDisplayMedia=()=>Promise.resolve(c.captureStream(25))});await rec(pg,name,name+'_scr',false)}
  else await rec(pg,name,name+'_cam',true);
  ck('overflow '+page,await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close()}
 ck('errors',pe,[]);console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
