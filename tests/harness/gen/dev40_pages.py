import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

HT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function halftone(d,w,h,cell,inv){cell=Math.floor(cell);if(!(cell>=2&&cell<=64))throw new Error("Cell size must be 2 to 64");const o=new Uint8ClampedArray(d.length);const bg=inv?0:255,fg=inv?255:0;
 for(let by=0;by<h;by+=cell)for(let bx=0;bx<w;bx+=cell){const x1=Math.min(w,bx+cell),y1=Math.min(h,by+cell),cnt=(x1-bx)*(y1-by);let s=0;
  for(let y=by;y<y1;y++)for(let x=bx;x<x1;x++){const i=(y*w+x)*4,a=d[i+3];const c=k=>Math.floor((d[i+k]*a+255*(255-a))/255);s+=Math.floor((299*c(0)+587*c(1)+114*c(2))/1000)}
  const L=Math.floor((s+Math.floor(cnt/2))/cnt);const cov=inv?L:255-L;
  for(let y=by;y<y1;y++)for(let x=bx;x<x1;x++){const dx=2*(x-bx)+1-cell,dy=2*(y-by)+1-cell;const on=(dx*dx+dy*dy)*255*355<=4*cov*cell*cell*113;const v=on?fg:bg,i=(y*w+x)*4;o[i]=o[i+1]=o[i+2]=v;o[i+3]=255}}return o}
window.__ht={halftone};
let img=null;function draw(){if(!img)return;try{const c=$("out");c.width=img.width;c.height=img.height;const x=c.getContext("2d",{willReadFrequently:true});x.drawImage(img,0,0);const id=x.getImageData(0,0,c.width,c.height);x.putImageData(new ImageData(halftone(id.data,c.width,c.height,Number($("b").value),$("inv").checked),c.width,c.height),0,0);$("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u});
$("b").addEventListener("input",draw);$("inv").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="halftone.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
})();"""
rows=[];meta=[]
def w(slug,name,desc,body,js,rel):
    path='images/%s.html'%slug;h=head(name,desc,path,name)
    page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<footer class="mu"><p>Related: %s<a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,rel,js)
    open(ROOT+'/'+path,'w').write(page);rows.append([path,name,'Images',desc]);meta.append(slug)

w('halftone-generator','Halftone Generator','Turn a picture into a black and white dot pattern like a newspaper print.','<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><label>Cell size <input id="b" type="number" min="2" max="64" value="8"></label><label><input id="inv" type="checkbox"> White dots on black</label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>',HT,'<a href="pixel-art-maker.html">Pixel Art Maker</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev40-pages.json','w'))
print(register(rows),'registered')
