import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
BODY="""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Remove White Background</h1>
<p class="mu">Make white and near-white pixels transparent and download a PNG. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"></div>
<div class="row"><label>Tolerance (0 to 100) <input class="f" name="tol" value="10" inputmode="decimal" autocomplete="off"></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="card" style="display:none;background:repeating-conic-gradient(#ccc 0 25%,#fff 0 50%) 0 0/16px 16px"><canvas id="cv" style="max-width:100%;height:auto"></canvas></div>
<p id="dlp" style="display:none"><a id="dl" download="transparent.png">Download PNG</a></p>
<footer class="mu"><p>Related: <a href="../design/color-converter.html">Color Converter</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function cut(t){const s=String(t==null?"":t).trim();if(!/^\d{1,3}$/.test(s)||Number(s)>100)throw new Error("Tolerance must be a whole number from 0 to 100");return 255-Math.floor(Number(s)*255/100+0.5)}
function proc(w,h,px,t){const thr=cut(t);if(!(w>=1&&h>=1&&Number.isInteger(w)&&Number.isInteger(h)))throw new Error("Image is empty");
 if(w*h>40000000)throw new Error("Image is too large (max 40 megapixels)");
 if(!px||px.length!==w*h*4)throw new Error("Image data does not match its size");
 const o=new Uint8ClampedArray(px.length);let n=0;
 for(let i=0;i<px.length;i+=4){o[i]=px[i];o[i+1]=px[i+1];o[i+2]=px[i+2];
  if(px[i]>=thr&&px[i+1]>=thr&&px[i+2]>=thr){o[i+3]=0;n++}else o[i+3]=px[i+3]}
 return{out:o,removed:n}}
window.__rwb={run:(w,h,px,t)=>{try{const r=proc(w,h,px,t);return{out:Array.from(r.out),removed:r.removed}}catch(e){return{error:e.message}}}};
let cur=null,url=null;
function render(){$("res").innerHTML="";$("dlp").style.display="none";$("card").style.display="none";if(!cur)return;
 let r;try{r=proc(cur.w,cur.h,cur.px,document.querySelector("[name=tol]").value)}catch(e){$("st").textContent=e.message;return}
 $("st").textContent="";const cv=$("cv");cv.width=cur.w;cv.height=cur.h;const g=cv.getContext("2d");
 g.putImageData(new ImageData(r.out,cur.w,cur.h),0,0);$("card").style.display="";
 $("res").innerHTML=[["Size",cur.w+" x "+cur.h],["Pixels removed",r.removed],["Share removed",(r.removed/(cur.w*cur.h)*100).toFixed(1)+"%"]].map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
 cv.toBlob(b=>{if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(b);$("dl").href=url;$("dlp").style.display=""},"image/png")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const file=$("f").files[0];cur=null;render();if(!file)return;
 if(file.size>50*1024*1024){$("st").textContent="Image file must be at most 50 MB";return}
 $("st").textContent="Decoding...";let bm;try{bm=await createImageBitmap(file)}catch(e){$("st").textContent="Could not read that image";return}
 if(bm.width*bm.height>40000000){$("st").textContent="Image is too large (max 40 megapixels)";return}
 const c=document.createElement("canvas");c.width=bm.width;c.height=bm.height;const g=c.getContext("2d",{willReadFrequently:true});g.drawImage(bm,0,0);
 cur={w:bm.width,h:bm.height,px:g.getImageData(0,0,bm.width,bm.height).data};render()});
})();"""
h=head("Remove White Background","Make white and near-white pixels transparent and download a PNG.","images/remove-white-background.html","Remove White Background")
open(ROOT+'/images/remove-white-background.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
register([["images/remove-white-background.html","Remove White Background","Images","Make white and near-white pixels transparent and download a PNG."]])
print("written")
