import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel_enc.txt').read(),{},ns);JSENC=ns['JS']
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>{throw new Error(m)};
const pj=(s,w)=>{try{return JSON.parse(s)}catch(e){E("Invalid JSON"+(w?" in "+w:"")+": "+e.message)}};
const isO=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
const has=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
function jpath(t,o){const doc=pj(t),p=String(o.path||"$").trim();if(p[0]!=="$")E("The path must start with $");
 let cur=[doc],i=1;
 while(i<p.length){let m;const rest=p.slice(i);
  if(m=rest.match(/^\.\*/)){cur=cur.flatMap(v=>Array.isArray(v)?v:isO(v)?Object.values(v):[]);i+=2}
  else if(m=rest.match(/^\.([A-Za-z0-9_]+)/)){const k=m[1];cur=cur.filter(v=>isO(v)&&has(v,k)).map(v=>v[k]);i+=m[0].length}
  else if(m=rest.match(/^\[\*\]/)){cur=cur.flatMap(v=>Array.isArray(v)?v:isO(v)?Object.values(v):[]);i+=3}
  else if(m=rest.match(/^\[(\d+)\]/)){const n=+m[1];cur=cur.filter(v=>Array.isArray(v)&&n<v.length).map(v=>v[n]);i+=m[0].length}
  else if(m=rest.match(/^\[(?:'([^']*)'|"([^"]*)")\]/)){const k=m[1]!==undefined?m[1]:m[2];cur=cur.filter(v=>isO(v)&&has(v,k)).map(v=>v[k]);i+=m[0].length}
  else E("Cannot read the path at position "+i)}
 return JSON.stringify(cur,null,2)}
const ID=/^[A-Za-z_$][A-Za-z0-9_$]*$/;
const qk=k=>ID.test(k)?k:JSON.stringify(k);
function pascal(s){const p=String(s).match(/[A-Za-z0-9]+/g);if(!p)return"Item";const r=p.map(x=>x[0].toUpperCase()+x.slice(1)).join("");return/^[0-9]/.test(r)?"_"+r:r}
function topU(s){let d=0;for(let i=0;i<s.length;i++){const c=s[i];if(c==="(")d++;else if(c===")")d--;else if(d===0&&s.startsWith(" | ",i))return true}return false}
function ts(t,o){const v=pj(t),root=pascal(o.name||"Root");const used=new Set(),L=[];
 const uniq=n=>{if(!used.has(n)){used.add(n);return n}let k=2;while(used.has(n+k))k++;used.add(n+k);return n+k};
 function iface(name,objs){const nm=uniq(name),idx=L.length;L.push(null);const keys=[];for(const ob of objs)for(const k of Object.keys(ob))if(!keys.includes(k))keys.push(k);
  const lines=keys.map(k=>{const vals=objs.filter(ob=>has(ob,k)).map(ob=>ob[k]);const opt=objs.some(ob=>!has(ob,k));return"  "+qk(k)+(opt?"?":"")+": "+tyOf(vals,pascal(k))+";"});
  L[idx]=lines.length?"interface "+nm+" {\n"+lines.join("\n")+"\n}":"interface "+nm+" {}";return nm}
 function tyOf(vals,name){const pr=[];for(const x of vals){const k=x===null?"null":typeof x==="string"?"string":typeof x==="boolean"?"boolean":typeof x==="number"?"number":null;if(k&&!pr.includes(k))pr.push(k)}
  const objs=vals.filter(isO),arrs=vals.filter(Array.isArray);const parts=pr.slice();if(objs.length)parts.push(iface(name,objs));
  if(arrs.length){const el=arrs.flat();let inner=el.length?tyOf(el,name):"any";if(topU(inner))inner="("+inner+")";parts.push(inner+"[]")}return parts.join(" | ")}
 if(isO(v)){iface(root,[v]);return L.join("\n\n")}
 const ty=tyOf([v],Array.isArray(v)?root+"Item":root);L.push("type "+root+" = "+ty+";");return L.join("\n\n")}
function sqlq(s){return"'"+s.replace(/'/g,"''")+"'"}
const qi=s=>'"'+s.replace(/"/g,'""')+'"';
function tosql(t,o){let v=pj(t);if(isO(v))v=[v];if(!Array.isArray(v)||!v.length)E("Provide a JSON array of objects");if(!v.every(isO))E("Every item must be an object");
 const tb=qi((o.table||"").trim()||"my_table"),cols=[];for(const r of v)for(const k of Object.keys(r))if(!cols.includes(k))cols.push(k);if(!cols.length)E("The objects have no keys");
 const ty=c=>{const x=v.filter(r=>has(r,c)).map(r=>r[c]).filter(z=>z!==null);if(!x.length)return"TEXT";if(x.every(z=>typeof z==="boolean"))return"BOOLEAN";if(x.every(z=>typeof z==="number"))return x.every(Number.isInteger)?"INTEGER":"REAL";return"TEXT"};
 const lit=z=>z===undefined||z===null?"NULL":typeof z==="boolean"?(z?"TRUE":"FALSE"):typeof z==="number"?String(z):typeof z==="string"?sqlq(z):sqlq(JSON.stringify(z));
 const out=["CREATE TABLE "+tb+" (\n"+cols.map(c=>"  "+qi(c)+" "+ty(c)).join(",\n")+"\n);",""];
 for(const r of v)out.push("INSERT INTO "+tb+" ("+cols.map(qi).join(", ")+") VALUES ("+cols.map(c=>lit(has(r,c)?r[c]:null)).join(", ")+");");return out.join("\n")}
function parseCsv(t){const rows=[];let row=[],f="",q=false,any=false,i=0;
 while(i<t.length){const c=t[i];
  if(q){if(c==='"'){if(t[i+1]==='"'){f+='"';i+=2;continue}q=false;i++;continue}f+=c;i++;continue}
  if(c==='"'&&f===""){q=true;any=true;i++;continue}
  if(c===","){row.push(f);f="";any=true;i++;continue}
  if(c==="\n"){if(any||f!==""||row.length){row.push(f);rows.push(row)}else rows.push([]);row=[];f="";any=false;i++;continue}
  f+=c;any=true;i++}
 if(q)E("Unclosed quote");if(any||f!==""||row.length){row.push(f);rows.push(row)}return rows}
const cell=f=>/[",\n\r]/.test(f)?'"'+f.replace(/"/g,'""')+'"':f;
function csvclean(t,o){let rows=parseCsv(t);if(o.trim)rows=rows.map(r=>r.map(c=>c.replace(/^[ \t]+|[ \t]+$/g,"")));if(o.blank)rows=rows.filter(r=>r.some(c=>c!==""));
 if(o.dupes){const s=new Set();rows=rows.filter(r=>{const k=JSON.stringify(r);if(s.has(k))return false;s.add(k);return true})}
 return rows.map(r=>r.map(cell).join(",")).join("\n")}
const FN={jpath,ts,tosql,csvclean};
function convert(t,o){return FN[KIND](t,o||{})}
'''
NUMS=r'''
const E=m=>({error:m});
const isO=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
const has=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const ID=/^[A-Za-z_][A-Za-z0-9_]*$/;
const cj=x=>JSON.stringify(x);
function diff(a,b){const L=[];let ad=0,rm=0,ch=0;
 const P=(p,k)=>p+(ID.test(k)?"."+k:"["+JSON.stringify(k)+"]");
 function w(x,y,p){
  if(isO(x)&&isO(y)){for(const k of Object.keys(x)){if(!has(y,k)){L.push("- "+P(p,k)+": "+cj(x[k]));rm++}else w(x[k],y[k],P(p,k))}for(const k of Object.keys(y))if(!has(x,k)){L.push("+ "+P(p,k)+": "+cj(y[k]));ad++}return}
  if(Array.isArray(x)&&Array.isArray(y)){const n=Math.max(x.length,y.length);for(let i=0;i<n;i++){if(i<x.length&&i<y.length)w(x[i],y[i],p+"["+i+"]");else if(i>=y.length){L.push("- "+p+"["+i+"]: "+cj(x[i]));rm++}else{L.push("+ "+p+"["+i+"]: "+cj(y[i]));ad++}}return}
  if(cj(x)!==cj(y)){L.push("~ "+p+": "+cj(x)+" -> "+cj(y));ch++}}
 w(a,b,"$");return{added:ad,removed:rm,changed:ch,diff:L.length?L.join("\n"):"No differences"}}
const CALC={jdiff(v){let a,b;try{a=JSON.parse(v.a)}catch(e){return E("Invalid JSON in A: "+e.message)}try{b=JSON.parse(v.b)}catch(e){return E("Invalid JSON in B: "+e.message)}return diff(a,b)}};
function compute(kind,v){return CALC[kind](v)}
'''
def ck(n,l):return '<label><input type="checkbox" class="opt" name="%s"> %s</label>'%(n,l)
def tin(n,l,d=''):return '<label>%s <input class="opt" name="%s" value="%s" autocomplete="off"></label>'%(l,n,html.escape(d))
TX=[
 ('json-path','JSON Path Tester','jpath','Run a JSONPath-style query like $.store.books[0].title or $.items[*].id on your JSON.',tin('path','Path','$.users[*].name'),'{"users":[{"name":"Ann","age":31},{"name":"Raj","age":28}]}'),
 ('json-to-typescript','JSON to TypeScript','ts','Generate TypeScript interfaces from a JSON sample.',tin('name','Root name','Root'),'{"id":1,"name":"Ann","tags":["a","b"],"address":{"city":"Pune","zip":null}}'),
 ('json-to-sql','JSON to SQL','tosql','Turn a JSON array of objects into CREATE TABLE and INSERT statements.',tin('table','Table name','people'),'[{"id":1,"name":"Ann","active":true},{"id":2,"name":"O\'Neil","active":false}]'),
 ('csv-cleaner','CSV Cleaner','csvclean','Trim cells, drop empty rows and remove duplicate rows from CSV.',ck('trim','Trim cells')+ck('blank','Remove empty rows')+ck('dupes','Remove duplicate rows'),'name, age\n Ann , 31\n\nAnn,31\n Ann , 31'),
]
CA=[('json-diff','JSON Diff','jdiff','Compare two JSON documents and list added, removed and changed values.',[inp('a','JSON A','{"a":1,"b":[1,2],"c":{"d":true}}','area'),inp('b','JSON B','{"a":2,"b":[1,2,3],"c":{"d":true,"e":null}}','area')],[('added','Added'),('removed','Removed'),('changed','Changed'),('diff','Differences')])]
rows=[];meta=[]
for slug,name,kind,desc,ctl,sample in TX:
    path='data/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Paste here" style="min-height:140px;font-family:monospace">%s</textarea>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:160px;font-family:monospace"></textarea>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JSENC.replace('%KIND%',json.dumps(kind)).replace('%LIB%',LIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Data',desc]);meta.append(['tx','data/'+slug,kind])
for slug,name,kind,desc,fields,out in CA:
    path='data/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<style>#res dd{white-space:pre-wrap;font-family:monospace}</style>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',NUMS))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Data',desc]);meta.append(['ca','data/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/data3-pages.json','w'))
print(register(rows),'registered')
