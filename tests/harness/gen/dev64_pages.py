import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ROWS=[]
def write(slug,title,h1,desc,cat,body,script,related,regdesc):
    h=head(title,desc,f"{cat.lower()}/{slug}.html",h1)
    return h,body,script
def emit(folder,slug,title,desc,cat,body,script,regdesc):
    h=head(title,desc,f"{folder}/{slug}.html",title)
    open(ROOT+f'/{folder}/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+body+'</main>\n<script>'+script+'</script></body></html>')
    ROWS.append([f"{folder}/{slug}.html",title,cat,regdesc])
FOOT='<footer class="mu"><p>Related: %s &middot; <a href="../index.html">All tools</a></p></footer>'
# ---------- HTML playground
emit('dev','html-playground','HTML Playground','Write HTML and see it render live in a sandbox.','Developer',
"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>HTML Playground</h1>
<p class="mu">Write HTML and see it render live. The preview is sandboxed: scripts do not run and nothing is sent anywhere.</p>
<div class="row"><textarea id="code" class="f" rows="10" style="width:100%;font-family:monospace" aria-label="HTML code"><h1>Hello</h1>
<p>Edit me.</p></textarea></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<iframe id="pv" title="Preview" sandbox="allow-same-origin" style="width:100%;height:320px;border:1px solid #888;background:#fff"></iframe>
"""+FOOT%'<a href="css-playground.html">CSS Playground</a> &middot; <a href="javascript-playground.html">JavaScript Playground</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
function build(h){if(typeof h!=="string")throw new Error("HTML must be text");if(h.length>500000)throw new Error("HTML must be at most 500,000 characters");
 return '<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="script-src \'none\'; connect-src \'none\'; form-action \'none\'">'+h}
window.__htmlp={build:h=>{try{return{doc:build(h)}}catch(e){return{error:e.message}}}};
function render(){const r=window.__htmlp.build($("code").value);if(r.error){$("st").textContent=r.error;return}$("st").textContent="";$("pv").srcdoc=r.doc}
$("code").addEventListener("input",render);render();
})();""","Write HTML and see it render live.")
# ---------- CSS playground
emit('dev','css-playground','CSS Playground','Write HTML and CSS and see the result live in a sandbox.','Developer',
"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>CSS Playground</h1>
<p class="mu">Write HTML and CSS and see the result live. The preview is sandboxed: scripts do not run.</p>
<div class="row"><label>HTML<textarea id="h" class="f" rows="7" style="width:100%;font-family:monospace"><div class="box">Box</div></textarea></label></div>
<div class="row"><label>CSS<textarea id="c" class="f" rows="7" style="width:100%;font-family:monospace">.box { color: tomato; padding: 8px; }</textarea></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<iframe id="pv" title="Preview" sandbox="allow-same-origin" style="width:100%;height:280px;border:1px solid #888;background:#fff"></iframe>
"""+FOOT%'<a href="html-playground.html">HTML Playground</a> &middot; <a href="javascript-playground.html">JavaScript Playground</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
function build(h,c){if(typeof h!=="string"||typeof c!=="string")throw new Error("HTML and CSS must be text");
 if(h.length+c.length>500000)throw new Error("Input must be at most 500,000 characters");
 if(/<\/style/i.test(c))throw new Error("CSS cannot contain a closing style tag");
 return '<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="script-src \'none\'; connect-src \'none\'; form-action \'none\'"><style>'+c+'</style>'+h}
window.__cssp={build:(h,c)=>{try{return{doc:build(h,c)}}catch(e){return{error:e.message}}}};
function render(){const r=window.__cssp.build($("h").value,$("c").value);if(r.error){$("st").textContent=r.error;return}$("st").textContent="";$("pv").srcdoc=r.doc}
$("h").addEventListener("input",render);$("c").addEventListener("input",render);render();
})();""","Write HTML and CSS and see the result live.")
# ---------- JS playground
emit('dev','javascript-playground','JavaScript Playground','Run JavaScript in a sandbox and see the console output.','Developer',
"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>JavaScript Playground</h1>
<p class="mu">Run JavaScript in an isolated background worker (no page or DOM access) and read the console output. Code stops after 3 seconds. Nothing is uploaded.</p>
<div class="row"><textarea id="code" class="f" rows="10" style="width:100%;font-family:monospace" aria-label="JavaScript code">console.log("Hello", 1 + 2);</textarea></div>
<div class="row"><button id="run" type="button">Run</button></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<pre id="out" style="white-space:pre-wrap;min-height:4em" aria-live="polite"></pre>
"""+FOOT%'<a href="html-playground.html">HTML Playground</a> &middot; <a href="css-playground.html">CSS Playground</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
const WSRC=`(function(){var L=[];
function f(a){if(typeof a==="string")return a;if(a===undefined)return "undefined";if(typeof a==="function")return String(a);
 if(a!==null&&typeof a==="object"){try{var j=JSON.stringify(a);if(j!==undefined)return j}catch(e){}}return String(a)}
function mk(lv){return function(){var p=[];for(var i=0;i<arguments.length;i++)p.push(f(arguments[i]));L.push([lv,p.join(" ")])}}
console.log=mk("log");console.info=mk("log");console.warn=mk("warn");console.error=mk("error");
self.addEventListener("unhandledrejection",function(e){var er=e.reason;L.push(["error","Unhandled rejection: "+(er&&er.message?er.message:f(er))]);e.preventDefault()});
self.addEventListener("error",function(e){L.push(["error",String(e.message)]);e.preventDefault()});
self.onmessage=function(m){try{(0,eval)(m.data)}catch(er){L.push(["error",er&&er.name?er.name+": "+er.message:String(er)])}
 setTimeout(function(){self.postMessage(L)},100)}})();`;
function run(code){return new Promise(res=>{
 if(typeof code!=="string"||!code.trim()){res({error:"Write some code first"});return}
 if(code.length>200000){res({error:"Code must be at most 200,000 characters"});return}
 let w,u;try{u=URL.createObjectURL(new Blob([WSRC],{type:"text/javascript"}));w=new Worker(u)}catch(e){res({error:"This browser cannot run the sandbox"});return}
 let done=false;const fin=r=>{if(done)return;done=true;clearTimeout(tm);w.terminate();URL.revokeObjectURL(u);res(r)};
 const tm=setTimeout(()=>fin({error:"Timed out after 3 seconds"}),3000);
 w.onmessage=e=>fin({lines:e.data});w.onerror=()=>fin({error:"The sandbox failed to start"});
 w.postMessage(code)})}
window.__jsp={run};
$("run").addEventListener("click",async()=>{$("st").textContent="Running...";$("out").textContent="";const r=await run($("code").value);
 if(r.error){$("st").textContent=r.error;return}$("st").textContent=r.lines.length?"":"No output";
 $("out").textContent=r.lines.map(l=>(l[0]==="log"?"":l[0]+": ")+l[1]).join("\n")});
})();""","Run JavaScript in a sandbox and read the console.")
register(ROWS)
print("written",len(ROWS))
