import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
GI={"node":["node_modules/","npm-debug.log*","yarn-error.log*",".npm/","dist/","coverage/"],
"python":["__pycache__/","*.py[cod]",".venv/","venv/","*.egg-info/",".pytest_cache/","build/"],
"java":["*.class","*.jar","*.war","target/","hs_err_pid*"],
"macos":[".DS_Store",".AppleDouble",".LSOverride","._*"],
"windows":["Thumbs.db","ehthumbs.db","Desktop.ini","$RECYCLE.BIN/"],
"jetbrains":[".idea/","*.iml","out/"],
"vscode":[".vscode/*","!.vscode/settings.json","*.code-workspace"],
"env":[".env",".env.*","!.env.example"]}
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const DIG="0123456789abcdefghijklmnopqrstuvwxyz";
function toBase(n,b){if(n===0n)return"0";let s="";let x=n<0n?-n:n;const B=BigInt(b);while(x>0n){s=DIG[Number(x%B)]+s;x/=B}return(n<0n?"-":"")+s}
function parseBase(t,b){let s=String(t).trim().toLowerCase();if(!s)throw new Error("Enter a number");let neg=false;if(s[0]==="-"){neg=true;s=s.slice(1)}if(!s)throw new Error("Enter a number");
 let n=0n;const B=BigInt(b);for(const ch of s){const d=DIG.indexOf(ch);if(d<0||d>=b)throw new Error("\""+ch+"\" is not a base "+b+" digit");n=n*B+BigInt(d)}return neg?-n:n}
function twos(v){const bits=Number(v.bits);if(![8,16,32,64].includes(bits))throw new Error("Unknown width");const t=String(v.value).trim();if(!/^-?\d+$/.test(t))throw new Error("Enter a whole number like -42");
 const n=BigInt(t),B=BigInt(bits),lo=-(1n<<(B-1n)),hi=(1n<<(B-1n))-1n;if(n<lo||n>hi)throw new Error("Out of range for "+bits+" bits ("+lo+" to "+hi+")");
 const u=n<0n?n+(1n<<B):n;return{binary:u.toString(2).padStart(bits,"0"),hex:u.toString(16).toUpperCase().padStart(bits/4,"0"),unsigned:u.toString()}}
function ieee(v){const t=String(v.value).trim();if(!/^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(t))throw new Error("Enter a decimal number like 0.1 or 1.5e-3");const x=Number(t);
 const d=new DataView(new ArrayBuffer(8));d.setFloat32(0,x);const h32=d.getUint32(0).toString(16).toUpperCase().padStart(8,"0");d.setFloat64(0,x);
 const h64=d.getUint32(0).toString(16).toUpperCase().padStart(8,"0")+d.getUint32(4).toString(16).toUpperCase().padStart(8,"0");d.setFloat32(0,x);const r32=d.getFloat32(0);
 return{f32:h32,f64:h64,f32value:String(r32),f64value:String(x)}}
const GI=%GI%;
const CALC={
 twos:wrap(twos),
 ieee:wrap(ieee),
 gi:wrap(v=>{const names=String(v.list).split(",").map(x=>x.trim().toLowerCase()).filter(x=>x!=="");if(!names.length)throw new Error("List at least one template");const seen=[];
  for(const n of names){if(!Object.prototype.hasOwnProperty.call(GI,n))throw new Error("No template named \""+n+"\"");if(!seen.includes(n))seen.push(n)}
  const text=seen.map(n=>"# "+n+"\n"+GI[n].join("\n")).join("\n\n");return{text,sections:seen.length,lines:text.split("\n").length}})
};
function compute(kind,v){return CALC[kind](v)}
'''.replace('%GI%',json.dumps(GI,separators=(',',':')))
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('twos-complement-converter','Two\'s Complement Converter','twos','Write a signed whole number as two\'s complement binary and hex for 8, 16, 32 or 64 bits.',[inp('value','Number','-42'),S('bits','Width',[(str(b),str(b)+' bits') for b in (8,16,32,64)],'8')],[('binary','Binary'),('hex','Hex'),('unsigned','As unsigned')],'Developer'),
('ieee754-float-converter','IEEE 754 Float Converter','ieee','See the 32-bit and 64-bit floating point bits of a decimal number, in hex, and the value that is really stored.',[inp('value','Decimal number','0.1')],[('f32','Float32 hex'),('f64','Float64 hex'),('f32value','Float32 stored value'),('f64value','Float64 stored value')],'Developer'),
('gitignore-generator','.gitignore Generator','gi','Build a .gitignore from templates: '+', '.join(GI)+'.',[inp('list','Templates (comma separated)','node,macos,vscode')],[('text','.gitignore'),('sections','Templates used'),('lines','Lines')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev18-pages.json','w'))
print(register(rows),'registered')
