import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel_enc.txt').read(),{},ns);JSENC=ns['JS']
LIB=r'''
const E=m=>{throw new Error(m)};
const WRE=/[\p{L}\p{N}]+(?:['\u2019][\p{L}\p{N}]+)*/gu;
const words=t=>t.match(WRE)||[];
const PH=/\+?\d[\d ().-]{6,}\d/g;
const phoneOk=m=>{const n=(m.match(/\d/g)||[]).length;return n>=8&&n<=15};
const EM=/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+/g;
const ENT={nbsp:" ",lt:"<",gt:">",quot:'"',amp:"&","#39":"'"};
function strip(t,o){t=t.replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1\s*>/gi,"").replace(/<!--[\s\S]*?-->/g,"").replace(/<\/?[a-zA-Z][^>]*>/g,"");
 t=t.replace(/&(nbsp|lt|gt|quot|amp|#39|#\d{1,7});/g,(m,e)=>{if(ENT[e]!==undefined)return ENT[e];const n=+e.slice(1);return n>=1&&n<=0x10FFFF?String.fromCodePoint(n):m});
 if(o.collapse)t=t.replace(/\s+/g," ").trim();return t}
const OPEN=/[\s(\[{<\u2014\u2013\-"'\u201C\u2018]/;
function smart(t,o){if(o.mode==="straight")return t.replace(/[\u201C\u201D\u201E]/g,'"').replace(/[\u2018\u2019\u201A]/g,"'");
 const a=Array.from(t);let r="";for(let i=0;i<a.length;i++){const c=a[i],p=i?a[i-1]:"";const op=i===0||OPEN.test(p);
  if(c==='"')r+=op?"\u201C":"\u201D";else if(c==="'")r+=(/[\p{L}\p{N}]/u.test(p))?"\u2019":(op?"\u2018":"\u2019");else r+=c}return r}
function dupes(t){const m=new Map();for(const w of words(t)){const k=w.toLowerCase();m.set(k,(m.get(k)||0)+1)}
 const r=[...m].filter(x=>x[1]>1).map((x,i)=>[x[0],x[1],i]).sort((a,b)=>b[1]-a[1]||a[2]-b[2]);return r.length?r.map(x=>x[0]+": "+x[1]).join("\n"):"No duplicate words found."}
function phrases(t,o){const n=+o.n||3,w=words(t).map(x=>x.toLowerCase()),m=new Map();for(let i=0;i+n<=w.length;i++){const k=w.slice(i,i+n).join(" ");m.set(k,(m.get(k)||0)+1)}
 const r=[...m].filter(x=>x[1]>1).map((x,i)=>[x[0],x[1],i]).sort((a,b)=>b[1]-a[1]||a[2]-b[2]);return r.length?r.map(x=>x[0]+": "+x[1]).join("\n"):"No repeated phrases found."}
function phones(t,o){let r=(t.match(PH)||[]).filter(phoneOk);if(o.unique)r=[...new Set(r)];return r.length?r.join("\n"):"No phone numbers found."}
function clean(t,o){let L=t.split("\n");if(o.collapse)L=L.map(x=>x.replace(/[ \t]+/g," "));if(o.trim)L=L.map(x=>x.replace(/^[ \t]+|[ \t]+$/g,""));if(o.blank)L=L.filter(x=>!/^[ \t]*$/.test(x));return L.join("\n")}
function fr(t,o){const f=o.find||"";if(f==="")return t;let src=o.regex?f:f.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");const re=new RegExp(src,o.matchcase?"g":"gi");const rep=o.replace||"";return t.replace(re,()=>rep)}
function redact(t,o){if(o.emails)t=t.replace(EM,"[REDACTED]");if(o.phones)t=t.replace(PH,m=>phoneOk(m)?"[REDACTED]":m);if(o.numbers)t=t.replace(/\d+/g,"[REDACTED]");return t}
const FN={strip,smart,dupes,phrases,phones,clean,fr,redact};
function convert(t,o){return FN[KIND](t,o||{})}
'''
def ck(n,l):return '<label><input type="checkbox" class="opt" name="%s"> %s</label>'%(n,l)
def tin(n,l):return '<label>%s <input class="opt" name="%s" autocomplete="off"></label>'%(l,n)
def sel(n,l,opts):return '<label>%s <select class="opt" name="%s">%s</select></label>'%(l,n,''.join('<option value="%s">%s</option>'%(v,t) for v,t in opts))
TX=[
 ('strip-html-tags','Strip HTML Tags','strip','Remove HTML tags, scripts, styles and comments and decode common entities.',ck('collapse','Collapse whitespace'),'<p>Hello <b>World</b> &amp; friends</p>'),
 ('smart-quotes','Smart Quotes Converter','smart','Convert straight quotes to curly quotes or the other way round.',sel('mode','Mode',[('smart','Straight to curly'),('straight','Curly to straight')]),'"Hello," she said. It\'s \'quoted\'.'),
 ('duplicate-word-finder','Duplicate Word Finder','dupes','List the words that appear more than once and how often.','','the cat and the dog and the bird'),
 ('repeated-phrase-finder','Repeated Phrase Finder','phrases','Find phrases of 2 to 4 words that repeat.',sel('n','Words per phrase',[('3','3'),('2','2'),('4','4')]),'to be or not to be, to be or not'),
 ('extract-phone-numbers','Phone Number Extractor','phones','Pull phone numbers out of any text.',ck('unique','Unique only'),'Call +1 (555) 123-4567 or 555-987-6543 today.'),
 ('text-cleaner','Line and Space Cleaner','clean','Trim lines, collapse spaces and remove blank lines.',ck('trim','Trim each line')+ck('collapse','Collapse spaces')+ck('blank','Remove blank lines'),'  a   b  \n\n   c'),
 ('find-replace','Find and Replace','fr','Find and replace text, with optional case matching and regular expressions.',tin('find','Find')+tin('replace','Replace with')+ck('matchcase','Match case')+ck('regex','Regular expression'),'The cat sat on the mat.'),
 ('text-redactor','Text Redactor','redact','Hide emails, phone numbers and digits.',ck('emails','Emails')+ck('phones','Phone numbers')+ck('numbers','All digits'),'Mail me@example.com or call 555-123-4567.'),
]
rows=[];meta=[]
for slug,name,kind,desc,ctl,sample in TX:
    path='text/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Paste here" style="min-height:140px">%s</textarea>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:140px"></textarea>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JSENC.replace('%KIND%',json.dumps(kind)).replace('%LIB%',LIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Text',desc]);meta.append(['tx','text/'+slug,kind])
json.dump(meta,open('/tmp/pw/text3-pages.json','w'))
print(register(rows),'registered')
