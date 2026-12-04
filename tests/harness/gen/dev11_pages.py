import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']

nums=r'''
const E=m=>({error:m});
const L_=["0001101","0011001","0010011","0111101","0100011","0110001","0101111","0111011","0110111","0001011"];
const G_=["0100111","0110011","0011011","0100001","0011101","0111001","0000101","0010001","0001001","0010111"];
const R_=L_.map(c=>c.replace(/[01]/g,d=>d==="0"?"1":"0"));
const PAR=["LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG","LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL"];
const C39={"0":"nnnwwnwnn","1":"wnnwnnnnw","2":"nnwwnnnnw","3":"wnwwnnnnn","4":"nnnwwnnnw","5":"wnnwwnnnn","6":"nnwwwnnnn","7":"nnnwnnwnw","8":"wnnwnnwnn","9":"nnwwnnwnn","A":"wnnnnwnnw","B":"nnwnnwnnw","C":"wnwnnwnnn","D":"nnnnwwnnw","E":"wnnnwwnnn","F":"nnwnwwnnn","G":"nnnnnwwnw","H":"wnnnnwwnn","I":"nnwnnwwnn","J":"nnnnwwwnn","K":"wnnnnnnww","L":"nnwnnnnww","M":"wnwnnnnwn","N":"nnnnwnnww","O":"wnnnwnnwn","P":"nnwnwnnwn","Q":"nnnnnnwww","R":"wnnnnnwwn","S":"nnwnnnwwn","T":"nnnnwnwwn","U":"wwnnnnnnw","V":"nwwnnnnnw","W":"wwwnnnnnn","X":"nwnnwnnnw","Y":"wwnnwnnnn","Z":"nwwnwnnnn","-":"nwnnnnwnw",".":"wwnnnnwnn"," ":"nwwnnnwnn","$":"nwnwnwnnn","/":"nwnwnnnwn","+":"nwnnnwnwn","%":"nnnwnwnwn","*":"nwnnwnwnn"};
function c39bits(ch){return C39[ch].split("").map((t,i)=>(i%2===0?"1":"0").repeat(t==="w"?3:1)).join("")}
function chk(d,n,wOdd){let s=0;for(let i=0;i<n;i++){const w=((i+1)%2===1)?wOdd:(4-wOdd);s+=Number(d[i])*w}return (10-s%10)%10}
function ean(code){const t=String(code);if(!/^(\d{12}|\d{13})$/.test(t))return E("Enter 12 or 13 digits");
 const c=chk(t,12,1);if(t.length===13&&Number(t[12])!==c)return E("Check digit should be "+c);
 const full=t.slice(0,12)+c;const par=PAR[Number(full[0])];let b="101";
 for(let i=0;i<6;i++){const d=Number(full[i+1]);b+=par[i]==="L"?L_[d]:G_[d]}
 b+="01010";for(let i=7;i<13;i++)b+=R_[Number(full[i])];b+="101";return{code:full,check:c,bars:b,modules:b.length}}
function upc(code){const t=String(code);if(!/^(\d{11}|\d{12})$/.test(t))return E("Enter 11 or 12 digits");
 const c=chk(t,11,3);if(t.length===12&&Number(t[11])!==c)return E("Check digit should be "+c);
 const full=t.slice(0,11)+c;let b="101";for(let i=0;i<6;i++)b+=L_[Number(full[i])];b+="01010";for(let i=6;i<12;i++)b+=R_[Number(full[i])];b+="101";
 return{code:full,check:c,bars:b,modules:b.length}}
function c39(code){const t=String(code).toUpperCase();if(!t)return E("Enter some text");
 for(const ch of t){if(ch==="*"||!(ch in C39))return E("Code 39 allows A-Z, 0-9, space and - . $ / + %")}
 const s="*"+t+"*";const b=s.split("").map(c39bits).join("0");return{code:t,check:"n/a",bars:b,modules:b.length}}
const CALC={
 eanbc(v){return ean(v.code)},upcbc(v){return upc(v.code)},
 barcode(v){if(v.type==="ean13")return ean(v.code);if(v.type==="upca")return upc(v.code);if(v.type==="code39")return c39(v.code);return E("Choose a barcode type")}
};
function compute(kind,v){return CALC[kind](v)}
'''
PREV='''<div id="bcprev" style="margin-top:12px"></div>
<script>
function bcDraw(){const r=window.__calc.compute(window.__calc.kind,window.__calc.vals());const c=document.getElementById("bcprev");
 if(!r||r.error||!r.bars){c.innerHTML="";return}
 const b=r.bars,q=10;let d="",x=0;while(x<b.length){if(b[x]==="1"){let e=x;while(e<b.length&&b[e]==="1")e++;d+="M"+(x+q)+" 0h"+(e-x)+"v60h-"+(e-x)+"z";x=e}else x++}
 const w=b.length+2*q;c.innerHTML='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' 60" preserveAspectRatio="none" style="max-width:100%;width:420px;height:110px"><rect width="'+w+'" height="60" fill="#fff"/><path d="'+d+'" fill="#000"/></svg>'}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",bcDraw);e.addEventListener("change",bcDraw)});bcDraw();
</script>'''

OUT=[('code','Full code'),('check','Check digit'),('modules','Width (modules)'),('bars','Bars (1 = black)')]
CA=[
 ('ean-barcode','EAN-13 Barcode Generator','eanbc','Make an EAN-13 barcode from 12 digits (the check digit is added) or check a full 13-digit code.',[inp('code','Digits','590123412345')],OUT,'Utilities','util'),
 ('upc-barcode','UPC-A Barcode Generator','upcbc','Make a UPC-A barcode from 11 digits (the check digit is added) or check a full 12-digit code.',[inp('code','Digits','03600029145')],OUT,'Utilities','util'),
 ('barcode-generator','Barcode Generator','barcode','Make EAN-13, UPC-A or Code 39 barcodes with a live preview. Everything is drawn in your browser.',[inp('type','Type','ean13','select',[('ean13','EAN-13'),('upca','UPC-A'),('code39','Code 39')]),inp('code','Value','590123412345')],OUT,'Utilities','util'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat,dirn in CA:
    path='%s/%s.html'%(dirn,slug);h=head(name,desc,path,name)
    lib=nums
    qrdiv=''
    extra=PREV
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
%s
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script>%s</body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),qrdiv,JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',lib),extra)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',dirn+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev11-pages.json','w'))
print(register(rows),'registered')
