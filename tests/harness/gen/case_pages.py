import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
PAGES=[
 ('camel-case','camelCase Converter','camel','Convert text or identifiers to camelCase: words are split on spaces, punctuation and case changes.'),
 ('pascal-case','PascalCase Converter','pascal','Convert text or identifiers to PascalCase.'),
 ('snake-case','snake_case Converter','snake','Convert text or identifiers to snake_case.'),
 ('kebab-case','kebab-case Converter','kebab','Convert text or identifiers to kebab-case.'),
 ('constant-case','CONSTANT_CASE Converter','constant','Convert text or identifiers to CONSTANT_CASE.'),
 ('dot-case','dot.case Converter','dot','Convert text or identifiers to dot.case.'),
 ('path-case','path/case Converter','path','Convert text or identifiers to path/case.'),
 ('lowercase','Lowercase Converter','lower','Convert all text to lowercase.'),
 ('uppercase','Uppercase Converter','upper','Convert all text to UPPERCASE.'),
 ('title-case','Title Case Converter','title','Capitalize the first letter of every word and lowercase the rest.'),
 ('sentence-case','Sentence Case Converter','sentence','Capitalize the first letter of each sentence and lowercase the rest.'),
]
JS=r'''
(function(){
"use strict";
const MODE=%MODE%;
const $=id=>document.getElementById(id);
function words(line){const out=[];let cur="",prev="";const cls=c=>/\p{Lu}/u.test(c)?"U":/\p{Nd}/u.test(c)?"D":/\p{L}|\p{M}/u.test(c)?"L":"S";
  const cs=[...line];
  for(let i=0;i<cs.length;i++){const c=cs[i],k=cls(c);
    if(k==="S"){if(cur){out.push(cur);cur=""}prev="S";continue}
    if(cur){const p=prev,n=i+1<cs.length?cls(cs[i+1]):"S";
      if(k==="U"&&p==="L")  {out.push(cur);cur=""}
      else if(k==="U"&&p==="U"&&n==="L"){out.push(cur);cur=""}}
    cur+=c;prev=k}
  if(cur)out.push(cur);return out}
const cap=w=>{const a=[...w];return a[0].toUpperCase()+a.slice(1).join("").toLowerCase()};
function ident(line,m){const w=words(line);
  switch(m){case"camel":return w.map((x,i)=>i?cap(x):x.toLowerCase()).join("");
   case"pascal":return w.map(cap).join("");case"snake":return w.map(x=>x.toLowerCase()).join("_");
   case"kebab":return w.map(x=>x.toLowerCase()).join("-");case"constant":return w.map(x=>x.toUpperCase()).join("_");
   case"dot":return w.map(x=>x.toLowerCase()).join(".");case"path":return w.map(x=>x.toLowerCase()).join("/")}}
function title(s){return s.toLowerCase().replace(/(^|[^\p{L}\p{N}'\u2019])(\p{L})/gu,(m,a,b)=>a+b.toUpperCase())}
function sentence(s){s=s.toLowerCase();let out="",up=true;for(const c of s){if(up&&/\p{L}/u.test(c)){out+=c.toUpperCase();up=false}else{out+=c;if(/[.!?]/.test(c))up=true;else if(/\p{L}|\p{N}/u.test(c))up=false}}
  return out}
function convert(text,m){
  if(m==="lower")return text.toLowerCase();if(m==="upper")return text.toUpperCase();
  if(m==="title")return text.split("\n").map(title).join("\n");if(m==="sentence")return sentence(text);
  return text.split("\n").map(l=>ident(l,m)).join("\n")}
window.__case={convert,words,mode:MODE};
function run(){$("out").value=convert($("in").value,MODE)}
$("in").addEventListener("input",run);
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("out").value);$("st").textContent="Copied."}catch(e){$("out").select();$("st").textContent="Press Ctrl+C to copy."}});
run();
})();
'''
def page(slug,name,mode,desc):
    path='text/%s.html'%slug
    h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input text" spellcheck="false" placeholder="Type or paste text">Hello World, this is my Sample_text-for XMLHttpRequest2</textarea>
<div class="row"><button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false"></textarea>
<footer class="mu"><p>Related: <a href="text-tools.html">Text Tools</a> &middot; <a href="slug-generator.html">Slug Generator</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),JS.replace('%MODE%',json.dumps(mode)))
    open(ROOT+'/'+path,'w').write(h+body)
    return [path,name,'Text',desc]
rows=[page(*p[:2],p[2],p[3]) for p in PAGES]
print(register(rows),'registered')
