import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

# ---------------- add-caption (caption bar below image) ----------------
AC_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Add Caption to Image</h1>
<p class="mu">Add a caption strip below your image, with your text, colors and size. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"></div>
<div class="row" style="flex-wrap:wrap;gap:12px"><label style="flex:1;min-width:260px">Caption<br><textarea class="f" name="text" rows="2" spellcheck="false">A quiet morning by the lake.</textarea></label></div>
<div class="row"><label>Text size <select class="f" name="size"><option>14</option><option selected>18</option><option>24</option><option>32</option></select></label><label>Bar color <select class="f" name="bar"><option value="white" selected>White</option><option value="black">Black</option></select></label><label>Text color <select class="f" name="fg"><option value="auto" selected>Auto</option><option value="black">Black</option><option value="white">White</option></select></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="vw" style="display:none;overflow:auto;max-height:70vh"><canvas id="cv" style="max-width:100%"></canvas></div>
<p id="dlrow" style="display:none"><a id="dl" download="captioned.png">Download PNG</a></p>
<footer class="mu"><p>Related: <a href="meme-generator.html">Meme Generator</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
AC_SCRIPT=r"""(function(){"use strict";const KIND="cap";const OUT=[["width","Image width"],["height","Image height"],["bar","Caption height"],["lines","Caption lines"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});const PAD=12;
function wraplines(text,cw,maxw){const out=[];
 String(text).split("\n").forEach(par=>{const words=par.split(/(\s+)/).filter(x=>x!=="");let cur="";
  words.forEach(w=>{if((cur+w).length*cw<=maxw||cur===""){cur+=w}else{if(cur.trim()!=="")out.push(cur.trimEnd());cur=w.replace(/^\s+/,"")}});
  if(cur.trim()!==""||par==="")out.push(cur.trimEnd())});
 while(out.length&&!out[0].trim())out.shift();while(out.length&&!out[out.length-1].trim())out.pop();
 return out}
function cap(v){const w=Number(v.width),h=Number(v.height);if(!(w>0&&h>0))throw new Error("Choose an image first");
 const text=String(v.text);if(!text.trim())throw new Error("Write a caption first");
 const size=Number(v.size);if(![14,18,24,32].includes(size))throw new Error("Pick a text size");
 const cw=Math.ceil(size*0.55),lh=Math.round(size*1.3);
 const lines=wraplines(text,cw,w-2*PAD);if(lines.length>10)throw new Error("Caption fits at most 10 lines");
 const bar=PAD*2+lines.length*lh;
 return{width:w,height:h+bar,bar:bar,lines:lines.length,cw:cw,lh:lh}}
function compute(kind,v){if(kind!=="cap")return E("Unknown kind");try{return cap(v)}catch(e){return E(e.message)}}
function vals(){const v={width:im?im.naturalWidth:0,height:im?im.naturalHeight:0};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
let im=null;
function render(){const o=$("res");if(!im)return;const r=compute("cap",vals());
 if(r.error){o.innerHTML="";$("st").textContent=r.error;$("vw").style.display="none";$("dlrow").style.display="none";return}
 $("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+r[k]+"</dd>").join("");
 const v=vals();const size=Number(v.size);
 const barC=String(v.bar)==="black"?"#000000":"#ffffff";
 const fg=String(v.fg);const fgC=fg==="auto"?(barC==="#000000"?"#ffffff":"#000000"):(fg==="black"?"#000000":"#ffffff");
 const cv=$("cv");cv.width=r.width;cv.height=r.height;const g=cv.getContext("2d");
 g.drawImage(im,0,0);g.fillStyle=barC;g.fillRect(0,im.naturalHeight,r.width,r.bar);
 g.fillStyle=fgC;g.font=size+"px system-ui,sans-serif";g.textBaseline="top";g.textAlign="center";
 const lines=wraplines(String(v.text),r.cw,r.width-2*PAD);
 lines.forEach((s,i)=>g.fillText(s,r.width/2,im.naturalHeight+PAD+i*r.lh));
 g.textAlign="left";$("vw").style.display="";$("dlrow").style.display="";$("dl").href=cv.toDataURL("image/png")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",()=>{const file=$("f").files[0];if(!file)return;const el=new Image();
 el.onload=()=>{im=el;render()};el.onerror=()=>{im=null;$("vw").style.display="none";$("st").textContent="That file is not an image, or it could not be decoded"};
 el.src=URL.createObjectURL(file)})})();"""
h=head("Add Caption to Image","Add a caption strip below your image, with your text, colors and size.","images/add-caption.html","Add Caption to Image")
open(ROOT+'/images/add-caption.html','w').write(h.split('<main>')[0]+'<main>'+AC_BODY+'</main>\n<script>'+AC_SCRIPT+'</script></body></html>')

