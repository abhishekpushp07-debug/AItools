import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

SP=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function layout(sizes,cols,pad){if(!Array.isArray(sizes)||sizes.length===0)throw new Error("Choose at least one image");cols=Math.floor(cols);pad=Math.floor(pad);if(!(cols>=1&&cols<=32))throw new Error("Columns must be 1 to 32");if(!(pad>=0&&pad<=64))throw new Error("Padding must be 0 to 64");
 for(const s of sizes)if(!(Number.isInteger(s[0])&&Number.isInteger(s[1])&&s[0]>0&&s[1]>0))throw new Error("Every image needs a width and height");
 const n=sizes.length,c=Math.min(cols,n),rows=Math.ceil(n/c);let cw=0,ch=0;for(const s of sizes){cw=Math.max(cw,s[0]);ch=Math.max(ch,s[1])}
 const W=pad+c*(cw+pad),H=pad+rows*(ch+pad);if(W>16384||H>16384)throw new Error("The sheet would be larger than 16384 px");
 return{w:W,h:H,cols:c,rows:rows,cell:[cw,ch],items:sizes.map((s,i)=>({i:i,x:pad+(i%c)*(cw+pad),y:pad+Math.floor(i/c)*(ch+pad),w:s[0],h:s[1]}))}}
window.__sp={layout};
let imgs=[],names=[];
function draw(){if(!imgs.length)return;try{const L=layout(imgs.map(i=>[i.width,i.height]),Number($("cols").value),Number($("pad").value));const c=$("out");c.width=L.w;c.height=L.h;const x=c.getContext("2d");x.clearRect(0,0,L.w,L.h);L.items.forEach(it=>x.drawImage(imgs[it.i],it.x,it.y));
 $("json").value=JSON.stringify({width:L.w,height:L.h,frames:L.items.map(it=>({name:names[it.i],x:it.x,y:it.y,w:it.w,h:it.h}))},null,2);$("st").textContent=L.w+" x "+L.h+" px, "+imgs.length+" images"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",async e=>{const fs=Array.from(e.target.files);if(!fs.length)return;const out=[],nm=[];
 for(const f of fs){const u=URL.createObjectURL(f);try{const im=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error("not an image"));i.src=u});out.push(im);nm.push(f.name)}catch(er){$("st").textContent="Error: "+f.name+" is not an image the browser can open";URL.revokeObjectURL(u);return}URL.revokeObjectURL(u)}
 imgs=out;names=nm;draw()});
["cols","pad"].forEach(i=>$(i).addEventListener("input",draw));
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="sprite-sheet.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
$("cp").addEventListener("click",()=>{navigator.clipboard&&navigator.clipboard.writeText($("json").value)});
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

w('sprite-sheet-generator','Sprite Sheet Generator','Pack several images into one sprite sheet with a JSON list of every frame position.','<div class="row"><input id="f" type="file" accept="image/*" multiple aria-label="Choose images"><label>Columns <input id="cols" type="number" min="1" max="32" value="4"></label><label>Padding (px) <input id="pad" type="number" min="0" max="64" value="2"></label><button id="dl" type="button">Download PNG</button><button id="cp" type="button">Copy JSON</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas><textarea id="json" rows="8" style="width:100%;margin-top:12px" readonly aria-label="Frame list as JSON"></textarea>',SP,'<a href="image-tile.html">Image Tile Splitter</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev41-pages.json','w'))
print(register(rows),'registered')
