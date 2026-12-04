import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel_enc.txt').read(),{},ns);JSENC=ns['JS']
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
HEX=r'''
const E=m=>{throw new Error(m)};
function hexview(t,o){const w=+o.width||16,b=new TextEncoder().encode(t);const h=n=>{const s=n.toString(16);return o.upper?s.toUpperCase():s};const L=[];
 for(let i=0;i<b.length;i+=w){const ch=Array.from(b.slice(i,i+w));const hx=ch.map(x=>h(x).padStart(2,"0")).join(" ");const as=ch.map(x=>x>=32&&x<=126?String.fromCharCode(x):".").join("");
  L.push(h(i).padStart(8,"0")+"  "+hx.padEnd(w*3-1," ")+"  |"+as+"|")}return L.join("\n")}
function convert(t,o){return hexview(t,o||{})}
'''
NUMS=r'''
const E=m=>({error:m});
const PHI=(1+Math.sqrt(5))/2;
function pn(s){s=String(s).trim();return /^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(s)?parseFloat(s):NaN}
function hexc(s){s=String(s).trim().replace(/^#/,"");if(/^[0-9a-fA-F]{3}$/.test(s))s=s.replace(/./g,"$&$&");if(!/^[0-9a-fA-F]{6}$/.test(s))return null;return[0,2,4].map(i=>parseInt(s.slice(i,i+2),16))}
function lum(c){const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])}
const ip=n=>[n>>>24,(n>>>16)&255,(n>>>8)&255,n&255].join(".");
const CALC={
 url(v){let u;const raw=String(v.url).trim();const au=(raw.split("://")[1]||"").split(/[\/?#]/)[0];if(/\s/.test(au))return E("Invalid URL. The host cannot contain spaces");try{u=new URL(raw)}catch(e){return E("Invalid URL. Include the scheme, for example https://example.com")}
  return{protocol:u.protocol,username:u.username,password:u.password,host:u.host,hostname:u.hostname,port:u.port,origin:u.origin,pathname:u.pathname,search:u.search,hash:u.hash}},
 contrast(v){const a=hexc(v.fg),b=hexc(v.bg);if(!a||!b)return E("Enter colors as hex, like #1a2b3c or #abc");const x=lum(a),y=lum(b);const r=(Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);const P=t=>r>=t?"Pass":"Fail";
  return{ratio:r,aa:P(4.5),aalarge:P(3),aaa:P(7),aaalarge:P(4.5)}},
 golden(v){const x=pn(v.value);if(!(x>0)||!isFinite(x))return E("Enter a positive number");let l;if(v.part==="short")l=x*PHI;else if(v.part==="whole")l=x/PHI;else l=x;const s=l/PHI;return{long:l,short:s,whole:l+s}},
 cidr(v){const m=String(v.cidr).trim().match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\/(\d{1,2})$/);if(!m)return E("Enter a CIDR like 192.168.0.0/24");const o=m.slice(1,5).map(Number),p=+m[5];if(o.some(x=>x>255)||p>32)return E("Invalid CIDR");
  const np=pn(v.newprefix);if(!Number.isInteger(np)||np<p||np>32)return E("New prefix must be a whole number from "+p+" to 32");
  const base=(((o[0]<<24)|(o[1]<<16)|(o[2]<<8)|o[3])>>>0);const mask=p===0?0:((0xFFFFFFFF<<(32-p))>>>0);const net=(base&mask)>>>0;const size=Math.pow(2,32-np),count=Math.pow(2,np-p);
  const L=[];for(let i=0;i<Math.min(count,16);i++)L.push(ip((net+i*size)>>>0)+"/"+np);
  return{network:ip(net)+"/"+p,count:count,size:size,first:L[0],last:ip((net+(count-1)*size)>>>0)+"/"+np,list:L.join(", ")+(count>16?", ...":"")}}
};
function compute(kind,v){return CALC[kind](v)}
'''
TX=[('hex-viewer','Hex Viewer','hexview','See the UTF-8 bytes of any text as a hex dump with offsets and ASCII.',
 '<label>Bytes per row <select class="opt" name="width"><option value="16">16</option><option value="8">8</option><option value="32">32</option></select></label><label><input type="checkbox" class="opt" name="upper"> Uppercase hex</label>','Hello, World! \u00e9\u65e5')]
SEL=lambda opts:opts
CA=[
 ('url-parser','URL Parser','url','Split a URL into protocol, host, port, path, query and hash.',[inp('url','URL','https://user:pw@Example.com:8080/a/b?x=1&y=2#top')],[('protocol','Protocol'),('username','Username'),('password','Password'),('host','Host'),('hostname','Hostname'),('port','Port'),('origin','Origin'),('pathname','Path'),('search','Query string'),('hash','Hash')]),
 ('contrast-checker','Contrast Checker','contrast','Check the WCAG contrast ratio between two colors.',[inp('fg','Text color','#1a2b3c'),inp('bg','Background','#ffffff')],[('ratio','Contrast ratio'),('aa','AA normal text (4.5)'),('aalarge','AA large text (3)'),('aaa','AAA normal text (7)'),('aaalarge','AAA large text (4.5)')]),
 ('golden-ratio-calculator','Golden Ratio Calculator','golden','Find the other parts of a golden-ratio split from one length.',[inp('value','Length','100'),inp('part','Given length is','long','select',[('long','The longer part'),('short','The shorter part'),('whole','The whole')])],[('long','Longer part'),('short','Shorter part'),('whole','Whole')]),
 ('cidr-splitter','CIDR Splitter','cidr','Split an IPv4 CIDR block into smaller subnets.',[inp('cidr','CIDR block','192.168.0.0/24'),inp('newprefix','New prefix length','26')],[('network','Network'),('count','Subnets'),('size','Addresses per subnet'),('first','First subnet'),('last','Last subnet'),('list','First 16 subnets')]),
]
rows=[];meta=[]
for slug,name,kind,desc,ctl,sample in TX:
    path='dev/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Paste here" style="min-height:140px">%s</textarea>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:140px;font-family:monospace;white-space:pre"></textarea>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JSENC.replace('%KIND%',json.dumps(kind)).replace('%LIB%',HEX))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Developer',desc]);meta.append(['tx','dev/'+slug,kind])
for slug,name,kind,desc,fields,out in CA:
    path='dev/%s.html'%slug;h=head(name,desc,path,name)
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
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',NUMS))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Developer',desc]);meta.append(['ca','dev/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev3-pages.json','w'))
print(register(rows),'registered')
