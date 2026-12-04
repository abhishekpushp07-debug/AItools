import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']

RX=[
 ["Email address","[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}"],
 ["URL (http/https)","https?://[^\\s/$.?#].[^\\s]*"],
 ["IPv4 address","\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b"],
 ["ISO date (YYYY-MM-DD)","\\d{4}-\\d{2}-\\d{2}"],
 ["24-hour time (HH:MM)","\\b(?:[01]\\d|2[0-3]):[0-5]\\d\\b"],
 ["Hex color","#(?:[0-9a-fA-F]{3}){1,2}\\b"],
 ["URL slug","\\b[a-z0-9]+(?:-[a-z0-9]+)*\\b"],
 ["Username (3-16 chars)","^[A-Za-z][A-Za-z0-9_]{2,15}$"],
 ["US phone (555) 123-4567","\\(\\d{3}\\) \\d{3}-\\d{4}"],
 ["US ZIP code","\\b\\d{5}(?:-\\d{4})?\\b"],
 ["UUID","[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"],
 ["Semantic version","\\b\\d+\\.\\d+\\.\\d+(?:-[0-9A-Za-z.-]+)?\\b"],
 ["Integer","[+-]?\\b\\d+\\b"],
 ["Decimal number","[+-]?\\d+\\.\\d+"],
 ["HTML tag","</?[a-z][^>]*>"],
 ["Double-quoted string","\"(?:[^\"\\\\]|\\\\.)*\""],
 ["MAC address","\\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\\b"],
 ["Base64 run","\\b(?:[A-Za-z0-9+/]{4})+(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?\\b"],
 ["Hashtag","#[A-Za-z0-9_]+"],
 ["Mention","@[A-Za-z0-9_]+"],
 ["CSS class selector","\\.[A-Za-z][\\w-]*"],
 ["JavaScript identifier","\\b[A-Za-z_$][\\w$]*\\b"],
 ["HTML comment","<!--[\\s\\S]*?-->"],
 ["SQL SELECT ... FROM","\\bSELECT\\b[\\s\\S]*?\\bFROM\\b"],
 ["Strong password (8+, aA1)","(?=\\S*[a-z])(?=\\S*[A-Z])(?=\\S*\\d)\\S{8,}"],
 ["ISO datetime","\\d{4}-\\d{2}-\\d{2}[T ]\\d{2}:\\d{2}(?::\\d{2})?"],
 ["Credit card groups","\\b(?:\\d{4}[- ]?){3}\\d{4}\\b"],
 ["IPv6 (full form)","\\b(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}\\b"],
 ["Latitude","[+-]?(?:[0-8]?\\d(?:\\.\\d+)?|90(?:\\.0+)?)"],
 ["Longitude","[+-]?(?:(?:1[0-7]\\d|[0-9]?\\d)(?:\\.\\d+)?|180(?:\\.0+)?)"],
 ["Unix absolute path","(?:/[\\w.-]+)+/?"],
 ["Windows path","\\b[A-Z]:\\\\(?:[^\\\\/:*?\"<>|\\r\\n]+\\\\?)*"],
 ["Version tag v1.2.3","v\\d+\\.\\d+(?:\\.\\d+)?"],
 ["Pixel value (CSS)","\\b\\d+(?:\\.\\d+)?px\\b"],
 ["YouTube video id","\\b[\\w-]{11}\\b"],
 ["Git commit SHA","\\b[0-9a-f]{7,40}\\b"],
 ["Domain name","\\b(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\\.)+[a-z]{2,}\\b"],
 ["Percent","\\b\\d{1,3}%"],
 ["US dollar amount","\\$\\d{1,3}(?:,\\d{3})*(?:\\.\\d{2})?"],
 ["snake_case word","\\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\\b"],
 ["camelCase word","\\b[a-z]+(?:[A-Z][a-z0-9]*)+\\b"],
 ["Whitespace run","\\s{2,}"],
 ["Blank line","^\\s*$"],
 ["ASCII-only line","^[\\x20-\\x7E]*$"],
 ["JWT token","\\beyJ[\\w-]+\\.[\\w-]+\\.[\\w-]+\\b"],
]

