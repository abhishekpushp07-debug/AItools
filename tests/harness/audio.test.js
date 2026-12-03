const {chromium,firefox}=require('playwright-core');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';
const cases=[];let seed=7;const rnd=()=>{seed=(seed*1103515245+12345)&0x7fffffff;return seed/0x7fffffff};
for(const [f,dur] of [['st44.wav',2.5],['mono22.wav',1.7],['st44.flac',2.5],['st44.mp3',2.55],['loud48.wav',1]]){
  cases.push({f,s:0,e:dur,m:false});cases.push({f,s:0,e:dur,m:true});
  for(let i=0;i<6;i++){const a=+(rnd()*dur*0.8).toFixed(3);const b=+(a+0.01+rnd()*(dur-a-0.01)).toFixed(3);cases.push({f,s:a,e:b,m:i%2==0})}}
fs.writeFileSync('/tmp/pw/audio-cases.json',JSON.stringify(cases));
(async()=>{let fails=0,n=0;
for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'media/audio-trim-wav.html');
 // bad file
 fs.writeFileSync('/tmp/pw/fx/bad.wav','not audio at all');await pg.setInputFiles('#f','/tmp/pw/fx/bad.wav');await pg.waitForFunction(()=>/could not decode/.test(document.getElementById('info').textContent));n++;
 if(!await pg.evaluate(()=>document.getElementById('go').disabled)){fails++;console.log('FAIL go enabled after bad file')}
 for(let i=0;i<cases.length;i++){const c=cases[i];
  await pg.setInputFiles('#f','/tmp/pw/fx/'+c.f);await pg.waitForFunction(()=>/ Hz, /.test(document.getElementById('info').textContent)&&!document.getElementById('go').disabled);
  await pg.fill('#s',String(c.s));await pg.fill('#e',String(c.e));await pg.setChecked('#m',c.m);
  await pg.evaluate(()=>{document.getElementById('dl').hidden=true;window.__audio.last=0});
  await pg.click('#go');await pg.waitForFunction(()=>window.__audio.last>0);
  const b64=await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);const a=new Uint8Array(await r.arrayBuffer());let s='';for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode.apply(null,a.subarray(i,i+8192));return btoa(s)});
  fs.writeFileSync('/tmp/pw/out/'+name+'-'+i+'.wav',Buffer.from(b64,'base64'));n++}
 // validation: end<=start
 await pg.fill('#s','1');await pg.fill('#e','0.5');await pg.click('#go');n++;
 const msg=await pg.textContent('#st');if(!/End must be greater/.test(msg)){fails++;console.log('FAIL validation',msg)}
 if(errs.length){fails++;console.log('FAIL page errors',errs)}
 console.log(name,'done');await b.close()}
 console.log('driver checks',n,'fails',fails);process.exit(fails?1:0)})();
