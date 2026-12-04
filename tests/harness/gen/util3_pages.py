import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
ZONES=['UTC','America/New_York','America/Chicago','America/Los_Angeles','America/Sao_Paulo','Europe/London','Europe/Paris','Europe/Moscow','Africa/Cairo','Asia/Dubai','Asia/Kolkata','Asia/Kathmandu','Asia/Shanghai','Asia/Tokyo','Australia/Sydney','Pacific/Auckland']
OFFS=['+00:00','+05:30','-08:00','+09:00','-03:30','+12:45','-05:00','+01:00']
nums=r'''
const E=m=>({error:m});
const ZONES=%ZONES%;
const FN={sin:null,cos:null,tan:null,asin:null,acos:null,atan:null,sqrt:Math.sqrt,cbrt:Math.cbrt,ln:Math.log,log:Math.log10,exp:Math.exp,abs:Math.abs,floor:Math.floor,ceil:Math.ceil};
const chk=x=>{if(!Number.isFinite(x))throw new Error("Math error: the result is not a finite number");return x};
function sciEval(src,deg){const s=String(src);const tk=[];let i=0;
 while(i<s.length){const c=s[i];if(/\s/.test(c)){i++;continue}
  let m=s.slice(i).match(/^(\d+\.?\d*|\.\d+)/);if(m){tk.push({n:parseFloat(m[1])});i+=m[1].length;continue}
  m=s.slice(i).match(/^[a-z]+/);if(m){tk.push({id:m[0]});i+=m[0].length;continue}
  if("+-*/^(),".includes(c)){tk.push({op:c});i++;continue}
  throw new Error("Unexpected character: "+c)}
 let p=0;const pk=()=>tk[p],op=o=>tk[p]&&tk[p].op===o;
 const R=deg?Math.PI/180:1;
 function atom(){const t=tk[p++];if(!t)throw new Error("Unexpected end");
  if(t.n!==undefined)return t.n;
  if(t.id){if(t.id==="pi")return Math.PI;if(t.id==="e")return Math.E;if(!(t.id in FN))throw new Error("Unknown name: "+t.id);
   if(!op("("))throw new Error("Expected ( after "+t.id);p++;const a=expr();if(!op(")"))throw new Error("Missing )");p++;
   let z;switch(t.id){case"sin":z=Math.sin(a*R);break;case"cos":z=Math.cos(a*R);break;case"tan":z=Math.tan(a*R);break;case"asin":z=Math.asin(a)/R;break;case"acos":z=Math.acos(a)/R;break;case"atan":z=Math.atan(a)/R;break;default:z=FN[t.id](a)}return chk(z)}
  if(t.op==="("){const a=expr();if(!op(")"))throw new Error("Missing )");p++;return a}
  throw new Error("Unexpected "+t.op)}
 function power(){const a=atom();if(op("^")){p++;return chk(Math.pow(a,unary()))}return a}
 function unary(){if(op("-")){p++;return -unary()}if(op("+")){p++;return unary()}return power()}
 function term(){let a=unary();while(op("*")||op("/")){const o=tk[p++].op;const b=unary();a=chk(o==="*"?a*b:a/b)}return a}
 function expr(){let a=term();while(op("+")||op("-")){const o=tk[p++].op;const b=term();a=chk(o==="+"?a+b:a-b)}return a}
 const v=expr();if(p<tk.length)throw new Error("Unexpected input");return v}
const pad=(n,w)=>String(n).padStart(w||2,"0");
function parseDT(s){const m=String(s).trim().match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?$/);if(!m)return null;const a=m.slice(1).map(x=>x===undefined?0:+x);
 const [y,mo,d,h,mi,se]=a;if(y<1970||y>2100)return null;const t=Date.UTC(y,mo-1,d,h,mi,se);const D=new Date(t);if(D.getUTCFullYear()!==y||D.getUTCMonth()!==mo-1||D.getUTCDate()!==d||h>23||mi>59||se>59)return null;return{y,mo,d,h,mi,se,t}}
const fmtU=t=>{const D=new Date(t);return D.getUTCFullYear()+"-"+pad(D.getUTCMonth()+1)+"-"+pad(D.getUTCDate())+" "+pad(D.getUTCHours())+":"+pad(D.getUTCMinutes())};
const fmtOff=o=>{const m=Math.round(o/60000),a=Math.abs(m);return "UTC"+(m<0?"-":"+")+pad(Math.floor(a/60))+":"+pad(a%60)};
function offAt(ms,z){const f=new Intl.DateTimeFormat("en-US",{timeZone:z,hourCycle:"h23",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit"});const P={};for(const x of f.formatToParts(new Date(ms)))P[x.type]=+x.value;
 return Date.UTC(P.year,P.month-1,P.day,P.hour%24,P.minute,P.second)-Math.floor(ms/1000)*1000}
const UN=[["year",31536000],["month",2592000],["week",604800],["day",86400],["hour",3600],["minute",60],["second",1]];
const CALC={
 sci(v){let r;try{r=sciEval(v.expr,v.mode!=="rad")}catch(e){return E(e.message)}if(!Number.isFinite(r))return E("Math error: the result is not a finite number");return{result:r}},
 tz(v){const d=parseDT(v.dt);if(!d)return E("Enter a date and time like 2026-03-15 09:30 (years 1970 to 2100)");if(!ZONES.includes(v.from)||!ZONES.includes(v.to))return E("Unknown time zone");
  const g=d.t;const u1=g-offAt(g,v.from);const u=g-offAt(u1,v.from);const o2=offAt(u,v.to);
  return{result:fmtU(u+o2),from:fmtOff(offAt(u,v.from)),to:fmtOff(o2),utc:fmtU(u)}},
 iso(v){const d=parseDT(v.dt);if(!d)return E("Enter a date and time like 2026-03-15 09:30:00");const m=String(v.off).match(/^([+-])(\d{2}):(\d{2})$/);if(!m)return E("Invalid offset");const om=(m[1]==="-"?-1:1)*(+m[2]*60+ +m[3]);
  const D=new Date(d.t);const wd=(D.getUTCDay()+6)%7+1;const th=new Date(Date.UTC(d.y,d.mo-1,d.d+4-wd));const y0=Date.UTC(th.getUTCFullYear(),0,1);const wk=Math.ceil(((th-y0)/86400000+1)/7);
  const u=d.t-om*60000;return{iso:d.y+"-"+pad(d.mo)+"-"+pad(d.d)+"T"+pad(d.h)+":"+pad(d.mi)+":"+pad(d.se)+v.off,utc:new Date(u).toISOString().slice(0,19)+"Z",unix:Math.floor(u/1000),week:th.getUTCFullYear()+"-W"+pad(wk)+"-"+wd}},
 rel(v){const a=parseDT(v.when),b=parseDT(v.now);if(!a||!b)return E("Enter both times like 2026-03-15 09:30:00");const s=Math.round((a.t-b.t)/1000);if(s===0)return{seconds:0,human:"just now"};const x=Math.abs(s);
  for(const [n,q] of UN){const k=Math.floor(x/q);if(k>=1){const t=k+" "+n+(k===1?"":"s");return{seconds:s,human:s<0?t+" ago":"in "+t}}}}
};
function compute(kind,v){return CALC[kind](v)}
'''.replace('%ZONES%',json.dumps(ZONES))
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CA=[
 ('scientific-calculator','Scientific Calculator','sci','Type an expression with + - * / ^, brackets, pi, e and functions like sin, ln, sqrt.',[inp('expr','Expression','2*(3+4)^2/sin(30)'),S('mode','Angles',[('deg','Degrees'),('rad','Radians')],'deg')],[('result','Result')]),
 ('timezone-converter','Time Zone Converter','tz','Convert a date and time between world time zones, with daylight saving.',[inp('dt','Date and time','2026-03-15 09:30'),S('from','From',[(z,z) for z in ZONES],'Asia/Kolkata'),S('to','To',[(z,z) for z in ZONES],'America/New_York')],[('result','Converted time'),('from','From offset'),('to','To offset'),('utc','UTC')]),
 ('iso-8601-formatter','ISO 8601 Formatter','iso','Write a date and time as ISO 8601 with an offset, plus UTC, Unix time and ISO week.',[inp('dt','Date and time','2026-03-15 09:30:00'),S('off','Offset',[(o,o) for o in OFFS],'+05:30')],[('iso','ISO 8601'),('utc','UTC'),('unix','Unix seconds'),('week','ISO week date')]),
 ('relative-time-calculator','Relative Time Calculator','rel','Say how long ago or how far ahead one time is from another, like "3 days ago".',[inp('when','Time','2026-03-12 09:00:00'),inp('now','Compared to','2026-03-15 09:30:00')],[('seconds','Difference (seconds)'),('human','In words')]),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out in CA:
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
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Utilities',desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/util3-pages.json','w'))
print(register(rows),'registered')
