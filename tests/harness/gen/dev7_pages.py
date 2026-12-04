import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const ASCN=["NUL","SOH","STX","ETX","EOT","ENQ","ACK","BEL","BS","HT","LF","VT","FF","CR","SO","SI","DLE","DC1","DC2","DC3","DC4","NAK","SYN","ETB","CAN","EM","SUB","ESC","FS","GS","RS","US"];
const wint=(s,lo,hi)=>{s=String(s).trim();if(!/^\d{1,9}$/.test(s))return null;const n=Number(s);return n>=lo&&n<=hi?n:null};
function mdslug(t){return t.replace(/[A-Z]/g,c=>String.fromCharCode(c.charCodeAt(0)+32)).replace(/[^a-z0-9 _-]/g,"").replace(/ /g,"-")}
const MD=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],DN=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
function cfield(s,lo,hi,isDow){const set=new Set();for(const it of s.split(",")){const m=it.match(/^(\*|\d+(?:-\d+)?)(?:\/(\d+))?$/);if(!m)return null;let a,b;const step=m[2]===undefined?1:Number(m[2]);if(step<1)return null;
  if(m[1]==="*"){a=lo;b=hi}else if(m[1].includes("-")){const q=m[1].split("-");a=Number(q[0]);b=Number(q[1])}else{a=Number(m[1]);b=m[2]===undefined?a:hi}
  if(a<lo||b>hi||a>b)return null;for(let x=a;x<=b;x+=step)set.add(isDow&&x===7?0:x)}
 return set}
