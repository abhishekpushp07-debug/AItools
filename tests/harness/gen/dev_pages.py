import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
SK=open('/tmp/pw/gen/skel.txt').read()
exec(SK)   # defines JS and inp
JSLIB=r'''
const num=s=>{s=String(s).trim();if(s==="")return NaN;const n=Number(s);return Number.isFinite(n)?n:NaN};
const E=m=>({error:m});
const DAYS=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
function pd(s){const m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s).trim());if(!m)return null;const y=+m[1],mo=+m[2],d=+m[3];if(y<1900||y>2100)return null;const t=Date.UTC(y,mo-1,d);const x=new Date(t);if(x.getUTCFullYear()!==y||x.getUTCMonth()!==mo-1||x.getUTCDate()!==d)return null;return t}
const iso=t=>{const x=new Date(t);return String(x.getUTCFullYear()).padStart(4,"0")+"-"+String(x.getUTCMonth()+1).padStart(2,"0")+"-"+String(x.getUTCDate()).padStart(2,"0")};
const DAY=864e5;
const dim=(y,m)=>new Date(Date.UTC(y,m,0)).getUTCDate();
function addMonths(t,n){const x=new Date(t);let y=x.getUTCFullYear(),m=x.getUTCMonth()+n;y+=Math.floor(m/12);m=((m%12)+12)%12;const d=Math.min(x.getUTCDate(),dim(y,m+1));return Date.UTC(y,m,d)}
function ymd(a,b){const x=new Date(a),y=new Date(b);let m=(y.getUTCFullYear()-x.getUTCFullYear())*12+(y.getUTCMonth()-x.getUTCMonth());if(addMonths(a,m)>b)m--;const d=Math.round((b-addMonths(a,m))/DAY);return{years:Math.floor(m/12),months:m%12,days:d}}
function ip4(s){const m=/^(0|[1-9]\d{0,2})\.(0|[1-9]\d{0,2})\.(0|[1-9]\d{0,2})\.(0|[1-9]\d{0,2})$/.exec(String(s).trim());if(!m)return null;const p=m.slice(1).map(Number);if(p.some(x=>x>255))return null;return((p[0]*256+p[1])*256+p[2])*256+p[3]}
const str4=n=>[n>>>24,(n>>>16)&255,(n>>>8)&255,n&255].join(".");
const tr=x=>{const s=x.toFixed(4).replace(/\.?0+$/,"");return s==="-0"?"0":s};
const SYM="rwxrwxrwx";
function sym(o){const sp=o>>9&7;let r="";for(let i=0;i<3;i++){const d=o>>(6-3*i)&7;r+=(d&4?"r":"-")+(d&2?"w":"-");const x=!!(d&1),sb=!!(sp&(4>>i));r+=i<2?(sb?(x?"s":"S"):(x?"x":"-")):(sb?(x?"t":"T"):(x?"x":"-"))}return r}
const SEMV=/^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$/;
const TRK=new Set(["fbclid","gclid","msclkid","mc_eid","igshid","yclid","dclid"]);
const lines=s=>String(s).split(/\r?\n/);
const CALC={
 chmod(v){const s=String(v.value).trim();let o;if(/^[0-7]{3,4}$/.test(s))o=parseInt(s,8);else{const t=s.length===10&&/^[-dl]/.test(s)?s.slice(1):s;if(!/^[r-][w-][xsS-][r-][w-][xsS-][r-][w-][xtT-]$/.test(t))return E("Use octal like 755 or symbolic like rwxr-xr-x");o=0;for(let i=0;i<3;i++){const a=t[3*i],b=t[3*i+1],c=t[3*i+2];let d=(a==="r"?4:0)+(b==="w"?2:0);if(c==="x"||c==="s"||c==="t")d+=1;o|=d<<(6-3*i);if(c==="s"||c==="S"||c==="t"||c==="T")o|=(4>>i)<<9}}
  const octal=o>0o777?o.toString(8).padStart(4,"0"):o.toString(8).padStart(3,"0");return{octal,symbolic:sym(o),command:"chmod "+octal+" file"}},
 pxrem(v){const x=num(v.value),b=num(v.base);if(isNaN(x)||!(b>0))return E("Enter a value and a base size above 0");return{result:v.dir==="r2p"?x*b:x/b}},
 semver(v){const m=SEMV.exec(String(v.v).trim());if(!m)return E("Not a valid semantic version (e.g. 1.2.3-beta.1+build.5)");return{major:m[1],minor:m[2],patch:m[3],pre:m[4]||"",build:m[5]||""}},
 reesc(v){return{result:String(v.s).replace(/[.*+?^${}()|[\]\\\/-]/g,"\\$&")}},
 sqlin(v){const a=lines(v.list).map(x=>x.trim()).filter(Boolean);if(!a.length)return E("Enter at least one value");return{result:"IN ("+a.map(x=>/^-?\d+(\.\d+)?$/.test(x)?x:"'"+x.replace(/'/g,"''")+"'").join(", ")+")",count:a.length}},
 qsparse(v){let s=String(v.qs).trim();const h=s.indexOf("#");if(h>=0)s=s.slice(0,h);const q=s.indexOf("?");if(q>=0)s=s.slice(q+1);const dec=x=>{x=x.replace(/\+/g," ");try{return decodeURIComponent(x)}catch(e){return x}};
  const p=s.split("&").filter(Boolean).map(x=>{const i=x.indexOf("=");return i<0?[dec(x),""]:[dec(x.slice(0,i)),dec(x.slice(i+1))]});if(!p.length)return E("No parameters found");return{result:p.map(a=>a[0]+" = "+a[1]).join("\n"),count:p.length}},
 qsbuild(v){const p=lines(v.pairs).filter(x=>x.trim()!=="").map(x=>{const i=x.indexOf("=");return i<0?[x,""]:[x.slice(0,i),x.slice(i+1)]});if(!p.length)return E("Enter key=value lines");return{result:p.map(a=>encodeURIComponent(a[0])+"="+encodeURIComponent(a[1])).join("&"),count:p.length}},
 utm(v){let u=String(v.url).trim();if(!u)return E("Enter a URL");let hash="";const h=u.indexOf("#");if(h>=0){hash=u.slice(h);u=u.slice(0,h)}const q=u.indexOf("?");if(q<0)return{result:u+hash,removed:0};const base=u.slice(0,q);const ps=u.slice(q+1).split("&").filter(Boolean);const keep=ps.filter(p=>{const k=p.split("=")[0].toLowerCase();return !(k.startsWith("utm_")||TRK.has(k))});return{result:base+(keep.length?"?"+keep.join("&"):"")+hash,removed:ps.length-keep.length}},
 ipconv(v){const s=String(v.ip).trim();let n;if(/^\d{1,10}$/.test(s)&&Number(s)<=4294967295)n=Number(s);else n=ip4(s);if(n===null||n===undefined)return E("Enter an IPv4 address or an integer from 0 to 4294967295");return{ip:str4(n),int:n,hex:"0x"+n.toString(16).padStart(8,"0"),binary:[n>>>24,(n>>>16)&255,(n>>>8)&255,n&255].map(x=>x.toString(2).padStart(8,"0")).join(".")}},
 subnet(v){const m=/^([^\/]+)(?:\/(\d{1,2}))?$/.exec(String(v.cidr).trim());if(!m)return E("Use a.b.c.d/prefix");const ip=ip4(m[1]);const p=m[2]===undefined?32:Number(m[2]);if(ip===null||p>32)return E("Use a valid IPv4 address and a prefix from 0 to 32");const mask=p===0?0:(0xFFFFFFFF<<(32-p))>>>0;const net=(ip&mask)>>>0,bc=(net|(~mask>>>0))>>>0;
  let first=net+1,last=bc-1,hosts=Math.pow(2,32-p)-2;if(p===32){first=net;last=net;hosts=1}else if(p===31){first=net;last=bc;hosts=2}return{network:str4(net),broadcast:str4(bc),mask:str4(mask),wildcard:str4((~mask)>>>0),first:str4(first),last:str4(last),hosts}},
 range2cidr(v){let a=ip4(v.start),b=ip4(v.end);if(a===null||b===null)return E("Enter two valid IPv4 addresses");if(a>b)return E("Start must not be after end");const out=[];let x=a;while(x<=b){let size=1;while(true){const ns=size*2;if(x%ns!==0||x+ns-1>b||ns>4294967296)break;size=ns}out.push(str4(x)+"/"+(32-Math.log2(size)));x+=size}return{result:out.join("\n"),count:out.length}},
 clamp(v){const a=num(v.minpx),b=num(v.maxpx),c=num(v.minvw),d=num(v.maxvw),r=num(v.root);if([a,b,c,d,r].some(isNaN)||!(r>0)||!(d>c)||b<a)return E("Check the values: max viewport must exceed min, max size must not be below min, root above 0");const sl=(b-a)/(d-c),ic=a-sl*c;return{result:"clamp("+tr(a/r)+"rem, "+tr(ic/r)+"rem + "+tr(sl*100)+"vw, "+tr(b/r)+"rem)"}},
 adddays(v){const t=pd(v.date),n=num(v.days);if(t===null||!Number.isInteger(n)||Math.abs(n)>100000)return E("Enter a date (YYYY-MM-DD, 1900 to 2100) and whole days");const r=t+n*DAY;const y=new Date(r).getUTCFullYear();if(y<1|y>9999)return E("Result is out of range");return{result:iso(r),weekday:DAYS[new Date(r).getUTCDay()]}},
 datediff(v){const a=pd(v.a),b=pd(v.b);if(a===null||b===null)return E("Enter two dates as YYYY-MM-DD (1900 to 2100)");const days=Math.round((b-a)/DAY);const [lo,hi]=a<=b?[a,b]:[b,a];const r=ymd(lo,hi);const ad=Math.abs(days);return{days,weeks:Math.floor(ad/7),remdays:ad%7,years:r.years,months:r.months,ddays:r.days}},
 weeknum(v){const t=pd(v.date);if(t===null)return E("Enter a date as YYYY-MM-DD (1900 to 2100)");const x=new Date(t);const wd=(x.getUTCDay()+6)%7;const th=new Date(t+(3-wd)*DAY);const iy=th.getUTCFullYear();const jan4=Date.UTC(iy,0,4);const j4wd=(new Date(jan4).getUTCDay()+6)%7;const w1=jan4-j4wd*DAY;const week=Math.floor((t-w1)/DAY/7)+1;const doy=Math.round((t-Date.UTC(x.getUTCFullYear(),0,1))/DAY)+1;return{week,isoyear:iy,doy,weekday:DAYS[x.getUTCDay()]}},
 age(v){const a=pd(v.dob),b=pd(v.asof);if(a===null||b===null)return E("Enter both dates as YYYY-MM-DD (1900 to 2100)");if(a>b)return E("Date of birth is after the other date");const r=ymd(a,b);return{years:r.years,months:r.months,days:r.days,total:Math.round((b-a)/DAY)}},
 workdays(v){let a=pd(v.a),b=pd(v.b);if(a===null||b===null)return E("Enter two dates as YYYY-MM-DD (1900 to 2100)");if(a>b)[a,b]=[b,a];let w=0,t=0;for(let x=a;x<=b;x+=DAY){t++;const d=new Date(x).getUTCDay();if(d!==0&&d!==6)w++}return{workdays:w,weekend:t-w,total:t}},
};
function compute(kind,v){return CALC[kind](v)}
'''
O=lambda *a:list(a)
T=[
 ('dev','chmod-calculator','chmod Calculator','chmod','Convert chmod permissions between octal and symbolic notation, including setuid, setgid and sticky.',[inp('value','Octal or symbolic','755')],[('octal','Octal'),('symbolic','Symbolic'),('command','Command')],'Developer'),
 ('dev','px-to-rem','PX to REM Converter','pxrem','Convert pixels to rem and rem to pixels.',[inp('value','Value','24'),inp('base','Base font size (px)','16'),inp('dir','Direction','p2r','select',[('p2r','px to rem'),('r2p','rem to px')])],[('result','Result')],'Developer'),
 ('dev','semver-parser','Semver Parser','semver','Split a semantic version into major, minor, patch, pre-release and build.',[inp('v','Version','1.4.2-beta.3+build.7')],[('major','Major'),('minor','Minor'),('patch','Patch'),('pre','Pre-release'),('build','Build')],'Developer'),
 ('dev','regex-escape','Regex Escape','reesc','Escape special characters so text can be used literally in a regular expression.',[inp('s','Text','price: $5.00 (approx) [a-z]?','area')],[('result','Escaped')],'Developer'),
 ('dev','sql-in-clause','SQL IN Clause Generator','sqlin','Turn a list of values into a SQL IN (...) clause. Numbers stay bare, text is quoted.',[inp('list','Values, one per line',"1\n2\nO'Brien\nabc",'area')],[('result','Clause'),('count','Values')],'Developer'),
 ('dev','query-string-parser','Query String Parser','qsparse','Break a URL or query string into decoded key and value pairs.',[inp('qs','URL or query string','https://x.com/p?a=1&b=hello%20world&c=x+y#top','area')],[('result','Parameters'),('count','Count')],'Developer'),
 ('dev','query-string-builder','Query String Builder','qsbuild','Build an encoded query string from key=value lines.',[inp('pairs','One key=value per line',"name=Abhishek Pushp\ncity=Delhi/NCR",'area')],[('result','Query string'),('count','Parameters')],'Developer'),
 ('dev','utm-cleaner','UTM and Tracking Cleaner','utm','Remove utm_ parameters and click IDs like fbclid and gclid from a URL.',[inp('url','URL','https://shop.com/item?id=5&utm_source=x&fbclid=abc&color=red#top','area')],[('result','Clean URL'),('removed','Removed')],'Developer'),
 ('dev','ip-converter','IPv4 Address Converter','ipconv','Convert an IPv4 address to integer, hex and binary, or an integer back to dotted form.',[inp('ip','IPv4 or integer','192.168.1.10')],[('ip','Dotted'),('int','Integer'),('hex','Hex'),('binary','Binary')],'Developer'),
 ('dev','subnet-calculator','IPv4 Subnet Calculator','subnet','Network, broadcast, mask, wildcard and host range for an IPv4 CIDR block.',[inp('cidr','Address/prefix','192.168.10.77/26')],[('network','Network'),('broadcast','Broadcast'),('mask','Subnet mask'),('wildcard','Wildcard'),('first','First host'),('last','Last host'),('hosts','Usable hosts')],'Developer'),
 ('dev','ip-range-to-cidr','IP Range to CIDR','range2cidr','Turn an IPv4 range into the smallest list of CIDR blocks.',[inp('start','Start','10.0.0.5'),inp('end','End','10.0.1.20')],[('result','CIDR blocks'),('count','Blocks')],'Developer'),
 ('dev','clamp-generator','CSS Clamp Generator','clamp','Fluid typography: build a CSS clamp() between two sizes and two viewport widths.',[inp('minpx','Min size (px)','16'),inp('maxpx','Max size (px)','24'),inp('minvw','Min viewport (px)','320'),inp('maxvw','Max viewport (px)','1280'),inp('root','Root size (px)','16')],[('result','CSS')],'Developer'),
 ('util','add-days','Add Days to Date','adddays','Add or subtract days from a date.',[inp('date','Date (YYYY-MM-DD)','2026-12-04'),inp('days','Days (negative to subtract)','90')],[('result','Result'),('weekday','Weekday')],'Utilities'),
 ('util','date-difference','Date Difference Calculator','datediff','Days, weeks, and years-months-days between two dates.',[inp('a','From (YYYY-MM-DD)','2024-01-31'),inp('b','To (YYYY-MM-DD)','2026-12-04')],[('days','Days (signed)'),('weeks','Weeks'),('remdays','Plus days'),('years','Years'),('months','Months'),('ddays','Days')],'Utilities'),
 ('util','week-number','Week Number Calculator','weeknum','ISO week number, day of year and weekday for a date.',[inp('date','Date (YYYY-MM-DD)','2026-12-04')],[('week','ISO week'),('isoyear','ISO year'),('doy','Day of year'),('weekday','Weekday')],'Utilities'),
 ('util','age-calculator','Age Calculator','age','Exact age in years, months and days, plus total days lived.',[inp('dob','Date of birth (YYYY-MM-DD)','1998-07-15'),inp('asof','As of (YYYY-MM-DD)','2026-12-04')],[('years','Years'),('months','Months'),('days','Days'),('total','Total days')],'Utilities'),
 ('util','working-days','Working Days Calculator','workdays','Count Monday to Friday days between two dates, inclusive.',[inp('a','From (YYYY-MM-DD)','2026-12-01'),inp('b','To (YYYY-MM-DD)','2026-12-31')],[('workdays','Working days'),('weekend','Weekend days'),('total','Total days')],'Utilities'),
]
rows=[];meta=[]
for d,slug,name,kind,desc,fields,out,cat in T:
    path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res" style="white-space:pre-wrap"></dl>
<footer class="mu"><p>Related: <a href="../util/unit-converter.html">Unit Converter</a> &middot; <a href="../util/date-calculator.html">Date Calculator</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JS.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',JSLIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc])
    meta.append([d+'/'+slug,kind,[f.split('name="')[1].split('"')[0] for f in fields]])
json.dump(meta,open('/tmp/pw/dev-pages.json','w'))
print(register(rows),'registered')
