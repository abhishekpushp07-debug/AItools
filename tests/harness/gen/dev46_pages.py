import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

ENGINE=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function process(px,w,h,rad){
 px=px.slice();const n=w*h;const g=new Uint8Array(n);
 for(let i=0;i<n;i++){const o=4*i;g[i]=(77*px[o]+150*px[o+1]+29*px[o+2])>>8}
 const inv=new Uint8Array(n);for(let i=0;i<n;i++)inv[i]=255-g[i];
 if(!(rad>=1&&rad<=20))throw new Error("Radius must be 1 to 20");
 const win=2*rad+1;const tmp=new Uint8Array(n);const out=new Uint8Array(n);
 for(let y=0;y<h;y++){let acc=0;
  for(let x=-rad;x<=rad;x++){const cx=x<0?0:(x>=w?w-1:x);acc+=inv[y*w+cx]}
  for(let x=0;x<w;x++){tmp[y*w+x]=Math.floor(acc/win);
   const xa=x-rad,xb=x+rad+1;
   const ca=xa<0?0:(xa>=w?w-1:xa),cb=xb<0?0:(xb>=w?w-1:xb);
   acc+=inv[y*w+cb]-inv[y*w+ca]}}
 for(let x=0;x<w;x++){let acc=0;
  for(let y=-rad;y<=rad;y++){const cy=y<0?0:(y>=h?h-1:y);acc+=tmp[cy*w+x]}
  for(let y=0;y<h;y++){out[y*w+x]=Math.floor(acc/win);
   const ya=y-rad,yb=y+rad+1;
   const ca=ya<0?0:(ya>=h?h-1:ya),cb=yb<0?0:(yb>=h?h-1:yb);
   acc+=tmp[cb*w+x]-tmp[ca*w+x]}}
 const res=new Uint8Array(n*4);
 for(let i=0;i<n;i++){const b=out[i];let v;
  if(b>=255)v=255;else{const d=Math.floor(g[i]*255/(255-b));v=d>255?255:d}
  res[4*i]=v;res[4*i+1]=v;res[4*i+2]=v;res[4*i+3]=255}
 return res}
window.__sketch={process};
let img=null;
function draw(){if(!img)return;try{
 const rad=Number($("rad").value);const c=$("out");c.width=img.width;c.height=img.height;
 const x=c.getContext("2d");x.drawImage(img,0,0);
 const d=x.getImageData(0,0,c.width,c.height);
 const r=process(d.data,c.width,c.height,rad);
 d.data.set(r);x.putImageData(d,0,0);
 $("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();
 im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};
 im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};
 im.src=u});
$("rad").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="sketch.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
})();"""

rows=[]
slug='photo-to-sketch';name='Photo to Sketch'
desc='Turn a photo into a pencil sketch with an adjustable softness control.'
path='images/%s.html'%slug
h=head(name,desc,path,name)
body='''<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose a photo"><label>Softness <input id="rad" type="range" min="1" max="20" value="7"></label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>'''
page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<footer class="mu"><p>Related: <a href="image-color-adjust.html">Image Color Adjust</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,ENGINE)
open(ROOT+'/'+path,'w').write(page)
rows.append([path,name,'Images',desc])
print(register(rows),'registered')
