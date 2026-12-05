const {chromium,firefox}=require('playwright-core');const D=require('./dev68-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,150),JSON.stringify(b).slice(0,150))}}
function cmp(m,a,b){n++;let bad=a.length!==b.length,i=0;if(!bad)for(;i<b.length;i++)if(a[i]!==b[i]){bad=true;break}if(bad){f++;if(f<8)console.log('FAIL',m,'at',i,a[i],b[i])}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pe=[];
 for(const [slug,hook,key,errk,uk] of [['screenshot-studio','__ss','ss','sserr','ss'],['photo-editor','__pe','pe','peerr','pe']]){
  const pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));await pg.goto(BASE+'images/'+slug+'.html');await pg.waitForFunction('window.'+hook);
  for(const [i,c] of D[key].entries()){const r=await pg.evaluate(([h,c])=>window[h].run(c.w,c.h,c.px,c.o),[hook,c]);ck(slug+i+' ok',r.error,undefined);ck(slug+i+' dims',[r.w,r.h],[c.W,c.H]);cmp(slug+i+' px',r.out||[],c.out)}
  for(const [o2,e] of D[errk])ck(slug+' err '+e.slice(0,20),(await pg.evaluate(([h,o2])=>window[h].run(2,2,new Array(16).fill(0),o2),[hook,o2])).error,e);
  for(const c of D.imgerr)ck(slug+' imgerr',(await pg.evaluate(([h,c])=>window[h].run(c.w,c.h,c.px,Object.assign({pad:'5',bg:'#000',bg2:'',bw:'0',bc:'#fff',br:'0',ct:'0',sa:'0',rot:'0'})),[hook,c])).error,c.err);
  await pg.setInputFiles('#f','/tmp/pw/src/ed_in.png');await pg.waitForFunction('document.querySelector("dd[data-k=\\"0\\"]")',{timeout:15000});
  const U=D.ui[uk];
  if(slug==='screenshot-studio'){for(const [nm,v] of Object.entries({pad:'20',bg:'#112233',bg2:'#ffeedd',bw:'4',bc:'#ff00aa'}))await pg.fill('[name='+nm+']',v)}
  else{await pg.fill('[name=br]','12');await pg.fill('[name=ct]','-20');await pg.fill('[name=sa]','35');await pg.check('[name=fh]');await pg.selectOption('[name=rot]','90')}
  await pg.waitForTimeout(400);
  ck(slug+' ui size',await pg.$eval('dd[data-k="0"]',e=>e.textContent),U.W+' x '+U.H);
  const px=await pg.evaluate(()=>{const c=document.getElementById('cv');return Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)});cmp(slug+' ui px',px,U.out);
  await pg.waitForFunction('document.getElementById("dlp").style.display===""');
  ck(slug+' ui png',await pg.evaluate(async()=>{const r=await fetch(document.getElementById('dl').href);const b=new Uint8Array(await r.arrayBuffer());return [b[0],b[1],b[2],b[3]]}),[137,80,78,71]);
  await pg.fill('[name='+(slug==='photo-editor'?'br':'pad')+']','9999');await pg.waitForTimeout(200);ck(slug+' ui err',/whole number/.test(await pg.textContent('#st')),true);
  await pg.setInputFiles('#f',{name:'x.png',mimeType:'image/png',buffer:Buffer.from('nope')});await pg.waitForFunction('document.getElementById("st").textContent==="Could not read that image"',{timeout:8000});
  ck(slug+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close()}
 ck('errors',pe,[]);console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
