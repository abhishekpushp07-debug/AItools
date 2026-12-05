const {chromium,firefox}=require('playwright-core');const D=require('./dev57-cases.json');
const {readFileSync}=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
function near(m,a,b,t){n++;let bad=false;
 const fa=x=>Array.isArray(x)?x.map(fa):x;
 const A=fa(a),B=fa(b);
 const flat=x=>Array.isArray(x)?x.flat(Infinity):[x];
 const x=flat(A),y=flat(B);
 if(x.length!==y.length)bad=true;else for(let i=0;i<x.length;i++)if(Math.abs(x[i]-y[i])>t)bad=true;
 if(bad){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'media/audio-waveform.html');await pg.waitForFunction('window.__wave');
 // pure peaks exact check
 ck('peaks pure',await pg.evaluate(()=>window.__wave.peaks([[-1,0.5,-0.5,1]],2)),[[-1,0.5],[-0.5,1]]);
 ck('peaks multich',await pg.evaluate(()=>window.__wave.peaks([[-1,0],[0,0.7]],2)),[[-1,0],[0,0.7]]);
 ck('peaks empty-bucket',await pg.evaluate(()=>window.__wave.peaks([[0.1,0.2]],5)),[[0,0],[0,0],[0.1,0.1],[0,0],[0.2,0.2]]);
 // decode + peaks vs python oracle (tol: float32 ulp)
 for(const c of D.files){
  const bytes=Array.from(readFileSync('/tmp/pw/src/'+c.file));
  const g=await pg.evaluate(bb=>window.__wave.decode(new Uint8Array(bb).buffer),bytes);
  ck(c.file+' meta',[g.sr,g.ch,g.len],[c.sr,c.ch,c.len]);
  for(const bk of ['1','7','50','200']){
   const got=await pg.evaluate(o=>window.__wave.peaks(o.chs,o.b),{chs:g.channels,b:Number(bk)});
   near(c.file+' peaks'+bk,got,c.peaks[bk],2e-7)}
 }
 // error decode
 const eb=Array.from(readFileSync('/tmp/pw/src/t.txt'));
 ck('err decode',(await pg.evaluate(bb=>window.__wave.decode(new Uint8Array(bb).buffer),eb)).error,'Could not decode that audio file');
 // UI
 await pg.setInputFiles('#f','/tmp/pw/src/a_sine.wav');
 await pg.waitForFunction('document.querySelector("dd[data-k=dur]")',{timeout:15000});
 ck('ui dur',await pg.$eval('dd[data-k="dur"]',e=>e.textContent),'0.13 s');
 ck('ui sr',await pg.$eval('dd[data-k="sr"]',e=>e.textContent),'8000 Hz');
 ck('ui ch',await pg.$eval('dd[data-k="ch"]',e=>e.textContent),'1');
 ck('ui n',await pg.$eval('dd[data-k="n"]',e=>e.textContent),'1024');
 ck('ui st',(await pg.textContent('#st')).trim(),'');
 ck('ui card',await pg.$eval('#wcard',e=>e.style.display!=='none'),true);
 ck('ui dl',await pg.$eval('#dl',e=>e.href.startsWith('data:image/png')),true);
 // canvas has waveform pixels (accent color drawn away from center line)
 ck('ui canvas',await pg.evaluate(()=>{const c=document.getElementById('wave');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  for(let i=0;i<d.length;i+=4)if(d[i]===124&&d[i+1]===92&&d[i+2]===255)return true;return false}),true);
 // UI error
 await pg.setInputFiles('#f','/tmp/pw/src/t.txt');
 await pg.waitForFunction('document.getElementById("st").textContent.length>0&&document.getElementById("st").textContent!=="Decoding..."',{timeout:15000});
 ck('ui err',(await pg.textContent('#st')).trim(),'Could not decode that audio file');
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
