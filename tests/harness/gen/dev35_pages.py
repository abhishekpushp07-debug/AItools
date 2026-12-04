import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const KW=new Set("SELECT FROM WHERE AND OR GROUP BY ORDER HAVING LIMIT OFFSET JOIN INNER LEFT RIGHT FULL OUTER CROSS ON AS INSERT INTO VALUES UPDATE SET DELETE UNION ALL DISTINCT NOT NULL IN IS LIKE BETWEEN ASC DESC CREATE TABLE".split(" "));
const TOK=/'(?:[^']|'')*'|"(?:[^"]|"")*"|--[^\n]*|\/\*[\s\S]*?\*\/|[ \t\r\n]+|[A-Za-z_\u0080-\u{10FFFF}][A-Za-z0-9_\u0080-\u{10FFFF}]*|[0-9]+(?:\.[0-9]+)?|[\s\S]/gu;
function sql(v){const s=String(v.text);if(s.trim()==="")throw new Error("Paste some SQL");const toks=[];
 for(const m of s.matchAll(TOK)){const t=m[0];if(/^[ \t\r\n]+$/.test(t))continue;if(t.startsWith("--")||t.startsWith("/*"))throw new Error("Comments are not supported");if(t==="'"||t==='"')throw new Error("Unclosed quote");toks.push(t)}
 const up=t=>/^[A-Za-z_]/.test(t)?t.toUpperCase():"";let out="",prev="",pu="",first=true;
 for(let i=0;i<toks.length;i++){let t=toks[i];const u=up(t);const isw=u!=="";if(isw&&KW.has(u))t=u;
  const nu=i+1<toks.length?up(toks[i+1]):"";let brk="";
  if(["SELECT","FROM","WHERE","HAVING","LIMIT","UNION"].includes(u)||(u==="GROUP"||u==="ORDER")&&nu==="BY")brk="\n";
  else if(u==="AND"||u==="OR")brk="\n  ";
  else if(["INNER","LEFT","RIGHT","FULL","CROSS"].includes(u))brk="\n";
  else if(u==="JOIN"&&!["INNER","LEFT","RIGHT","FULL","CROSS","OUTER"].includes(pu))brk="\n";
  if(first){out+=t}else if(brk!==""){out+=brk+t}
  else{let sp=" ";if(t===","||t===")"||t===";"||t==="."||prev==="("||prev===".")sp="";else if(t==="("&&pu!==""&&!KW.has(pu))sp="";out+=sp+t}
  first=false;prev=t;pu=isw?u:""}
 return{sql:out,lines:out.split("\n").length}}
const CALC={sql:wrap(sql)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('sql-formatter','SQL Formatter','sql','Put clauses on their own lines and uppercase common SQL keywords.',[inp('text','SQL','select id, name from users u left join orders o on o.uid = u.id where u.age > 18 and o.total >= 10 order by name limit 5;','area')],[('sql','Formatted SQL'),('lines','Lines')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev35-pages.json','w'))
print(register(rows),'registered')
