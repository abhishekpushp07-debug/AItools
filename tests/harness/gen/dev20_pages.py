import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const big=(t,l)=>{const s=String(t).trim();if(!/^-?\d+$/.test(s))throw new Error("Enter a whole number for "+l);return BigInt(s)};
const sg=n=>(n<0n?"-":"")
function bitw(v){const a=big(v.a,"A"),op=v.op;let r;
 if(op==="not")r=~a;else{const b=big(v.b,"B");if(op==="and")r=a&b;else if(op==="or")r=a|b;else if(op==="xor")r=a^b;
  else if(op==="shl"||op==="shr"){if(b<0n||b>256n)throw new Error("Shift by 0 to 256");r=op==="shl"?a<<b:a>>b}else throw new Error("Unknown operation")}
 const ab=r<0n?-r:r;return{dec:r.toString(),hex:sg(r)+"0x"+ab.toString(16),bin:sg(r)+"0b"+ab.toString(2)}}
const lp=y=>(y%4===0&&y%100!==0)||y%400===0;
function leap(v){const y=Number(String(v.year).trim()),z=Number(String(v.year2).trim());if(!Number.isInteger(y)||y<1||y>9999)throw new Error("Year must be 1 to 9999");if(!Number.isInteger(z)||z<y||z>9999)throw new Error("Second year must be from the first year to 9999");
 let nx=y;while(!lp(nx))nx++;let c=0;for(let i=y;i<=z;i++)if(lp(i))c++;return{leap:lp(y)?"yes":"no",next:nx,count:c}}
function collatz(v){const s=String(v.n).trim();if(!/^\d+$/.test(s))throw new Error("Enter a whole number from 1 to 1000000000");let n=Number(s);if(n<1||n>1e9)throw new Error("Enter a whole number from 1 to 1000000000");
 const seq=[n];let mx=n;while(n!==1){n=n%2===0?n/2:3*n+1;seq.push(n);if(n>mx)mx=n}
 return{steps:seq.length-1,peak:mx,sequence:seq.slice(0,30).join(", ")+(seq.length>30?", ...":"")}}
function ord(v){const n=big(v.n,"the number"),a=n<0n?-n:n,m=Number(a%100n);const k=Number(a%10n);const sfx=(m>=11&&m<=13)?"th":k===1?"st":k===2?"nd":k===3?"rd":"th";return{ordinal:n.toString()+sfx}}
const CALC={bitw:wrap(bitw),leap:wrap(leap),collatz:wrap(collatz),ord:wrap(ord)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('bitwise-calculator','Bitwise Calculator','bitw','AND, OR, XOR, NOT and shifts on whole numbers of any size, shown in decimal, hex and binary.',[inp('a','A','12'),S('op','Operation',[('and','A AND B'),('or','A OR B'),('xor','A XOR B'),('shl','A << B'),('shr','A >> B'),('not','NOT A')],'and'),inp('b','B','10')],[('dec','Decimal'),('hex','Hex'),('bin','Binary')],'Developer'),
('leap-year-checker','Leap Year Checker','leap','Check if a year is a leap year, find the next one and count leap years in a range.',[inp('year','Year','2024'),inp('year2','Count leap years up to','2100')],[('leap','Leap year'),('next','Next leap year (this year or later)'),('count','Leap years in range')],'Utilities'),
('collatz-sequence','Collatz Sequence Calculator','collatz','Follow the 3n+1 sequence of a number down to 1.',[inp('n','Starting number','27')],[('steps','Steps'),('peak','Highest value'),('sequence','First 30 terms')],'Utilities'),
('ordinal-number-converter','Ordinal Number Converter','ord','Turn a number into its ordinal form, like 1st, 22nd or 113th.',[inp('n','Number','21')],[('ordinal','Ordinal')],'Text'),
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
json.dump(meta,open('/tmp/pw/dev20-pages.json','w'))
print(register(rows),'registered')
