import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
WORDS="""able acid aged also area army atom aunt away baby back ball band bank barn base bath bead beam bear beat bell belt bend best bike bird blue boat body bold bolt bone book boot born boss bowl brad bulb burn bush busy cake calm camp card care cart case cash cast cave cell chef chin chip city clay clip club coal coat code coin cold cook cool cope copy cord core corn cost crab crew crop cube cure dark data dawn deal deck deep deer desk dial dice dish dive dock door dove down draw drum duck dusk dust each earn east easy edge epic even exit face fact fair farm fast fawn fern file film find fire firm fish five flag flat flow foam fold folk food ford fork form fort four frog fuel full gain game gate gear gift glad glow goat gold golf good gown grab gray grid grow gulf hail hall hand harp hawk heal heat herb hill hint hold home hook hope horn host hour hunt hush icon idea inch iron isle item jade jazz join jump jury keen kelp kept kind king kite knot lake lamp land lane lark lava lawn leaf lean lens life lift lily line lion list loft logo loop lord luck lump lunar maze mild mile mint moon moss moth near neat nest news nine node noon note oak oasis ocean open orca oval pace pack page palm park path peak pear pine pink plan play plum pond port pour pure quay quiz race rain rank reed rice ride ring rise road rock roof root rose rope ruby sail salt sand seal seed shed ship silk snow soft song sort star step stew tide tile tiny tree true tusk vale vine warm wave west wind wolf wood yard year zeal zero zinc zone""".split()
assert len(set(WORDS))==len(WORDS),[w for w in WORDS if WORDS.count(w)>1]
import random
WORDS=sorted(random.Random(1).sample(sorted(set(WORDS)),256));print(len(WORDS),file=sys.stderr)
LIB=r'''
const WORDS=@@W@@;
function rnd(n){const a=new Uint32Array(1),lim=4294967296-(4294967296%n);for(;;){crypto.getRandomValues(a);if(a[0]<lim)return a[0]%n}}
function bytes(n){const b=new Uint8Array(n);for(let i=0;i<n;i+=65536)crypto.getRandomValues(b.subarray(i,Math.min(n,i+65536)));return b}
function lim(v,lo,hi,msg){const n=Math.floor(Number(v));if(!(n>=lo&&n<=hi))throw new Error(msg);return n}
const G={
 hex(o){const n=lim(o.len,1,4096,"Length must be 1 to 4096");const b=bytes(Math.ceil(n/2));let s=Array.from(b,x=>x.toString(16).padStart(2,"0")).join("").slice(0,n);return o.upper?s.toUpperCase():s},
 b64(o){const n=lim(o.bytes,1,65536,"Bytes must be 1 to 65536");const b=bytes(n);let s=btoa(Array.from(b,x=>String.fromCharCode(x)).join(""));if(o.url)s=s.replace(/\+/g,"-").replace(/\//g,"_");if(o.url&&!o.pad)s=s.replace(/=+$/,"");return s},
 pin(o){const n=lim(o.len,3,32,"Length must be 3 to 32"),c=lim(o.count,1,100,"Count must be 1 to 100");const out=[];for(let i=0;i<c;i++){let s="";for(let j=0;j<n;j++)s+=rnd(10);out.push(s)}return out.join("\n")},
 phrase(o){const n=lim(o.words,2,20,"Words must be 2 to 20");const sep={dash:"-",space:" ",dot:".",none:""}[o.sep||"dash"];const w=[];for(let i=0;i<n;i++){let x=WORDS[rnd(WORDS.length)];if(o.cap)x=x[0].toUpperCase()+x.slice(1);w.push(x)}let s=w.join(sep);if(o.num)s+=sep+rnd(100);return s}
};
function make(kind,o){return G[kind](o||{})}
'''
PAGES=[
 ('random-hex','Random Hex Generator','hex','Random hexadecimal strings from your browser\'s secure random source.','<label>Length (characters) <input class="opt" name="len" value="32" inputmode="numeric" style="width:6em"></label><label><input type="checkbox" class="opt" name="upper"> Uppercase</label>',{'len':'32'}),
 ('random-base64','Random Base64 Generator','b64','Random bytes, shown as Base64 or Base64URL.','<label>Bytes <input class="opt" name="bytes" value="24" inputmode="numeric" style="width:6em"></label><label><input type="checkbox" class="opt" name="url"> URL-safe</label><label><input type="checkbox" class="opt" name="pad" checked> Keep = padding</label>',{'bytes':'24'}),
 ('pin-generator','PIN Generator','pin','Random numeric PINs. Every digit is drawn with no bias.','<label>Digits <input class="opt" name="len" value="6" inputmode="numeric" style="width:5em"></label><label>How many <input class="opt" name="count" value="5" inputmode="numeric" style="width:5em"></label>',{'len':'6','count':'5'}),
 ('passphrase-generator','Passphrase Generator','phrase','Memorable passphrases from a list of 256 short words (8 bits per word).','<label>Words <input class="opt" name="words" value="5" inputmode="numeric" style="width:5em"></label><label>Separator <select class="opt" name="sep"><option value="dash">Dash</option><option value="space">Space</option><option value="dot">Dot</option><option value="none">None</option></select></label><label><input type="checkbox" class="opt" name="cap"> Capitalize</label><label><input type="checkbox" class="opt" name="num"> Add number</label>',{'words':'5'}),
]
rows=[];meta=[]
for slug,name,kind,desc,ctl,_ in PAGES:
    path='security/%s.html'%slug;h=head(name,desc,path,name)
    js='''(function(){"use strict";const KIND=@@K@@;const $=id=>document.getElementById(id);
@@L@@
function opts(){const o={};document.querySelectorAll(".opt").forEach(e=>{o[e.name]=e.type==="checkbox"?e.checked:e.value});return o}
window.__gen={make,kind:KIND,opts,words:KIND==="phrase"?WORDS:null};
function run(){try{$("out").value=make(KIND,opts());$("st").textContent=KIND==="phrase"?"About "+(8*lim($("w").value||5,2,20,"x")+0)+" bits of entropy":""}catch(e){$("out").value="";$("st").textContent="Error: "+e.message}}
$("go").addEventListener("click",run);document.querySelectorAll(".opt").forEach(e=>e.addEventListener("change",run));
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("out").value);$("st").textContent="Copied."}catch(e){$("out").select();$("st").textContent="Press Ctrl+C to copy."}});
run()})();'''.replace('@@K@@',json.dumps(kind)).replace('@@L@@',LIB.replace('@@W@@',json.dumps(WORDS)))
    if kind!='phrase':js=js.replace('$("st").textContent=KIND==="phrase"?"About "+(8*lim($("w").value||5,2,20,"x")+0)+" bits of entropy":""','$("st").textContent=""')
    else:js=js.replace('$("w").value','document.querySelector(".opt[name=words]").value')
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser with crypto.getRandomValues; nothing is sent anywhere.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="go">Generate</button> <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:120px"></textarea>
<footer class="mu"><p>Related: <a href="../util/password-generator.html">Password Generator</a> &middot; <a href="../util/uuid-generator.html">UUID Generator</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),ctl,js)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Security',desc]);meta.append(['security/'+slug,kind])
json.dump({'pages':meta,'words':WORDS},open('/tmp/pw/sec-pages.json','w'))
print(register(rows),'registered')
