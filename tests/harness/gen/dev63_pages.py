import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
BODY="""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>SVG Tools</h1>
<p class="mu">Minify an SVG: remove comments, metadata and editor data, drop blank text and round numbers. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept=".svg,image/svg+xml" aria-label="Choose an SVG file"></div>
<div class="row"><textarea id="in" class="f" rows="8" style="width:100%;font-family:monospace" aria-label="SVG code" placeholder="Paste SVG code here"></textarea></div>
<div class="row"><label>Decimal places (0 to 6) <input class="f" name="prec" value="2" inputmode="decimal" autocomplete="off"></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="row"><textarea id="out" rows="8" readonly style="width:100%;font-family:monospace" aria-label="Minified SVG"></textarea></div>
<p id="dlp" style="display:none"><a id="dl" download="minified.svg">Download SVG</a></p>
<footer class="mu"><p>Related: <a href="../images/svg-inspector.html">SVG Inspector</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const NUMATTR=new Set(["d","points","viewBox","x","y","width","height","cx","cy","r","rx","ry","x1","x2","y1","y2","transform","stroke-width","offset"]);
const NUM=/-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?/g;
function rnd(s,p){const k=Math.pow(10,p);return s.replace(NUM,t=>{const x=Number(t);if(!isFinite(x))return t;let v=Math.floor(x*k+0.5)/k;if(v===0)v=0;
 let o=String(v);if(/e/.test(o))o=v.toFixed(p).replace(/\.?0+$/,"");return o})}
const escA=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;");
const escT=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
function bad(n){const nm=n.nodeName,i=nm.indexOf(":"),pre=i<0?"":nm.slice(0,i),loc=i<0?nm:nm.slice(i+1);
 return pre==="inkscape"||pre==="sodipodi"||loc.toLowerCase()==="metadata"}
function clean(el){for(const c of Array.from(el.childNodes)){
  if(c.nodeType===8||c.nodeType===7)el.removeChild(c);
  else if(c.nodeType===1){if(bad(c))el.removeChild(c);else clean(c)}}
 el.normalize();
 for(const c of Array.from(el.childNodes))if(c.nodeType===3&&!/\S/.test(c.data))el.removeChild(c)}
function ser(el,p){let s="<"+el.nodeName;
 for(const a of Array.from(el.attributes)){const n=a.name;if(/^(inkscape:|sodipodi:|xmlns:inkscape$|xmlns:sodipodi$)/.test(n))continue;
  s+=" "+n+'="'+escA(NUMATTR.has(n)?rnd(a.value,p):a.value)+'"'}
 if(!el.childNodes.length)return s+"/>";s+=">";
 for(const c of Array.from(el.childNodes))s+=c.nodeType===1?ser(c,p):escT(c.data);
 return s+"</"+el.nodeName+">"}
function minify(src,pr){const ps=String(pr).trim();if(!/^[0-6]$/.test(ps))throw new Error("Precision must be a whole number from 0 to 6");
 if(typeof src!=="string"||!src.trim())throw new Error("Paste or choose an SVG first");
 if(src.length>5000000)throw new Error("SVG must be at most 5 MB");
 const d=new DOMParser().parseFromString(src,"image/svg+xml");
 if(d.getElementsByTagName("parsererror").length||!d.documentElement)throw new Error("That is not valid SVG or XML");
 const r=d.documentElement;if(r.nodeName!=="svg")throw new Error("The root element is not svg");
 clean(r);const out=ser(r,Number(ps));
 const enc=new TextEncoder();return{out,before:enc.encode(src).length,after:enc.encode(out).length}}
window.__svgmin={run:(s,p)=>{try{return minify(s,p)}catch(e){return{error:e.message}}}};
let url=null;
function render(){const r=window.__svgmin.run($("in").value,document.querySelector("[name=prec]").value);
 $("res").innerHTML="";$("dlp").style.display="none";
 if(r.error){$("st").textContent=$("in").value.trim()||/^Precision/.test(r.error)?r.error:"";$("out").value="";return}
 $("st").textContent="";$("out").value=r.out;
 const pc=r.before?((r.before-r.after)/r.before*100).toFixed(1)+"%":"0.0%";
 $("res").innerHTML=[["Before",r.before+" bytes"],["After",r.after+" bytes"],["Saved",pc]].map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
 if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(new Blob([r.out],{type:"image/svg+xml"}));$("dl").href=url;$("dlp").style.display=""}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const file=$("f").files[0];if(!file)return;
 if(file.size>5000000){$("st").textContent="SVG must be at most 5 MB";return}
 $("in").value=await file.text();render()});
})();"""
h=head("SVG Tools","Minify SVG code: strip comments, metadata and editor data, round numbers.","images/svg-tools.html","SVG Tools")
open(ROOT+'/images/svg-tools.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
register([["images/svg-tools.html","SVG Tools","Images","Minify SVG code: remove comments, metadata and editor data, round numbers."]])
print("written")
