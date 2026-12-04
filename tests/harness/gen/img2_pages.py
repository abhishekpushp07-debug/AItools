import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
CV=r'''(function(){"use strict";const FROM=%FROM%,TO=%TO%;const MIME={png:"image/png",jpg:"image/jpeg",webp:"image/webp"};const $=id=>document.getElementById(id);
window.__cv={to:TO,last:null,from:FROM};
function run(file){const u=URL.createObjectURL(file),im=new Image();
 im.onload=()=>{const c=document.createElement("canvas");c.width=im.naturalWidth;c.height=im.naturalHeight;const x=c.getContext("2d");if(TO==="jpg"){x.fillStyle="#fff";x.fillRect(0,0,c.width,c.height)}x.drawImage(im,0,0);URL.revokeObjectURL(u);
  const q=$("q")?Number($("q").value)/100:undefined;
  c.toBlob(b=>{if(!b){$("st").textContent="Could not convert this image";return}
   const got=b.type,want=MIME[TO];let note="";if(got!==want)note=" This browser cannot save "+TO.toUpperCase()+", so it saved as "+got.replace("image/","").toUpperCase()+" instead.";
   window.__cv.last=b;window.__cv.type=got;const ext=got==="image/jpeg"?"jpg":got.replace("image/","");
   const old=$("dl").href;if(old&&old.startsWith("blob:"))URL.revokeObjectURL(old);
   $("dl").href=URL.createObjectURL(b);$("dl").download=(file.name.replace(/\.[^.]+$/,"")||"image")+"."+ext;$("dl").style.display="";
   $("pv").src=$("dl").href;$("st").textContent="Done: "+c.width+" x "+c.height+" px, "+(b.size/1024).toFixed(1)+" KB."+note},MIME[TO],q)};
 im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Could not read that file as an image"};im.src=u}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(f){$("st").textContent="Converting...";run(f)}});
const dz=document.body;dz.addEventListener("dragover",e=>e.preventDefault());dz.addEventListener("drop",e=>{e.preventDefault();const f=e.dataTransfer.files[0];if(f){run(f)}});
})();'''
GEO=r'''(function(){"use strict";const KIND=%KIND%;const $=id=>document.getElementById(id);
const hx=s=>[1,3,5].map(i=>parseInt(String(s).slice(i,i+2),16));
function process(kind,d,w,h,o){o=o||{};
 if(kind==="flip"){const out=new Uint8ClampedArray(d.length);const fh=o.mode==="h"||o.mode==="both",fv=o.mode==="v"||o.mode==="both";for(let y=0;y<h;y++)for(let x=0;x<w;x++){const sx=fh?w-1-x:x,sy=fv?h-1-y:y;for(let c=0;c<4;c++)out[(y*w+x)*4+c]=d[(sy*w+sx)*4+c]}return{w,h,data:out}}
 if(kind==="border"){const b=Math.max(0,Math.floor(o.width||0)),W=w+2*b,H=h+2*b,col=hx(o.color||"#000000");const out=new Uint8ClampedArray(W*H*4);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;const inside=x>=b&&x<b+w&&y>=b&&y<b+h;if(inside){const s=((y-b)*w+(x-b))*4;for(let c=0;c<4;c++)out[i+c]=d[s+c]}else{out[i]=col[0];out[i+1]=col[1];out[i+2]=col[2];out[i+3]=255}}return{w:W,h:H,data:out}}
 if(kind==="circle"){const s=Math.min(w,h),ox=Math.floor((w-s)/2),oy=Math.floor((h-s)/2),r=s/2;const out=new Uint8ClampedArray(s*s*4);for(let y=0;y<s;y++)for(let x=0;x<s;x++){const i=(y*s+x)*4,j=((y+oy)*w+(x+ox))*4;const dx=x+0.5-r,dy=y+0.5-r;if(dx*dx+dy*dy<=r*r){for(let c=0;c<4;c++)out[i+c]=d[j+c]}}return{w:s,h:s,data:out}}
 if(kind==="round"){const rad=Math.round(Math.min(w,h)*(o.pct===undefined?20:o.pct)/100);const out=new Uint8ClampedArray(d);for(let y=0;y<h;y++)for(let x=0;x<w;x++){let cx=null,cy=null;if(x<rad)cx=rad;else if(x>=w-rad)cx=w-rad;if(y<rad)cy=rad;else if(y>=h-rad)cy=h-rad;if(cx!==null&&cy!==null){const dx=x+0.5-cx,dy=y+0.5-cy;if(dx*dx+dy*dy>rad*rad)out[(y*w+x)*4+3]=0}}return{w,h,data:out}}}
function opts(){const o={};document.querySelectorAll(".opt").forEach(e=>{o[e.name]=e.type==="range"?Number(e.value):e.value;const l=document.getElementById("v_"+e.name);if(l)l.textContent=e.value});return o}
let img=null;
function sample(){const c=document.createElement("canvas");c.width=160;c.height=100;const x=c.getContext("2d");const g=x.createLinearGradient(0,0,160,0);g.addColorStop(0,"#e63946");g.addColorStop(0.5,"#f1fa8c");g.addColorStop(1,"#1d3557");x.fillStyle=g;x.fillRect(0,0,160,100);x.fillStyle="#fff";x.fillRect(20,20,40,40);x.fillStyle="#111";x.beginPath();x.arc(110,55,28,0,7);x.fill();return c}
function draw(){const s=$("src"),o=$("out");s.width=img.width;s.height=img.height;const sx=s.getContext("2d");sx.drawImage(img,0,0);const id=sx.getImageData(0,0,s.width,s.height);
 const r=process(KIND,id.data,s.width,s.height,opts());o.width=r.w;o.height=r.h;o.getContext("2d").putImageData(new ImageData(r.data,r.w,r.h),0,0);$("st").textContent=r.w+" x "+r.h+" px"}
window.__img={process,kind:KIND,opts,draw};
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f);const i=new Image();i.onload=()=>{img=i;draw();URL.revokeObjectURL(u)};i.onerror=()=>{$("st").textContent="Could not read that image"};i.src=u});
document.querySelectorAll(".opt").forEach(e=>e.addEventListener("input",()=>{if(img)draw()}));
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=KIND+".png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
img=sample();draw()})();'''
Q='<label>Quality <input id="q" type="range" min="10" max="100" value="92"></label>'
CVT=[('jpg','png','JPG to PNG Converter','Convert JPG images to lossless PNG.','.jpg,.jpeg,image/jpeg'),
 ('png','jpg','PNG to JPG Converter','Convert PNG images to JPG. Transparent areas become white.','.png,image/png'),
 ('jpg','webp','JPG to WebP Converter','Convert JPG images to smaller WebP files.','.jpg,.jpeg,image/jpeg'),
 ('png','webp','PNG to WebP Converter','Convert PNG images to WebP.','.png,image/png'),
 ('webp','jpg','WebP to JPG Converter','Convert WebP images to JPG. Transparent areas become white.','.webp,image/webp'),
 ('webp','png','WebP to PNG Converter','Convert WebP images to PNG.','.webp,image/webp'),
 ('avif','jpg','AVIF to JPG Converter','Convert AVIF images to JPG. Needs a browser that can open AVIF.','.avif,image/avif'),
 ('avif','png','AVIF to PNG Converter','Convert AVIF images to PNG. Needs a browser that can open AVIF.','.avif,image/avif'),
 ('bmp','png','BMP to PNG Converter','Convert BMP images to PNG.','.bmp,image/bmp'),
 ('gif','png','GIF to PNG Converter','Convert a GIF (first frame) to PNG.','.gif,image/gif')]
