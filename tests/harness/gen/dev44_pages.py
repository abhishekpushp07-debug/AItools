import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

MK=r"""(function(){"use strict";const $=id=>document.getElementById(id);const P=location.pathname;const STYLE=/phone-mockup/.test(P)?"phone":/laptop-mockup/.test(P)?"laptop":"browser";
function layout(style,iw,ih,pad){iw=Math.floor(iw);ih=Math.floor(ih);pad=Math.floor(pad);if(!["phone","laptop","browser"].includes(style))throw new Error("Unknown style");if(!(iw>=1&&ih>=1&&iw<=8192&&ih<=8192))throw new Error("Image must be 1 to 8192 px on each side");if(!(pad>=0&&pad<=128))throw new Error("Margin must be 0 to 128");
 if(style==="phone")return{w:iw+28+2*pad,h:ih+28+2*pad,img:{x:pad+14,y:pad+14},rects:[{x:pad,y:pad,w:iw+28,h:ih+28,c:"#111111"}],dots:[]};
 if(style==="laptop")return{w:iw+64+2*pad,h:ih+38+2*pad,img:{x:pad+32,y:pad+12},rects:[{x:pad+20,y:pad,w:iw+24,h:ih+24,c:"#1b1b1b"},{x:pad,y:pad+ih+24,w:iw+64,h:14,c:"#c9c9c9"}],dots:[]};
 const rects=[{x:pad,y:pad,w:iw,h:40,c:"#f1f3f4"}];if(iw>=120)rects.push({x:pad+72,y:pad+10,w:iw-88,h:20,c:"#ffffff"});
 return{w:iw+2*pad,h:ih+40+2*pad,img:{x:pad,y:pad+40},rects:rects,dots:[0,1,2].map(i=>({x:pad+14+i*16,y:pad+20,r:5,c:"#c7c7c7"}))}}
window.__mk={layout};
let img=null;function draw(){if(!img)return;try{const L=layout(STYLE,img.width,img.height,Number($("pad").value));const c=$("out");c.width=L.w;c.height=L.h;const x=c.getContext("2d");x.clearRect(0,0,L.w,L.h);
 for(const r of L.rects){x.fillStyle=r.c;x.fillRect(r.x,r.y,r.w,r.h)}for(const d of L.dots){x.fillStyle=d.c;x.beginPath();x.arc(d.x,d.y,d.r,0,Math.PI*2);x.fill()}
 x.drawImage(img,L.img.x,L.img.y);$("st").textContent=L.w+" x "+L.h+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u});
$("pad").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="mockup.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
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

for slug,name,desc in [('phone-mockup','Phone Mockup','Place a screenshot inside a simple phone frame.'),('laptop-mockup','Laptop Mockup','Place a screenshot on a simple laptop screen with a base.'),('browser-mockup','Browser Mockup','Place a screenshot inside a simple browser window with an address bar.')]:
    w(slug,name,desc,'<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose a screenshot"><label>Margin (px) <input id="pad" type="number" min="0" max="128" value="16"></label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>',MK,'<a href="macos-window-frame.html">macOS Window Frame</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev44-pages.json','w'))
print(register(rows),'registered')
