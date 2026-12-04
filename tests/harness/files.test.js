const {chromium,firefox}=require('playwright-core');const fs=require('fs');const M=require('./files-manifest.json'),C=require('./files-cases.json'),P=require('./files-pages.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const D='/tmp/pw/fx2/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const MIME={png:'image/png',jpeg:'image/jpeg',pdf:'application/pdf',zip:'application/zip',docx:'application/vnd.openxmlformats-officedocument.wordprocessingml.document',mp3:'audio/mpeg',wav:'audio/wav',text:'text/plain',json:'application/json',bin:'application/octet-stream',empty:'application/x-empty',svg:'image/svg+xml',webm:'video/webm',mkv:'video/x-matroska',mp4:'video/mp4'};
async function fields(pg,keys){const o={};for(const k of keys)o[k]=await pg.textContent(`#res dd[data-k=${k}]`);return o}
async function waitRes(pg,k){await pg.waitForSelector(`#res dd[data-k=${k}]`,{timeout:15000})}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);const pages={};
 for(const [slug,kind] of P){const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.goto(BASE+slug+'.html');await pg.waitForFunction('window.__ft');ck(slug+' kind',await pg.evaluate(()=>window.__ft.kind),kind);pages[kind]=[pg,errs,slug]}
 // API sniff
 {const pg=pages.detect[0];const names=Object.keys(M);
  for(const nm of names){const d=fs.readFileSync(D+nm);const k=await pg.evaluate(a=>window.__ft.sniff(new Uint8Array(a),'x').key,Array.from(d));ck('sniff '+nm,k,M[nm])}
  const H=await pg.evaluate(ns=>ns.map(x=>window.__ft.human(x)),Object.keys(C.H).map(Number));Object.keys(C.H).forEach((k,i)=>ck('human '+k,H[i],C.H[k]));
  // name match
  const mm=await pg.evaluate(()=>{const png=new Uint8Array([0x89,0x50,0x4e,0x47,0x0d,0x0a,0x1a,0x0a,0,0]);return [window.__ft.sniff(png,'a.png').match,window.__ft.sniff(png,'a.jpg').match,window.__ft.sniff(png,'noext').match,window.__ft.sniff(new Uint8Array([0xff,0xd8,0xff,0]),'X.JPEG').match,window.__ft.sniff(new Uint8Array([65,66]),'a.zip').match]});ck('match',mm,['yes','no','no','yes','n/a'])}
 // DOM detect
 {const [pg]=pages.detect;for(const nm of ['s.png','a.docx','v.mkv','t.txt','empty.bin','j.json','b.mp3','nosig.mp3']){await pg.evaluate(()=>{document.getElementById('res').innerHTML=''});await pg.setInputFiles('#f',D+nm);await waitRes(pg,'label');const r=await fields(pg,['name','size','label','mime','kind','match']);
   ck('detect '+nm,[r.name,r.size],[nm,String(C.ex[nm].size)]);if(MIME[M[nm]])ck('detect mime '+nm,r.mime,MIME[M[nm]])}
  await pg.evaluate(()=>{document.getElementById('res').innerHTML=''});await pg.setInputFiles('#f',{name:'photo.jpg',mimeType:'image/png',buffer:fs.readFileSync(D+'s.png')});await waitRes(pg,'match');ck('detect mismatch',await pg.textContent('#res dd[data-k=match]'),'no');ck('detect label',await pg.textContent('#res dd[data-k=label]'),'PNG image')}
 // inspector
 {const [pg]=pages.inspect;for(const nm of ['s.png','a.mp3','big.txt','empty.bin','a.db','cut.txt']){await pg.evaluate(()=>{document.getElementById('res').innerHTML=''});await pg.setInputFiles('#f',D+nm);await waitRes(pg,'sha1');const r=await fields(pg,['size','human','sha256','sha1','head','modified']);const e=C.ex[nm];
   ck('inspect '+nm,[r.size,r.human,r.sha256,r.sha1,r.head],[String(e.size),e.human,e.sha256,e.sha1,e.head]);ck('inspect mtime '+nm,Date.parse(r.modified),e.mtime)}}
 // compare
 {const [pg]=pages.compare;for(const c of C.CM){await pg.evaluate(()=>{document.getElementById('res').innerHTML=''});await pg.setInputFiles('#fa',D+c.fa);await pg.setInputFiles('#fb',D+c.fb);await waitRes(pg,'diffs');const r=await fields(pg,Object.keys(c.exp));ck('compare '+c.fa,r,c.exp)}}
 // dups
 {const [pg]=pages.dups;for(const c of C.DU){await pg.evaluate(()=>{document.getElementById('res').innerHTML=''});await pg.setInputFiles('#f',c.files.map(x=>D+x));await waitRes(pg,'wastedh');const r=await fields(pg,['files','groups','extra','wasted','wastedh']);const e=c.exp;ck('dups '+c.files[0],r,{files:e.files,groups:e.groups,extra:e.extra,wasted:e.wasted,wastedh:e.wastedh});ck('dups detail',await pg.textContent('#det'),e.detail)}}
 // sizes
 {const [pg]=pages.sizes;for(const c of C.SZ){await pg.evaluate(()=>{document.getElementById('res').innerHTML=''});await pg.setInputFiles('#f',c.names.map(x=>D+x));await waitRes(pg,'smallestsize');const keys=Object.keys(c.exp).filter(k=>k!=='rows');const r=await fields(pg,keys);const e={};keys.forEach(k=>e[k]=c.exp[k]);ck('sizes '+c.names.length,r,e);ck('sizes rows',(await pg.textContent('#det')).split('\n').slice(1).join('\n'),c.exp.rows)}}
 for(const k of Object.keys(pages)){const [pg,errs,slug]=pages[k];ck(slug+' title',(await pg.title()).includes('AItools'),true);ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[])}
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
