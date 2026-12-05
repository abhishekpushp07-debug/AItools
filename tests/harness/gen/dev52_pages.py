import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

HUMAN=r"""function human(n){if(n<1024)return n+" B";const U=["KB","MB","GB","TB"];let v=n,i=-1;do{v/=1024;i++}while(v>=1024&&i<3);
 const sc=Math.pow(1024,i+1);const c=Math.floor((n*200+sc)/(2*sc));return (c/100).toFixed(2)+" "+U[i]}"""

# ---------------- image-viewer ----------------
IV_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Image Viewer</h1>
<p class="mu">Open an image to view it and see its size, dimensions and format. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><label>Zoom <select id="z"><option value="fit" selected>Fit to width</option><option value="25">25%</option><option value="50">50%</option><option value="100">100%</option><option value="200">200%</option><option value="400">400%</option></select></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="vw" style="display:none;overflow:auto;max-height:70vh"><img id="im" alt="Selected image preview"></div>
<footer class="mu"><p>Related: <a href="image-metadata.html">Image Metadata</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
IV_SCRIPT=r"""(function(){"use strict";const KIND="meta";const OUT=[["name","File"],["dims","Dimensions"],["size","Size"],["type","Format"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
HUMAN
function compute(kind,v){if(kind!=="meta")return E("Unknown kind");
 const nm=String(v.name);if(!nm)throw new Error("Choose an image file");
 const w=Number(v.width),h=Number(v.height);if(!(w>0&&h>0))throw new Error("Could not read image dimensions");
 const sz=Number(v.size);if(!(sz>=0))throw new Error("Could not read file size");
 const t=String(v.type||"");return{name:nm,dims:w+" \u00d7 "+h,size:human(sz),type:t?t.split("/")[1].toUpperCase():"Unknown"}}
function fmtres(r){const o=$("res");if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+String(r[k]).replace(/&/g,"&amp;").replace(/</g,"&lt;")+"</dd>").join("")}
window.__calc={compute:(k,v)=>{try{return compute(k,v)}catch(e){return E(e.message)}},kind:KIND,vals:()=>({})};
let cur=null;
function zoom(){const z=$("z").value,im=$("im");if(!cur)return;
 if(z==="fit"){im.style.maxWidth="100%";im.style.width="";im.style.imageRendering=""}
 else{im.style.maxWidth="none";im.style.width=(cur.w*Number(z)/100)+"px";im.style.imageRendering=Number(z)>100?"pixelated":""}}
$("z").addEventListener("change",zoom);
$("f").addEventListener("change",()=>{const file=$("f").files[0];if(!file)return;
 const im=$("im");const url=URL.createObjectURL(file);
 im.onload=()=>{cur={w:im.naturalWidth,h:im.naturalHeight};$("vw").style.display="";zoom();
  fmtres(compute("meta",{name:file.name,size:file.size,type:file.type,width:im.naturalWidth,height:im.naturalHeight}))};
 im.onerror=()=>{cur=null;$("vw").style.display="none";fmtres(E("That file is not an image, or it could not be decoded"))};
 im.src=url})})();"""
h=head("Image Viewer","Open an image to view it at different zoom levels and see its size, dimensions and format.","images/image-viewer.html","Image Viewer")
open(ROOT+'/images/image-viewer.html','w').write(h.split('<main>')[0]+'<main>'+IV_BODY+'</main>\n<script>'+IV_SCRIPT.replace('HUMAN',HUMAN)+'</script></body></html>')

