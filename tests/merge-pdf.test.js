const pw=require('playwright-core');const {execSync}=require('child_process');const fs=require('fs');
const URL=process.argv[2]||'file:///downloads/AItools/pdf/merge-pdf.html';const FX='/tmp/fx/';
const matrix=[['chrome-desktop',pw.chromium,{executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']},{viewport:{width:1280,height:800}}],
['chrome-mobile',pw.chromium,{executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']},{viewport:{width:375,height:667},isMobile:true,hasTouch:true}],
['firefox-desktop',pw.firefox,{},{viewport:{width:1280,height:800}}]];
let total=0,bad=[];
const T=(env,n,c,x)=>{total++;if(!c){bad.push(env+': '+n+' '+(x||''))}console.log((c?'PASS ':'FAIL ')+env+' | '+n+(x?'  '+x:''))};
const py=(code)=>execSync("python3 -c \""+code.replace(/"/g,'\\"')+"\"").toString().trim();
(async()=>{for(const [env,bt,lo,co] of matrix){const br=await bt.launch(lo);const ctx=await br.newContext({...co,acceptDownloads:true});await ctx.route(/cdn\.jsdelivr\.net/,r=>r.abort());const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(URL);await p.waitForFunction('window.AIT&&window.PDFLib&&window.__pdfjs',null,{timeout:20000});
 const pr=await p.evaluate(()=>{const o={};const t=(k,f)=>{try{o[k]=JSON.stringify(f())}catch(e){o[k]='ERR'}};t('a',()=>AIT.parseRanges('',4));t('b',()=>AIT.parseRanges('1-3, 5',6));t('c',()=>AIT.parseRanges('4-',6));t('d',()=>AIT.parseRanges('3-1',6));t('e',()=>AIT.parseRanges('7',6));t('f',()=>AIT.parseRanges('0',6));t('g',()=>AIT.parseRanges('x',6));t('h',()=>AIT.compress(new Set([0,1,2,4]),6));t('i',()=>AIT.compress(new Set(),6));o.w1=AIT.sizeWarning(50*1048576);o.w2=AIT.sizeWarning(150*1048576);o.w3=AIT.sizeWarning(400*1048576);return o});
 T(env,'range parser',pr.a==='[0,1,2,3]'&&pr.b==='[0,1,2,4]'&&pr.c==='[3,4,5]'&&pr.d==='[2,1,0]'&&pr.e==='ERR'&&pr.f==='ERR'&&pr.g==='ERR',JSON.stringify(pr));
 T(env,'compress ranges',pr.h==='"1-3,5"'&&pr.i==='""');T(env,'size warnings',pr.w1===''&&/Large/.test(pr.w2)&&/Very large/.test(pr.w3));
 await p.setInputFiles('#file',['A.pdf','B.pdf','C.pdf','enc.pdf','bad.pdf','Aoutline.pdf'].map(f=>FX+f));await p.waitForSelector('li.f canvas',{timeout:10000});await p.waitForTimeout(1500);
 const rows=await p.$$eval('li.f',l=>l.map(x=>x.innerText.replace(/\n+/g,' | ')));
 T(env,'6 rows, flags',rows.length===6&&/Password protected/.test(rows[3])&&/Not a readable/.test(rows[4])&&/3 pages/.test(rows[0]),rows.length);
 T(env,'thumbnails drawn',(await p.$$('li.f canvas')).length>=4);
 if(co.isMobile){const ov=await p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);T(env,'no horizontal overflow',ov<=0,'overflow='+ov);
  const small=await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().height<36).length);T(env,'tap targets >=36px',small===0,small+' small')}
 // remove enc,bad,A-first? Keep A(0),B(1),C(2), Aoutline(5): remove rows 3,4 (enc,bad)
 await p.click('li.f:nth-of-type(5) button:last-child');await p.click('li.f:nth-of-type(4) button:last-child');
 T(env,'remove rows',(await p.$$('li.f')).length===4);
 // page picker on C (row 3)
 await p.click('li.f:nth-of-type(3) button.pbtn');await p.waitForSelector('.pv .t');
 T(env,'page panel shows 5 tiles',(await p.$$('.pv .t')).length===5);
 await p.waitForTimeout(1200);const drawn=await p.evaluate(()=>[...document.querySelectorAll('.pv canvas')].filter(c=>c.width>0&&c.getContext('2d').getImageData(1,1,1,1).data[3]>0).length);T(env,'panel tiles rendered',drawn===5,drawn);
 await p.click('.pv .t:nth-child(2)');await p.click('.pv .t:nth-child(4)');
 T(env,'toggle writes range',(await p.inputValue('li.f:nth-of-type(3) input.rg'))==='1,3,5',await p.inputValue('li.f:nth-of-type(3) input.rg'));
 await p.fill('#title','Deep Merge');
 await p.click('#go');await p.waitForSelector('#result a[download]');
 const [dl]=await Promise.all([p.waitForEvent('download'),p.click('#result a[download]')]);const out='/tmp/fx/out-'+env+'.pdf';await dl.saveAs(out);
 const chk=(()=>{try{return execSync('qpdf --check '+out+' 2>&1').toString()}catch(e){return e.stdout.toString()}})();
 T(env,'qpdf check clean',/No syntax or stream encoding errors/.test(chk));
 const info=execSync('pdfinfo '+out).toString();T(env,'pdfinfo 3+2+3+3=11 pages, title',/Pages:\s+11/.test(info)&&/Title:\s+Deep Merge/.test(info),(info.match(/Pages:.*/)||[])[0]);
 const txt=py("import pypdf;r=pypdf.PdfReader('"+out+"');print('|'.join(p.extract_text().strip() for p in r.pages))");
 T(env,'page order and selection',txt==='Doc A page 1|Doc A page 2|Doc A page 3|Doc B page 1|Doc B page 2|Doc C page 1|Doc C page 3|Doc C page 5|Doc A page 1|Doc A page 2|Doc A page 3',txt);
 const ol=execSync('python3 /tmp/pw/outline.py '+out).toString().trim();
 console.log(env,'outline:',ol);
 T(env,'bookmarks per file',/'A@0'/.test(ol)&&/'B@3'/.test(ol)&&/'C@5'/.test(ol)&&/Aoutline@8/.test(ol),ol);
 T(env,'source outline nested + remapped',/Intro@8/.test(ol)&&/Chapter@10/.test(ol)&&/Sec@9/.test(ol),ol);
 // bookmarks off
 await p.uncheck('#bm');await p.click('#go');await p.waitForTimeout(1500);const o2=await p.evaluate(()=>btoa(String.fromCharCode(...window.__lastMerged)));fs.writeFileSync('/tmp/fx/o2.pdf',Buffer.from(o2,'base64'));
 const ol2=execSync('python3 /tmp/pw/outline.py /tmp/fx/o2.pdf').toString().trim();T(env,'bookmarks off keeps only source outline',/^\['Intro@0', 'Chapter@2', \['Sec@1'\]\]$/.test(ol2)||/Intro@8/.test(ol2)&&!/'A@/.test(ol2),ol2);
 T(env,'no page errors',errs.length===0,errs.join(';'));
 await br.close()}
console.log('\n'+(total-bad.length)+'/'+total+' passed');if(bad.length){console.log('FAILURES:\n'+bad.join('\n'));process.exit(1)}})().catch(e=>{console.error(e);process.exit(2)});
