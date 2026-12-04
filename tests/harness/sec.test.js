const {chromium,firefox}=require('playwright-core');const fs=require('fs');const P=require('./sec-pages.json').pages;
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const PLAN={hex:[{len:'32'},{len:'1'},{len:'7',upper:true},{len:'4096'},{len:'0'},{len:'4097'},{len:'x'}],
 b64:[{bytes:'24'},{bytes:'1',url:true,pad:true},{bytes:'2',url:true,pad:false},{bytes:'3'},{bytes:'1000',url:true},{bytes:'0'},{bytes:'65537'}],
 pin:[{len:'6',count:'5'},{len:'3',count:'1'},{len:'32',count:'100'},{len:'2',count:'1'},{len:'6',count:'101'}],
 phrase:[{words:'5'},{words:'2',sep:'space'},{words:'4',sep:'dot',cap:true},{words:'3',sep:'none',num:true},{words:'20',sep:'dash',cap:true,num:true},{words:'1'},{words:'21'}]};
(async()=>{const out={};for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);out[name]={};
 for(const [slug,kind] of P){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__gen');ck(slug+' kind',await pg.evaluate(()=>window.__gen.kind),kind);
  const plan=PLAN[kind];
  out[name][kind]=await pg.evaluate(async(plan)=>{const R=[];for(const o of plan){const reps=(o.len==='4096'||o.bytes==='1000'||o.bytes==='65537'||o.len==='32'&&o.count==='100'||o.words==='20')?3:400;const s=[];let err=null;for(let i=0;i<reps;i++){try{s.push(window.__gen.make(window.__gen.kind,o))}catch(e){err=e.message;break}}R.push({o,s,err})}return R},plan);
  if(kind==='phrase')out[name].words=await pg.evaluate(()=>window.__gen.words);
  // DOM: set controls, click generate
  const o0=plan[0];for(const [k,v] of Object.entries(o0)){await pg.fill(`.opt[name=${k}]`,v)}
  await pg.click('#go');const val=await pg.inputValue('#out');ck(slug+' dom nonempty',val.length>0,true);
  const o1=plan[plan.length-1];for(const [k,v] of Object.entries(o1)){await pg.fill(`.opt[name=${k}]`,v)}await pg.click('#go');
  ck(slug+' dom err',(await pg.inputValue('#out'))===''&&(await pg.textContent('#st')).startsWith('Error'),true);
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 // big samples for uniformity
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const pg=await b.newPage();await pg.goto(BASE+'security/pin-generator.html');await pg.waitForFunction('window.__gen');
 out.uni=await pg.evaluate(()=>{const g=window.__gen,a=[];for(let i=0;i<300;i++)a.push(g.make('pin',{len:'32',count:'100'}));return a});
 await pg.goto(BASE+'security/passphrase-generator.html');await pg.waitForFunction('window.__gen');
 out.uniw=await pg.evaluate(()=>{const g=window.__gen,a=[];for(let i=0;i<3000;i++)a.push(g.make('phrase',{words:'20',sep:'space'}));return a});
 await pg.goto(BASE+'security/random-base64.html');await pg.waitForFunction('window.__gen');
 out.unib=await pg.evaluate(()=>{const g=window.__gen,a=[];for(let i=0;i<20;i++)a.push(g.make('b64',{bytes:'65536'}));return a});
 await b.close();
 fs.writeFileSync('/tmp/pw/sec-samples.json',JSON.stringify(out));
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
