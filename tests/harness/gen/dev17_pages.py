import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ICO=r'''(function(){"use strict";const $=id=>document.getElementById(id);
const SIZES=[16,24,32,48,64,128,256];
function le16(n){return[n&255,(n>>8)&255]}function le32(n){return[n&255,(n>>8)&255,(n>>16)&255,(n>>>24)&255]}
function pack(pngs,sizes){const n=pngs.length;let off=6+16*n;const h=[0,0,1,0].concat(le16(n)),parts=[];
 pngs.forEach((p,i)=>{const s=sizes[i];h.push(s>=256?0:s,s>=256?0:s,0,0,...le16(1),...le16(32),...le32(p.length),...le32(off));off+=p.length;parts.push(p)});
 const out=new Uint8Array(off);out.set(h,0);let o=6+16*n;parts.forEach(p=>{out.set(p,o);o+=p.length});return out}
async function make(img,sizes){const pngs=[];for(const s of sizes){const c=document.createElement("canvas");c.width=c.height=s;const x=c.getContext("2d");x.imageSmoothingQuality="high";
  const k=Math.min(s/img.width,s/img.height),w=Math.max(1,Math.round(img.width*k)),h=Math.max(1,Math.round(img.height*k));x.drawImage(img,Math.floor((s-w)/2),Math.floor((s-h)/2),w,h);
  const b=await new Promise(r=>c.toBlob(r,"image/png"));pngs.push(new Uint8Array(await b.arrayBuffer()))}
 return pack(pngs,sizes)}
window.__ico={make,pack,SIZES};
function chosen(){return Array.from(document.querySelectorAll(".sz")).filter(e=>e.checked).map(e=>Number(e.value))}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const sizes=chosen();if(!sizes.length){$("st").textContent="Error: Pick at least one size";return}
 const u=URL.createObjectURL(f),im=new Image();im.onload=async()=>{try{const bytes=await make(im,sizes);URL.revokeObjectURL(u);
   const a=$("dl");if(a.href.startsWith("blob:"))URL.revokeObjectURL(a.href);a.href=URL.createObjectURL(new Blob([bytes],{type:"image/x-icon"}));a.download=(f.name.replace(/\.[^.]+$/,"")||"icon")+".ico";a.style.display="";
   $("st").textContent="Done. "+sizes.length+" sizes, "+bytes.length+" bytes."}catch(err){$("st").textContent="Error: "+err.message}};
  im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u});
})();'''
PH=r'''(function(){"use strict";const $=id=>document.getElementById(id);
function render(o){const w=Math.floor(Number(o.w)),h=Math.floor(Number(o.h));if(!(w>=1&&w<=4000&&h>=1&&h<=4000))throw new Error("Width and height must be 1 to 4000");
 if(!/^#[0-9a-fA-F]{6}$/.test(o.bg)||!/^#[0-9a-fA-F]{6}$/.test(o.fg))throw new Error("Colors must look like #aabbcc");
 const c=document.createElement("canvas");c.width=w;c.height=h;const x=c.getContext("2d");x.fillStyle=o.bg;x.fillRect(0,0,w,h);
 const t=o.text===""||o.text===undefined?w+" x "+h:String(o.text);
 if(o.text!=="-"){x.fillStyle=o.fg;x.textAlign="center";x.textBaseline="middle";const fs=Math.max(8,Math.floor(Math.min(h*0.25,w/Math.max(4,t.length)*1.6)));x.font="bold "+fs+"px system-ui,sans-serif";x.fillText(t,w/2,h/2,w*0.9)}
 return c}
window.__ph={render};
function run(){const o={};document.querySelectorAll(".f").forEach(e=>o[e.name]=e.value);try{const c=render(o);const out=$("out");out.width=c.width;out.height=c.height;out.getContext("2d").drawImage(c,0,0);$("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
document.querySelectorAll(".f").forEach(e=>e.addEventListener("input",run));
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="placeholder-"+$("out").width+"x"+$("out").height+".png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
run()})();'''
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
sz=''.join('<label><input type="checkbox" class="sz" value="%d"%s> %d</label> '%(s,' checked' if s in(16,32,48,256) else '',s) for s in [16,24,32,48,64,128,256])
w('image-to-ico','Image to ICO Converter','Turn a PNG, JPG or WebP into a Windows .ico file with several icon sizes.','<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><span>Sizes: '+sz+'</span><a id="dl" href="#" style="display:none"><button type="button">Download .ico</button></a><span id="st" class="mu" role="status" aria-live="polite"></span></div>',ICO,'<a href="image-convert.html">Image Convert</a> &middot; <a href="image-icon-pack.html">Icon Pack</a> &middot; ')
f=lambda n,l,v,t='text':'<label>%s <input class="f" name="%s" value="%s" type="%s" autocomplete="off"></label>'%(l,n,v,t)
w('placeholder-image','Placeholder Image Generator','Make a placeholder image of any size with your own colors and text.','<div class="row">'+f('w','Width','600')+f('h','Height','400')+f('bg','Background','#cccccc','color')+f('fg','Text color','#333333','color')+f('text','Text (blank = size, - = none)','')+'<button id="dl">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>',PH,'<a href="image-border.html">Image Border</a> &middot; <a href="image-convert.html">Image Convert</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev17-pages.json','w'))
print(register(rows),'registered')
