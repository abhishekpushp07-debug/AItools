import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const VOID=new Set("br hr img input meta link area base col embed source track wbr".split(" "));
function hfmt(v){const s=String(v.text);if(s.trim()==="")throw new Error("Paste some HTML");if(/<(pre|textarea|script|style)[\s>]/i.test(s))throw new Error("Pages with pre, textarea, script or style are not supported");
 let n=0;const lines=[];let d=0;
 for(const m of s.matchAll(/<!--[\s\S]*?-->|<\/?[A-Za-z][^>]*>|[^<]+/g)){const t=m[0];n+=t.length;let x=t;
  if(t.startsWith("<!--")){lines.push("  ".repeat(d)+t);continue}
  if(t[0]!=="<"){x=t.replace(/[ \t\r\n]+/g," ").trim();if(x!=="")lines.push("  ".repeat(d)+x);continue}
  if(t.startsWith("</")){d=Math.max(0,d-1);lines.push("  ".repeat(d)+t);continue}
  const nm=/^<([A-Za-z][A-Za-z0-9-]*)/.exec(t)[1].toLowerCase();lines.push("  ".repeat(d)+t);if(!VOID.has(nm)&&!t.endsWith("/>"))d++}
 if(n!==s.length)throw new Error("Found a stray < or an unclosed tag");const o=lines.join("\n");return{html:o,lines:lines.length}}
const CALC={hfmt:wrap(hfmt)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('html-formatter','HTML Formatter','hfmt','Indent simple HTML so each tag sits on its own line.',[inp('text','HTML','<div><p>Hello <b>world</b></p><img src="a.png"><ul><li>one</li><li>two</li></ul></div>','area')],[('html','Formatted HTML'),('lines','Lines')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev37-pages.json','w'))
print(register(rows),'registered')
