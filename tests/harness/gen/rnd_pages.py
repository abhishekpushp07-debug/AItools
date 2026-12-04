import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
function fnv(s){let h=2166136261;for(const b of new TextEncoder().encode(s)){h^=b;h=Math.imul(h,16777619)>>>0}return h>>>0}
function mk(seed){const s=String(seed).trim();if(s===""){const u=new Uint32Array(1);return()=>{crypto.getRandomValues(u);return u[0]/4294967296}}
 let a=fnv(s);return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}}
function int(x,lo,hi,nm){const s=String(x).trim();if(!/^-?\d{1,10}$/.test(s))throw new Error(nm+" must be a whole number");const v=Number(s);if(v<lo||v>hi)throw new Error(nm+" must be from "+lo+" to "+hi);return v}
const CS={alnum:"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",letters:"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",digits:"0123456789",hex:"0123456789abcdef",symbols:"!@#$%^&*()-_=+[]{};:,.<>?"};
const CALC={
 num(v){const lo=int(v.min,-1e9,1e9,"Minimum"),hi=int(v.max,-1e9,1e9,"Maximum"),n=int(v.count,1,1000,"Count"),d=int(v.dec,0,6,"Decimals");if(hi<lo)throw new Error("Maximum must not be below minimum");
  const sc=Math.pow(10,d),L=lo*sc,span=hi*sc-L+1,r=mk(v.seed),out=[],seen=new Set();if(v.unique==="yes"&&n>span)throw new Error("Not enough different values in that range");
  while(out.length<n){const k=L+Math.floor(r()*span);if(v.unique==="yes"){if(seen.has(k))continue;seen.add(k)}
   const neg=k<0,a=Math.abs(k);let t=String(Math.floor(a/sc));if(d)t+="."+String(a%sc).padStart(d,"0");out.push((neg?"-":"")+t)}
  return{result:out.join("\n"),count:out.length}},
 str(v){const len=int(v.len,1,256,"Length"),n=int(v.count,1,100,"Count"),cs=CS[v.set];if(!cs)throw new Error("Unknown character set");const r=mk(v.seed),out=[];for(let i=0;i<n;i++){let s="";for(let j=0;j<len;j++)s+=cs[Math.floor(r()*cs.length)];out.push(s)}return{result:out.join("\n"),count:n}},
 pick(v){const it=String(v.items).split("\n").map(x=>x.trim()).filter(x=>x!=="");if(!it.length)throw new Error("Add at least one item, one per line");if(it.length>1000)throw new Error("Up to 1000 items");const n=int(v.count,1,1000,"Count"),r=mk(v.seed),out=[];
  if(v.unique==="yes"){if(n>it.length)throw new Error("Count is more than the number of items");for(let i=0;i<n;i++){const j=i+Math.floor(r()*(it.length-i));const t=it[i];it[i]=it[j];it[j]=t;out.push(it[i])}}
  else for(let i=0;i<n;i++)out.push(it[Math.floor(r()*it.length)]);return{result:out.join("\n"),count:n}},
 dice(v){const m=String(v.expr).trim().toLowerCase().match(/^(\d{1,3})d(\d{1,4})([+-]\d{1,6})?$/);if(!m)throw new Error("Use a roll like 2d6 or 1d20+5");const n=+m[1],s=+m[2],k=m[3]?+m[3]:0;if(n<1||n>100)throw new Error("Roll 1 to 100 dice");if(s<2||s>1000)throw new Error("Dice need 2 to 1000 sides");
  const r=mk(v.seed),rolls=[];let sum=0;for(let i=0;i<n;i++){const x=Math.floor(r()*s)+1;rolls.push(x);sum+=x}return{rolls:rolls.join(", "),sum:sum+k,expr:n+"d"+s+(k>0?"+"+k:k<0?String(k):"")}},
 color(v){const n=int(v.count,1,100,"Count"),r=mk(v.seed),out=[];for(let i=0;i<n;i++){const x=Math.floor(r()*16777216);const R=x>>16,G=(x>>8)&255,B=x&255;out.push(v.fmt==="rgb"?"rgb("+R+", "+G+", "+B+")":"#"+x.toString(16).padStart(6,"0"))}return{result:out.join("\n"),count:n}}
};
function compute(kind,v){try{return CALC[kind](v)}catch(e){return E(e.message)}}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
YN=[('no','No'),('yes','Yes')]
SEED=lambda:inp('seed','Seed (optional, repeats the same results)','')
CA=[
 ('random-number','Random Number Generator','num','Pick random whole numbers or decimals in a range, with or without repeats.',[inp('min','Minimum','1'),inp('max','Maximum','100'),inp('count','How many','5'),inp('dec','Decimals (0 to 6)','0'),S('unique','No repeats',YN,'no'),SEED()],[('result','Numbers'),('count','Count')],'Utilities'),
 ('random-string-generator','Random String Generator','str','Make random strings from letters, digits or symbols.',[inp('len','Length','16'),inp('count','How many','5'),S('set','Characters',[('alnum','Letters and digits'),('letters','Letters'),('digits','Digits'),('hex','Hex'),('symbols','Symbols')],'alnum'),SEED()],[('result','Strings'),('count','Count')],'Utilities'),
 ('random-picker','Random Picker','pick','Pick one or more items at random from your list.',[inp('items','Items, one per line','Ann\nBob\nCy\nDee','area'),inp('count','How many','1'),S('unique','No repeats',YN,'yes'),SEED()],[('result','Picked'),('count','Count')],'Utilities'),
 ('dice-roller','Dice Roller','dice','Roll dice written like 2d6 or 1d20+5.',[inp('expr','Roll','2d6+3'),SEED()],[('rolls','Rolls'),('sum','Total'),('expr','Roll')],'Utilities'),
 ('random-color-generator','Random Color Generator','color','Make random colors as hex or rgb values.',[inp('count','How many','5'),S('fmt','Format',[('hex','Hex'),('rgb','RGB')],'hex'),SEED()],[('result','Colors'),('count','Count')],'Utilities'),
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
json.dump(meta,open('/tmp/pw/rnd-pages.json','w'))
print(register(rows),'registered')