# ---------------- add-text-to-image (overlay) ----------------
AT_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Add Text to Image</h1>
<p class="mu">Overlay text on your image at any corner or the center, with size and color. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"></div>
<div class="row" style="flex-wrap:wrap;gap:12px"><label style="flex:1;min-width:260px">Text<br><textarea class="f" name="text" rows="2" spellcheck="false">Sample text</textarea></label></div>
<div class="row"><label>Position <select class="f" name="pos"><option value="tl">Top left</option><option value="tc">Top center</option><option value="tr">Top right</option><option value="c" selected>Center</option><option value="bl">Bottom left</option><option value="bc">Bottom center</option><option value="br">Bottom right</option></select></label><label>Size <select class="f" name="size"><option>14</option><option selected>24</option><option>36</option><option>48</option></select></label><label>Color <select class="f" name="color"><option value="#ffffff" selected>White</option><option value="#000000">Black</option><option value="#ffd400">Yellow</option><option value="#ff3355">Red</option></select></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="vw" style="display:none;overflow:auto;max-height:70vh"><canvas id="cv" style="max-width:100%"></canvas></div>
<p id="dlrow" style="display:none"><a id="dl" download="text-image.png">Download PNG</a></p>
<footer class="mu"><p>Related: <a href="add-caption.html">Add Caption to Image</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
AT_SCRIPT=r"""(function(){"use strict";const KIND="ov";const OUT=[["width","Image width"],["height","Image height"],["x","Text X"],["y","Text Y"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
function ov(v){const w=Number(v.width),h=Number(v.height);if(!(w>0&&h>0))throw new Error("Choose an image first");
 const text=String(v.text);if(!text.trim())throw new Error("Write some text first");
 const size=Number(v.size);if(![14,24,36,48].includes(size))throw new Error("Pick a text size");
 const pos=String(v.pos);if(!["tl","tc","tr","c","bl","bc","br"].includes(pos))throw new Error("Pick a position");
 const lines=text.replace(/\n+$/,"").split("\n");if(lines.length>10)throw new Error("Up to 10 lines");
 const cw=Math.ceil(size*0.55),lh=Math.round(size*1.3);
 const tw=Math.max.apply(null,lines.map(l=>l.length))*cw,th=lines.length*lh;
 const m=Math.max(4,Math.round(Math.min(w,h)*0.04));
 let x,y;
 if(pos.includes("l"))x=m;else if(pos.includes("r"))x=w-m-tw;else x=Math.round((w-tw)/2);
 if(pos.startsWith("t"))y=m;else if(pos.startsWith("b"))y=h-m-th;else y=Math.round((h-th)/2);
 if(x<0)x=0;if(y<0)y=0;
 return{width:w,height:h,x:x,y:y,tw:tw,th:th,cw:cw,lh:lh}}
function compute(kind,v){if(kind!=="ov")return E("Unknown kind");try{return ov(v)}catch(e){return E(e.message)}}
function vals(){const v={width:im?im.naturalWidth:0,height:im?im.naturalHeight:0};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
let im=null;
function render(){const o=$("res");if(!im)return;const r=compute("ov",vals());
 if(r.error){o.innerHTML="";$("st").textContent=r.error;$("vw").style.display="none";$("dlrow").style.display="none";return}
 $("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+r[k]+"</dd>").join("");
 const v=vals();const size=Number(v.size);
 const cv=$("cv");cv.width=r.width;cv.height=r.height;const g=cv.getContext("2d");
 g.drawImage(im,0,0);g.font=size+"px ui-monospace,Menlo,Consolas,monospace";g.textBaseline="top";
 const lines=String(v.text).replace(/\n+$/,"").split("\n");
 g.lineWidth=Math.max(2,Math.round(size/10));g.strokeStyle="rgba(0,0,0,0.65)";
 lines.forEach((s,i)=>{g.strokeText(s,r.x,r.y+i*r.lh)});
 g.fillStyle=String(v.color);
 lines.forEach((s,i)=>{g.fillText(s,r.x,r.y+i*r.lh)});
 $("vw").style.display="";$("dlrow").style.display="";$("dl").href=cv.toDataURL("image/png")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",()=>{const file=$("f").files[0];if(!file)return;const el=new Image();
 el.onload=()=>{im=el;render()};el.onerror=()=>{im=null;$("vw").style.display="none";$("st").textContent="That file is not an image, or it could not be decoded"};
 el.src=URL.createObjectURL(file)})})();"""
h=head("Add Text to Image","Overlay text on your image at any corner or the center, with size and color.","images/add-text-to-image.html","Add Text to Image")
open(ROOT+'/images/add-text-to-image.html','w').write(h.split('<main>')[0]+'<main>'+AT_BODY+'</main>\n<script>'+AT_SCRIPT+'</script></body></html>')

register([["images/add-caption.html","Add Caption to Image","Images","Add a caption strip below your image, with your text, colors and size."],
["images/add-text-to-image.html","Add Text to Image","Images","Overlay text on your image at any corner or the center, with size and color."]])
print("written")
