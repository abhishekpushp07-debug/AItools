const {chromium,firefox}=require('playwright-core');const D=require('./dev58-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
function near(m,a,b){n++;let bad=a.length!==b.length;if(!bad)for(let i=0;i<a.length&&!bad;i++){if(a[i].length!==b[i].length){bad=true;break}for(let k=0;k<a[i].length;k++)if(Math.abs(a[i][k]-b[i][k])>1e-9*Math.max(1,Math.abs(b[i][k]))){bad=true;break}}
 if(bad){f++;if(f<8)console.log('FAIL',m)}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'media/audio-spectrogram.html');await pg.waitForFunction('window.__spec');
 for(const c of D.cases){const r=await pg.evaluate(o=>window.__spec.stft(o.chs,o.N,o.hop),c);ck(c.file+c.N+'/'+c.hop+' ok',r.error,undefined);near(c.file+' '+c.N+'/'+c.hop,r.mags||[],c.mags)}
 for(const [i,p] of D.plans.entries()){const r=await pg.evaluate(v=>window.__spec.plan(v),p.v);ck('plan '+i,p.err?r.error:r,p.err||p.exp)}
 ck('wrong stft err',(await pg.evaluate(()=>window.__spec.stft([[0,1]],512,256))).error,'Audio is shorter than the FFT size');
 // UI
 await pg.setInputFiles('#f','/tmp/pw/src/a_sine.wav');await pg.waitForFunction('document.querySelector("dd[data-k=frames]")',{timeout:15000});
 ck('ui frames',await pg.$eval('dd[data-k="frames"]',e=>e.textContent),'3');
 ck('ui bins',await pg.$eval('dd[data-k="bins"]',e=>e.textContent),'257');
 ck('ui res',await pg.$eval('dd[data-k="res"]',e=>e.textContent),'15.63 Hz');
 ck('ui dur',await pg.$eval('dd[data-k="dur"]',e=>e.textContent),'0.13 s');
 ck('ui dl',await pg.$eval('#dl',e=>e.href.startsWith('data:image/png')),true);
 ck('ui canvas',await pg.evaluate(()=>{const c=document.getElementById('spec');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=0;i<d.length;i+=4)if(d[i]>100)return true;return false}),true);
 await pg.fill('.f[name=hop]','0');await pg.waitForTimeout(200);
 ck('ui hop err',(await pg.textContent('#st')).trim(),'Hop must be from 1 to the FFT size');
 await pg.fill('.f[name=hop]','128');await pg.selectOption('.f[name=fft]','1024');await pg.waitForTimeout(200);
 ck('ui short err',(await pg.textContent('#st')).trim(),'');
 await pg.setInputFiles('#f','/tmp/pw/src/t.txt');await pg.waitForFunction('document.getElementById("st").textContent.length>0&&document.getElementById("st").textContent!=="Decoding..."',{timeout:15000});
 ck('ui bad file',(await pg.textContent('#st')).trim(),'Could not decode that audio file');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
