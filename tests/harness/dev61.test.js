const {chromium,firefox}=require('playwright-core');const D=require('./dev61-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
const B=s=>Array.from(Buffer.from(s,'base64'));
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [slug,hook,key,errs,ek] of [['audio-converter','__aconv','conv','cerr','o'],['audio-pitch','__apitch','pit','perr','o']]){
  const pg=await ctx.newPage();const pe=[];pg.on('pageerror',e=>pe.push(e.message));
  await pg.goto(BASE+'media/'+slug+'.html');await pg.waitForFunction('window.'+hook);
  for(const c of D[key]){const r=await pg.evaluate(([h,a])=>window[h].run(a.chs,a.sr,a.o),[hook,{chs:D.inputs[c.file],sr:c.sr,o:c.o}]);
   ck(c.file+JSON.stringify(c.o),r.bytes,B(c.bytes));ck('frames',r.frames,c.frames);if(key==='conv'){ck('rate',r.rate,c.rate);ck('ch',r.ch,c.ch)}}
  for(const [o2,e] of D[errs])ck('err '+JSON.stringify(o2),(await pg.evaluate(([h,a,o])=>window[h].run(a.chs,a.sr,o),[hook,{chs:D.inputs['a_sine.wav'],sr:8000},o2])).error,e);
  ck('no audio',(await pg.evaluate(([h,o])=>window[h].run([[]],8000,o),[hook,D[errs][0][0]])).error!==undefined,true);
  // UI
  await pg.setInputFiles('#f','/tmp/pw/src/a_stereo.wav');await pg.waitForFunction('document.querySelector("dd[data-k=\\"0\\"]")',{timeout:15000});
  if(slug==='audio-converter'){ck('ui ch',await pg.$eval('dd[data-k="0"]',e=>e.textContent),'2');ck('ui rate',await pg.$eval('dd[data-k="1"]',e=>e.textContent),'44100 Hz');ck('ui size',await pg.$eval('dd[data-k="4"]',e=>e.textContent),'2044 bytes');
   await pg.check('[name=mono]');await pg.fill('[name=rate]','22050');await pg.selectOption('[name=bits]','8');await pg.waitForTimeout(200);
   ck('ui mono frames',await pg.$eval('dd[data-k="2"]',e=>e.textContent),'250');ck('ui size2',await pg.$eval('dd[data-k="4"]',e=>e.textContent),'294 bytes');
   await pg.fill('[name=rate]','5');await pg.waitForTimeout(200);ck('ui err',(await pg.textContent('#st')).trim(),'Sample rate must be a whole number from 3000 to 192000');}
  else{ck('ui frames',await pg.$eval('dd[data-k="2"]',e=>e.textContent),'445');ck('ui rate',await pg.$eval('dd[data-k="1"]',e=>e.textContent),'44100 Hz');
   await pg.fill('[name=semi]','x');await pg.waitForTimeout(200);ck('ui err',(await pg.textContent('#st')).trim(),'Semitones must be a number from -12 to 12');}
  await pg.fill('[name='+(slug==='audio-pitch'?'semi':'rate')+']',slug==='audio-pitch'?'0':'');await pg.waitForTimeout(200);
  ck('ui dl',await pg.$eval('#dl',e=>e.href.startsWith('blob:')),true);
  ck('ui dl bytes',await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);return (await r.arrayBuffer()).byteLength>44}),true);
  await pg.setInputFiles('#f','/tmp/pw/src/t.txt');await pg.waitForFunction('document.getElementById("st").textContent.length>0&&document.getElementById("st").textContent!=="Decoding..."',{timeout:15000});
  ck('ui bad file',(await pg.textContent('#st')).trim(),'Could not decode that audio file');
  ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',pe,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
