const {chromium,firefox}=require('playwright-core');const D=require('./dev47-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<8)console.log('FAIL',m,JSON.stringify(a).slice(0,120),JSON.stringify(b).slice(0,120))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'images/signature-extractor.html');await pg.waitForFunction('window.__sig');
 for(const [i,c] of D.cases.entries()){
  const rgba=[];for(let k=0;k<c.in.length;k+=3)rgba.push(c.in[k],c.in[k+1],c.in[k+2],255);
  const got=await pg.evaluate(A=>{const r=window.__sig.process(new Uint8Array(A.rgba),A.w,A.h,A.c);const o=[];for(let k=0;k<r.length;k+=4)o.push([r[k],r[k+1],r[k+2],r[k+3]]);return o},{rgba,w:c.w,h:c.h,c:c.c});
  let bad=-1;for(let k=0;k<got.length;k++)if(JSON.stringify(got[k])!==JSON.stringify(c.exp[k])){bad=k;break}
  ck('case '+i+' full',bad,-1);
 }
 for(const [i,c] of [[0,D.cases[1]],[1,D.cases[3]]]){
  await pg.setInputFiles('#f','/tmp/pw/src/'+c.file);
  await pg.waitForFunction(s=>document.getElementById('st').textContent===s,c.w+' x '+c.h+' px');
  await pg.$eval('#cl',(el,v)=>{el.value=v;el.dispatchEvent(new Event('input'))},String(c.c));
  await pg.waitForTimeout(200);
  const got=await pg.evaluate(P=>{const cv=document.getElementById('out');const x=cv.getContext('2d');return P.map(p=>{const d=x.getImageData(p%cv.width,Math.floor(p/cv.width),1,1).data;return [d[0],d[1],d[2],d[3]]})},c.probes);
  ck('ui '+i+' size',[await pg.$eval('#out',e=>e.width),await pg.$eval('#out',e=>e.height)],[c.w,c.h]);
  // canvas readback zeroes RGB where A=0; compare alpha exactly, RGB only where alpha>0
  const exp=c.probes.map(p=>c.exp[p]);
  const ga=got.map(g=>g[3]),ea=exp.map(e=>e[3]);
  ck('ui '+i+' alpha',ga,ea);
  let rgbbad=0,rgbcnt=0;got.forEach((g,k)=>{if(ea[k]>=128){rgbcnt++;for(let ch=0;ch<3;ch++)if(Math.abs(g[ch]-exp[k][ch])>1)rgbbad++}});
  ck('ui '+i+' rgb a>=128 tol1',rgbbad,0);ck('ui '+i+' rgb cnt',rgbcnt>0,true);
 }
 await pg.setInputFiles('#f',{name:'x.txt',mimeType:'text/plain',buffer:Buffer.from('hi')});await pg.waitForTimeout(400);
 ck('bad file',(await pg.textContent('#st')).startsWith('Error'),true);
 ck('title',(await pg.title()).includes('AItools'),true);
 ck('overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 ck('errors',errs,[]);await pg.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
