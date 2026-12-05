import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>SVG Inspector</h1>
<p class="mu">Paste SVG markup to see its size, view box, element counts and colors. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept=".svg,image/svg+xml" aria-label="Choose an SVG file"></div>
<label>SVG markup<textarea class="f" name="src" rows="8" spellcheck="false" aria-label="SVG markup"></textarea></label>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="image-svg-optimize.html">SVG Optimizer</a> &middot; <a href="image-svg-rasterize.html">SVG to PNG</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
SCRIPT=r"""(function(){"use strict";const KIND="svginspect";const OUT=[["root","Root element"],["width","Width"],["height","Height"],["viewbox","View box"],["elements","Elements"],["tags","Element counts"],["colors","Colors"],["script","Contains script"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
function inspect(v){const s=String(v.src==null?"":v.src);if(!s.trim())throw new Error("Paste SVG markup");
 if(s.length>1000000)throw new Error("SVG must be at most 1 MB");
 const doc=new DOMParser().parseFromString(s,"image/svg+xml");
 if(doc.getElementsByTagName("parsererror").length)throw new Error("Not valid XML");
 const root=doc.documentElement;const ln=n=>n.localName;
 if(ln(root)!=="svg")throw new Error("Root element is not svg");
 const counts={},cols=new Set();let total=0,script=false;
 const walk=el=>{total++;const t=ln(el);counts[t]=(counts[t]||0)+1;if(t==="script")script=true;
  for(const a of ["fill","stroke"]){const x=el.getAttribute(a);if(x!==null){const y=x.trim().toLowerCase();if(y&&y!=="none")cols.add(y)}}
  for(const c of el.children)walk(c)};
 walk(root);
 const tags=Object.keys(counts).sort((a,b)=>counts[b]-counts[a]||(a<b?-1:a>b?1:0)).map(k=>k+":"+counts[k]).join(", ");
 const g=n=>{const x=root.getAttribute(n);return x===null?"-":x.trim()};
 return{root:"svg",width:g("width"),height:g("height"),viewbox:g("viewBox"),elements:String(total),tags,colors:cols.size?Array.from(cols).sort().join(", "):"-",script:script?"Yes":"No"}}
function compute(kind,v){if(kind!==KIND)return E("Unknown kind");try{return inspect(v)}catch(e){return E(e.message)}}
window.__calc={compute,kind:KIND};
function vals(){const v={};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
function render(){const r=compute(KIND,vals());const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=vals().src.trim()?r.error:"";return}
 $("st").textContent="";o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\"></dd>").join("");
 OUT.forEach(([k])=>{o.querySelector('[data-k="'+k+'"]').textContent=r[k]})}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const f=$("f").files[0];if(!f)return;
 if(f.size>1000000){$("st").textContent="SVG must be at most 1 MB";return}
 document.querySelector('[name=src]').value=await f.text();render()});
})();"""
h=head("SVG Inspector","Inspect SVG markup: size, view box, element counts and colors.","images/svg-inspector.html","SVG Inspector")
open(ROOT+'/images/svg-inspector.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
register([["images/svg-inspector.html","SVG Inspector","Images","Inspect SVG markup: size, view box, element counts and colors."]])
stub='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting to color-converter</title><meta name="robots" content="noindex"><link rel="canonical" href="https://abhishekpushp07-debug.github.io/AItools/design/color-converter.html"><meta http-equiv="refresh" content="0; url=../design/color-converter.html"><script>location.replace("../design/color-converter.html")</script></head><body><p>This tool lives at <a href="../design/color-converter.html">design/color-converter</a>.</p></body></html>\n'
open(ROOT+'/a/color-tools.html','w').write(stub)
print("written")
