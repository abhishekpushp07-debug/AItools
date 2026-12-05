import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

ENGINE=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const LOCN=["Standard","Left","Right","Numpad"];
function describe(e){
 const which=e.which||e.keyCode||0;
 const loc=LOCN[e.location]||"Unknown ("+e.location+")";
 const mods=[];if(e.ctrlKey)mods.push("Ctrl");if(e.altKey)mods.push("Alt");if(e.shiftKey)mods.push("Shift");if(e.metaKey)mods.push("Meta");
 return {key:String(e.key),code:String(e.code),which:which,loc:loc,mods:mods.join("+")||"None"}}
window.__kb={describe};
const hist=[];
function show(d){
 $("key").textContent=d.key;$("code").textContent=d.code;$("which").textContent=String(d.which);
 $("loc").textContent=d.loc;$("mods").textContent=d.mods;
 hist.unshift(d.code+" ("+d.key+")");if(hist.length>10)hist.pop();
 $("hist").textContent=hist.join(", ")||"None yet"}
$("zone").addEventListener("keydown",e=>{e.preventDefault();show(describe(e))});
$("zone").addEventListener("click",()=>$("zone").focus());
$("clr").addEventListener("click",()=>{hist.length=0;$("hist").textContent="None yet"});
})();"""

rows=[]
slug='keyboard-tester';name='Keyboard Tester'
desc='Press keys to see their key, code, keyCode, location and modifiers, with a short history.'
path='dev/%s.html'%slug
h=head(name,desc,path,name)
body='''<div id="zone" tabindex="0" class="card" role="button" aria-label="Key test area">Click here, then press any key.</div>
<div class="row">
<div class="card"><b>key</b><div id="key" class="mu">-</div></div>
<div class="card"><b>code</b><div id="code" class="mu">-</div></div>
<div class="card"><b>keyCode / which</b><div id="which" class="mu">-</div></div>
<div class="card"><b>location</b><div id="loc" class="mu">-</div></div>
<div class="card"><b>modifiers</b><div id="mods" class="mu">-</div></div>
</div>
<h3>History</h3><p id="hist" class="mu">None yet</p>
<div class="row"><button id="clr" type="button">Clear history</button></div>'''
page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<footer class="mu"><p>Related: <a href="../util/user-agent-parser.html">User Agent Parser</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,ENGINE)
open(ROOT+'/'+path,'w').write(page)
rows.append([path,name,'Developer',desc])
print(register(rows),'registered')
