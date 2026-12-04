import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
function ent(v){const t=String(v.text);if(!t)throw new Error("Type a password");const cs=[...t];let p=0;if(/[a-z]/.test(t))p+=26;if(/[A-Z]/.test(t))p+=26;if(/[0-9]/.test(t))p+=10;if(cs.some(c=>!/[A-Za-z0-9]/.test(c)))p+=33;
 const bits=Math.round(cs.length*Math.log2(p)*100)/100;const lab=bits<28?"very weak":bits<36?"weak":bits<60?"fair":bits<128?"strong":"very strong";return{length:cs.length,pool:p,bits,rating:lab}}
const UB={KB:1000n,MB:1000000n,GB:1000000000n,TB:1000000000000n},US={Kbps:1000n,Mbps:1000000n,Gbps:1000000000n};
function dl(v){const a=String(v.size).trim(),b=String(v.speed).trim();if(!/^\d{1,12}$/.test(a)||!/^\d{1,12}$/.test(b))throw new Error("Size and speed must be whole numbers");if(!(v.su in UB)||!(v.pu in US))throw new Error("Unknown unit");if(BigInt(b)===0n)throw new Error("Speed must be above zero");
 const sec=(BigInt(a)*UB[v.su]*8n)/(BigInt(b)*US[v.pu]);if(sec>9007199254740991n)throw new Error("That would take too long to show");const s=Number(sec);const d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),r=s%60;
 const parts=[];if(d)parts.push(d+"d");if(d||h)parts.push(h+"h");if(d||h||m)parts.push(m+"m");parts.push(r+"s");return{seconds:s,text:parts.join(" ")}}
function nums(t){const k=String(t).split(/[\s,;]+/).filter(x=>x!=="");if(!k.length)throw new Error("Enter some numbers");if(k.length>10000)throw new Error("Up to 10000 numbers");return k.map(x=>{if(!/^-?\d+(\.\d+)?$/.test(x))throw new Error("\""+x+"\" is not a number");return Number(x)})}
const F=x=>String(x);
function med(v){const a=nums(v.list).sort((x,y)=>x-y);const n=a.length;const m=n%2?a[(n-1)/2]:(a[n/2-1]+a[n/2])/2;const c=new Map();for(const x of a)c.set(x,(c.get(x)||0)+1);const mx=Math.max(...c.values());
 const mode=mx===1?"none":[...c].filter(([k,q])=>q===mx).map(([k])=>F(k)).join(", ");return{count:n,median:m,mode,min:a[0],max:a[n-1],range:a[n-1]-a[0]}}
function sd(v){const a=nums(v.list);const n=a.length;const sample=v.kind==="sample";if(v.kind!=="sample"&&v.kind!=="population")throw new Error("Unknown kind");if(sample&&n<2)throw new Error("A sample needs at least 2 numbers");
 const mean=a.reduce((s,x)=>s+x,0)/n;const ss=a.reduce((s,x)=>s+(x-mean)*(x-mean),0);const va=ss/(sample?n-1:n);return{count:n,mean,variance:va,stdev:Math.sqrt(va)}}
const CALC={ent:wrap(ent),dl:wrap(dl),med:wrap(med),sd:wrap(sd)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
O=lambda *a:[(x,x) for x in a]
CA=[
('password-entropy-calculator','Password Entropy Calculator','ent','Estimate the strength of a password in bits from its length and the kinds of characters it uses. Runs here; nothing is sent.',[inp('text','Password','correct horse battery staple')],[('length','Characters'),('pool','Character pool'),('bits','Entropy (bits)'),('rating','Rating')],'Security'),
('download-time-calculator','Download Time Calculator','dl','Estimate how long a download takes from the file size and your speed.',[inp('size','File size','4'),S('su','Size unit',O('KB','MB','GB','TB'),'GB'),inp('speed','Speed','100'),S('pu','Speed unit',O('Kbps','Mbps','Gbps'),'Mbps')],[('seconds','Seconds'),('text','Time')],'Utilities'),
('median-mode-calculator','Median and Mode Calculator','med','Find the median, mode, range, smallest and largest of a list of numbers.',[inp('list','Numbers (comma, space or line separated)','3, 7, 7, 2, 9, 4','area')],[('count','Count'),('median','Median'),('mode','Mode'),('min','Smallest'),('max','Largest'),('range','Range')],'Utilities'),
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
<dl id="res" style="white-space:pre-wrap"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',LIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev25-pages.json','w'))
print(register(rows),'registered')
