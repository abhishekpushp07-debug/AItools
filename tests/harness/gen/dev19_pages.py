import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
IB={"GB":22,"DE":22,"FR":27,"ES":24,"IT":27,"NL":18,"BE":16,"CH":21,"AT":20,"IE":22,"PT":25}
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const IB=%IB%;
function luhn(v){const s=String(v.value).replace(/[ -]/g,"");if(!/^\d{2,30}$/.test(s))throw new Error("Enter 2 to 30 digits (spaces and hyphens are fine)");
 const sum=(str,start)=>{let t=0,dbl=start;for(let i=str.length-1;i>=0;i--){let d=+str[i];if(dbl){d*=2;if(d>9)d-=9}t+=d;dbl=!dbl}return t};
 return{valid:sum(s,false)%10===0?"yes":"no",expected:String((10-sum(s.slice(0,-1),true)%10)%10),digits:s.length}}
function isbn(v){const s=String(v.value).replace(/[ -]/g,"").toUpperCase();
 if(/^\d{9}[\dX]$/.test(s)){let t=0;for(let i=0;i<10;i++)t+=(10-i)*(s[i]==="X"?10:+s[i]);const ok=t%11===0;
  let i13="n/a";if(ok){const b="978"+s.slice(0,9);let u=0;for(let i=0;i<12;i++)u+=(+b[i])*(i%2?3:1);i13=b+String((10-u%10)%10)}
  return{valid:ok?"yes":"no",type:"ISBN-10",isbn10:ok?s:"n/a",isbn13:i13}}
 if(/^\d{13}$/.test(s)){let t=0;for(let i=0;i<13;i++)t+=(+s[i])*(i%2?3:1);const ok=t%10===0;let i10="n/a";
  if(ok&&s.startsWith("978")){const b=s.slice(3,12);let u=0;for(let i=0;i<9;i++)u+=(10-i)*(+b[i]);const c=(11-u%11)%11;i10=b+(c===10?"X":String(c))}
  return{valid:ok?"yes":"no",type:"ISBN-13",isbn10:i10,isbn13:ok?s:"n/a"}}
 throw new Error("An ISBN has 10 or 13 characters")}
function iban(v){const s=String(v.value).replace(/ /g,"").toUpperCase();if(!/^[A-Z]{2}\d\d[A-Z0-9]{11,30}$/.test(s))throw new Error("Use letters for the country, 2 check digits, then the account part");
 const r=s.slice(4)+s.slice(0,4);let m=0;for(const ch of r){const d=/\d/.test(ch)?ch:String(ch.charCodeAt(0)-55);for(const x of d)m=(m*10+(+x))%97}
 const cc=s.slice(0,2),exp=IB[cc];const lenok=exp===undefined||exp===s.length;
 return{valid:(m===1&&lenok)?"yes":"no",country:cc,length:s.length,expected:exp===undefined?"n/a":exp,formatted:s.replace(/(.{4})/g,"$1 ").trim()}}
let T=null;function tab(){if(T)return T;T=[];for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?(0xEDB88320^(c>>>1)):c>>>1;T.push(c>>>0)}return T}
function crc(v){const b=new TextEncoder().encode(String(v.text));const t=tab();let c=0xFFFFFFFF;for(const x of b)c=t[(c^x)&255]^(c>>>8);c=(c^0xFFFFFFFF)>>>0;
 let a=1,s=0;for(const x of b){a=(a+x)%65521;s=(s+a)%65521}const ad=((s*65536)+a)>>>0;
 return{crc32:c.toString(16).padStart(8,"0"),adler32:ad.toString(16).padStart(8,"0"),bytes:b.length}}
const CALC={luhn:wrap(luhn),isbn:wrap(isbn),iban:wrap(iban),crc:wrap(crc)};
function compute(kind,v){return CALC[kind](v)}
'''.replace('%IB%',json.dumps(IB,separators=(',',':')))
CA=[
('luhn-validator','Luhn Check Digit Validator','luhn','Check a card or ID number with the Luhn formula and see which last digit would make it valid.',[inp('value','Number','4539 1488 0343 6467')],[('valid','Passes Luhn'),('expected','Correct last digit'),('digits','Digits')],'Utilities'),
('isbn-validator','ISBN Validator and Converter','isbn','Check an ISBN-10 or ISBN-13 and convert between them.',[inp('value','ISBN','978-0-306-40615-7')],[('valid','Valid'),('type','Format'),('isbn10','ISBN-10'),('isbn13','ISBN-13')],'Utilities'),
('iban-validator','IBAN Validator','iban','Check an IBAN with the mod 97 rule and the country length.',[inp('value','IBAN','GB82 WEST 1234 5698 7654 32')],[('valid','Valid'),('country','Country code'),('length','Length'),('expected','Expected length'),('formatted','Formatted')],'Utilities'),
('crc32-adler32-calculator','CRC32 and Adler-32 Calculator','crc','Get the CRC32 and Adler-32 checksums of some text (UTF-8).',[inp('text','Text','hello world','area')],[('crc32','CRC32 (hex)'),('adler32','Adler-32 (hex)'),('bytes','Bytes')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev19-pages.json','w'))
print(register(rows),'registered')
