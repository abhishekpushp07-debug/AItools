import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const pn=(t,l)=>{const s=String(t).trim();if(!/^\d+(\.\d+)?$/.test(s))throw new Error("Enter a number for "+l);const n=Number(s);if(!(n>0))throw new Error(l+" must be above zero");return n};
function ppi(v){const w=pn(v.w,"width"),h=pn(v.h,"height"),d=pn(v.d,"diagonal");if(w>100000||h>100000)throw new Error("Pixels must be 100000 or less");const p=Math.sqrt(w*w+h*h)/d;return{ppi:p,dot:25.4/p}}
const RC={black:0,brown:1,red:2,orange:3,yellow:4,green:5,blue:6,violet:7,grey:8,white:9};
const RM=Object.assign({},RC,{gold:-1,silver:-2});
const RT={brown:1,red:2,green:0.5,blue:0.25,violet:0.1,grey:0.05,gold:5,silver:10};
function res(v){if(!(v.a in RC)||!(v.b in RC)||!(v.m in RM)||!(v.t in RT))throw new Error("Unknown color");const base=RC[v.a]*10+RC[v.b];const e=RM[v.m];const ohms=e>=0?base*Math.pow(10,e):base/Math.pow(10,-e);return{ohms,tolerance:RT[v.t],low:ohms*(1-RT[v.t]/100),high:ohms*(1+RT[v.t]/100)}}
function br(v){const a=String(v.mb).trim(),b=String(v.sec).trim();if(!/^\d{1,12}$/.test(a)||!/^\d{1,9}$/.test(b))throw new Error("Use whole numbers");if(BigInt(b)===0n)throw new Error("Duration must be above zero");const k=(BigInt(a)*8000n)/BigInt(b);return{kbps:Number(k)}}
const K=100*3.785411784/1.609344;
function mpg(v){const x=pn(v.x,"the value");if(v.mode==="m2l")return{result:K/x};if(v.mode==="l2m")return{result:K/x};throw new Error("Unknown mode")}
const CALC={ppi:wrap(ppi),res:wrap(res),br:wrap(br),mpg:wrap(mpg)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
O=lambda *a:[(x,x) for x in a]
C10=O('black','brown','red','orange','yellow','green','blue','violet','grey','white')
CA=[
('resistor-color-code-calculator','Resistor Color Code Calculator','res','Read the value of a 4-band resistor from its colors.',[S('a','Band 1',C10,'yellow'),S('b','Band 2',C10,'violet'),S('m','Multiplier',C10+[('gold','gold'),('silver','silver')],'red'),S('t','Tolerance',O('brown','red','green','blue','violet','grey','gold','silver'),'gold')],[('ohms','Ohms'),('tolerance','Tolerance (%)'),('low','Lowest (ohms)'),('high','Highest (ohms)')],'Utilities'),
('bitrate-calculator','Video Bitrate Calculator','br','Work out the average bitrate in kbps from a file size in MB and a duration in seconds.',[inp('mb','File size (MB, 1 MB = 1,000,000 bytes)','700'),inp('sec','Duration (seconds)','5400')],[('kbps','Bitrate (kbps)')],'Media'),
('mpg-l100km-converter','MPG to L/100km Converter','mpg','Convert US miles per gallon to litres per 100 km. The same formula converts back.',[inp('x','Value','30'),S('mode','From',[('m2l','MPG (US) to L/100km'),('l2m','L/100km to MPG (US)')],'m2l')],[('result','Result')],'Utilities'),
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
json.dump(meta,open('/tmp/pw/dev26-pages.json','w'))
print(register(rows),'registered')
