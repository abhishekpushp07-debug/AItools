import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
function parse(v){const url=String(v.url).trim();if(!/^https?:\/\/[^\s]+$/.test(url))throw new Error("URL must start with http:// or https:// and have no spaces");
 const m=String(v.method);if(!["GET","POST","PUT","PATCH","DELETE"].includes(m))throw new Error("Unknown method");
 const hs=[],seen={};for(const raw of String(v.headers).split("\n")){const l=raw.trim();if(l==="")continue;const i=l.indexOf(":");const n=i<0?"":l.slice(0,i).trim(),x=i<0?"":l.slice(i+1).trim();
  if(!/^[A-Za-z0-9-]+$/.test(n)||x==="")throw new Error("Each header must look like Name: value");if(seen[n.toLowerCase()])throw new Error("Duplicate header "+n);seen[n.toLowerCase()]=1;hs.push([n,x])}
 const body=String(v.body);if(m==="GET"&&body.trim()!=="")throw new Error("GET requests cannot have a body");return{url,m,hs,body:body.trim()===""?null:body}}
const J=JSON.stringify;
function curl(v){const p=parse(v);const q=s=>"'"+s.replace(/'/g,"'\\''")+"'";const L=["curl"+(p.m==="GET"?"":" -X "+p.m)+" "+q(p.url)];p.hs.forEach(h=>L.push("  -H "+q(h[0]+": "+h[1])));if(p.body!==null)L.push("  -d "+q(p.body));return{code:L.join(" \\\n"),lines:L.length}}
function fetchg(v){const p=parse(v);const L=["fetch("+J(p.url)+", {","  method: "+J(p.m)+(p.hs.length||p.body!==null?",":"")];
 if(p.hs.length){L.push("  headers: {");p.hs.forEach((h,i)=>L.push("    "+J(h[0])+": "+J(h[1])+(i<p.hs.length-1?",":"")));L.push("  }"+(p.body!==null?",":""))}
 if(p.body!==null)L.push("  body: "+J(p.body));L.push("});");return{code:L.join("\n"),lines:L.length}}
function axg(v){const p=parse(v);const parts=["  method: "+J(p.m.toLowerCase()),"  url: "+J(p.url)];
 if(p.hs.length)parts.push("  headers: {\n"+p.hs.map(h=>"    "+J(h[0])+": "+J(h[1])).join(",\n")+"\n  }");if(p.body!==null)parts.push("  data: "+J(p.body));
 const c="axios({\n"+parts.join(",\n")+"\n});";return{code:c,lines:c.split("\n").length}}
const CALC={curl:wrap(curl),fetchg:wrap(fetchg),axg:wrap(axg)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('curl-generator','cURL Command Generator','curl','Build a cURL command from a method, URL, headers and body.',[S('method','Method',[('GET','GET'),('POST','POST'),('PUT','PUT'),('PATCH','PATCH'),('DELETE','DELETE')],'POST'),inp('url','URL','https://api.example.com/items'),inp('headers','Headers (Name: value, one per line)','Content-Type: application/json','area'),inp('body','Body','{"name":"demo"}','area')],[('code','Code'),('lines','Lines')],'Developer'),
('fetch-generator','Fetch Code Generator','fetchg','Build a JavaScript fetch call from a method, URL, headers and body.',[S('method','Method',[('GET','GET'),('POST','POST'),('PUT','PUT'),('PATCH','PATCH'),('DELETE','DELETE')],'POST'),inp('url','URL','https://api.example.com/items'),inp('headers','Headers (Name: value, one per line)','Content-Type: application/json','area'),inp('body','Body','{"name":"demo"}','area')],[('code','Code'),('lines','Lines')],'Developer'),
('axios-generator','Axios Code Generator','axg','Build a JavaScript axios call from a method, URL, headers and body.',[S('method','Method',[('GET','GET'),('POST','POST'),('PUT','PUT'),('PATCH','PATCH'),('DELETE','DELETE')],'POST'),inp('url','URL','https://api.example.com/items'),inp('headers','Headers (Name: value, one per line)','Content-Type: application/json','area'),inp('body','Body','{"name":"demo"}','area')],[('code','Code'),('lines','Lines')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev30-pages.json','w'))
print(register(rows),'registered')