nums=r'''
const E=m=>({error:m});
const RX=%RX%;
function rxFlags(fl,allowG){if(!/^[gims]*$/.test(fl)||new Set(fl).size!==fl.length)return null;
 let s="";if(fl.includes("i"))s+="i";if(fl.includes("m"))s+="m";if(fl.includes("s"))s+="s";return s}
const CALC={
 rxlib(v){const q=String(v.q).trim().toLowerCase();
  const hits=RX.filter(x=>!q||(x[0]+" "+x[1]).toLowerCase().includes(q));
  if(!hits.length)return E("No library pattern matches that");
  return{count:hits.length,list:hits.map(x=>x[0]+": "+x[1]).join("\n")}},
 rxmatch(v){const p=String(v.pattern);if(!p.trim())return E("Enter a pattern");
  const fl=String(v.flags).trim();const core=rxFlags(fl,true);if(core===null)return E("Flags: only g i m s, each at most once");
  let re;try{re=new RegExp(p,core+"g")}catch(e){return E("Invalid regular expression")}
  const t=String(v.text);const out=[];let m,g=0;
  while((m=re.exec(t))!==null){out.push(m);if(!fl.includes("g"))break;if(m[0]==="")re.lastIndex++;if(++g>100000)break}
  if(!out.length)return E("No matches");
  return{count:out.length,matches:out.map(x=>{let s=x.index+": "+x[0];if(x.length>1)s+=" ["+x.slice(1).map(y=>y===undefined?"-":y).join(", ")+"]";return s}).join("\n")}},
 rxsplit(v){const p=String(v.pattern);if(!p.trim())return E("Enter a pattern");
  const fl=String(v.flags).trim();const core=rxFlags(fl,true);if(core===null)return E("Flags: only g i m s, each at most once");
  let re;try{re=new RegExp(p,core)}catch(e){return E("Invalid regular expression")}
  const parts=String(v.text).split(re).map(x=>x===undefined?"":x);
  return{count:parts.length,parts:parts.join("\n")}},
};
function compute(kind,v){return CALC[kind](v)}
'''.replace('%RX%',json.dumps(RX))

QRLIB=open(ROOT+'/util/qr-generator.html').read()
QRLIB=QRLIB[QRLIB.index('const ECC'):QRLIB.index('function toSvg')]
qrnums=r'''
const E=m=>({error:m});
'''+QRLIB+r'''
function wifiPayload(v){const esc=s=>String(s).replace(/([\\;,:"])/g,"\\$1");
 const ssid=String(v.ssid);if(!ssid.trim())return null;
 let p="WIFI:T:"+v.enc+";S:"+esc(ssid)+";";
 const pw=String(v.pass);if(pw)p+="P:"+esc(pw)+";";
 if(v.hidden==="yes")p+="H:true;";
 return p+";"}
function vcardPayload(v){const esc=s=>String(s).replace(/\\/g,"\\\\").replace(/;/g,"\\;").replace(/,/g,"\\,").replace(/\n/g,"\\n");
 const f=String(v.first).trim(),l=String(v.last).trim();
 if(!f&&!l)return null;
 const fn=(f+" "+l).trim();const L=["BEGIN:VCARD","VERSION:3.0","N:"+esc(l)+";"+esc(f)+";;;","FN:"+esc(fn)];
 const tel=String(v.phone).trim(),em=String(v.email).trim();
 if(tel)L.push("TEL;TYPE=CELL:"+esc(tel));
 if(em)L.push("EMAIL:"+esc(em));
 L.push("END:VCARD");return L.join("\r\n")+"\r\n"}
const CALC={
 wifiqr(v){if(v.enc!=="WPA"&&v.enc!=="WEP"&&v.enc!=="nopass")return E("Choose a security type");
  if(v.ecl!=="L"&&v.ecl!=="M"&&v.ecl!=="Q"&&v.ecl!=="H")return E("Choose an error-correction level");
  const p=wifiPayload(v);if(p===null)return E("Enter a network name (SSID)");
  let q;try{q=encode(p,v.ecl)}catch(e){return E(e.message)}
  return{payload:p,version:q.version,size:q.size,modules:q.modules.map(r=>r.map(c=>c?"1":"0").join("")).join("\n")}},
 vcardqr(v){if(v.ecl!=="L"&&v.ecl!=="M"&&v.ecl!=="Q"&&v.ecl!=="H")return E("Choose an error-correction level");
  const p=vcardPayload(v);if(p===null)return E("Enter at least a first or last name");
  let q;try{q=encode(p,v.ecl)}catch(e){return E(e.message)}
  return{payload:p,version:q.version,size:q.size,modules:q.modules.map(r=>r.map(c=>c?"1":"0").join("")).join("\n")}},
};
function compute(kind,v){return CALC[kind](v)}
'''
QRDIV='<div id="qrprev" style="margin-top:12px"></div>'
QRSCRIPT='''<script>
function qrDraw(){const r=window.__calc.compute(window.__calc.kind,window.__calc.vals());const c=document.getElementById("qrprev");
 if(!r||r.error||!r.modules){c.innerHTML="";return}
 const rows=r.modules.split("\\n"),n=rows.length,m=4;let d="";
 for(let y=0;y<n;y++){let x=0;while(x<n){if(rows[y][x]==="1"){let e=x;while(e<n&&rows[y][e]==="1")e++;d+="M"+(x+m)+" "+(y+m)+"h"+(e-x)+"v1h-"+(e-x)+"z";x=e}else x++}}
 const s=n+2*m;c.innerHTML='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+s+" "+s+'" shape-rendering="crispEdges" style="max-width:260px;width:100%"><rect width="'+s+'" height="'+s+'" fill="#fff"/><path d="'+d+'" fill="#111"/></svg>'}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",qrDraw);e.addEventListener("change",qrDraw)});qrDraw();
</script>'''

