import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ROWS=[]
def emit(folder,slug,title,desc,cat,body,script,regdesc):
    h=head(title,desc,f"{folder}/{slug}.html",title)
    open(ROOT+f'/{folder}/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+body+'</main>\n<script>'+script+'</script></body></html>')
    ROWS.append([f"{folder}/{slug}.html",title,cat,regdesc])
FOOT='<footer class="mu"><p>Related: %s &middot; <a href="../index.html">All tools</a></p></footer>'
JS=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const FORB=["accept-charset","accept-encoding","access-control-request-headers","access-control-request-method","connection","content-length","cookie","cookie2","date","dnt","expect","host","keep-alive","origin","referer","te","trailer","transfer-encoding","upgrade","via"];
const METHODS=["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"];
function parseHeaders(t){const out=[];t.split(/\r?\n/).forEach((l,i)=>{if(!l.trim())return;const k=l.indexOf(":");
 if(k<1)throw new Error("Line "+(i+1)+" is not a header (use Name: value)");
 const n=l.slice(0,k).trim(),v=l.slice(k+1).trim();
 if(!/^[!#$%&'*+.^_`|~0-9A-Za-z-]+$/.test(n))throw new Error("Line "+(i+1)+" has an invalid header name");
 if(/[\u0000-\u0008\u000a-\u001f\u007f]/.test(v))throw new Error("Line "+(i+1)+" has an invalid header value");
 const ln=n.toLowerCase();if(FORB.includes(ln)||ln.indexOf("proxy-")===0||ln.indexOf("sec-")===0)throw new Error("The header "+n+" cannot be set by a browser");
 out.push([n,v])});return out}
function validate(m,u,h,b){
 if(!/^https?:\/\/\S+$/i.test(u))throw new Error("URL must start with http:// or https://");
 try{new URL(u)}catch(e){throw new Error("That URL is not valid")}
 if(!METHODS.includes(m))throw new Error("Unknown method");
 const hs=parseHeaders(h);
 if((m==="GET"||m==="HEAD")&&b!=="")throw new Error("GET and HEAD requests cannot have a body");
 return hs}
const LIM=100000;
function pretty(t){try{return JSON.stringify(JSON.parse(t),null,2)}catch(e){return t}}
window.__http={validate:(m,u,h,b)=>{try{return{headers:validate(m,u,h,b)}}catch(e){return{error:e.message}}},parse:t=>{try{return{headers:parseHeaders(t)}}catch(e){return{error:e.message}}},pretty};
const FAIL="The request failed. The server may be offline, the address may be wrong, or it does not allow requests from this page (CORS).";
$("go").addEventListener("click",async()=>{
 const m=$("m").value,u=$("u").value.trim();let hs;
 try{hs=validate(m,u,$("h").value,$("b").value)}catch(e){$("st").textContent=e.message;return}
 $("go").disabled=true;$("res").innerHTML="";$("rh").textContent="";$("rb").textContent="";$("st").textContent="Sending...";
 const ctl=new AbortController();const to=setTimeout(()=>ctl.abort(),20000);const t0=performance.now();
 try{const hd=new Headers();hs.forEach(([k,v])=>hd.append(k,v));
  const r=await fetch(u,{method:m,headers:hd,body:(m==="GET"||m==="HEAD"||$("b").value==="")?undefined:$("b").value,cache:"no-store",credentials:"omit",redirect:"follow",signal:ctl.signal});
  const text=await r.text();const ms=Math.floor(performance.now()-t0+0.5);
  const lines=[];r.headers.forEach((v,k)=>lines.push(k+": "+v));lines.sort();
  let shown=text,note="";if(text.length>LIM){shown=text.slice(0,LIM);note="Showing first "+LIM+" of "+text.length+" characters"}
  if($("pr").checked&&!note)shown=pretty(shown);
  $("rh").textContent=lines.join("\n");$("rb").textContent=shown;
  const rows=[["Status",(r.status+" "+r.statusText).trim()],["Time",ms+" ms"],["Size",text.length+" characters"]];if(note)rows.push(["Note",note]);
  $("res").innerHTML=rows.map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\"></dd>").join("");
  $("res").querySelectorAll("dd").forEach((d,i)=>{d.textContent=rows[i][1]});$("st").textContent="Done"}
 catch(e){$("st").textContent=e&&e.name==="AbortError"?"The request timed out after 20 seconds":FAIL}
 clearTimeout(to);$("go").disabled=false});
})();"""
emit('dev','http-client','HTTP Client','Send an HTTP request from your browser and read the status, headers and body.','Developer',
"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>HTTP Client</h1>
<p class="mu">Send a request straight from your browser. The request goes from your device to the server you enter, never through us. Browsers only allow this when the server permits it with CORS headers, and they set some headers themselves (Cookie, Host, Origin and others), so many APIs will not work here.</p>
<div class="row"><label>Method <select id="m"><option>GET</option><option>POST</option><option>PUT</option><option>PATCH</option><option>DELETE</option><option>HEAD</option><option>OPTIONS</option></select></label> <label>URL <input type="text" id="u" size="40" placeholder="https://api.example.com/items"></label></div>
<div class="row"><label>Headers, one per line as Name: value<br><textarea id="h" rows="3" cols="50"></textarea></label></div>
<div class="row"><label>Body (not for GET or HEAD)<br><textarea id="b" rows="4" cols="50"></textarea></label></div>
<div class="row"><button id="go" type="button">Send</button> <label><input type="checkbox" id="pr"> Pretty-print JSON</label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<h2>Response headers</h2><pre id="rh" style="white-space:pre-wrap;overflow-wrap:anywhere"></pre>
<h2>Response body</h2><pre id="rb" style="white-space:pre-wrap;overflow-wrap:anywhere"></pre>
"""+FOOT%'<a href="../data/json-formatter.html">JSON Formatter</a> &middot; <a href="url-parser.html">URL Parser</a>',
JS,'Send an HTTP request from your browser and read the response.')
register(ROWS);print("written",len(ROWS))
