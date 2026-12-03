const {chromium,firefox}=require('playwright-core');const D=require('./col-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const URL=BASE+'design/color-converter.html';
let f=0,c=0,loose=0;function ck(n,a,b){c++;if(String(a)!==String(b)){f++;if(f<15)console.log('FAIL',n,a,b)}}
function near(n,a,b,t){c++;if(Math.abs(a-b)>t){f++;if(f<15)console.log('FAIL',n,a,b)}}
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true,isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const f0=f,c0=c;const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(URL);await pg.waitForFunction('window.__col');
 const r=await pg.evaluate(D=>{const C=window.__col;return{cs:D.cs.map(x=>({all:C.all(C.parse(x.hex)),ins:x.inputs.map(s=>{const p=C.parse(s);return p&&C.all(p).rgb})})),
   ex:D.extra.map(e=>{const p=C.parse(e[0]);return p&&C.all(p).rgb}),bad:D.bad.map(s=>C.parse(s))}},D);
 D.cs.forEach((x,i)=>{const a=r.cs[i].all;ck('hex '+x.hex,a.hex,x.hex);ck('rgb',a.rgb,x.rgb);
  ['h','s','l'].forEach((k,j)=>near('hsl'+k+x.hex,a.hsl[k],x.hsl[j],1e-9*(k==='h'?360:1)+1e-9));
  ['h','s','v'].forEach((k,j)=>near('hsv'+k+x.hex,a.hsv[k],x.hsv[j],1e-9*360));
  ['c','m','y','k'].forEach((k,j)=>near('cmyk'+k+x.hex,a.cmyk[k],x.cmyk[j],1e-9));
  near('onWhite '+x.hex,a.onWhite,x.onWhite,1e-9);near('onBlack '+x.hex,a.onBlack,x.onBlack,1e-9);
  r.cs[i].ins.forEach((rg,k)=>{ck('input '+x.inputs[k],rg&&rg.join(','),x.rgb.join(','))})});
 D.extra.forEach((e,i)=>ck('extra '+e[0],r.ex[i]&&r.ex[i].join(','),e[1].join(',')));
 D.bad.forEach((s,i)=>ck('bad '+JSON.stringify(s),r.bad[i],null));
 await pg.fill('#in','hsl(210, 40%, 17%)');let t=await pg.innerText('#out');ck('ui hex',/#1a2b3d/i.test(t),true);
 await pg.fill('#in','nope');ck('ui err',/Could not/.test(await pg.innerText('#st')),true);
 await pg.fill('#in','#ffffff');t=await pg.innerText('#out');ck('ui contrast',/1:1 fails/.test(t)&&/21:1 AAA/.test(t),true);
 await pg.fill('#in','#7c5cff');ck('swatch',await pg.evaluate(()=>getComputedStyle(document.getElementById('sw')).backgroundColor),'rgb(124, 92, 255)');
 ck('no errors',errs.length,0);ck('no hscroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'fails',f);process.exit(f?1:0)})();