ECL=[('M','M (15%)'),('L','L (7%)'),('Q','Q (25%)'),('H','H (30%)')]
CA=[
 ('regex-library','Regex Library','rxlib','Search a curated library of forty common regular expressions, from email and URLs to JWTs and semantic versions.',[inp('q','Search','email')],[('count','Patterns'),('list','Library')],'Developer','dev'),
 ('regex-match-extractor','Regex Match Extractor','rxmatch','Run a regular expression over text and list every match with its position and capture groups.',[inp('pattern','Pattern','\\d+'),inp('flags','Flags (g i m s)','g'),inp('text','Text','Order 12 costs $345, order 67 costs $8.','area')],[('count','Matches'),('matches','Matches (index: text [groups])')],'Developer','dev'),
 ('regex-splitter','Regex Splitter','rxsplit','Split text into parts wherever a regular expression matches. Capture groups are kept as their own parts.',[inp('pattern','Pattern',',\\s*'),inp('flags','Flags (g i m s)',''),inp('text','Text','apples, oranges,grapes,  pears','area')],[('count','Parts'),('parts','Parts')],'Developer','dev'),
 ('wifi-qr','WiFi QR Code','wifiqr','Make a QR code that joins a WiFi network when scanned. Stays in your browser; the password is never uploaded.',[inp('ssid','Network name (SSID)','Home Net'),inp('pass','Password','s3cret'),inp('enc','Security','WPA','select',[('WPA','WPA/WPA2/WPA3'),('WEP','WEP'),('nopass','Open (no password)')]),inp('hidden','Hidden network','no','select',[('no','No'),('yes','Yes')]),inp('ecl','Error correction','M','select',ECL)],[('payload','QR payload'),('version','QR version'),('size','Size (modules)')],'Utilities','util'),
 ('vcard-qr','vCard QR Code','vcardqr','Make a QR code that adds a contact when scanned. Everything is generated locally.',[inp('first','First name','Ada'),inp('last','Last name','Lovelace'),inp('phone','Phone','+1 555 0100'),inp('email','Email','ada@example.com'),inp('ecl','Error correction','M','select',ECL)],[('payload','QR payload'),('version','QR version'),('size','Size (modules)')],'Utilities','util'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat,dirn in CA:
    path='%s/%s.html'%(dirn,slug);h=head(name,desc,path,name)
    lib=qrnums if kind in('wifiqr','vcardqr') else nums
    qrdiv=QRDIV if kind in('wifiqr','vcardqr') else ''
    extra=QRSCRIPT if kind in('wifiqr','vcardqr') else ''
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
json.dump(meta,open('/tmp/pw/dev10-pages.json','w'))
print(register(rows),'registered')
