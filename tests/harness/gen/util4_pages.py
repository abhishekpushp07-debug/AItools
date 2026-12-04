import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const pad=(n,w)=>String(n).padStart(w,"0");
const WD=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
const DIG="0123456789abcdefghijklmnopqrstuvwxyz";
const ONES=["zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"];
const TENS=["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"];
const SCALE=["","thousand","million","billion","trillion"];
function below1000(n){const p=[];if(n>=100){p.push(ONES[Math.floor(n/100)]+" hundred");n%=100}if(n>=20){p.push(TENS[Math.floor(n/10)]+(n%10?"-"+ONES[n%10]:""))}else if(n>0||p.length===0&&false)p.push(ONES[n]);return p.join(" ")}
function words(s){if(s==="0")return "zero";const ch=[];while(s.length){ch.unshift(s.slice(-3));s=s.slice(0,-3)}const o=[];ch.forEach((c,i)=>{const n=+c;if(n){const sc=SCALE[ch.length-1-i];o.push(below1000(n)+(sc?" "+sc:""))}});return o.join(" ")}
const TRACK=/^(utm_.*|fbclid|gclid|dclid|msclkid|mc_cid|mc_eid|igshid|yclid|_hsenc|_hsmi|ref_src|twclid)$/;
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"");
const CALC={
 unix(v){const t=String(v.ts).trim();if(!/^-?\d{1,16}$/.test(t))return E("Enter a whole number, like 1700000000");const n=Number(t);const ms=Math.abs(n)>=1e11?n:n*1000;
  if(ms<-62135596800000||ms>253402300799999)return E("That is outside the years 0001 to 9999");const D=new Date(ms);
  return{unit:Math.abs(n)>=1e11?"milliseconds":"seconds",iso:D.getUTCFullYear().toString().padStart(4,"0")+"-"+pad(D.getUTCMonth()+1,2)+"-"+pad(D.getUTCDate(),2)+"T"+pad(D.getUTCHours(),2)+":"+pad(D.getUTCMinutes(),2)+":"+pad(D.getUTCSeconds(),2)+"."+pad(D.getUTCMilliseconds(),3)+"Z",seconds:Math.floor(ms/1000),ms:ms,weekday:WD[D.getUTCDay()]}},
 base(v){let s=String(v.val).trim().toLowerCase();const b=+v.base;if(!(b>=2&&b<=36))return E("Base must be 2 to 36");let neg=false;if(s[0]==="-"){neg=true;s=s.slice(1)}
  if(!s||s.length>200)return E("Enter a number up to 200 digits");let x=0n;const B=BigInt(b);for(const c of s){const d=DIG.indexOf(c);if(d<0||d>=b)return E("\""+c+"\" is not a valid digit in base "+b);x=x*B+BigInt(d)}
  const f=r=>(neg&&x!==0n?"-":"")+x.toString(r);return{bin:f(2),oct:f(8),dec:f(10),hex:f(16).toUpperCase(),b36:f(36)}},
 words(v){const s=String(v.n).trim();const m=s.match(/^(-?)(\d{1,15})(?:\.(\d{1,2}))?$/);if(!m)return E("Enter a number up to 15 digits with at most 2 decimals");const ip=m[2].replace(/^0+(?=\d)/,"");
  let r=words(ip);const neg=m[1]==="-"&&(ip!=="0"||(m[3]&&+m[3]>0));if(m[3]!==undefined)r+=" and "+m[3].padEnd(2,"0")+"/100";return{words:(neg?"minus ":"")+r}},
 semver(v){const m=String(v.ver).trim().replace(/^v/,"").match(/^(0|[1-9]\d{0,14})\.(0|[1-9]\d{0,14})\.(0|[1-9]\d{0,14})(?:-((?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*))?$/);
  if(!m)return E("Enter a version like 1.4.2 or 2.0.0-rc.1");let [a,b,c]=[+m[1],+m[2],+m[3]];const pre=m[4];const k=v.bump;let out;
  if(k==="major"){out=(pre&&b===0&&c===0)?a+".0.0":(a+1)+".0.0"}
  else if(k==="minor"){out=(pre&&c===0)?a+"."+b+".0":a+"."+(b+1)+".0"}
  else if(k==="patch"){out=pre?a+"."+b+"."+c:a+"."+b+"."+(c+1)}
  else if(k==="prerelease"){const id=String(v.pre||"rc").trim();if(!/^[0-9A-Za-z-]+$/.test(id))return E("Pre-release label can use letters, digits and hyphens");
   if(!pre)out=a+"."+b+"."+(c+1)+"-"+id+".0";else{const p=pre.split(".");const l=p[p.length-1];if(/^\d+$/.test(l))p[p.length-1]=String(+l+1);else p.push("0");out=a+"."+b+"."+c+"-"+p.join(".")}}
  else return E("Unknown bump");return{next:out}},
 branch(v){const ty=v.type;if(!["feature","fix","hotfix","chore","docs","refactor","test"].includes(ty))return E("Unknown type");let s=slug(String(v.ticket).trim()+" "+String(v.title).trim());if(!s)return E("Enter a title");s=s.slice(0,50).replace(/-+$/,"");return{branch:ty+"/"+s}},
 commit(v){const ty=v.type;if(!["feat","fix","docs","style","refactor","perf","test","build","ci","chore","revert"].includes(ty))return E("Unknown type");const sc=String(v.scope).trim();if(!/^[a-z0-9._\/-]*$/.test(sc))return E("Scope can use lowercase letters, digits, . _ / -");
  const d=String(v.desc).trim();if(!d)return E("Enter a short description");const br=v.brk==="yes";const h=ty+(sc?"("+sc+")":"")+(br?"!":"")+": "+d;let msg=h;const body=String(v.body).trim();if(body)msg+="\n\n"+body;const note=String(v.note).trim();if(br&&note)msg+="\n\nBREAKING CHANGE: "+note;
  return{header:h,length:h.length,message:msg}},
 utm(v){const u=String(v.url).trim();if(!/^https?:\/\/[^\s#]+(#\S*)?$/.test(u))return E("Enter a full URL starting with http:// or https://");const P=[["utm_source",v.source,1],["utm_medium",v.medium,1],["utm_campaign",v.campaign,1],["utm_term",v.term,0],["utm_content",v.content,0]];
  const q=[];for(const [k,x,req] of P){const t=String(x).trim();if(!t){if(req)return E("Source, medium and campaign are required");continue}q.push(k+"="+encodeURIComponent(t))}
  const i=u.indexOf("#");const base=i<0?u:u.slice(0,i),hash=i<0?"":u.slice(i);const sep=base.includes("?")?(/[?&]$/.test(base)?"":"&"):"?";return{url:base+sep+q.join("&")+hash}},
 clean(v){const u=String(v.url).trim();if(!/^https?:\/\/\S+$/.test(u))return E("Enter a full URL starting with http:// or https://");const i=u.indexOf("#");const base=i<0?u:u.slice(0,i),hash=i<0?"":u.slice(i);const j=base.indexOf("?");
  if(j<0)return{url:u,removed:0};const head=base.slice(0,j),qs=base.slice(j+1);const keep=[];let rm=0;for(const p of qs.split("&")){if(p==="")continue;const k=p.split("=")[0].toLowerCase();if(TRACK.test(k))rm++;else keep.push(p)}
  return{url:head+(keep.length?"?"+keep.join("&"):"")+hash,removed:rm}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
TY=['feature','fix','hotfix','chore','docs','refactor','test']
CT=['feat','fix','docs','style','refactor','perf','test','build','ci','chore','revert']
CA=[
 ('unix-timestamp','Unix Timestamp Converter','unix','Turn a Unix timestamp (seconds or milliseconds) into a UTC date and weekday.',[inp('ts','Timestamp','1700000000')],[('iso','UTC (ISO 8601)'),('weekday','Weekday'),('unit','Read as'),('seconds','Seconds'),('ms','Milliseconds')],'Developer'),
 ('amount-in-words','Amount in Words','words','Write a number as English words, like a cheque: 1234.50 becomes one thousand two hundred thirty-four and 50/100.',[inp('n','Number','1234.50')],[('words','In words')],'Utilities'),
 ('semver-calculator','Semver Bump Calculator','semver','Find the next version after a major, minor, patch or pre-release bump.',[inp('ver','Current version','1.4.2'),S('bump','Bump',[(x,x) for x in ['major','minor','patch','prerelease']],'minor'),inp('pre','Pre-release label','rc')],[('next','Next version')],'Developer'),
 ('git-branch-name','Git Branch Name Generator','branch','Make a clean git branch name from a type, a ticket and a title.',[S('type','Type',[(x,x) for x in TY],'feature'),inp('ticket','Ticket (optional)','ABC-123'),inp('title','Title','Fix the login redirect bug')],[('branch','Branch name')],'Developer'),
 ('conventional-commit','Conventional Commit Builder','commit','Build a Conventional Commits message with a scope, body and breaking change note.',[S('type','Type',[(x,x) for x in CT],'feat'),inp('scope','Scope (optional)','api'),inp('desc','Description','add pagination to the list endpoint'),S('brk','Breaking change',[('no','No'),('yes','Yes')],'no'),inp('body','Body (optional)',''),inp('note','Breaking change note','')],[('header','Header'),('length','Header length'),('message','Full message')],'Developer'),
 ('utm-builder','UTM Link Builder','utm','Add utm_source, utm_medium, utm_campaign, utm_term and utm_content to a URL.',[inp('url','Page URL','https://example.com/pricing'),inp('source','Source','newsletter'),inp('medium','Medium','email'),inp('campaign','Campaign','spring sale'),inp('term','Term (optional)',''),inp('content','Content (optional)','')],[('url','Tracked URL')],'Developer'),
 ('url-cleaner','URL Tracking Cleaner','clean','Strip utm_*, fbclid, gclid and other tracking parameters from a link.',[inp('url','URL','https://example.com/a?id=5&utm_source=x&fbclid=abc#top')],[('url','Clean URL'),('removed','Parameters removed')],'Developer'),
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
json.dump(meta,open('/tmp/pw/util4-pages.json','w'))
print(register(rows),'registered')
