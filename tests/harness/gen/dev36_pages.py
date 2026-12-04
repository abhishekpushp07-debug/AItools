import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
function h2m(v){let s=String(v.text);if(s.trim()==="")throw new Error("Paste some HTML");
 s=s.replace(/<!--[\s\S]*?-->/g,"");
 s=s.replace(/<h([1-6])[^>]*>([\s\S]*?)<\/h\1>/gi,(m,n,t)=>"\n\n"+"#".repeat(Number(n))+" "+t.trim()+"\n\n");
 s=s.replace(/<a\s[^>]*?href="([^"]*)"[^>]*>([\s\S]*?)<\/a>/gi,(m,h,t)=>"["+t+"]("+h+")");
 s=s.replace(/<(strong|b)>([\s\S]*?)<\/\1>/gi,(m,k,t)=>"**"+t+"**").replace(/<(em|i)>([\s\S]*?)<\/\1>/gi,(m,k,t)=>"*"+t+"*").replace(/<code>([\s\S]*?)<\/code>/gi,(m,t)=>"`"+t+"`");
 s=s.replace(/<li[^>]*>([\s\S]*?)<\/li>/gi,(m,t)=>"\n- "+t.trim()).replace(/<br\s*\/?>/gi,"\n").replace(/<\/p>/gi,"\n\n");
 s=s.replace(/<[^>]+>/g,"");
 s=s.replace(/&lt;/g,"<").replace(/&gt;/g,">").replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&nbsp;/g," ").replace(/&amp;/g,"&");
 s=s.split("\n").map(l=>l.trim()).join("\n").replace(/\n{3,}/g,"\n\n").trim();return{markdown:s,lines:s===""?0:s.split("\n").length}}
const CALC={h2m:wrap(h2m)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('html-to-markdown','HTML to Markdown','h2m','Convert simple HTML (headings, paragraphs, lists, links, bold, italic, code) to Markdown.',[inp('text','HTML','<h1>Title</h1>\n<p>Some <strong>bold</strong> and <em>italic</em> with <a href="https://example.com">a link</a>.</p>\n<ul><li>one</li><li>two</li></ul>','area')],[('markdown','Markdown'),('lines','Lines')],'Developer'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat in CA:
    path='util/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res" style="white-space:pre-wrap"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',LIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev36-pages.json','w'))
print(register(rows),'registered')
