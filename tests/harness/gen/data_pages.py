import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
JSE=open('/tmp/pw/gen/skel_enc.txt').read().replace('.addEventListener("change",run)','.addEventListener("input",run)')
JSC=open('/tmp/pw/gen/skel.txt').read()
exec(JSE.replace('JS=r','JSENC=r',1).replace("\nJS=","\nJSENC=")) if False else None
ns={};exec(JSE,{},ns);JSENC=ns['JS']
ns={};exec(JSC,{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
TXT=r'''
const E=m=>{throw new Error(m)};
function jparse(s){let i=0;const ws=()=>{while(i<s.length&&" \t\n\r".includes(s[i]))i++};
 const err=m=>E(m+" at position "+i);
 function val(d){if(d>512)err("Too deeply nested");ws();const c=s[i];
  if(c==="{"){i++;const p=[];ws();if(s[i]==="}"){i++;return{t:"o",p}}for(;;){ws();if(s[i]!=='"')err("Expected a string key");const k=str();ws();if(s[i]!==":")err("Expected ':'");i++;p.push([k,val(d+1)]);ws();if(s[i]===","){i++;continue}if(s[i]==="}"){i++;return{t:"o",p}}err("Expected ',' or '}'")}}
  if(c==="["){i++;const v=[];ws();if(s[i]==="]"){i++;return{t:"a",v}}for(;;){v.push(val(d+1));ws();if(s[i]===","){i++;continue}if(s[i]==="]"){i++;return{t:"a",v}}err("Expected ',' or ']'")}}
  if(c==='"')return{t:"s",v:str()};
  if(s.startsWith("true",i)){i+=4;return{t:"l",raw:"true"}}if(s.startsWith("false",i)){i+=5;return{t:"l",raw:"false"}}if(s.startsWith("null",i)){i+=4;return{t:"l",raw:"null"}}
  const m=/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(s.slice(i,i+400));if(m&&m[0]){i+=m[0].length;return{t:"n",raw:m[0]}}
  err(i>=s.length?"Unexpected end":"Unexpected character")}
 function str(){const st=i;i++;while(i<s.length){const c=s[i];if(c==='"'){i++;try{return JSON.parse(s.slice(st,i))}catch(e){i=st;err("Bad string")}}if(c==="\\"){i+=2;continue}if(c<" ")err("Control character in string");i++}err("Unterminated string")}
 const r=val(0);ws();if(i<s.length)err("Unexpected extra text");return r}
function jstr(n,ind,lv){lv=lv||0;const nl=ind?"\n"+ind.repeat(lv+1):"",nc=ind?"\n"+ind.repeat(lv):"";
 switch(n.t){case"s":return JSON.stringify(n.v);case"n":case"l":return n.raw;
  case"a":return n.v.length?"["+nl+n.v.map(x=>jstr(x,ind,lv+1)).join(","+nl)+nc+"]":"[]";
  default:return n.p.length?"{"+nl+n.p.map(([k,v])=>JSON.stringify(k)+(ind?": ":":")+jstr(v,ind,lv+1)).join(","+nl)+nc+"}":"{}"}}
const IND=o=>({"2":"  ","4":"    ",tab:"\t"}[o.indent||"2"]);
function sortk(n){if(n.t==="o")return{t:"o",p:n.p.map(([k,v])=>[k,sortk(v)]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)};if(n.t==="a")return{t:"a",v:n.v.map(sortk)};return n}
function flat(n,pre,out){const add=(k,v)=>{const p=pre===""?k:pre+"."+k;if((v.t==="o"&&v.p.length)||(v.t==="a"&&v.v.length))flat(v,p,out);else out.push([p,v])};
 if(n.t==="o")n.p.forEach(([k,v])=>add(k,v));else n.v.forEach((v,i)=>add(String(i),v))}
function unflat(n){if(n.t!=="o")E("Input must be a JSON object of flat keys");const root={k:null,c:new Map()};
 for(const [key,val] of n.p){const seg=key.split(".");let cur=root;for(let j=0;j<seg.length;j++){const s=seg[j];if(cur.leaf)E("Key conflict at "+key);let nx=cur.c.get(s);if(j===seg.length-1){if(nx)E("Key conflict at "+key);cur.c.set(s,{leaf:val})}else{if(!nx){nx={c:new Map()};cur.c.set(s,nx)}cur=nx}}}
 const build=nd=>{if(nd.leaf)return nd.leaf;const ks=[...nd.c.keys()];if(ks.length&&ks.every(k=>/^(0|[1-9]\d*)$/.test(k))){const idx=ks.map(Number).sort((a,b)=>a-b);idx.forEach((v,i)=>{if(v!==i)E("Array index gap")});return{t:"a",v:idx.map(i=>build(nd.c.get(String(i))))}}return{t:"o",p:ks.map(k=>[k,build(nd.c.get(k))])}};return build(root)}
const DL={comma:",",semicolon:";",tab:"\t",pipe:"|"};
function csvParse(s,d){const rows=[];let row=[],f="",st=0;/*0 start rec,1 start field,2 in field,3 quoted,4 quote in quoted*/
 const endField=()=>{row.push(f);f=""},endRec=()=>{rows.push(row);row=[];f=""};
 for(let i=0;i<s.length;i++){const c=s[i];
  if(st===0){if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;continue}st=1}
  if(st===1){if(c===d){endField();continue}if(c==='"'){st=3;continue}if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;endField();endRec();st=0;continue}f+=c;st=2;continue}
  if(st===2){if(c===d){endField();st=1;continue}if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;endField();endRec();st=0;continue}f+=c;continue}
  if(st===3){if(c==='"'){st=4;continue}f+=c;continue}
  if(st===4){if(c==='"'){f+='"';st=3;continue}if(c===d){endField();st=1;continue}if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;endField();endRec();st=0;continue}f+=c;st=2;continue}}
 if(st===3)E("Unterminated quoted field");if(st!==0){endField();endRec()}return rows}
function csvWrite(rows,d){return rows.map(r=>r.map(x=>(x.includes(d)||x.includes('"')||x.includes("\n")||x.includes("\r"))?'"'+x.replace(/"/g,'""')+'"':x).join(d)).join("\n")}
const ident=x=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(x)?x:'"'+x.replace(/"/g,'""')+'"';
const FN={
 jmin:t=>jstr(jparse(t),""),
 jfmt:(t,o)=>jstr(jparse(t),IND(o)),
 jvalid:t=>{try{jparse(t);return"Valid JSON"}catch(e){return"Invalid JSON: "+e.message}},
 jsort:(t,o)=>jstr(sortk(jparse(t)),IND(o)),
 jflat:(t,o)=>{const n=jparse(t);if(n.t!=="o"&&n.t!=="a")E("Input must be a JSON object or array");const out=[];flat(n,"",out);return jstr({t:"o",p:out},IND(o))},
 junflat:(t,o)=>jstr(unflat(jparse(t)),IND(o)),
 jesc:t=>JSON.stringify(t).slice(1,-1),
 junesc:t=>{try{return JSON.parse('"'+t+'"')}catch(e){E("Not a valid escaped JSON string")}},
 csv2json:(t,o)=>{const r=csvParse(t,DL[o.delim||"comma"]);if(!r.length)E("Enter CSV with a header row");const h=r[0];return jstr({t:"a",v:r.slice(1).map(x=>({t:"o",p:h.map((k,i)=>[k,{t:"s",v:i<x.length?x[i]:""}])}))},"  ")},
 json2csv:(t,o)=>{let n=jparse(t);if(n.t==="o")n={t:"a",v:[n]};if(n.t!=="a"||n.v.some(x=>x.t!=="o"))E("Input must be an array of objects");const keys=[];const seen=new Set();n.v.forEach(x=>x.p.forEach(([k])=>{if(!seen.has(k)){seen.add(k);keys.push(k)}}));if(!keys.length)E("No keys found");
  const cell=v=>v===undefined?"":v.t==="s"?v.v:v.t==="n"?v.raw:v.t==="l"?(v.raw==="null"?"":v.raw):jstr(v,"");
  return csvWrite([keys].concat(n.v.map(x=>{const m=new Map(x.p);return keys.map(k=>cell(m.get(k)))})),DL[o.delim||"comma"])},
 tsv2csv:t=>csvWrite(csvParse(t,"\t"),","),
 csv2tsv:t=>csvWrite(csvParse(t,","),"\t"),
 csvdelim:(t,o)=>csvWrite(csvParse(t,DL[o.from||"semicolon"]),DL[o.to||"comma"]),
 csvdup:(t,o)=>{const d=DL[o.delim||"comma"];const seen=new Set(),out=[];for(const r of csvParse(t,d)){const k=JSON.stringify(r);if(!seen.has(k)){seen.add(k);out.push(r)}}return csvWrite(out,d)},
 csv2sql:(t,o)=>{const r=csvParse(t,DL[o.delim||"comma"]);if(r.length<2)E("Need a header row and at least one data row");const tb=ident((o.table||"").trim()||"my_table");const h=r[0].map(ident).join(", ");
  return r.slice(1).map(x=>"INSERT INTO "+tb+" ("+h+") VALUES ("+r[0].map((_,i)=>{const v=i<x.length?x[i]:"";return v===""?"NULL":/^-?\d+(\.\d+)?$/.test(v)?v:"'"+v.replace(/'/g,"''")+"'"}).join(", ")+");").join("\n")}
};
function convert(t,o){return FN[KIND](t,o||{})}
'''
nums=r'''
const num=s=>{s=String(s).trim();if(s==="")return NaN;const n=Number(s);return Number.isFinite(n)?n:NaN};
const E=m=>({error:m});
const fm=x=>String(Number(x.toPrecision(12)));
function list(s){const p=String(s).split(/[\s,;]+/).filter(Boolean);if(!p.length)return null;const a=p.map(num);return a.some(isNaN)?null:a}
function desc(a){const n=a.length;let sum=0;for(const x of a)sum+=x;const mean=sum/n;let ss=0;for(const x of a)ss+=(x-mean)*(x-mean);const s=[...a].sort((x,y)=>x-y),h=n>>1;return{n,sum,mean,ss,s,median:n%2?s[h]:(s[h-1]+s[h])/2}}
const CALC={
 stats(v){const a=list(v.list);if(!a)return E("Enter numbers separated by commas, spaces or new lines");const d=desc(a);const cnt=new Map();a.forEach(x=>cnt.set(x,(cnt.get(x)||0)+1));const mx=Math.max(...cnt.values());const modes=mx===1?"none":[...cnt].filter(e=>e[1]===mx).map(e=>e[0]).sort((x,y)=>x-y).map(fm).join(", ");
  return{count:d.n,sum:d.sum,mean:d.mean,median:d.median,mode:modes,min:d.s[0],max:d.s[d.n-1],range:d.s[d.n-1]-d.s[0],varp:d.ss/d.n,sdp:Math.sqrt(d.ss/d.n),vars:d.n>1?d.ss/(d.n-1):null,sds:d.n>1?Math.sqrt(d.ss/(d.n-1)):null}},
 sd(v){const a=list(v.list);if(!a)return E("Enter numbers separated by commas, spaces or new lines");const d=desc(a);return{count:d.n,mean:d.mean,varp:d.ss/d.n,sdp:Math.sqrt(d.ss/d.n),vars:d.n>1?d.ss/(d.n-1):null,sds:d.n>1?Math.sqrt(d.ss/(d.n-1)):null}},
 pct(v){const a=list(v.list),p=num(v.p);if(!a||isNaN(p)||p<0||p>100)return E("Enter numbers and a percentile from 0 to 100");const s=a.sort((x,y)=>x-y);const rank=(s.length-1)*p/100,lo=Math.floor(rank),hi=Math.ceil(rank);return{value:s[lo]+(s[hi]-s[lo])*(rank-lo),rank:rank+1}},
 margin(v){const c=num(v.cost),r=num(v.rev);if(isNaN(c)||isNaN(r))return E("Enter cost and revenue");const p=r-c;return{profit:p,margin:r===0?null:p/r*100,markup:c===0?null:p/c*100}},
 markup(v){const c=num(v.cost),m=num(v.pct);if(isNaN(c)||isNaN(m))return E("Enter cost and markup %");const price=c*(1+m/100),p=price-c;return{price,profit:p,margin:price===0?null:p/price*100}},
 breakeven(v){const f=num(v.fixed),p=num(v.price),c=num(v.vc);if(isNaN(f)||isNaN(p)||isNaN(c))return E("Enter fixed costs, price and variable cost");const cm=p-c;if(!(cm>0))return E("Price must be above variable cost per unit");const u=Math.ceil(f/cm-1e-9);return{units:u,revenue:u*p,cm}},
 commission(v){const s=num(v.sales),r=num(v.rate);if(isNaN(s)||isNaN(r))return E("Enter sales and rate");const c=s*r/100;return{commission:c,net:s-c}},
 roas(v){const r=num(v.rev),s=num(v.spend);if(isNaN(r)||!(s>0))return E("Enter revenue and ad spend above 0");return{roas:r/s,roi:(r-s)/s*100}},
 convrate(v){const c=num(v.conv),n=num(v.visitors);if(isNaN(c)||!(n>0))return E("Enter conversions and visitors above 0");return{rate:c/n*100,per:c===0?null:n/c}},
 ctr(v){const c=num(v.clicks),n=num(v.impr);if(isNaN(c)||!(n>0))return E("Enter clicks and impressions above 0");return{ctr:c/n*100}},
 cpm(v){const c=num(v.cost),n=num(v.impr);if(isNaN(c)||!(n>0))return E("Enter cost and impressions above 0");return{cpm:c/n*1000}},
 cpc(v){const c=num(v.cost),n=num(v.clicks);if(isNaN(c)||!(n>0))return E("Enter cost and clicks above 0");return{cpc:c/n}},
 revenue(v){const u=num(v.units),p=num(v.price),d=num(v.disc);if(isNaN(u)||isNaN(p)||isNaN(d))return E("Enter units, price and discount");const g=u*p;return{gross:g,disc:g*d/100,revenue:g-g*d/100}},
 vat(v){const a=num(v.amount),r=num(v.rate);if(isNaN(a)||isNaN(r)||r<=-100)return E("Enter an amount and a VAT rate");if(v.mode==="remove"){const net=a/(1+r/100);return{net,vat:a-net,gross:a}}const vat=a*r/100;return{net:a,vat,gross:a+vat}},
};
function compute(kind,v){return CALC[kind](v)}
'''
DIRSEL=lambda n,l,opts,d=None:'<label>%s <select class="opt" name="%s">%s</select></label>'%(l,n,''.join('<option value="%s"%s>%s</option>'%(v,' selected' if v==d else '',t) for v,t in opts))
IND=DIRSEL('indent','Indent',[('2','2 spaces'),('4','4 spaces'),('tab','Tab')])
DEL=lambda n='delim',l='Delimiter',d='comma':DIRSEL(n,l,[('comma','Comma'),('semicolon','Semicolon'),('tab','Tab'),('pipe','Pipe')],d)
SJ='{"name":"Abhishek","skills":["js","python"],"address":{"city":"Delhi","pin":110001},"active":true,"score":9.5}'
SC='name,city,age\nAsha,Delhi,31\n"Rao, Vik","New ""Delhi""",28\nMei,,40'
TX=[ # slug,name,kind,desc,ctl,sample,cat
 ('json-minifier','JSON Minifier','jmin','Remove all extra whitespace from JSON.','',SJ,'Data'),
 ('json-formatter','JSON Formatter','jfmt','Pretty-print JSON with 2 spaces, 4 spaces or tabs. Key order and number text are kept exactly.',IND,SJ,'Data'),
 ('json-validator','JSON Validator','jvalid','Check if text is valid JSON and see where it breaks.','',SJ,'Data'),
 ('json-sort-keys','JSON Key Sorter','jsort','Sort the keys of every object in a JSON document.',IND,SJ,'Data'),
 ('json-flatten','JSON Flattener','jflat','Flatten nested JSON into dotted paths like a.b.0.',IND,SJ,'Data'),
 ('json-unflatten','JSON Unflattener','junflat','Turn dotted-path JSON back into nested JSON.',IND,'{"a.b":1,"a.c.0":"x","a.c.1":"y","d":true}','Data'),
 ('json-escape','JSON String Escape','jesc','Escape text so it can sit inside a JSON string.','','Line 1\n"quoted" \\ path\tTab','Data'),
 ('json-unescape','JSON String Unescape','junesc','Turn an escaped JSON string back into plain text.','','Line 1\\n\\"quoted\\" \\\\ path\\tTab','Data'),
 ('csv-to-json','CSV to JSON','csv2json','Convert CSV with a header row into a JSON array of objects.',DEL(),SC,'Data'),
 ('json-to-csv','JSON to CSV','json2csv','Convert a JSON array of objects into CSV.',DEL(),'[{"name":"Asha","age":31},{"name":"Rao, Vik","city":"Delhi"}]','Data'),
 ('tsv-to-csv','TSV to CSV','tsv2csv','Convert tab-separated values into comma-separated values.','','name\tcity\nAsha\tDelhi','Data'),
 ('csv-to-tsv','CSV to TSV','csv2tsv','Convert comma-separated values into tab-separated values.','',SC,'Data'),
 ('csv-delimiter-converter','CSV Delimiter Converter','csvdelim','Change the delimiter of a CSV file.',DEL('from','From','semicolon')+DEL('to','To','comma'),'name;city\nAsha;Delhi','Data'),
 ('csv-duplicates','CSV Duplicate Row Remover','csvdup','Remove repeated rows from CSV and keep the first of each.',DEL(),'a,b\n1,2\n1,2\n3,4','Data'),
 ('csv-to-sql','CSV to SQL Inserts','csv2sql','Turn CSV rows into SQL INSERT statements.',DEL()+'<label>Table <input class="opt" name="table" value="people"></label>',SC,'Data'),
]
def f(n,l,d):return inp(n,l,d)
CA=[
 ('statistics-calculator','Statistics Calculator','stats','Mean, median, mode, range, variance and standard deviation of a list.',[inp('list','Numbers','4, 8, 15, 16, 23, 42, 8','area')],[('count','Count'),('sum','Sum'),('mean','Mean'),('median','Median'),('mode','Mode'),('min','Min'),('max','Max'),('range','Range'),('varp','Population variance'),('sdp','Population std dev'),('vars','Sample variance'),('sds','Sample std dev')],'Data'),
 ('standard-deviation','Standard Deviation Calculator','sd','Population and sample standard deviation and variance.',[inp('list','Numbers','4, 8, 15, 16, 23, 42','area')],[('count','Count'),('mean','Mean'),('varp','Population variance'),('sdp','Population std dev'),('vars','Sample variance'),('sds','Sample std dev')],'Data'),
 ('percentile-calculator','Percentile Calculator','pct','Find any percentile of a list (linear interpolation).',[inp('list','Numbers','4, 8, 15, 16, 23, 42','area'),inp('p','Percentile (0-100)','90')],[('value','Value'),('rank','Rank')],'Data'),
 ('profit-margin','Profit Margin Calculator','margin','Profit, margin % and markup % from cost and revenue.',[inp('cost','Cost','650'),inp('rev','Revenue','1000')],[('profit','Profit'),('margin','Margin (%)'),('markup','Markup (%)')],'Business'),
 ('markup-calculator','Markup Calculator','markup','Selling price and margin from cost and markup %.',[inp('cost','Cost','650'),inp('pct','Markup %','40')],[('price','Selling price'),('profit','Profit'),('margin','Margin (%)')],'Business'),
 ('break-even-calculator','Break-Even Calculator','breakeven','Units and revenue needed to cover fixed costs.',[inp('fixed','Fixed costs','50000'),inp('price','Price per unit','250'),inp('vc','Variable cost per unit','150')],[('units','Break-even units'),('revenue','Break-even revenue'),('cm','Contribution per unit')],'Business'),
 ('commission-calculator','Commission Calculator','commission','Commission and net amount from sales and rate.',[inp('sales','Sales','120000'),inp('rate','Rate %','7.5')],[('commission','Commission'),('net','Net after commission')],'Business'),
 ('roas-calculator','ROAS Calculator','roas','Return on ad spend and ROI.',[inp('rev','Revenue from ads','90000'),inp('spend','Ad spend','25000')],[('roas','ROAS (x)'),('roi','ROI (%)')],'Business'),
 ('conversion-rate','Conversion Rate Calculator','convrate','Conversion rate from conversions and visitors.',[inp('conv','Conversions','45'),inp('visitors','Visitors','1800')],[('rate','Conversion rate (%)'),('per','Visitors per conversion')],'Business'),
 ('ctr-calculator','CTR Calculator','ctr','Click-through rate from clicks and impressions.',[inp('clicks','Clicks','320'),inp('impr','Impressions','25000')],[('ctr','CTR (%)')],'Business'),
 ('cpm-calculator','CPM Calculator','cpm','Cost per thousand impressions.',[inp('cost','Cost','5000'),inp('impr','Impressions','250000')],[('cpm','CPM')],'Business'),
 ('cpc-calculator','CPC Calculator','cpc','Cost per click.',[inp('cost','Cost','5000'),inp('clicks','Clicks','1250')],[('cpc','CPC')],'Business'),
 ('revenue-calculator','Revenue Calculator','revenue','Revenue from units, price and discount.',[inp('units','Units','240'),inp('price','Price','499'),inp('disc','Discount %','5')],[('gross','Gross'),('disc','Discount'),('revenue','Revenue')],'Business'),
 ('vat-calculator','VAT Calculator','vat','Add VAT to a net price or remove it from a gross price.',[inp('amount','Amount','1000'),inp('rate','VAT rate %','18'),inp('mode','Mode','add','select',[('add','Add VAT'),('remove','Remove VAT')])],[('net','Net'),('vat','VAT'),('gross','Gross')],'Business'),
]
rows=[];meta=[]
D={'Data':'data','Business':'business'}
for slug,name,kind,desc,ctl,sample,cat in TX:
    path='data/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Paste here" style="min-height:140px">%s</textarea>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:140px"></textarea>
<footer class="mu"><p>Related: <a href="csv-studio.html">CSV Studio</a> &middot; <a href="../dev/json-studio.html">JSON Studio</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JSENC.replace('%KIND%',json.dumps(kind)).replace('%LIB%',TXT))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['tx','data/'+slug,kind])
for slug,name,kind,desc,fields,out,cat in CA:
    d=D[cat];path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../util/unit-converter.html">Unit Converter</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',d+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/data-pages.json','w'))
print(register(rows),'registered')
