import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const bytes=s=>new TextEncoder().encode(s).length;
function hmin(v){const s=String(v.text);if(s.trim()==="")throw new Error("Paste some HTML");if(/<(pre|textarea|script|style)[\s>]/i.test(s))throw new Error("Pages with pre, textarea, script or style are not supported");
 const o=s.replace(/<!--[\s\S]*?-->/g,"").replace(/\s+/g," ").replace(/> </g,"><").trim();return{html:o,before:bytes(s),after:bytes(o),saved:bytes(s)-bytes(o)}}
const esc=t=>t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
function inl(t){const keep=[];t=esc(t).replace(/`([^`\n]+)`/g,(m,c)=>{keep.push("<code>"+c+"</code>");return "\u0000"+(keep.length-1)+"\u0001"});
 t=t.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,'<a href="$2">$1</a>').replace(/\*\*(.+?)\*\*/g,"<strong>$1</strong>").replace(/\*([^*\s](?:[^*]*[^*\s])?)\*/g,"<em>$1</em>");
 return t.replace(/\u0000(\d+)\u0001/g,(m,i)=>keep[Number(i)])}
function md(v){const s=String(v.text);if(s.trim()==="")throw new Error("Write some Markdown");const out=[];let para=[],list=[];
 const fp=()=>{if(para.length){out.push("<p>"+inl(para.join(" "))+"</p>");para=[]}};const fl=()=>{if(list.length){out.push("<ul>"+list.map(x=>"<li>"+inl(x)+"</li>").join("")+"</ul>");list=[]}};
 for(const raw of s.split("\n")){const l=raw.replace(/\s+$/,"");let m;if(l.trim()===""){fp();fl()}
  else if(m=/^(#{1,6}) +(.+)$/.exec(l)){fp();fl();out.push("<h"+m[1].length+">"+inl(m[2])+"</h"+m[1].length+">")}
  else if(m=/^[-*] +(.+)$/.exec(l)){fp();list.push(m[1])}else{fl();para.push(l.trim())}}
 fp();fl();return{html:out.join("\n"),blocks:out.length}}
const CALC={hmin:wrap(hmin),md:wrap(md)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('html-minifier','HTML Minifier','hmin','Strip comments and extra whitespace from simple HTML.',[inp('text','HTML','<div>\n  <!-- note -->\n  <p>Hello   world</p>\n</div>','area')],[('html','Minified HTML'),('before','Bytes before'),('after','Bytes after'),('saved','Bytes saved')],'Developer'),
('markdown-to-html','Markdown to HTML','md','Turn basic Markdown (headings, lists, bold, italic, code, links) into HTML.',[inp('text','Markdown','# Title\n\nSome **bold** and *italic* text with `code`.\n\n- one\n- two','area')],[('html','HTML'),('blocks','Blocks')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev33-pages.json','w'))
print(register(rows),'registered')
