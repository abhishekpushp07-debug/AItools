import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const DL={comma:",",semicolon:";",tab:"\t",pipe:"|"};
function parse(t,d){const rows=[];let i=0;const n=t.length;
 while(i<n){if(t[i]==="\n"){i++;continue}if(t[i]==="\r"){i++;if(t[i]==="\n")i++;continue}
  const row=[];
  for(;;){let f="";
   if(t[i]==="\""){i++;for(;;){if(i>=n)throw new Error("A quoted field is never closed");if(t[i]==="\""){if(t[i+1]==="\""){f+="\"";i+=2;continue}i++;break}f+=t[i++]}
    if(i<n&&t[i]!==d&&t[i]!=="\n"&&t[i]!=="\r")throw new Error("Unexpected text after a closing quote")}
   else{while(i<n&&t[i]!==d&&t[i]!=="\n"&&t[i]!=="\r")f+=t[i++]}
   row.push(f);
   if(i>=n)break;
   if(t[i]===d){i++;continue}
   if(t[i]==="\r"){i++;if(t[i]==="\n")i++}else i++;break}
  rows.push(row)}
 return rows}
const q=(f,d)=>(f.includes(d)||f.includes("\"")||f.includes("\n")||f.includes("\r"))?"\""+f.replace(/"/g,"\"\"")+"\"":f;
const ser=(rows,d)=>rows.map(r=>r.map(x=>q(x,d)).join(d)).join("\n");
function load(v){const t=String(v.csv);if(!t.trim())throw new Error("Paste some CSV");const d=DL[v.delim];if(!d)throw new Error("Unknown delimiter");const rows=parse(t,d);if(!rows.length)throw new Error("Paste some CSV");return{rows,d}}
function col(h,x){const s=String(x).trim();if(/^\d+$/.test(s)){const k=+s;if(k<1||k>h.length)throw new Error("Column "+k+" does not exist");return k-1}const k=h.indexOf(s);if(k<0)throw new Error("No column named \""+s+"\"");return k}
const pad=(rows,w)=>rows.map(r=>r.length<w?r.concat(Array(w-r.length).fill("")):r);
const NUM=/^-?\d+(\.\d+)?$/;
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const CALC={
 valid:wrap(v=>{const {rows}=load(v);const w=rows[0].length;let bad=0;for(let i=1;i<rows.length;i++)if(rows[i].length!==w){bad=i+1;break}return{rows:rows.length-1,columns:w,consistent:bad?"no":"yes",badrow:bad}}),
 sortf:wrap(v=>{const {rows,d}=load(v);const h=rows[0];const c=col(h,v.col);let body=rows.slice(1);const fl=String(v.filter).toLowerCase();if(fl)body=body.filter(r=>(r[c]||"").toLowerCase().includes(fl));
  const key=r=>r[c]||"";const o=v.order;if(o==="asc"||o==="desc"){const sg=o==="asc"?1:-1;
   if(v.mode==="number"){const A=body.filter(r=>NUM.test(key(r).trim())),B=body.filter(r=>!NUM.test(key(r).trim()));A.sort((x,y)=>sg*(parseFloat(key(x))-parseFloat(key(y))));body=A.concat(B)}
   else body=body.slice().sort((x,y)=>key(x)<key(y)?-sg:key(x)>key(y)?sg:0)}
  return{csv:ser([h].concat(body),d),rows:body.length}}),
 split:wrap(v=>{const {rows,d}=load(v);const h=rows[0];const c=col(h,v.col);const sep=String(v.sep);if(!sep)throw new Error("Enter a separator");const P=pad(rows,h.length);
  const parts=P.slice(1).map(r=>r[c].split(sep));const N=Math.max(1,...parts.map(p=>p.length));const names=[];for(let k=1;k<=N;k++)names.push(h[c]+" "+k);
  const out=[P[0].slice(0,c).concat(names,P[0].slice(c+1))];P.slice(1).forEach((r,i)=>{const p=parts[i].concat(Array(N-parts[i].length).fill(""));out.push(r.slice(0,c).concat(p,r.slice(c+1)))});return{csv:ser(out,d),parts:N}}),
 merge:wrap(v=>{const {rows,d}=load(v);const h=rows[0];const P=pad(rows,h.length);const ix=String(v.cols).split(",").map(x=>col(h,x));if(ix.length<2)throw new Error("Choose at least two columns, like 1,3");
  const nm=String(v.name)||"Merged";const drop=v.keep==="no"?new Set(ix):new Set();const out=P.map((r,i)=>r.filter((_,k)=>!drop.has(k)).concat(i===0?nm:ix.map(k=>r[k]).join(String(v.join))));return{csv:ser(out,d),columns:out[0].length}}),
 missing:wrap(v=>{const {rows}=load(v);const h=rows[0];if(rows.length<2)throw new Error("There are no data rows");const P=pad(rows,h.length).slice(1);const cnt=h.map((_,k)=>P.filter(r=>r[k].trim()==="").length);
  return{report:h.map((x,k)=>x+": "+cnt[k]+" empty ("+Math.floor(100*cnt[k]/P.length)+"%)").join("\n"),empty:cnt.reduce((a,b)=>a+b,0),rows:P.length}})
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
DL=[('comma','Comma'),('semicolon','Semicolon'),('tab','Tab'),('pipe','Pipe')]
SAMPLE='name,city,age\nAnn,Paris,31\nBob,"New York, NY",25\nCy,,40'
CA=[
 ('csv-validator','CSV Validator','valid','Check that a CSV parses and that every row has the same number of columns.',[inp('csv','CSV',SAMPLE,'area'),S('delim','Delimiter',DL,'comma')],[('rows','Data rows'),('columns','Columns'),('consistent','All rows same width'),('badrow','First uneven row (0 = none)')],'Data'),
 ('csv-sort-filter','CSV Sort and Filter','sortf','Keep rows where a column contains some text, then sort by that column.',[inp('csv','CSV',SAMPLE,'area'),S('delim','Delimiter',DL,'comma'),inp('col','Column (name or number)','age'),inp('filter','Keep rows containing (optional)',''),S('order','Sort',[('none','Keep order'),('asc','Ascending'),('desc','Descending')],'asc'),S('mode','Compare as',[('text','Text'),('number','Numbers')],'number')],[('csv','Result'),('rows','Rows kept')],'Data'),
 ('csv-split-column','CSV Split Column','split','Split one column into several at a separator, like a full name at the space.',[inp('csv','CSV','name,city\nAnn Lee,Paris\nBob Ray Cox,Rome','area'),S('delim','Delimiter',DL,'comma'),inp('col','Column (name or number)','name'),inp('sep','Separator',' ')],[('csv','Result'),('parts','New columns')],'Data'),
 ('csv-merge-columns','CSV Merge Columns','merge','Join two or more columns into one new column with a joiner.',[inp('csv','CSV','first,last,city\nAnn,Lee,Paris\nBob,Ray,Rome','area'),S('delim','Delimiter',DL,'comma'),inp('cols','Columns (names or numbers, comma separated)','first,last'),inp('join','Joiner',' '),inp('name','New column name','full name'),S('keep','Keep the originals',[('yes','Yes'),('no','No')],'no')],[('csv','Result'),('columns','Columns')],'Data'),
 ('csv-missing-values','CSV Missing Values Report','missing','Count empty cells in every column of a CSV.',[inp('csv','CSV',SAMPLE,'area'),S('delim','Delimiter',DL,'comma')],[('report','Empty cells by column'),('empty','Total empty cells'),('rows','Data rows')],'Data'),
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
json.dump(meta,open('/tmp/pw/util6-pages.json','w'))
print(register(rows),'registered')
