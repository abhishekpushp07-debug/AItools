import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const int=(t,l,lo,hi)=>{const s=String(t).trim();if(!/^\d+$/.test(s))throw new Error("Enter a whole number for "+l);const n=Number(s);if(n<lo||n>hi)throw new Error(l+" must be "+lo+" to "+hi);return n};
function fib(v){const n=int(v.n,"n",0,5000);let a=0n,b=1n;for(let i=0;i<n;i++){[a,b]=[b,a+b]}const s=a.toString();return{value:s,digits:s.length,even:a%2n===0n?"yes":"no"}}
function gray(v){const s=String(v.bits).trim();if(!/^[01]{1,64}$/.test(s))throw new Error("Enter 1 to 64 binary digits (0 and 1)");const b=BigInt("0b"+s),w=s.length;let r;
 if(v.mode==="b2g")r=b^(b>>1n);else if(v.mode==="g2b"){r=0n;let x=b;while(x>0n){r^=x;x>>=1n}}else throw new Error("Unknown mode");
 return{result:r.toString(2).padStart(w,"0"),decimal:r.toString()}}
function bcd(v){const t=String(v.text);
 if(v.mode==="d2b"){const s=t.trim();if(!/^\d{1,30}$/.test(s))throw new Error("Enter 1 to 30 decimal digits");return{result:[...s].map(c=>(+c).toString(2).padStart(4,"0")).join(" ")}}
 if(v.mode==="b2d"){const s=t.replace(/\s/g,"");if(!/^[01]+$/.test(s)||s.length%4)throw new Error("Enter binary digits in groups of 4");let o="";for(let i=0;i<s.length;i+=4){const d=parseInt(s.slice(i,i+4),2);if(d>9)throw new Error("Group "+(i/4+1)+" is above 9, so it is not BCD");o+=d}return{result:o}}
 throw new Error("Unknown mode")}
function ncr(v){const n=int(v.n,"n",0,1000),r=int(v.r,"r",0,1000);if(r>n)throw new Error("r cannot be bigger than n");let p=1n;for(let i=0;i<r;i++)p*=BigInt(n-i);let f=1n;for(let i=2;i<=r;i++)f*=BigInt(i);const c=p/f;return{npr:p.toString(),ncr:c.toString(),digits:c.toString().length}}
function pal(v){const t=String(v.text);let s=[...t];if(v.mode==="loose")s=[...t.toLowerCase()].filter(c=>/[\p{L}\p{N}]/u.test(c));else if(v.mode!=="strict")throw new Error("Unknown mode");
 if(!s.length)throw new Error("Type some text");const r=s.slice().reverse();return{palindrome:s.join("")===r.join("")?"yes":"no",checked:s.join(""),length:s.length}}
const CALC={fib:wrap(fib),gray:wrap(gray),bcd:wrap(bcd),ncr:wrap(ncr),pal:wrap(pal)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('fibonacci-calculator','Fibonacci Number Calculator','fib','Get the nth Fibonacci number exactly, up to n = 5000.',[inp('n','n','100')],[('value','F(n)'),('digits','Digits'),('even','Even')],'Utilities'),
('gray-code-converter','Gray Code Converter','gray','Convert a binary number to Gray code and back.',[inp('bits','Binary digits','101101'),S('mode','Direction',[('b2g','Binary to Gray'),('g2b','Gray to binary')],'b2g')],[('result','Result'),('decimal','As decimal')],'Developer'),
('bcd-converter','BCD Converter','bcd','Convert decimal digits to binary coded decimal (4 bits per digit) and back.',[inp('text','Input','1996'),S('mode','Direction',[('d2b','Decimal to BCD'),('b2d','BCD to decimal')],'d2b')],[('result','Result')],'Developer'),
('combinations-permutations-calculator','Combinations and Permutations Calculator','ncr','Work out nCr and nPr exactly for n up to 1000.',[inp('n','n','10'),inp('r','r','3')],[('ncr','Combinations nCr'),('npr','Permutations nPr'),('digits','Digits in nCr')],'Utilities'),
('palindrome-checker','Palindrome Checker','pal','Check if text reads the same backwards, strictly or ignoring case, spaces and punctuation.',[inp('text','Text','A man, a plan, a canal: Panama','area'),S('mode','Check',[('loose','Ignore case and punctuation'),('strict','Exact characters')],'loose')],[('palindrome','Palindrome'),('checked','Text checked'),('length','Characters')],'Text'),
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
json.dump(meta,open('/tmp/pw/dev21-pages.json','w'))
print(register(rows),'registered')
