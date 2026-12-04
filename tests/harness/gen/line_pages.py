import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
JSLIB=r'''
const split=t=>t.split(/\r?\n/);
const FN={
 dedupe(t,o){const s=new Set(),r=[];for(const l of split(t)){const k=o.ic?l.toLowerCase():l;if(!s.has(k)){s.add(k);r.push(l)}}return r.join("\n")},
 sort(t,o){const L=split(t).map((l,i)=>[l,i]);const num=l=>{const m=/^\s*[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?/.exec(l);return m?Number(m[0]):null};
  let c;switch(o.mode){case"za":c=(a,b)=>a[0]<b[0]?1:a[0]>b[0]?-1:0;break;
   case"aic":c=(a,b)=>{const x=a[0].toLowerCase(),y=b[0].toLowerCase();return x<y?-1:x>y?1:0};break;
   case"len":c=(a,b)=>a[0].length-b[0].length;break;
   case"num":c=(a,b)=>{const x=num(a[0]),y=num(b[0]);if(x===null&&y===null)return 0;if(x===null)return 1;if(y===null)return -1;return x<y?-1:x>y?1:0};break;
   default:c=(a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0}
  return L.sort((a,b)=>c(a,b)||a[1]-b[1]).map(x=>x[0]).join("\n")},
 reverse(t){return split(t).reverse().join("\n")},
 empty(t){return split(t).filter(l=>!/^[ \t]*$/.test(l)).join("\n")},
 shuffle(t){const a=split(t);for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a.join("\n")},
 number(t){return split(t).map((l,i)=>(i+1)+". "+l).join("\n")},
 trim(t){return split(t).map(l=>l.replace(/^[ \t]+|[ \t]+$/g,"")).join("\n")},
 spaces(t){return split(t).map(l=>l.replace(/[ \t]+/g," ").replace(/^ | $/g,"")).join("\n")},
};
const EX={
 urls:[/https?:\/\/[^\s<>"')\]]+/gi,m=>m.replace(/[.,;:!?]+$/,"")],
 emails:[/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}/g,m=>m],
 hashtags:[/(?<![A-Za-z0-9_#])#[A-Za-z0-9_]+/g,m=>m],
 mentions:[/(?<![A-Za-z0-9_@.])@[A-Za-z0-9_]{1,30}/g,m=>m],
 numbers:[/-?\d+(?:\.\d+)?/g,m=>m]};
function convert(t,o){o=o||{};if(FN[KIND])return FN[KIND](t,o);
 const [re,fix]=EX[KIND];let r=(t.match(re)||[]).map(fix);if(o.u)r=[...new Set(r)];return r.join("\n")}
'''
JS=r'''(function(){"use strict";const KIND=%KIND%;const $=id=>document.getElementById(id);
%LIB%
function opts(){const e=$("o");return !e?{}:e.type==="checkbox"?{[e.name]:e.checked}:{[e.name]:e.value}}
window.__tx={convert,kind:KIND,opts};
function run(){const t=$("in").value;const r=convert(t,opts());$("out").value=r;$("st").textContent=(r===""?0:r.split("\n").length)+" lines in result"}
$("in").addEventListener("input",run);if($("o"))$("o").addEventListener("change",run);
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("out").value);$("st").textContent="Copied."}catch(e){$("out").select();$("st").textContent="Press Ctrl+C to copy."}});
run()})();'''
SAMPLE={'urls':'Docs at https://example.com/a?b=1, and http://test.org/x.\nSee also https://example.com/a?b=1!','emails':'Mail jane.doe@example.com or sales@shop.co.uk; again jane.doe@example.com','hashtags':'Loving #AItools and #web_dev today #AItools','mentions':'Thanks @alice and @bob_99, cc @alice','numbers':'Order 12 cost 3.50, saved -4 and 0.25 more'}
CHK=lambda n,l,c='':'<label><input type="checkbox" id="o" name="%s"%s> %s</label>'%(n,c,l)
T=[
 ('remove-duplicate-lines','Remove Duplicate Lines','dedupe','Remove repeated lines and keep the first occurrence of each.',CHK('ic','Ignore case'),'one\nTwo\none\ntwo\nthree'),
 ('sort-lines','Sort Lines','sort','Sort lines A to Z, Z to A, by length or by leading number.','<select id="o" name="mode" aria-label="Sort order"><option value="az">A to Z</option><option value="za">Z to A</option><option value="aic">A to Z (ignore case)</option><option value="len">By length</option><option value="num">By number</option></select>','pear\napple\nBanana\ncherry'),
 ('reverse-lines','Reverse Lines','reverse','Reverse the order of lines.','','first\nsecond\nthird'),
 ('remove-empty-lines','Remove Empty Lines','empty','Delete blank lines and lines that only contain spaces or tabs.','','a\n\nb\n   \nc'),
 ('shuffle-lines','Shuffle Lines','shuffle','Put the lines in random order.','','one\ntwo\nthree\nfour\nfive'),
 ('line-numbers','Add Line Numbers','number','Add a number in front of every line.','','alpha\nbeta\ngamma'),
 ('trim-whitespace','Trim Whitespace','trim','Remove spaces and tabs from the start and end of every line.','','   padded   \n\tTabbed\t'),
 ('remove-extra-spaces','Remove Extra Spaces','spaces','Collapse runs of spaces and tabs into one space and trim each line.','','too    many   spaces  \n  and\t\ttabs'),
 ('extract-urls','Extract URLs','urls','Pull every http and https link out of any text.',CHK('u','Unique only'),SAMPLE['urls']),
 ('extract-emails','Extract Emails','emails','Find every email address in any text.',CHK('u','Unique only'),SAMPLE['emails']),
 ('extract-hashtags','Extract Hashtags','hashtags','List every #hashtag in a text.',CHK('u','Unique only'),SAMPLE['hashtags']),
 ('extract-mentions','Extract Mentions','mentions','List every @mention in a text.',CHK('u','Unique only'),SAMPLE['mentions']),
 ('extract-numbers','Extract Numbers','numbers','List every number found in a text.',CHK('u','Unique only'),SAMPLE['numbers']),
]
rows=[]
for slug,name,kind,desc,ctl,sample in T:
    path='text/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input text" spellcheck="false" placeholder="Type or paste text">%s</textarea>
<div class="row">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false"></textarea>
<footer class="mu"><p>Related: <a href="text-tools.html">Text Tools</a> &middot; <a href="word-frequency.html">Word Frequency</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JS.replace('%KIND%',json.dumps(kind)).replace('%LIB%',JSLIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Text',desc])
print(register(rows),'registered')
