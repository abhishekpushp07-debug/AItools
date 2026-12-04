const {chromium,firefox}=require('playwright-core');const C=require('./dev16-cases.json');const P=require('./dev16-pages.json');const E=require('./dev16-e2e.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;const notes=[];
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const EXT={png:'png',jpg:'jpg',webp:'webp',avif:'avif',bmp:'bmp',gif:'gif'};
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const ctx=await b.newContext(o);
 for(const p of P){
  const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
  const slug=p[1];if(p[0]==='cv'){const [,,fr,to]=p;await pg.goto(BASE+'images/'+slug+'.html');await pg.waitForFunction('window.__cv');
   const src='/tmp/pw/src/s.'+EXT[fr];
   await pg.setInputFiles('#f',src);
   await pg.waitForFunction(()=>/^(Done|Could)/.test(document.getElementById('st').textContent),null,{timeout:15000});
   const st=await pg.textContent('#st');
   if(fr==='avif'&&st.startsWith('Could')){notes.push(name+' '+slug+': browser cannot decode AVIF (reported to user)');ck(slug+' avif graceful',st,'Could not read that file as an image');await pg.close();continue}
   ck(slug+' done',st.startsWith('Done: 64 x 48'),true);
   const b64=require('fs').readFileSync(src).toString('base64');const mt={png:'image/png',jpg:'image/jpeg',webp:'image/webp',avif:'image/avif',bmp:'image/bmp',gif:'image/gif'}[fr];const r=await pg.evaluate(async ([b64,mt])=>{const sb=new Blob([Uint8Array.from(atob(b64),c=>c.charCodeAt(0))],{type:mt});const px=async bl=>{let bm;try{bm=await createImageBitmap(bl)}catch(e){bm=await new Promise((res,rej)=>{const i=new Image();i.onload=()=>res(i);i.onerror=()=>rej(new Error('decode'));i.src=URL.createObjectURL(bl)});bm={width:bm.naturalWidth,height:bm.naturalHeight,_i:bm}}const c=document.createElement('canvas');c.width=bm.width;c.height=bm.height;const x=c.getContext('2d');x.drawImage(bm._i||bm,0,0);return [bm.width,bm.height,Array.from(x.getImageData(0,0,bm.width,bm.height).data)]};
    const out=window.__cv.last;const head=Array.from(new Uint8Array(await out.slice(0,12).arrayBuffer()));const a=await px(sb),o=await px(out);let sum=0,mx=0,cnt=0;for(let i=0;i<a[2].length;i+=4)for(let c=0;c<3;c++){const d=Math.abs(a[2][i+c]-o[2][i+c]);sum+=d;cnt++;if(d>mx)mx=d}
    return{type:out.type,head,dims:[o[0],o[1]],mean:sum/cnt,max:mx,alpha:a[2].filter((v,i)=>i%4===3&&v!==255).length+o[2].filter((v,i)=>i%4===3&&v!==255).length}},[b64,mt]);
   const magic=r.head;const isPng=magic[0]===0x89&&magic[1]===0x50,isJpg=magic[0]===0xff&&magic[1]===0xd8,isWebp=String.fromCharCode(...magic.slice(0,4))==='RIFF'&&String.fromCharCode(...magic.slice(8,12))==='WEBP';
   if(to==='png'){ck(slug+' png magic',isPng,true);ck(slug+' lossless exact',[r.mean,r.max],[0,0])}
   else if(to==='jpg'){ck(slug+' jpg magic',isJpg,true);ck(slug+' jpg close',r.mean<6,true)}
   else{ if(isWebp){ck(slug+' webp close',r.mean<6,true)}else{ck(slug+' webp fallback png',isPng&&/saved as PNG/.test(st),true);notes.push(name+' '+slug+': WebP encode unavailable, fell back to PNG with notice')}}
   ck(slug+' dims',r.dims,[64,48]);ck(slug+' opaque',r.alpha,0);
  }else{const [,,kind]=p;await pg.goto(BASE+'images/'+slug+'.html');await pg.waitForFunction('window.__img');
   ck(slug+' kind',await pg.evaluate(()=>window.__img.kind),kind);
   const cs=C.filter(c=>c[0]===kind);
   const r=await pg.evaluate(cs=>cs.map(c=>{const o=window.__img.process(c[0],new Uint8ClampedArray(c[3]),c[1],c[2],c[4]);return[o.w,o.h,Array.from(o.data)]}),cs);
   cs.forEach((c,i)=>ck(slug+' case '+i,r[i],[c[5],c[6],c[7]]));
   await pg.setInputFiles('#f','/tmp/pw/src/s.png');await pg.waitForFunction(()=>document.getElementById('st').textContent.startsWith('64 x')||document.getElementById('st').textContent.startsWith('84 x')||document.getElementById('st').textContent.startsWith('48 x')||true);
   await pg.waitForTimeout(300);
   const px=await pg.evaluate(()=>{const c=document.getElementById('out');return[c.width,c.height,Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data)]});
   const nz=a=>{const o=a.slice();for(let i=0;i<o.length;i+=4)if(o[i+3]===0){o[i]=o[i+1]=o[i+2]=0}return o};ck(slug+' e2e',[px[0],px[1],nz(px[2])],[E[kind][0],E[kind][1],nz(E[kind][2])]);}
  ck(slug+' title',(await pg.title()).includes('AItools'),true);
  ck(slug+' no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(slug+' errors',errs,[]);await pg.close()}
 console.log(name,'done');await b.close()}
 console.log([...new Set(notes)].join('\n'));console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
