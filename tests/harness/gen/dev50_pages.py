import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Browser Info</h1>
<p class="mu">See the details your browser reports: user agent, screen, viewport, timezone and more. Runs in your browser; nothing is uploaded.</p>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="url-parser.html">URL Parser</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""

SCRIPT=r"""(function(){"use strict";const KIND="info";const OUT=[["ua","User agent"],["platform","Platform"],["vendor","Vendor"],["lang","Language"],["langs","Languages"],["cookies","Cookies enabled"],["online","Online"],["dnt","Do Not Track"],["cores","CPU cores"],["memory","Device memory (GB)"],["touch","Max touch points"],["screen","Screen resolution"],["avail","Available screen"],["depth","Color depth"],["ratio","Pixel ratio"],["viewport","Viewport"],["tz","Timezone"],["conn","Connection type"]];const $=id=>document.getElementById(id);
const S=x=>(x===undefined||x===null||x==="")?null:String(x);
function compute(kind,v){if(kind!=="info")return{error:"Unknown kind"};
 try{const n=navigator,s=screen,c=n.connection||n.mozConnection||n.webkitConnection;
 return{ua:S(n.userAgent),platform:S(n.platform),vendor:S(n.vendor),lang:S(n.language),langs:n.languages?Array.from(n.languages).join(", "):S(n.language),cookies:n.cookieEnabled?"Yes":"No",online:n.onLine?"Yes":"No",dnt:S(n.doNotTrack),cores:typeof n.hardwareConcurrency==="number"?String(n.hardwareConcurrency):null,memory:typeof n.deviceMemory==="number"?String(n.deviceMemory):null,touch:typeof n.maxTouchPoints==="number"?String(n.maxTouchPoints):null,screen:s.width+" \u00d7 "+s.height,avail:s.availWidth+" \u00d7 "+s.availHeight,depth:String(s.colorDepth)+"-bit",ratio:String(window.devicePixelRatio),viewport:window.innerWidth+" \u00d7 "+window.innerHeight,tz:S(Intl.DateTimeFormat().resolvedOptions().timeZone),conn:c?S(c.effectiveType||c.type):null}}catch(e){return{error:e.message}}}
const fmt=x=>x===null?"n/a":typeof x==="number"?String(Number(x.toPrecision(12))):String(x);
function vals(){const v={};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
function run(){const r=compute(KIND,vals());const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+fmt(r[k]).replace(/&/g,"&amp;").replace(/</g,"&lt;")+"</dd>").join("")}
window.addEventListener("resize",run);run()})();"""

h=head("Browser Info","See the details your browser reports: user agent, platform, screen, viewport, timezone and more.","dev/browser-info.html","Browser Info")
main=h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>'
open(ROOT+'/dev/browser-info.html','w').write(main)
register(["dev/browser-info.html","Browser Info","Dev","See the details your browser reports: user agent, platform, screen, viewport, timezone and more."])
print("written")
