import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
name,slug,desc='Image to Base64','image-to-base64','Turn an image into a Base64 data URI, plain Base64, a CSS background or an HTML img tag.'
path='images/%s.html'%slug;h=head(name,desc,path,name)
JS=r'''(function(){"use strict";const $=id=>document.getElementById(id);
function b64(u){let s="";for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)}
function build(fmt,mime,u,name){const b=b64(u),uri="data:"+mime+";base64,"+b;
 if(fmt==="uri")return uri;if(fmt==="base64")return b;
 if(fmt==="css")return "background-image: url('"+uri+"');";
 if(fmt==="html")return '<img src="'+uri+'" alt="'+String(name||"image").replace(/\.[^.]+$/,"").replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;")+'">';
 throw new Error("Choose a format")}
let cur=null;
window.__b64={build,b64};
function show(){const o=$("out");if(!cur){o.value="";return}try{o.value=build($("fmt").value,cur.mime,cur.u,cur.name);$("st").textContent=cur.u.length+" bytes in, "+o.value.length+" characters out."}catch(e){o.value="";$("st").textContent="Error: "+e.message}}
$("f").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;
 if(f.size>20*1024*1024){$("st").textContent="Error: File is larger than 20 MB";return}
 const mime=f.type&&/^image\//.test(f.type)?f.type:"";if(!mime){$("st").textContent="Error: That file is not an image";$("out").value="";cur=null;return}
 cur={mime,name:f.name,u:new Uint8Array(await f.arrayBuffer())};$("pv").src=URL.createObjectURL(f);show()});
$("fmt").addEventListener("change",show);
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("out").value);$("st").textContent="Copied."}catch(e){$("out").select();$("st").textContent="Press Ctrl+C to copy."}});
})();'''
body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; your image is never uploaded. Base64 makes files about a third bigger, so use it for small images.</p>
<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"><label>Output <select id="fmt"><option value="uri">Data URI</option><option value="base64">Base64 only</option><option value="css">CSS background</option><option value="html">HTML img tag</option></select></label><button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<img id="pv" alt="Preview" style="max-width:240px;max-height:160px;margin:8px 0;display:block">
<label>Result<br><textarea id="out" readonly spellcheck="false" style="min-height:180px"></textarea></label>
<footer class="mu"><p>Related: <a href="../security/random-base64.html">Random Base64</a> &middot; <a href="image-convert.html">Image Convert</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),JS)
open(ROOT+'/'+path,'w').write(h+body)
print(register([[path,name,'Images',desc]]),'registered')
