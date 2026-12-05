import sys,json;sys.path.insert(0,'/tmp/pw/gen')
from common import *
MALE="James John Robert Michael William David Richard Joseph Thomas Charles Christopher Daniel Matthew Anthony Mark Donald Steven Paul Andrew Joshua Kevin Brian George Edward Ronald Timothy Jason Jeffrey Ryan Jacob Gary Nicholas Eric Jonathan Stephen Larry Justin Scott Brandon Benjamin".split()
FEMALE="Mary Patricia Jennifer Linda Elizabeth Barbara Susan Jessica Sarah Karen Nancy Lisa Betty Margaret Sandra Ashley Kimberly Emily Donna Michelle Dorothy Carol Amanda Melissa Deborah Stephanie Rebecca Sharon Laura Cynthia Kathleen Amy Shirley Angela Helen Anna Brenda Pamela Nicole Emma".split()
LAST="Smith Johnson Williams Brown Jones Garcia Miller Davis Rodriguez Martinez Hernandez Lopez Gonzalez Wilson Anderson Thomas Taylor Moore Jackson Martin Lee Perez Thompson White Harris Sanchez Clark Ramirez Lewis Robinson Walker Young Allen King Wright Scott Torres Nguyen Hill Flores Green Adams Nelson Baker Hall Rivera Campbell Mitchell Carter Roberts Gomez Phillips Evans Turner Diaz Parker Cruz Edwards Collins Reyes".split()
assert len(MALE)==40 and len(FEMALE)==40 and len(LAST)==60,(len(MALE),len(FEMALE),len(LAST))

BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Random Name Generator</h1>
<p class="mu">Generate random names for characters, test data or placeholders. Runs in your browser; nothing is uploaded.</p>
<div class="row"><label>Gender <select class="f" name="gender"><option value="any" selected>Any</option><option value="male">Male</option><option value="female">Female</option></select></label><label>How many <input class="f" name="count" value="5" inputmode="decimal" autocomplete="off"></label><label>Include surname <select class="f" name="surname"><option value="yes" selected>Yes</option><option value="no">No</option></select></label><label>Seed (optional, repeats the same results) <input class="f" name="seed" value="" autocomplete="off"></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="random-picker.html">Random Picker</a> &middot; <a href="random-string-generator.html">Random String Generator</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""

SCRIPT="""(function(){"use strict";const KIND="rname";const OUT=[["names","Names"],["count","Count"]];const $=id=>document.getElementById(id);
const MALE=%s,FEMALE=%s,LAST=%s;
const E=m=>({error:m});
function fnv(s){let h=2166136261;for(const b of new TextEncoder().encode(s)){h^=b;h=Math.imul(h,16777619)>>>0}return h>>>0}
function mk(seed){const s=String(seed).trim();if(s===""){const u=new Uint32Array(1);return()=>{crypto.getRandomValues(u);return u[0]/4294967296}}
 let a=fnv(s);return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}}
function int(x,lo,hi,nm){const s=String(x).trim();if(!/^-?\\d{1,10}$/.test(s))throw new Error(nm+" must be a whole number");const v=Number(s);if(v<lo||v>hi)throw new Error(nm+" must be from "+lo+" to "+hi);return v}
function names(v){const n=int(v.count,1,50,"Count");const g=String(v.gender);if(!["any","male","female"].includes(g))throw new Error("Pick a gender");
 const pool=g==="male"?MALE:g==="female"?FEMALE:MALE.concat(FEMALE);const sur=String(v.surname)!=="no";const r=mk(v.seed);const out=[];
 for(let i=0;i<n;i++){const f=pool[Math.floor(r()*pool.length)];out.push(sur?f+" "+LAST[Math.floor(r()*LAST.length)]:f)}
 return{names:out.join("\\n"),count:n}}
function compute(kind,v){if(kind!=="rname")return E("Unknown kind");try{return names(v)}catch(e){return E(e.message)}}
const fmt=x=>x===null?"n/a":typeof x==="number"?String(Number(x.toPrecision(12))):String(x);
function vals(){const v={};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
function run(){const r=compute(KIND,vals());const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\\""+k+"\\">"+fmt(r[k]).replace(/&/g,"&amp;").replace(/</g,"&lt;")+"</dd>").join("")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",run);e.addEventListener("change",run)});run()})();""" % (json.dumps(MALE),json.dumps(FEMALE),json.dumps(LAST))

h=head("Random Name Generator","Generate random names for characters, test data or placeholders, with optional surnames and a repeatable seed.","util/random-name.html","Random Name Generator")
main=h.split('<main>')[0]+'<main>'+BODY+'</main>\n<style>dd[data-k=names]{white-space:pre-line}</style>\n<script>'+SCRIPT+'</script></body></html>'
open(ROOT+'/util/random-name.html','w').write(main)
register([["util/random-name.html","Random Name Generator","Utilities","Generate random names for characters, test data or placeholders, with optional surnames and a repeatable seed."]])
print("written")
