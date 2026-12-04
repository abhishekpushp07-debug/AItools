import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
function ua(v){const s=String(v.text).trim();if(s==="")throw new Error("Paste a user agent string");if(s.length>1000)throw new Error("Too long");let m,b="Unknown",bv="";
 if(m=/Edg(?:e|A|iOS)?\/([\d.]+)/.exec(s)){b="Edge";bv=m[1]}else if(m=/OPR\/([\d.]+)/.exec(s)){b="Opera";bv=m[1]}else if(m=/(?:Firefox|FxiOS)\/([\d.]+)/.exec(s)){b="Firefox";bv=m[1]}
 else if(m=/(?:Chrome|CriOS)\/([\d.]+)/.exec(s)){b="Chrome";bv=m[1]}else if((m=/Version\/([\d.]+)/.exec(s))&&/Safari\//.test(s)){b="Safari";bv=m[1]}
 let os="Unknown";
 if(m=/Windows NT ([\d.]+)/.exec(s))os="Windows NT "+m[1];else if(m=/(?:iPhone|CPU) OS (\d+(?:_\d+)*)/.exec(s))os="iOS "+m[1].replace(/_/g,".");else if(m=/Android ([\d.]+)/.exec(s))os="Android "+m[1];
 else if(m=/Mac OS X (\d+(?:[_.]\d+)*)/.exec(s))os="macOS "+m[1].replace(/_/g,".");else if(/CrOS/.test(s))os="ChromeOS";else if(/Linux/.test(s))os="Linux";
 let d="Desktop";if(/iPad/.test(s)||(/Android/.test(s)&&!/Mobile/.test(s)))d="Tablet";else if(/Mobi|iPhone/.test(s))d="Mobile";
 return{browser:b,version:bv===""?"n/a":bv,os:os,device:d}}
const CALC={ua:wrap(ua)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('user-agent-parser','User Agent Parser','ua','Read the browser, version, system and device type from a user agent string.',[inp('text','User agent','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36','area')],[('browser','Browser'),('version','Version'),('os','System'),('device','Device')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev34-pages.json','w'))
print(register(rows),'registered')
