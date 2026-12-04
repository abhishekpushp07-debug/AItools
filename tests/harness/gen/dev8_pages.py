import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
function parseCSV(t){t=t.replace(/\r\n?/g,"\n");const n=t.length;const rows=[];let row=[],i=0;
 while(i<n){if(row.length===0&&t[i]==="\n"){i++;continue}
  let f="";if(t[i]==='"'){i++;for(;;){if(i>=n)return null;if(t[i]==='"'){if(t[i+1]==='"'){f+='"';i+=2;continue}i++;break}f+=t[i++]}if(i<n&&t[i]!==","&&t[i]!=="\n")return null}
  else{while(i<n&&t[i]!==","&&t[i]!=="\n")f+=t[i++]}
  row.push(f);if(i>=n){rows.push(row);row=[];break}
  if(t[i]===","){i++;if(i>=n){row.push("");rows.push(row);row=[];break}continue}
  i++;rows.push(row);row=[]}
 return rows}
const qid=(x,d)=>d==="mysql"?"`"+x.replace(/`/g,"``")+"`":'"'+x.replace(/"/g,'""')+'"';
function lit(v,d,nul){if(v===""&&nul==="yes")return "NULL";if(/^-?(0|[1-9][0-9]*)(\.[0-9]+)?$/.test(v))return v;if(d==="mysql")v=v.replace(/\\/g,"\\\\");return "'"+v.replace(/'/g,"''")+"'"}
const uniqPush=(a,x)=>{if(!a.includes(x))a.push(x)};
function infer(v){if(v===null)return{k:"null"};if(typeof v==="boolean")return{k:"boolean"};if(typeof v==="string")return{k:"string"};if(typeof v==="number")return{k:Number.isInteger(v)?"integer":"number"};
 if(Array.isArray(v)){const all=[];for(const x of v)all.push(...[infer(x)]);return{k:"array",items:mergeSet(all.map(x=>[x]))}}
 const props={};for(const key of Object.keys(v))props[key]=[infer(v[key])];return{k:"object",props,req:Object.keys(v)}}
function mergeSet(sets){const flat=[];for(const s of sets)for(const x of s)flat.push(x);const out=[];let obj=null,arr=null;
 for(const x of flat){if(x.k==="object"){if(!obj){obj={k:"object",props:{},req:[],_n:0,_cnt:{}};out.push(obj)}
   obj._n++;for(const key of Object.keys(x.props)){(obj._cnt[key]=(obj._cnt[key]||0)+(x.req.includes(key)?1:0));obj.props[key]=(obj.props[key]||[]).concat(x.props[key])}}
  else if(x.k==="array"){if(!arr){arr={k:"array",lists:[]};out.push(arr)}arr.lists.push(x.items)}
  else if(!out.some(o=>o.k===x.k))out.push({k:x.k})}
 for(const o of out){if(o.k==="object"){const p={};for(const key of Object.keys(o.props))p[key]=mergeSet(o.props[key].map(s=>[s]));o.req=Object.keys(o._cnt).filter(key=>o._cnt[key]===o._n);o.props=p;delete o._n;delete o._cnt}
  else if(o.k==="array"){o.items=mergeSet(o.lists);delete o.lists}}
 if(out.some(o=>o.k==="number"))return out.filter(o=>o.k!=="integer");return out}
const cmpk=(a,b)=>a<b?-1:a>b?1:0;
function rset(s,ind,req){if(s.length===0)return "{}";if(s.length===1)return rnode(s[0],ind,req);const p=" ".repeat(ind+2);return "{\n"+p+'"anyOf": [\n'+s.map(x=>" ".repeat(ind+4)+rnode(x,ind+4,req)).join(",\n")+"\n"+p+"]\n"+" ".repeat(ind)+"}"}
function rnode(o,ind,req){const p=" ".repeat(ind+2);if(o.k==="array")return "{\n"+p+'"type": "array",\n'+p+'"items": '+rset(o.items,ind+2,req)+"\n"+" ".repeat(ind)+"}";
 if(o.k!=="object")return "{\n"+p+'"type": "'+o.k+'"\n'+" ".repeat(ind)+"}";
 const keys=Object.keys(o.props).sort(cmpk);let s="{\n"+p+'"type": "object",\n'+p+'"properties": ';
 if(!keys.length)s+="{}";else s+="{\n"+keys.map(k=>" ".repeat(ind+4)+JSON.stringify(k)+": "+rset(o.props[k],ind+4,req)).join(",\n")+"\n"+p+"}";
 const rq=o.req.slice().sort(cmpk);if(req==="yes"&&rq.length)s+=",\n"+p+'"required": [\n'+rq.map(k=>" ".repeat(ind+4)+JSON.stringify(k)).join(",\n")+"\n"+p+"]";
 return s+"\n"+" ".repeat(ind)+"}"}
const CALC={
 sqlins(v){const rows=parseCSV(String(v.csv));if(rows===null)return E("The CSV has an unterminated or misplaced quote");if(rows.length<2)return E("Add a header row and at least one data row");const tb=String(v.table).trim();if(!tb)return E("Enter a table name");
  const d=String(v.dialect);if(!["standard","mysql","postgres"].includes(d))return E("Choose a dialect");const hd=rows[0].map(x=>x.trim());if(hd.some(x=>x===""))return E("Every column needs a header name");if(new Set(hd).size!==hd.length)return E("Header names must be different");
  for(let i=1;i<rows.length;i++)if(rows[i].length!==hd.length)return E("Row "+(i+1)+" has "+rows[i].length+" values, expected "+hd.length);
  const head="INSERT INTO "+qid(tb,d)+" ("+hd.map(x=>qid(x,d)).join(", ")+") VALUES";const vals=rows.slice(1).map(r=>"("+r.map(x=>lit(x,d,String(v.nulls))).join(", ")+")");
  const sql=v.batch==="single"?head+"\n  "+vals.join(",\n  ")+";":vals.map(x=>head+" "+x+";").join("\n");return{sql,rows:vals.length}},
 jschema(v){const t=String(v.json);if(!t.trim())return E("Paste some JSON");let j;try{j=JSON.parse(t)}catch(e){return E("That is not valid JSON")}const n=infer(j);const r=String(v.req)==="no"?"no":"yes";
  const s=mergeSet([[n]]);const body=rset(s,0,r);const lines=body.split("\n");lines.splice(1,0,'  "$schema": "http://json-schema.org/draft-07/schema#",');return{schema:lines.join("\n")}},
 xmlv(v){const t=String(v.xml);if(!t.trim())return E("Paste some XML");const d=new DOMParser().parseFromString(t,"application/xml");const pe=d.getElementsByTagName("parsererror");
  if(pe.length)return{valid:"no",root:null,elements:null,depth:null,problem:(pe[0].textContent||"").trim().split("\n")[0].slice(0,200)};
  let mx=0;const walk=(e,l)=>{mx=Math.max(mx,l);for(const c of e.children)walk(c,l+1)};walk(d.documentElement,1);
  return{valid:"yes",root:d.documentElement.nodeName,elements:d.getElementsByTagName("*").length,depth:mx,problem:null}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
YN=[('yes','Yes'),('no','No')]
CA=[
 ('sql-insert-generator','SQL INSERT Generator','sqlins','Turn CSV rows into SQL INSERT statements. Numbers stay unquoted, text is quoted and escaped.',[inp('csv','CSV (first row = column names)','id,name,note\n1,Ada,"likes, commas"\n2,O\'Neil,\n','area'),inp('table','Table name','people'),S('dialect','Dialect',[('standard','Standard SQL'),('mysql','MySQL'),('postgres','PostgreSQL')],'standard'),S('batch','Statements',[('single','One multi-row INSERT'),('each','One INSERT per row')],'single'),S('nulls','Empty values',[('yes','Write NULL'),('no','Write empty text')],'yes')],[('sql','SQL'),('rows','Rows')],'Data'),
 ('json-schema-generator','JSON Schema Generator','jschema','Make a draft-07 JSON Schema from sample JSON. Array items with different shapes are merged.',[inp('json','Sample JSON','{"id":1,"name":"Ada","tags":["a","b"],"address":{"city":"X","zip":null}}','area'),S('req','Mark keys as required',YN,'yes')],[('schema','JSON Schema')],'Developer'),
 ('xml-validator','XML Validator','xmlv','Check that XML is well-formed and see the root element, element count and nesting depth.',[inp('xml','XML','<?xml version="1.0"?>\n<root>\n  <item id="1">A</item>\n  <item id="2"/>\n</root>','area')],[('valid','Well-formed'),('root','Root element'),('elements','Elements'),("depth","Depth"),("problem","Problem")],'Developer'),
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
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev8-pages.json','w'))
print(register(rows),'registered')
