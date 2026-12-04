const {chromium,firefox}=require('playwright-core');const {execFileSync}=require('child_process');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<15)console.log('FAIL',m,JSON.stringify(a).slice(0,300),JSON.stringify(b).slice(0,200))}}
const orc=(p,src,sz)=>JSON.parse(execFileSync('python3',['/tmp/pw/dev17_oracle.py',p,src,JSON.stringify(sz)]).toString());
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{acceptDownloads:true}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true,acceptDownloads:true}],['firefox',()=>firefox.launch(),{acceptDownloads:true}]]){
 const b=await L();const ctx=await b.newContext(o);
 const open=async s=>{const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.goto(BASE+'images/'+s+'.html');pg.errs=errs;return pg};
 let pg=await open('image-to-ico');
 for(const [src,sizes] of [['/tmp/pw/src/sq256.png',[16,32,48,256]],['/tmp/pw/src/r64.png',[16,32,48,256]],['/tmp/pw/src/sq256.png',[24,64,128]],['/tmp/pw/src/s.jpg',[16,32,48,256]],['/tmp/pw/src/s.webp',[32]]]){
  await pg.evaluate(s=>document.querySelectorAll('.sz').forEach(e=>e.checked=s.includes(Number(e.value))),sizes);
  await pg.setInputFiles('#f',src);await pg.waitForFunction(()=>/^(Done|Error)/.test(document.getElementById('st').textContent),null,{timeout:30000});
  ck('ico status',(await pg.textContent('#st')).startsWith('Done.'),true);
  const [dl]=await Promise.all([pg.waitForEvent('download'),pg.click('#dl')]);const p='/tmp/o.ico';await dl.saveAs(p);
  ck('ico name '+src,dl.suggestedFilename(),src.split('/').pop().replace(/\.[^.]+$/,'')+'.ico');
  ck('ico '+src+' '+sizes,orc(p,src,sizes),[]);}
 await pg.evaluate(()=>document.querySelectorAll('.sz').forEach(e=>e.checked=false));await pg.setInputFiles('#f','/tmp/pw/src/sq256.png');await pg.waitForTimeout(300);
 ck('ico no sizes',await pg.textContent('#st'),'Error: Pick at least one size');
 ck('ico errors',pg.errs,[]);ck('ico title',(await pg.title()).includes('AItools'),true);ck('ico overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close();
 pg=await open('placeholder-image');await pg.waitForFunction('window.__ph');
 const cases=[[600,400,'#cccccc','#333333','-'],[1,1,'#ff0000','#00ff00','-'],[37,91,'#123456','#abcdef','-'],[300,200,'#102030','#f0e0d0',''],[200,100,'#ffffff','#000000','Hello 🙂'],[4000,2,'#010203','#fefefe','-']];
 for(const [w,h,bg,fg,text] of cases){const r=await pg.evaluate(([w,h,bg,fg,text])=>{const c=window.__ph.render({w,h,bg,fg,text});const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let cb=0,cf=0,other=0;const B=[1,3,5].map(i=>parseInt(bg.slice(i,i+2),16)),F=[1,3,5].map(i=>parseInt(fg.slice(i,i+2),16));
   for(let i=0;i<d.length;i+=4){if(d[i]===B[0]&&d[i+1]===B[1]&&d[i+2]===B[2]&&d[i+3]===255)cb++;else if(d[i]===F[0]&&d[i+1]===F[1]&&d[i+2]===F[2])cf++;else other++}
   return{w:c.width,h:c.height,cb,cf,other,total:c.width*c.height,corner:Array.from(d.slice(0,4))}},[w,h,bg,fg,text]);
  ck('ph dims',[r.w,r.h],[w,h]);const B=[1,3,5].map(i=>parseInt(bg.slice(i,i+2),16));ck('ph corner',r.corner,[...B,255]);
  if(text==='-')ck('ph solid',[r.cb,r.cf,r.other],[w*h,0,0]);else{ck('ph has text pixels',r.cf>0,true);ck('ph mostly bg',r.cb>r.total*0.5,true)}}
 for(const bad of [[0,5,'#ffffff','#000000',''],[5,4001,'#ffffff','#000000',''],[5,5,'red','#000000',''],[5,5,'#ffffff','#00000','']]){const m=await pg.evaluate(o=>{try{window.__ph.render({w:o[0],h:o[1],bg:o[2],fg:o[3],text:o[4]});return 'ok'}catch(e){return e.message}},bad);ck('ph err',m!=='ok',true)}
 await pg.fill('input[name=w]','320');await pg.fill('input[name=h]','180');await pg.waitForTimeout(100);
 ck('ph ui',[await pg.textContent('#st'),await pg.evaluate(()=>[document.getElementById('out').width,document.getElementById('out').height])],['320 x 180 px',[320,180]]);
 await pg.fill('input[name=w]','0');await pg.waitForTimeout(100);ck('ph ui err',await pg.textContent('#st'),'Error: Width and height must be 1 to 4000');
 const [dl]=await Promise.all([pg.waitForEvent('download'),(async()=>{await pg.fill('input[name=w]','64');await pg.fill('input[name=h]','32');await pg.fill('input[name=text]','-');await pg.click('#dl')})()]);
 ck('ph dl name',dl.suggestedFilename(),'placeholder-64x32.png');await dl.saveAs('/tmp/o.png');
 const pil=JSON.parse(execFileSync('python3',['-c',"from PIL import Image;import json;im=Image.open('/tmp/o.png').convert('RGB');print(json.dumps([im.size,sorted(set(im.getdata()))[:3]]))"]).toString());
 ck('ph png pixels',pil,[[64,32],[[204,204,204]]]);
 ck('ph errors',pg.errs,[]);ck('ph title',(await pg.title()).includes('AItools'),true);ck('ph overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);await pg.close();
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
