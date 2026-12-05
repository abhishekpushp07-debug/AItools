import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

ME=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function wrapText(t,max){const ws=String(t).toUpperCase().split(/[ \t\r\n]+/).filter(x=>x!=="");const out=[];let cur="";
 for(let wd of ws){const cp=Array.from(wd);while(cp.length>max){if(cur!==""){out.push(cur);cur=""}out.push(cp.splice(0,max).join(""))}wd=cp.join("");if(wd==="")continue;
  if(cur===""){cur=wd}else if(Array.from(cur).length+1+cp.length<=max){cur+=" "+wd}else{out.push(cur);cur=wd}}
 if(cur!=="")out.push(cur);return out}
function layout(w,h,top,bottom){w=Math.floor(w);h=Math.floor(h);if(!(w>=16&&h>=16&&w<=8192&&h<=8192))throw new Error("Image must be 16 to 8192 px on each side");
 const font=Math.max(12,Math.floor(w/10)),max=Math.max(1,Math.floor(w*10/(font*6))),lh=Math.floor(font*11/10);const t=wrapText(top,max),b=wrapText(bottom,max);
 return{font:font,max:max,top:t.map((s,i)=>({s:s,y:font+8+i*lh})),bottom:b.map((s,i)=>({s:s,y:h-8-(b.length-1-i)*lh}))}}
window.__meme={layout,wrapText};
let img=null;function draw(){if(!img)return;try{const c=$("out");const L=layout(img.width,img.height,$("top").value,$("bot").value);c.width=img.width;c.height=img.height;const x=c.getContext("2d");x.drawImage(img,0,0);
 x.font="bold "+L.font+"px Impact,'Arial Black',sans-serif";x.textAlign="center";x.textBaseline="alphabetic";x.lineJoin="round";x.lineWidth=Math.max(2,Math.floor(L.font/8));x.strokeStyle="#000000";x.fillStyle="#ffffff";
 for(const l of L.top.concat(L.bottom)){x.strokeText(l.s,c.width/2,l.y);x.fillText(l.s,c.width/2,l.y)}$("st").textContent=c.width+" x "+c.height+" px"}catch(e){$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{img=im;draw();URL.revokeObjectURL(u)};im.onerror=()=>{URL.revokeObjectURL(u);$("st").textContent="Error: That file is not an image the browser can open"};im.src=u});
$("top").addEventListener("input",draw);$("bot").addEventListener("input",draw);
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{if(!b)return;const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="meme.png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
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

w('meme-generator','Meme Generator','Put top and bottom captions on any picture in the classic white outlined meme style.','<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><label>Top text <input id="top" type="text" value="" maxlength="200"></label><label>Bottom text <input id="bot" type="text" value="" maxlength="200"></label><button id="dl" type="button">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div><canvas id="out" style="max-width:100%;height:auto;margin-top:12px"></canvas>',ME,'<a href="image-watermark.html">Image Watermark</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev42-pages.json','w'))
print(register(rows),'registered')
