const {chromium,firefox}=require('playwright-core');const C=require('./img-cases.json');const P=require('./img-pages.json');const E=require('./img-e2e.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0,off=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const [slug,kind] of P){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__img');
  ck(slug+' kind',await pg.evaluate(()=>window.__img.kind),kind);
  const cs=C.filter(c=>c[0]===kind);
  const r=await pg.evaluate(cs=>cs.map(c=>Array.from(window.__img.process(c[0],new Uint8ClampedArray(c[3]),c[1],c[2],c[4]))),cs);
  cs.forEach((c,i)=>{const tol=(kind==='gamma'||kind==='hue')?1:0;let bad=0;for(let j=0;j<c[5].length;j++)if(Math.abs(r[i][j]-c[5][j])>tol)bad++;if(bad)off++;ck(slug+' case '+i,bad,0)});
  // e2e: upload png, read canvas
  await pg.setInputFiles('#f','/tmp/pw/e2e.png');await pg.waitForFunction(w=>document.getElementById('st').textContent.startsWith(w+' x'),E.w);
  const px=await pg.evaluate(()=>{const c=document.getElementById('out');return Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)});
  const exp=E.exp[kind];let bad=0;const tol=(kind==='gamma'||kind==='hue')?1:0;for(let j=0;j<exp.length;j++)if(Math.abs(px[j]-exp[j])>tol)bad++;ck(slug+' e2e pixels',bad,0);
  ck(slug+' e2e dims',await pg.evaluate(()=>[document.getElementById('out').width,document.getElementById('out').height]),[E.w,E.h]);
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
