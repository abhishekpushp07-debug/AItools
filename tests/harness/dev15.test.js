const {chromium,firefox}=require('playwright-core');const {execFileSync}=require('child_process');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',m,JSON.stringify(a).slice(0,300),JSON.stringify(b).slice(0,200))}}
const py=o=>JSON.parse(execFileSync('python3',['/tmp/pw/dev15_oracle.py'],{input:JSON.stringify(o),maxBuffer:1<<28}).toString());
const hex=b=>Buffer.from(b).toString('hex');
const rnd=n=>{const b=Buffer.alloc(n);for(let i=0;i<n;i++)b[i]=(i*2654435761>>>13)&255;return b};
const DATA=[Buffer.alloc(0),Buffer.from('hello'),Buffer.from('नमस्ते दुनिया 🔐 ünï\r\nline2','utf8'),rnd(1),rnd(255),rnd(100000),Buffer.alloc(300000,7)];
const PWS=['pw','pässwörd 🔑','a very long password '.repeat(10)];
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{acceptDownloads:true}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true,acceptDownloads:true}],['firefox',()=>firefox.launch(),{acceptDownloads:true}]]){
 const b=await L();const ctx=await b.newContext(o);
 const open=async(d,s)=>{const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.goto(BASE+d+'/'+s+'.html');await pg.waitForFunction('window.__sec');pg.errs=errs;return pg};
 // bytes API against python
 const pg=await open('security','encrypt-text');
 for(let i=0;i<DATA.length;i++){const pw=PWS[i%3],d=DATA[i];
  const ct=await pg.evaluate(async([h,pw])=>{const u=Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));const r=await window.__sec.encBytes(u,pw);return Array.from(r,x=>x.toString(16).padStart(2,'0')).join('')},[hex(d),pw]);
  ck('py decrypts browser '+i,py({mode:'dec',hex:ct,pw}).hex,hex(d));
  ck('wrong pw '+i,py({mode:'dec',hex:ct,pw:pw+'x'}).hex,null);
  const pc=py({mode:'enc',hex:hex(d),pw}).hex;
  const back=await pg.evaluate(async([h,pw])=>{const u=Uint8Array.from(h.match(/../g),x=>parseInt(x,16));const r=await window.__sec.decBytes(u,pw);return Array.from(r,x=>x.toString(16).padStart(2,'0')).join('')},[pc,pw]);
  ck('browser decrypts py '+i,back,hex(d));
  const bad=await pg.evaluate(async([h,pw])=>{const u=Uint8Array.from(h.match(/../g),x=>parseInt(x,16));u[u.length-1]^=1;try{await window.__sec.decBytes(u,pw);return 'ok'}catch(e){return e.message}},[pc,pw]);
  ck('tamper '+i,bad,'Wrong password, or the data was changed');
  const h=await pg.evaluate(async h=>{const u=Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));return window.__sec.hashBytes(u)},hex(d));
  ck('hash '+i,h,py({mode:'hash',hex:hex(d)}));
 }
 ck('not aitools',await pg.evaluate(async()=>{try{await window.__sec.decBytes(new Uint8Array(60),'x');return 'ok'}catch(e){return e.message}}),'This is not data encrypted by AItools');
 ck('empty pw',await pg.evaluate(async()=>{try{await window.__sec.encBytes(new Uint8Array(1),'');return 'ok'}catch(e){return e.message}}),'Enter a password');
 ck('unique ct',await pg.evaluate(async()=>{const a=await window.__sec.encText('x','p'),b=await window.__sec.encText('x','p');return a!==b}),true);
 // text UI
 for(const [txt,pw] of [['hello world','secret'],['नमस्ते 🔐\nline2','pä']]){
  await pg.fill('#in',txt);await pg.fill('#pw',pw);await pg.click('#go');await pg.waitForFunction(()=>document.getElementById('st').textContent==='Done.',null,{timeout:30000});
  const ct=await pg.inputValue('#out');const r=py({mode:'dec',hex:Buffer.from(ct,'base64').toString('hex'),pw});
  ck('ui enc text',Buffer.from(r.hex,'hex').toString('utf8'),txt);
  const pc=py({mode:'enc',hex:Buffer.from(txt).toString('hex'),pw}).hex;
  const p2=await open('security','decrypt-text');await p2.fill('#in',Buffer.from(pc,'hex').toString('base64'));await p2.fill('#pw',pw);await p2.click('#go');await p2.waitForFunction(()=>document.getElementById('st').textContent==='Done.',null,{timeout:30000});
  ck('ui dec text',(await p2.inputValue('#out')).replace(/\r\n/g,'\n'),txt.replace(/\r\n/g,'\n'));
  await p2.fill('#pw',pw+'!');await p2.click('#go');await p2.waitForFunction(()=>/^Error/.test(document.getElementById('st').textContent),null,{timeout:30000});
  ck('ui wrong pw',[await p2.textContent('#st'),await p2.inputValue('#out')],['Error: Wrong password, or the data was changed','']);
  ck('dec errors',p2.errs,[]);await p2.close()}
 await pg.fill('#in','');await pg.fill('#pw','');await pg.click('#go');await pg.waitForFunction(()=>/^Error/.test(document.getElementById('st').textContent));
 ck('ui empty pw',await pg.textContent('#st'),'Error: Enter a password');ck('enc errors',pg.errs,[]);await pg.close();
 // file UI
 for(const d of [DATA[1],DATA[5]]){
  const pe=await open('security','encrypt-file');await pe.setInputFiles('#file',{name:'a b.txt',mimeType:'application/octet-stream',buffer:d});await pe.fill('#pw','fpw');
  const [dl]=await Promise.all([pe.waitForEvent('download'),pe.click('#go')]);ck('enc name',dl.suggestedFilename(),'a b.txt.enc');
  const p=await dl.path();const enc=fs.readFileSync(p);ck('py decrypts file',py({mode:'dec',hex:hex(enc),pw:'fpw'}).hex,hex(d));await pe.close();
  const pd=await open('security','decrypt-file');await pd.setInputFiles('#file',{name:'x.txt.enc',mimeType:'application/octet-stream',buffer:Buffer.from(py({mode:'enc',hex:hex(d),pw:'fpw'}).hex,'hex')});await pd.fill('#pw','fpw');
  const [d2]=await Promise.all([pd.waitForEvent('download'),pd.click('#go')]);ck('dec name',d2.suggestedFilename(),'x.txt');ck('dec content',hex(fs.readFileSync(await d2.path())),hex(d));
  await pd.fill('#pw','nope');await pd.click('#go');await pd.waitForFunction(()=>/^Error/.test(document.getElementById('st').textContent));ck('dec file wrong',await pd.textContent('#st'),'Error: Wrong password, or the data was changed');
  ck('file errors',pd.errs,[]);await pd.close()}
 const ph=await open('files','file-hash');await ph.setInputFiles('#file',{name:'h.bin',mimeType:'application/octet-stream',buffer:DATA[5]});await ph.click('#go');await ph.waitForFunction(()=>document.getElementById('st').textContent==='Done.');
 const hh=py({mode:'hash',hex:hex(DATA[5])});ck('hash ui',(await ph.inputValue('#out')).split('\n'),['SHA-1   '+hh.sha1,'SHA-256 '+hh.sha256,'SHA-384 '+hh.sha384,'SHA-512 '+hh.sha512,'CRC-32  '+hh.crc32,'Size    '+hh.size+' bytes']);
 await ph.click('#go');
 for(const [d,s] of [['security','encrypt-text'],['security','decrypt-text'],['security','encrypt-file'],['security','decrypt-file'],['files','file-hash']]){const q=await open(d,s);
  ck(s+' title',(await q.title()).includes('AItools'),true);ck(s+' no overflow',await q.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(s+' errs',q.errs,[]);await q.close()}
 ck('hash errs',ph.errs,[]);await ph.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
