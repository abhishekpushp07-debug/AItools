import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']

nums=r'''
const E=m=>({error:m});
const D={"first": ["Aarav", "Priya", "Liam", "Emma", "Noah", "Olivia", "Mateo", "Sofia", "Yuki", "Chen", "Amara", "Omar", "Hana", "Lucas", "Mia", "Ravi", "Zoe", "Kai", "Nora", "Ivan"], "last": ["Sharma", "Patel", "Smith", "Garcia", "Kim", "Nguyen", "Silva", "Mueller", "Rossi", "Khan", "Ivanov", "Tanaka", "Lopez", "Brown", "Singh", "Cohen", "Ali", "Costa", "Novak", "Park"], "city": ["Mumbai", "Delhi", "London", "New York", "Paris", "Berlin", "Tokyo", "Sydney", "Toronto", "Sao Paulo", "Cairo", "Washington, DC"], "dom": ["example.com", "mail.test", "demo.org", "sample.net", "test.dev", "inbox.example"]};
const KNOWN=["id","first","last","name","email","age","city","date","bool","uuid","price"];
function mb(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function mock(v,fmtOverride){
 const seedS=String(v.seed).trim(),rowsS=String(v.rows).trim();
 if(!/^\d+$/.test(seedS)||Number(seedS)>4294967295)return E("Seed must be a whole number from 0 to 4294967295");
 if(!/^\d+$/.test(rowsS)||Number(rowsS)<1||Number(rowsS)>1000)return E("Rows must be a whole number from 1 to 1000");
 const fs=String(v.fields).split(",").map(x=>x.trim().toLowerCase()).filter(x=>x);
 if(!fs.length||fs.length>12)return E("List 1 to 12 fields");
 for(const f of fs)if(!KNOWN.includes(f))return E("Unknown field: "+f+". Use: "+KNOWN.join(", "));
 const fmt=fmtOverride||v.format;if(!["csv","json","ndjson"].includes(fmt))return E("Choose a format");
 const r=mb(Number(seedS)),n=Number(rowsS);
 const ri=(a,b)=>a+Math.floor(r()*(b-a+1));const pick=L=>L[ri(0,L.length-1)];
 const gen={id:i=>i+1,first:()=>pick(D.first),last:()=>pick(D.last),name:()=>{const a=pick(D.first);return a+" "+pick(D.last)},
  email:()=>{const a=pick(D.first).toLowerCase(),b=pick(D.last).toLowerCase(),c=ri(1,99);return a+"."+b+c+"@"+pick(D.dom)},
  age:()=>ri(18,80),city:()=>pick(D.city),date:()=>new Date(Date.UTC(2020,0,1+ri(0,2556))).toISOString().slice(0,10),bool:()=>r()<0.5,
  uuid:()=>{const h="0123456789abcdef";let s="";for(let i=0;i<32;i++){let d=ri(0,15);if(i===12)d=4;if(i===16)d=(d&3)|8;s+=h[d]}return s.slice(0,8)+"-"+s.slice(8,12)+"-"+s.slice(12,16)+"-"+s.slice(16,20)+"-"+s.slice(20)},
  price:()=>{const c=ri(100,99999);return Math.floor(c/100)+"."+String(c%100).padStart(2,"0")}};
 const rows=[];for(let i=0;i<n;i++){const o={};for(const f of fs)o[f]=gen[f](i);rows.push(o)}
 let out;
 if(fmt==="json")out=JSON.stringify(rows,null,2);
 else if(fmt==="ndjson")out=rows.map(o=>JSON.stringify(o)).join("\n");
 else{const q=x=>{const s=String(x);return /[",\n\r]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s};out=[fs.join(",")].concat(rows.map(o=>fs.map(f=>q(o[f])).join(","))).join("\n")}
 return{out:out,count:n,fields:fs.length};
}
function compute(kind,v){if(kind==="mockcsv")return mock(v,"csv");if(kind==="mockjson")return mock(v,"json");return mock(v)}
'''
PREV=''

FLD=inp('fields','Fields (comma separated)','id,name,email,age,city,date,bool,uuid,price')
BASE=[inp('seed','Seed (same seed, same data)','42'),inp('rows','Rows (1-1000)','10'),FLD]
OUT=[('count','Rows'),('fields','Fields'),('out','Output')]
CA=[
 ('mock-csv','Mock CSV Generator','mockcsv','Generate repeatable fake CSV data with names, emails, dates and more.',BASE,OUT,'Data','data'),
 ('mock-json','Mock JSON Generator','mockjson','Generate repeatable fake JSON data with names, emails, dates and more.',BASE,OUT,'Data','data'),
 ('mock-data-generator','Mock Data Generator','mockdata','Generate repeatable fake data as CSV, JSON or NDJSON. The same seed always gives the same rows.',BASE+[inp('format','Format','csv','select',[('csv','CSV'),('json','JSON'),('ndjson','NDJSON')])],OUT,'Data','data'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat,dirn in CA:
    path='%s/%s.html'%(dirn,slug);h=head(name,desc,path,name)
    lib=nums
    qrdiv=''
    extra=PREV
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
%s
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script>%s</body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),qrdiv,JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',lib),extra)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',dirn+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev13-pages.json','w'))
print(register(rows),'registered')