const p2=n=>String(n).padStart(2,"0");
const CALC={
 ascii(v){const a=wint(v.from,0,127),b=wint(v.to,0,127);if(a===null||b===null)return E("Enter whole numbers from 0 to 127");if(a>b)return E("From must not be larger than To");const L=[];
  for(let c=a;c<=b;c++){const ch=c<32?ASCN[c]:c===32?"SP":c===127?"DEL":String.fromCharCode(c);L.push(String(c).padStart(3," ")+"  "+c.toString(16).toUpperCase().padStart(2,"0")+"  "+c.toString(8).padStart(3,"0")+"  "+c.toString(2).padStart(8,"0")+"  "+ch)}
  return{table:L.join("\n"),count:b-a+1}},
 golden(v){const s=String(v.value).trim();if(!/^\d+(\.\d+)?$/.test(s))return E("Enter a positive number");const x=Number(s);if(!(x>0)||x>1e12)return E("Enter a number above 0 and up to 1e12");const f=(1+Math.sqrt(5))/2;let lg,sh,wh;
  if(v.mode==="whole"){wh=x;lg=x/f;sh=x/(f*f)}else if(v.mode==="long"){lg=x;sh=x/f;wh=x*f}else if(v.mode==="short"){sh=x;lg=x*f;wh=x*f*f}else return E("Choose what you know");return{longer:lg,shorter:sh,whole:wh}},
 toc(v){const t=String(v.md);if(!t.trim())return E("Paste some Markdown");const lo=wint(v.min,1,6),hi=wint(v.max,1,6);if(lo===null||hi===null||lo>hi)return E("Levels must be 1 to 6, and min must not exceed max");
  const lines=t.replace(/\r\n/g,"\n").split("\n");let fence=false;const seen={};const out=[];
  for(const ln of lines){if(/^(```|~~~)/.test(ln)){fence=!fence;continue}if(fence)continue;const m=ln.match(/^(#{1,6})[ \t]+(.*)$/);if(!m)continue;let x=m[2].replace(/[ \t]+$/,"");x=x.replace(/[ \t]+#+$/,"");if(/^#+$/.test(x))x="";x=x.replace(/^[ \t]+|[ \t]+$/g,"");if(x==="")continue;
   const lv=m[1].length;let sl=mdslug(x);const n=seen[sl]||0;seen[sl]=n+1;if(n>0)sl+="-"+n;if(lv>=lo&&lv<=hi)out.push("  ".repeat(lv-lo)+"- ["+x+"](#"+sl+")")}
  if(!out.length)return E("No headings found in that level range");return{toc:out.join("\n"),count:out.length}},
 links(v){const t=String(v.md);if(!t.trim())return E("Paste some Markdown");const re=/(!?)\[([^\]\n]*)\]\(([^)\s]+)(?:\s+"[^"\n]*")?\)/g;const L=[],I=[],U=[];let m;
  while((m=re.exec(t))!==null){(m[1]?I:L).push(m[2]+" | "+m[3]);if(!U.includes(m[3]))U.push(m[3])}
  return{links:L.join("\n"),images:I.join("\n"),nlinks:L.length,nimages:I.length,urls:U.join("\n"),nurls:U.length}},
 cron(v){const f=String(v.expr).trim().split(/\s+/);if(f.length!==5)return E("A cron expression has 5 fields: minute hour day month weekday");const mi=cfield(f[0],0,59,false),ho=cfield(f[1],0,23,false),dm=cfield(f[2],1,31,false),mo=cfield(f[3],1,12,false),dw=cfield(f[4],0,7,true);
  if(!mi||!ho||!dm||!mo||!dw)return E("Invalid cron field");const n=wint(v.count,1,20);if(n===null)return E("Count must be 1 to 20");
  const ss=String(v.start).trim();let y,mn,d,h,mm;if(ss===""){const q=new Date();q.setUTCSeconds(0,0);y=q.getUTCFullYear();mn=q.getUTCMonth()+1;d=q.getUTCDate();h=q.getUTCHours();mm=q.getUTCMinutes()}
  else{const m=ss.match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})$/);if(!m)return E("Start must look like 2026-12-04 09:30 (UTC)");[y,mn,d,h,mm]=m.slice(1).map(Number);if(y<1970||y>2200)return E("Year must be 1970 to 2200");const q=new Date(Date.UTC(y,mn-1,d,h,mm));if(q.getUTCFullYear()!==y||q.getUTCMonth()!==mn-1||q.getUTCDate()!==d||q.getUTCHours()!==h||q.getUTCMinutes()!==mm)return E("That date or time does not exist")}
  const startMin=Date.UTC(y,mn-1,d,h,mm)/60000;const ha=[...ho].sort((a,b)=>a-b),ma=[...mi].sort((a,b)=>a-b);const sd=f[2][0]==="*",sw=f[4][0]==="*";const res=[];let day=Date.UTC(y,mn-1,d)/86400000;
  for(let k=0;k<366*8&&res.length<n;k++,day++){const q=new Date(day*86400000);if(!mo.has(q.getUTCMonth()+1))continue;const a=dm.has(q.getUTCDate()),b=dw.has(q.getUTCDay());const ok=(sd||sw)?(a&&b):(a||b);if(!ok)continue;
   for(const H of ha){for(const M of ma){const t=day*1440+H*60+M;if(t>startMin&&res.length<n)res.push(DN[q.getUTCDay()]+" "+q.getUTCFullYear()+"-"+p2(q.getUTCMonth()+1)+"-"+p2(q.getUTCDate())+" "+p2(H)+":"+p2(M))}}}
  if(!res.length)return E("No run times found in the next 8 years");return{next:res.join("\n"),found:res.length}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CA=[
 ('ascii-table','ASCII Table','ascii','Look up ASCII codes in decimal, hex, octal and binary, with names for control characters.',[inp('from','From code (0-127)','32'),inp('to','To code (0-127)','126')],[('table','Codes'),('count','Characters')],'Developer'),
 ('markdown-toc','Markdown Table of Contents','toc','Build a linked table of contents from the headings in your Markdown. Code blocks are skipped.',[inp('md','Markdown','# Title\n## Setup\n## Usage\n### Options\n','area'),S('min','Top level',[(str(i),'H%d'%i) for i in range(1,7)],'1'),S('max','Deepest level',[(str(i),'H%d'%i) for i in range(1,7)],'3')],[('toc','Table of contents'),('count','Entries')],'Text'),
 ('markdown-link-extractor','Markdown Link Extractor','links','Pull every link and image out of Markdown, with a de-duplicated URL list.',[inp('md','Markdown','See [docs](https://example.com/docs "Docs") and ![logo](img/logo.png).','area')],[('links','Links'),('nlinks','Link count'),('images','Images'),('nimages','Image count'),('urls','Unique URLs'),('nurls','Unique URL count')],'Text'),
 ('cron-helper','Cron Helper','cron','Check a 5-field cron expression and list its next run times (UTC).',[inp('expr','Cron expression','*/15 9-17 * * 1-5'),inp('start','Start (UTC, blank = now)','2026-12-04 09:30'),inp('count','How many runs','5')],[('next','Next runs (UTC)'),('found','Found')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev7-pages.json','w'))
print(register(rows),'registered')
