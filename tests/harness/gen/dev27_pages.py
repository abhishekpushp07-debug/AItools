import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

ASC=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const SETS={standard:"@%#*+=-:. ",blocks:"\u2588\u2593\u2592\u2591 ",simple:"#. ",binary:"10"};
function map(d,w,h,set,inv){const cs=Array.from(SETS[set]||"");if(!cs.length)throw new Error("Unknown character set");const n=cs.length;const lines=[];
 for(let y=0;y<h;y++){let l="";for(let x=0;x<w;x++){const i=(y*w+x)*4,a=d[i+3];const c=k=>Math.floor((d[i+k]*a+255*(255-a))/255);
  const g=Math.floor((299*c(0)+587*c(1)+114*c(2))/1000);let k=Math.floor(g*n/256);if(inv)k=n-1-k;l+=cs[k]}lines.push(l)}return lines.join("\n")}
async function conv(img,cols,set,inv){const w=Math.max(10,Math.min(300,Math.floor(cols)));const h=Math.max(1,Math.round(w*img.height/img.width*0.5));const c=document.createElement("canvas");c.width=w;c.height=h;const x=c.getContext("2d",{willReadFrequently:true});x.imageSmoothingQuality="high";x.drawImage(img,0,0,w,h);return map(x.getImageData(0,0,w,h).data,w,h,set,inv)}
window.__ascii={map,SETS};
function load(f){const u=URL.createObjectURL(f),im=new Image();im.onload=async()=>{try{$("out").textContent=await conv(im,Number($("cols").value),$("set").value,$("inv").checked);$("st").textContent="Done."}catch(e){$("st").textContent="Error: "+e.message}URL.revokeObjectURL(u)};im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u}
let last=null;$("f").addEventListener("change",e=>{last=e.target.files[0];if(last)load(last)});["cols","set","inv"].forEach(i=>$(i).addEventListener("input",()=>{if(last)load(last)}));
$("cp").addEventListener("click",()=>{navigator.clipboard&&navigator.clipboard.writeText($("out").textContent)});
})();"""
PIX=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function pixelate(d,w,h,b){b=Math.floor(b);if(!(b>=1&&b<=256))throw new Error("Block size must be 1 to 256");const o=new Uint8ClampedArray(d.length);
 for(let by=0;by<h;by+=b)for(let bx=0;bx<w;bx+=b){const x1=Math.min(w,bx+b),y1=Math.min(h,by+b),cnt=(x1-bx)*(y1-by);const s=[0,0,0,0];
  for(let y=by;y<y1;y++)for(let x=bx;x<x1;x++){const i=(y*w+x)*4;for(let k=0;k<4;k++)s[k]+=d[i+k]}
  const m=s.map(v=>Math.floor((v+Math.floor(cnt/2))/cnt));for(let y=by;y<y1;y++)for(let x=bx;x<x1;x++){const i=(y*w+x)*4;for(let k=0;k<4;k++)o[i+k]=m[k]}}return o}
window.__pix={pixelate};
let img=null;function draw(){if(!img)return;try{const c=$("out");c.width=img.width;c.height=img.height;const x=c.getContext("2d",{willReadFrequently:true});x.drawImage(img,0,0);const id=x.getImageData(0,0,c.width,c.height);x.putImageData(new ImageData(pixelate(id.data,c.width,c.height,Number($("b").value)),c.width,c.height),0,0);$("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u});
$("b").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="pixel-art.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
})();"""
FAV=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function render(o){const s=Math.floor(Number(o.size));if(!(s>=16&&s<=512))throw new Error("Size must be 16 to 512");const r=Number(o.radius);if(!(r>=0&&r<=50))throw new Error("Roundness must be 0 to 50");
 if(!/^#[0-9a-fA-F]{6}$/.test(o.bg)||!/^#[0-9a-fA-F]{6}$/.test(o.fg))throw new Error("Colors must look like #aabbcc");const t=Array.from(String(o.text)).slice(0,3).join("");
 const c=document.createElement("canvas");c.width=c.height=s;const x=c.getContext("2d");const rr=Math.floor(s*r/100);x.fillStyle=o.bg;x.beginPath();x.moveTo(rr,0);x.arcTo(s,0,s,s,rr);x.arcTo(s,s,0,s,rr);x.arcTo(0,s,0,0,rr);x.arcTo(0,0,s,0,rr);x.closePath();x.fill();
 if(t){x.fillStyle=o.fg;x.textAlign="center";x.textBaseline="middle";const fs=Math.floor(s*(t.length===1?0.7:t.length===2?0.5:0.38));x.font="bold "+fs+"px system-ui,sans-serif";x.fillText(t,s/2,s/2+fs*0.04)}return c}
window.__fav={render};
function run(){const o={};document.querySelectorAll(".f").forEach(e=>o[e.name]=e.value);try{const c=render(o);const out=$("out");out.width=c.width;out.height=c.height;out.getContext("2d").drawImage(c,0,0);$("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
document.querySelectorAll(".f").forEach(e=>e.addEventListener("input",run));
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="favicon-"+$("out").width+".png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
run()})();"""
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

sel=lambda n,l,o,d:'<label>%s <select id="%s">%s</select></label>'%(l,n,''.join('<option value="%s"%s>%s</option>'%(v,' selected' if v==d else '',t) for v,t in o))
w('image-to-ascii','Image to ASCII Art','Turn a picture into text art made of characters.','<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><label>Columns <input id="cols" type="number" min="10" max="300" value="80"></label>'+sel('set','Characters',[('standard','Standard'),('blocks','Blocks'),('simple','Simple'),('binary','Binary')],'standard')+'<label><input id="inv" type="checkbox"> Invert</label><button id="cp" type="button">Copy</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><pre id="out" style="overflow:auto;font-size:6px;line-height:6px;font-family:monospace;margin-top:12px"></pre>',ASC,'<a href="image-convert.html">Image Convert</a> &middot; ')
w('pixel-art-maker','Pixel Art Maker','Make any picture look like pixel art by averaging it into big square blocks.','<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><label>Block size <input id="b" type="number" min="1" max="256" value="8"></label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>',PIX,'<a href="image-convert.html">Image Convert</a> &middot; ')
f=lambda n,l,v,t='text':'<label>%s <input class="f" name="%s" value="%s" type="%s" autocomplete="off"></label>'%(l,n,v,t)
w('text-favicon-generator','Text Favicon Generator','Make a favicon from one to three letters or an emoji on a colored square.','<div class="row">'+f('text','Text (1 to 3 characters)','A')+f('bg','Background','#336699','color')+f('fg','Text color','#ffffff','color')+f('size','Size (px)','64')+f('radius','Roundness (0 to 50)','20')+'<button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="margin-top:12px"></canvas>',FAV,'<a href="image-to-ico.html">Image to ICO</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev27-pages.json','w'))
print(register(rows),'registered')
