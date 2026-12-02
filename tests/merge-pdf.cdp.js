const {spawn}=require('child_process');const fs=require('fs');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
const ch=spawn('google-chrome',['--headless=new','--no-sandbox','--disable-gpu','--remote-debugging-port=9333','--user-data-dir=/tmp/chprof','about:blank'],{stdio:'ignore'});
let list;for(let i=0;i<40;i++){try{list=await (await fetch('http://127.0.0.1:9333/json')).json();if(list.length)break}catch(e){}await sleep(250)}
const page=list.find(t=>t.type==='page');const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let id=0;const pend={};ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id&&pend[d.id]){pend[d.id](d);delete pend[d.id]}};
const send=(method,params={})=>new Promise(r=>{const i=++id;pend[i]=r;ws.send(JSON.stringify({id:i,method,params}))});
const ev=async e=>{const r=await send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true});if(r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails.exception&&r.result.exceptionDetails.exception.description));return r.result.result.value};
const fails=[];const T=(n,c,x)=>{console.log((c?'PASS ':'FAIL ')+n+(x?'  '+x:''));if(!c)fails.push(n)};
await send('Page.enable');await send('DOM.enable');await send('Page.navigate',{url:'file:///downloads/AItools/pdf/merge-pdf.html'});await sleep(4000);
// unit: parseRanges
const pr=await ev(`(()=>{const o={};const t=(k,f)=>{try{o[k]=JSON.stringify(f())}catch(e){o[k]='ERR:'+e.message}};
t('empty',()=>AIT.parseRanges('',4));t('mix',()=>AIT.parseRanges('1-3, 5',6));t('open',()=>AIT.parseRanges('4-',6));t('openstart',()=>AIT.parseRanges('-2',6));t('rev',()=>AIT.parseRanges('3-1',6));t('oob',()=>AIT.parseRanges('7',6));t('zero',()=>AIT.parseRanges('0',6));t('junk',()=>AIT.parseRanges('a',6));t('dash',()=>AIT.parseRanges('-',6));t('dup',()=>AIT.parseRanges('1,1',6));return o})()`);
T('ranges empty=all',pr.empty==='[0,1,2,3]');T('ranges mix',pr.mix==='[0,1,2,4]');T('ranges open end',pr.open==='[3,4,5]');T('ranges open start',pr.openstart==='[0,1]');T('ranges reverse',pr.rev==='[2,1,0]');T('ranges out of bounds errors',pr.oob.startsWith('ERR'));T('ranges zero errors',pr.zero.startsWith('ERR'));T('ranges junk errors',pr.junk.startsWith('ERR'));T('ranges lone dash errors',pr.dash.startsWith('ERR'));T('ranges dup allowed',pr.dup==='[0,0]');
// UI
const doc=await send('DOM.getDocument');const inp=await send('DOM.querySelector',{nodeId:doc.result.root.nodeId,selector:'#file'});
await send('DOM.setFileInputFiles',{nodeId:inp.result.nodeId,files:['A.pdf','B.pdf','C.pdf','enc.pdf','bad.pdf'].map(f=>'/tmp/fx/'+f)});await sleep(2500);
const rows=await ev(`[...document.querySelectorAll('li.f')].map(l=>l.innerText.replace(/\\n+/g,' | '))`);console.log(rows);
T('5 rows',rows.length===5);T('A has 3 pages',/A\.pdf.*3 pages/.test(rows[0]));T('encrypted flagged',/Password protected/.test(rows[3]));T('corrupt flagged',/Not a readable/.test(rows[4]));
T('merge enabled',await ev(`!document.querySelector('#go').disabled`));
T('thumbnail drawn',await ev(`document.querySelectorAll('li.f canvas').length>=3`),await ev(`document.querySelectorAll('li.f canvas').length`));
// set C range, move C to top, merge
await ev(`(()=>{const r=document.querySelectorAll('li.f input.rg')[2];r.value='2-3,5';r.dispatchEvent(new Event('input'))})()`);
await ev(`(()=>{const b=document.querySelectorAll('li.f')[2].querySelectorAll('button')[0];b.click()})()`);await sleep(200);await ev(`(()=>{document.querySelectorAll('li.f')[1].querySelectorAll('button')[0].click()})()`);await sleep(200);
const order=await ev(`[...document.querySelectorAll('li.f .nm')].map(n=>n.textContent).join(',')`);T('reorder via arrows',order.startsWith('C.pdf,A.pdf,B.pdf'),order);
await ev(`document.querySelector('#title').value='My Merge'`);await ev(`document.querySelector('#go').click()`);await sleep(2500);
const b64=await ev(`btoa(String.fromCharCode(...window.__lastMerged))`);fs.writeFileSync('/tmp/fx/out.pdf',Buffer.from(b64,'base64'));
T('download link shown',await ev(`!!document.querySelector('#result a[download]')`));
// error path: only bad range
await ev(`(()=>{const r=document.querySelectorAll('li.f input.rg')[0];r.value='99';r.dispatchEvent(new Event('input'))})()`);await ev(`document.querySelector('#go').click()`);await sleep(800);
T('bad range shows error',await ev(`/outside 1-5/.test(document.querySelector('#result').innerText)`),await ev(`document.querySelector('#result').innerText`));
// perf: 300 pages
const perf=await ev(`(async()=>{const {PDFDocument}=PDFLib;const d=await PDFDocument.create();for(let i=0;i<150;i++)d.addPage([300,400]);const by=await d.save();const t=performance.now();const o=await AIT.merge([{bytes:by},{bytes:by}]);return {ms:Math.round(performance.now()-t),pages:(await PDFDocument.load(o)).getPageCount()}})()`);
T('300-page merge',perf.pages===300,JSON.stringify(perf));
console.log(fails.length?'FAILED: '+fails.join('; '):'ALL BROWSER TESTS PASSED');ws.close();ch.kill();process.exit(fails.length?1:0)})();
