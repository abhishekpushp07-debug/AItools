const {chromium,firefox}=require('playwright-core');const D=require('./dev46-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,120),JSON.stringify(b).slice(0,120))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/photo-to-sketch.html');await pg.waitForFunction('window.__sketch');
 for(const [i,c] of D.cases.entries()){
  const rgba=[];for(let k=0;k<c.in.length;k+=3)rgba.push(c.in[k],c.in[k+1],c.in[k+2],255);
  const got=await pg.evaluate(A=>{const r=window.__sketch.process(new Uint8Array(A.rgba),A.w,A.h,A.rad);const o=[];for(let k=0;k<r.length;k+=4)o.push(r[k]);return o},{rgba,w:c.w,h:c.h,rad:c.rad});
  let bad=-1;for(let k=0;k<got.length;k++)if(got[k]!==c.exp[k]){bad=k;break}
  ck('case '+i+' full',bad,-1);
 }
 // UI end-to-end with probes, one radius per fixture
 for(const [i,c] of [[0,D.cases[1]],[1,D.cases[3]]]){
  await pg.setInputFiles('#f','/tmp/pw/src/'+c.file);
  await pg.waitForFunction(s=>document.getElementById('st').textContent===s,c.w+' x '+c.h+' px');
  await pg.$eval('#rad',(el,v)=>{el.value=v;el.dispatchEvent(new Event('input'))},String(c.rad));
  await pg.waitForFunction(()=>true);
  await pg.waitForTimeout(200);
  const got=await pg.evaluate(P=>{const cv=document.getElementById('out');const x=cv.getContext('2d');return P.map(p=>{const d=x.getImageData(p%cv.width,Math.floor(p/cv.width),1,1).data;return [d[0],d[1],d[2],d[3]]})},c.probes);
  ck('ui '+i+' size',[await pg.$eval('#out',e=>e.width),await pg.$eval('#out',e=>e.height)],[c.w,c.h]);
  ck('ui '+i+' probes',got,c.probes.map(p=>{const v=c.exp[p];return [v,v,v,255]}));
 }
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(400);
 ck('bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);await pg.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
