import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

WF=r"""(function(){"use strict";const $=id=>document.getElementById(id);const STYLE=/macos-window-frame/.test(location.pathname)?"mac":"win";
const BAR={mac:28,win:32},BARC={mac:"#ececec",win:"#ffffff"},DOTS=["#ff5f57","#febc2e","#28c840"];
function layout(style,iw,ih,pad){iw=Math.floor(iw);ih=Math.floor(ih);pad=Math.floor(pad);if(!BAR[style])throw new Error("Unknown style");if(!(iw>=1&&ih>=1&&iw<=8192&&ih<=8192))throw new Error("Image must be 1 to 8192 px on each side");if(!(pad>=0&&pad<=128))throw new Error("Margin must be 0 to 128");
 const bar=BAR[style];return{w:iw+2*pad,h:ih+bar+2*pad,bar:bar,barColor:BARC[style],img:{x:pad,y:pad+bar,w:iw,h:ih},bar_rect:{x:pad,y:pad,w:iw,h:bar},dots:style==="mac"?DOTS.map((c,i)=>({x:pad+16+i*20,y:pad+14,r:6,c:c})):[]}}
window.__wf={layout};
let img=null;function draw(){if(!img)return;try{const L=layout(STYLE,img.width,img.height,Number($("pad").value));const c=$("out");c.width=L.w;c.height=L.h;const x=c.getContext("2d");x.clearRect(0,0,L.w,L.h);
 x.fillStyle=L.barColor;x.fillRect(L.bar_rect.x,L.bar_rect.y,L.bar_rect.w,L.bar_rect.h);
 if(STYLE==="mac"){for(const d of L.dots){x.fillStyle=d.c;x.beginPath();x.arc(d.x,d.y,d.r,0,Math.PI*2);x.fill()}}
 else{x.strokeStyle="#222222";x.lineWidth=1;const r=L.bar_rect,cy=r.y+16;const bx=r.x+r.w;x.beginPath();x.moveTo(bx-110,cy+0.5);x.lineTo(bx-100,cy+0.5);x.moveTo(bx-65.5,cy-5);x.lineTo(bx-55.5,cy-5);x.lineTo(bx-55.5,cy+5);x.lineTo(bx-65.5,cy+5);x.closePath();x.moveTo(bx-30,cy-5);x.lineTo(bx-20,cy+5);x.moveTo(bx-20,cy-5);x.lineTo(bx-30,cy+5);x.stroke()}
 x.drawImage(img,L.img.x,L.img.y);$("st").textContent=L.w+" x "+L.h+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u});
$("pad").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="window-frame.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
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

for slug,name,desc,st in [('macos-window-frame','macOS Window Frame','Put a screenshot inside a macOS style window frame with traffic light buttons.','mac'),('windows-window-frame','Windows Window Frame','Put a screenshot inside a Windows style window frame with title bar buttons.','win')]:
    w(slug,name,desc,'<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose a screenshot"><label>Margin (px) <input id="pad" type="number" min="0" max="128" value="16"></label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>',WF,'<a href="image-border.html">Image Border</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev43-pages.json','w'))
print(register(rows),'registered')
