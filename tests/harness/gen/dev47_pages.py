import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

ENGINE=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function process(px,w,h,c){
 if(!(c>=0&&c<=128))throw new Error("Clean level must be 0 to 128");
 const n=w*h;const res=new Uint8Array(n*4);const den=255-c;
 for(let i=0;i<n;i++){const o=4*i;
  const g=(77*px[o]+150*px[o+1]+29*px[o+2])>>8;
  let a=255-g-c;if(a<0)a=0;
  a=Math.floor(a*255/den);if(a>255)a=255;
  res[o]=px[o];res[o+1]=px[o+1];res[o+2]=px[o+2];res[o+3]=a}
 return res}
window.__sig={process};
let img=null;
function draw(){if(!img)return;try{
 const c=$("out");c.width=img.width;c.height=img.height;
 const x=c.getContext("2d");x.clearRect(0,0,c.width,c.height);x.drawImage(img,0,0);
 const d=x.getImageData(0,0,c.width,c.height);
 d.data.set(process(d.data,c.width,c.height,Number($("cl").value)));
 x.putImageData(d,0,0);
 $("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();
 im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};
 im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};
 im.src=u});
$("cl").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="signature.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
})();"""

rows=[]
slug='signature-extractor';name='Signature Extractor'
desc='Cut a signature out of a photo of paper and save it as a transparent PNG.'
path='images/%s.html'%slug
h=head(name,desc,path,name)
body='''<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose a photo of the signature"><label>Clean <input id="cl" type="range" min="0" max="128" value="32"></label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>'''
page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<footer class="mu"><p>Related: <a href="photo-to-sketch.html">Photo to Sketch</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,ENGINE)
open(ROOT+'/'+path,'w').write(page)
rows.append([path,name,'Images',desc])
print(register(rows),'registered')