# ---------------- batch-rename ----------------
BR_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Batch Rename Files</h1>
<p class="mu">Rename many files at once with find-and-replace, a prefix, a suffix and numbering. Then download each renamed file. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" multiple aria-label="Choose files"></div>
<div class="row"><label>Find <input class="f" name="find" value="" autocomplete="off"></label><label>Replace with <input class="f" name="replace" value="" autocomplete="off"></label><label>Prefix <input class="f" name="prefix" value="" autocomplete="off"></label><label>Suffix (before extension) <input class="f" name="suffix" value="" autocomplete="off"></label><label>Numbering <select class="f" name="num"><option value="no" selected>No</option><option value="yes">Yes</option></select></label><label>Start at <input class="f" name="start" value="1" inputmode="decimal" autocomplete="off"></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="file-inspector.html">File Inspector</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
BR_SCRIPT=r"""(function(){"use strict";const KIND="rename";const OUT=[["plan","Rename plan"],["count","Files"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;");
function int(x,lo,hi,nm){const s=String(x).trim();if(!/^-?\d{1,10}$/.test(s))throw new Error(nm+" must be a whole number");const v=Number(s);if(v<lo||v>hi)throw new Error(nm+" must be from "+lo+" to "+hi);return v}
function plan(v){const names=v.names;if(!names||!names.length)throw new Error("Choose files first");if(names.length>500)throw new Error("Up to 500 files");
 const f=String(v.find),rp=String(v.replace),pre=String(v.prefix),suf=String(v.suffix),num=String(v.num)==="yes";
 const st=int(v.start===undefined?"1":v.start,0,1e6,"Start");
 const pad=num?String(st+names.length-1).length:0;const used={};const out=[];
 names.forEach((nm,i)=>{nm=String(nm);const dot=nm.lastIndexOf(".");const ext=dot>0?nm.slice(dot):"";let base=dot>0?nm.slice(0,dot):nm;
  if(f!=="")base=base.split(f).join(rp);
  let nb=pre+base+suf+(num?"-"+String(st+i).padStart(pad,"0"):"");
  if(nb===""&&ext==="")throw new Error("New name would be empty for \""+nm+"\"");
  let cand=nb+ext;if(used[cand]){let k=used[cand]+1;used[cand]=k;let c2=nb+"_"+k+ext;while(used[c2]){k++;c2=nb+"_"+k+ext}used[cand]=k;cand=c2}
  used[cand]=1;out.push({from:nm,to:cand})});
 return{plan:out.map(p=>p.from+" \u2192 "+p.to).join("\n"),count:out.length,pairs:out}}
function compute(kind,v){if(kind!=="rename")return E("Unknown kind");try{return plan(v)}catch(e){return E(e.message)}}
function vals(){const v={names:cur.map(f=>f.name)};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
let cur=[];
function run(){const o=$("res");if(!cur.length){o.innerHTML="";return}
 const r=compute("rename",vals());
 if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML="<dt>Rename plan</dt>"+r.pairs.map((p,i)=>"<dd data-k=\"p"+i+"\"><a href=\"#\" data-i=\""+i+"\">"+esc(p.to)+"</a> &larr; "+esc(p.from)+"</dd>").join("")+"<dt>Files</dt><dd data-k=\"count\">"+r.count+"</dd>"}
$("res").addEventListener("click",e=>{const a=e.target.closest("a[data-i]");if(!a)return;e.preventDefault();
 const file=cur[Number(a.dataset.i)];if(!file)return;const url=URL.createObjectURL(file);a.href=url;a.download=a.textContent;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)});
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",run);e.addEventListener("change",run)});
$("f").addEventListener("change",()=>{cur=Array.from($("f").files);run()})})();"""
h=head("Batch Rename Files","Rename many files at once with find-and-replace, prefix, suffix and numbering, then download the renamed files.","files/batch-rename.html","Batch Rename Files")
open(ROOT+'/files/batch-rename.html','w').write(h.split('<main>')[0]+'<main>'+BR_BODY+'</main>\n<script>'+BR_SCRIPT+'</script></body></html>')

register([["images/image-viewer.html","Image Viewer","Images","Open an image to view it at different zoom levels and see its size, dimensions and format."],
["files/batch-rename.html","Batch Rename Files","Files","Rename many files at once with find-and-replace, prefix, suffix and numbering, then download the renamed files."]])
print("written")
