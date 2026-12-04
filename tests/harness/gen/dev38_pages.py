import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
import json as _j
D=_j.load(open('/tmp/pw/dev38-data.json'))
HD_=D['H'];GD_=D['G']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const HD=%HD%;const GD=%GD%;
function hdr(v){const q=String(v.name).trim().toLowerCase();if(q==="")throw new Error("Type a header name");const r=HD.find(h=>h[0].toLowerCase()===q);if(!r)throw new Error("Header not in the list");return{name:r[0],kind:r[1],meaning:r[2],example:r[3]}}
function git(v){const k=String(v.task);const r=GD.find(g=>g[0]===k);if(!r)throw new Error("Unknown task");return{what:r[1],command:r[2]}}
const CALC={hdr:wrap(hdr),git:wrap(git)};
function compute(kind,v){return CALC[kind](v)}
'''.replace('%HD%',json.dumps(HD_)).replace('%GD%',json.dumps(GD_))
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('http-headers-reference','HTTP Headers Reference','hdr','Look up what a common HTTP header does, who sends it and an example.',[inp('name','Header name','Content-Type')],[('name','Header'),('kind','Sent by'),('meaning','What it does'),('example','Example')],'Developer'),
('git-commands','Git Commands Cheat Sheet','git','Pick a common Git task and get the command for it.',[S('task','Task',[(g[0],g[1]) for g in GD_],'new-branch')],[('what','Task'),('command','Command')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev38-pages.json','w'))
print(register(rows),'registered')