R=lambda n,l,mn,mx,d,st=1:'<label>%s <input class="opt" type="range" name="%s" min="%s" max="%s" step="%s" value="%s"> <span id="v_%s">%s</span></label>'%(l,n,mn,mx,st,d,n,d)
GT=[('image-flip','Flip Image','flip','Flip an image horizontally, vertically or both.','<label>Direction <select class="opt" name="mode"><option value="h">Horizontal</option><option value="v">Vertical</option><option value="both">Both</option></select></label>'),
 ('circle-crop','Circle Crop','circle','Crop an image to a circle with a transparent background.',''),
 ('rounded-corners','Rounded Corners','round','Round the corners of an image with a transparent background.',R('pct','Radius % of short side',0,50,20)),
 ('image-border','Add Image Border','border','Add a solid color border around an image.',R('width','Width px',0,100,10)+'<label>Color <input class="opt" type="color" name="color" value="#222222"></label>')]
rows=[];meta=[]
for fr,to,name,desc,acc in CVT:
    slug='%s-to-%s'%(fr,to);path='images/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; your file is never uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px"><input id="f" type="file" accept="%s" aria-label="Choose an image">%s<a id="dl" href="#" style="display:none"><button type="button">Download</button></a><span id="st" class="mu" role="status" aria-live="polite">Choose a file or drop it on the page.</span></div>
<img id="pv" alt="Converted preview" style="max-width:100%%;margin-top:12px">
<footer class="mu"><p>Related: <a href="image-convert.html">Image Convert</a> &middot; <a href="image-compress.html">Image Compress</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),acc,Q if to!='png' else '',CV.replace('%FROM%',json.dumps(fr)).replace('%TO%',json.dumps(to)))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Images',desc]);meta.append(['cv',slug,fr,to])
for slug,name,kind,desc,ctl in GT:
    path='images/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; your image is never uploaded. A sample is shown until you choose a file.</p>
<div class="row" style="flex-wrap:wrap;gap:12px"><input id="f" type="file" accept="image/*" aria-label="Choose an image">%s<button id="dl">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:12px"><figure style="margin:0"><figcaption class="mu">Original</figcaption><canvas id="src" style="max-width:100%%;height:auto"></canvas></figure><figure style="margin:0"><figcaption class="mu">Result</figcaption><canvas id="out" style="max-width:100%%;height:auto"></canvas></figure></div>
<footer class="mu"><p>Related: <a href="image-rotate-flip.html">Rotate &amp; Flip</a> &middot; <a href="image-crop.html">Image Crop</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),ctl,GEO.replace('%KIND%',json.dumps(kind)))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Images',desc]);meta.append(['geo',slug,kind])
json.dump(meta,open('/tmp/pw/img2-pages.json','w'))
print(register(rows),'registered')
