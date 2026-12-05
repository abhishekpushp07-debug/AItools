import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

# ---------------- code-to-image ----------------
CI_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Code to Image</h1>
<p class="mu">Turn a code snippet into a PNG image, for slides, docs or social posts. Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px"><label style="flex:1;min-width:260px">Code<br><textarea class="f" name="code" rows="8" spellcheck="false">function greet(name) {
  return "Hello, " + name;
}</textarea></label></div>
<div class="row"><label>Font size <select class="f" name="size"><option>12</option><option selected>14</option><option>16</option><option>18</option><option>24</option></select></label><label>Theme <select class="f" name="theme"><option value="dark" selected>Dark</option><option value="light">Light</option></select></label><label>Line numbers <select class="f" name="ln"><option value="no" selected>No</option><option value="yes">Yes</option></select></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="vw" style="display:none;overflow:auto"><canvas id="cv"></canvas></div>
<p id="dlrow" style="display:none"><a id="dl" download="code.png">Download PNG</a></p>
<footer class="mu"><p>Related: <a href="../data/json-formatter.html">JSON Formatter</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
CI_SCRIPT=r"""(function(){"use strict";const KIND="layout";const OUT=[["lines","Lines"],["maxchars","Longest line"],["width","Image width"],["height","Image height"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
const THEMES={dark:{bg:"#1e2430",fg:"#e8eaf0",ln:"#8b91a1"},light:{bg:"#f5f5f5",fg:"#1a1a1a",ln:"#999999"}};
const PAD=16;
function layout(v){const code=String(v.code);if(!code.trim())throw new Error("Paste some code first");
 const lines=code.replace(/\n+$/,"").split("\n");if(lines.length>5000)throw new Error("Up to 5000 lines");
 const size=Number(v.size);if(![12,14,16,18,24].includes(size))throw new Error("Pick a font size");
 const ln=String(v.ln)==="yes";
 const cw=Math.ceil(size*0.6),lh=Math.round(size*1.5);
 const maxc=Math.max.apply(null,lines.map(l=>l.length));
 const gutter=ln?String(lines.length).length+2:0;
 return{lines:lines.length,maxchars:maxc,width:PAD*2+(gutter+maxc)*cw,height:PAD*2+lines.length*lh,cw:cw,lh:lh,gutter:gutter}}
function compute(kind,v){if(kind!=="layout")return E("Unknown kind");try{return layout(v)}catch(e){return E(e.message)}}
const fmt=x=>typeof x==="number"?String(x):String(x);
function vals(){const v={};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
function render(){const r=compute("layout",vals());const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=r.error;$("vw").style.display="none";$("dlrow").style.display="none";return}
 $("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+r[k]+"</dd>").join("");
 const code=String(vals().code).replace(/\n+$/,"").split("\n"),t=THEMES[String(vals().theme)]||THEMES.dark,size=Number(vals().size),ln=String(vals().ln)==="yes";
 const cv=$("cv");cv.width=r.width;cv.height=r.height;const g=cv.getContext("2d");
 g.fillStyle=t.bg;g.fillRect(0,0,r.width,r.height);g.font=size+"px ui-monospace,Menlo,Consolas,monospace";g.textBaseline="top";
 code.forEach((s,i)=>{const y=PAD+i*r.lh;
  if(ln){g.fillStyle=t.ln;g.fillText(String(i+1).padStart(String(code.length).length," "),PAD,y)}
  g.fillStyle=t.fg;g.fillText(s,PAD+r.gutter*r.cw,y)});
 $("vw").style.display="";$("dlrow").style.display="";
 $("dl").href=cv.toDataURL("image/png")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});render()})();"""
h=head("Code to Image","Turn a code snippet into a PNG image with a dark or light theme, for slides, docs or social posts.","dev/code-to-image.html","Code to Image")
open(ROOT+'/dev/code-to-image.html','w').write(h.split('<main>')[0]+'<main>'+CI_BODY+'</main>\n<script>'+CI_SCRIPT+'</script></body></html>')

# ---------------- folder-inspector ----------------
FI_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Folder Inspector</h1>
<p class="mu">Pick a folder to see how many files it holds, their total size, the breakdown by extension and the largest files. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" webkitdirectory multiple aria-label="Choose a folder"></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="file-size-analyzer.html">File Size Analyzer</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
FI_SCRIPT=r"""(function(){"use strict";const KIND="stats";const OUT=[["count","Files"],["total","Total size"],["exts","By extension"],["largest","Largest files"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
function human(n){if(n<1024)return n+" B";const U=["KB","MB","GB","TB"];let v=n,i=-1;do{v/=1024;i++}while(v>=1024&&i<3);
 const sc=Math.pow(1024,i+1);const c=Math.floor((n*200+sc)/(2*sc));return (c/100).toFixed(2)+" "+U[i]}
function stats(v){const files=v.files;if(!files||!files.length)throw new Error("Choose a folder");if(files.length>10000)throw new Error("Up to 10000 files");
 let tot=0;const exts={};
 files.forEach(f=>{const p=String(f.path),s=Number(f.size);tot+=s;
  const base=p.split("/").pop();const dot=base.lastIndexOf(".");const e=dot>0?base.slice(dot+1).toLowerCase():"(none)";
  if(!(e in exts))exts[e]={n:0,s:0};exts[e].n++;exts[e].s+=s});
 const order=Object.keys(exts).sort((a,b)=>exts[b].n-exts[a].n||exts[b].s-exts[a].s||(a<b?-1:1));
 const top=files.slice().sort((a,b)=>Number(b.size)-Number(a.size)||(String(a.path)<String(b.path)?-1:1)).slice(0,5);
 return{count:files.length,total:human(tot),exts:order.map(e=>e+": "+exts[e].n+" ("+human(exts[e].s)+")").join("\n"),largest:top.map(f=>String(f.path)+" ("+human(Number(f.size))+")").join("\n")}}
function compute(kind,v){if(kind!=="stats")return E("Unknown kind");try{return stats(v)}catch(e){return E(e.message)}}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals:()=>({})};
$("f").addEventListener("change",()=>{const files=Array.from($("f").files).map(f=>({path:f.webkitRelativePath||f.name,size:f.size}));
 const r=compute("stats",{files:files});const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\" style=\"white-space:pre-line\">"+String(r[k]).replace(/&/g,"&amp;").replace(/</g,"&lt;")+"</dd>").join("")})})();"""
h=head("Folder Inspector","Pick a folder to see file count, total size, the breakdown by extension and the largest files.","files/folder-inspector.html","Folder Inspector")
open(ROOT+'/files/folder-inspector.html','w').write(h.split('<main>')[0]+'<main>'+FI_BODY+'</main>\n<script>'+FI_SCRIPT+'</script></body></html>')

register([["dev/code-to-image.html","Code to Image","Developer","Turn a code snippet into a PNG image with a dark or light theme, for slides, docs or social posts."],
["files/folder-inspector.html","Folder Inspector","Files","Pick a folder to see file count, total size, the breakdown by extension and the largest files."]])
print("written")
