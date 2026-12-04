import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const enc=s=>new TextEncoder().encode(s);
const dec=b=>{try{return new TextDecoder("utf-8",{fatal:true}).decode(b)}catch(e){throw new Error("The decoded bytes are not valid UTF-8 text")}};
const B85="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~";
function w32(b,i,k){let n=0;for(let j=0;j<4;j++)n=n*256+(j<k?b[i+j]:0);return n}
function enc85(b,a){let o="";for(let i=0;i<b.length;i+=4){const k=Math.min(4,b.length-i);let n=w32(b,i,k);let d=[];
  if(a&&k===4&&n===0){o+="z";continue}
  for(let j=0;j<5;j++){d.unshift(n%85);n=Math.floor(n/85)}
  const ch=a?d.map(x=>String.fromCharCode(33+(x%85))):d.map(x=>B85[x]);
  if(a){let m=w32(b,i,k);d=[];for(let j=0;j<5;j++){d.unshift(m%85);m=Math.floor(m/85)}o+=d.slice(0,k+1).map(x=>String.fromCharCode(33+x)).join("")}
  else o+=ch.slice(0,k+1).join("")}return o}
function dec85(s,a){let t=s;if(a)t=t.replace(/[ \t\n\r\v]/g,"");const out=[];const val=a?c=>{const x=c.charCodeAt(0)-33;if(x<0||x>84)throw new Error("Character "+c+" is not valid here");return x}:c=>{const x=B85.indexOf(c);if(x<0)throw new Error("Character "+c+" is not valid here");return x};
 let g=[];const flush=(m)=>{if(m===1)throw new Error("The text ends in the middle of a group");const pad=a?84:84;const d=g.slice();while(d.length<5)d.push(pad);let n=0;for(const x of d)n=n*85+x;if(n>4294967295)throw new Error("A group is too large to be valid");
  const by=[n>>>24&255,n>>>16&255,n>>>8&255,n&255];for(let j=0;j<(m===5?4:m-1);j++)out.push(by[j]);g=[]};
 for(const c of t){if(a&&c==="z"){if(g.length)throw new Error("z must stand alone");out.push(0,0,0,0);continue}g.push(val(c));if(g.length===5)flush(5)}
 if(g.length)flush(g.length);return Uint8Array.from(out)}
function b85(v){const t=String(v.text);if(!t)throw new Error("Type something");const m=v.mode;
 if(m==="e85")return{result:enc85(enc(t),false)};if(m==="d85")return{result:dec(dec85(t.trim(),false))};if(m==="ea")return{result:enc85(enc(t),true)};if(m==="da")return{result:dec(dec85(t.trim(),true))};throw new Error("Unknown mode")}
const B58="123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";
function b58(v){const t=String(v.text);if(!t)throw new Error("Type something");
 if(v.mode==="e"){const b=enc(t);let z=0;while(z<b.length&&b[z]===0)z++;let n=0n;for(const x of b)n=n*256n+BigInt(x);let s="";while(n>0n){s=B58[Number(n%58n)]+s;n/=58n}return{result:"1".repeat(z)+s}}
 if(v.mode==="d"){const s=t.trim();let z=0;while(z<s.length&&s[z]==="1")z++;let n=0n;for(const c of s){const x=B58.indexOf(c);if(x<0)throw new Error("Character "+c+" is not in the Base58 alphabet");n=n*58n+BigInt(x)}
  const h=[];while(n>0n){h.unshift(Number(n%256n));n/=256n}return{result:dec(Uint8Array.from(Array(z).fill(0).concat(h)))}}throw new Error("Unknown mode")}
const BASE=36,TMIN=1,TMAX=26,SKEW=38,DAMP=700;
function adapt(d,n,f){d=f?Math.floor(d/DAMP):d>>1;d+=Math.floor(d/n);let k=0;while(d>((BASE-TMIN)*TMAX>>1)){d=Math.floor(d/(BASE-TMIN));k+=BASE}return k+Math.floor((BASE-TMIN+1)*d/(d+SKEW))}
const dg=d=>String.fromCharCode(d<26?97+d:22+d);
function pEnc(s){const cp=[...s].map(c=>c.codePointAt(0));let o=cp.filter(c=>c<128).map(c=>String.fromCharCode(c)).join("");const b=o.length;let h=b;if(b)o+="-";let n=128,d=0,bias=72;
 while(h<cp.length){let m=Infinity;for(const c of cp)if(c>=n&&c<m)m=c;d+=(m-n)*(h+1);n=m;for(const c of cp){if(c<n)d++;if(c===n){let q=d;for(let k=BASE;;k+=BASE){const t=k<=bias?TMIN:k>=bias+TMAX?TMAX:k-bias;if(q<t)break;o+=dg(t+(q-t)%(BASE-t));q=Math.floor((q-t)/(BASE-t))}o+=dg(q);bias=adapt(d,h+1,h===b);d=0;h++}}d++;n++}return o}
function pDec(s){const i=s.lastIndexOf("-");const out=i>0?[...s.slice(0,i)].map(c=>{if(c.charCodeAt(0)>127)throw new Error("Bad punycode");return c.codePointAt(0)}):[];let n=128,ii=0,bias=72;let p=i>0?i+1:0;
 while(p<s.length){const old=ii;let w=1;for(let k=BASE;;k+=BASE){if(p>=s.length)throw new Error("Bad punycode");const c=s.charCodeAt(p++);const dgt=c>=48&&c<=57?c-22:c>=65&&c<=90?c-65:c>=97&&c<=122?c-97:99;if(dgt>=BASE)throw new Error("Bad punycode");ii+=dgt*w;const t=k<=bias?TMIN:k>=bias+TMAX?TMAX:k-bias;if(dgt<t)break;w*=BASE-t}
  bias=adapt(ii-old,out.length+1,old===0);n+=Math.floor(ii/(out.length+1));ii%=out.length+1;if(n>0x10FFFF)throw new Error("Bad punycode");out.splice(ii,0,n);ii++}return String.fromCodePoint(...out)}
function puny(v){const t=String(v.text).trim();if(!t)throw new Error("Type a domain or word");const L=t.split(".");
 if(v.mode==="e")return{result:L.map(l=>/^[\x00-\x7f]*$/.test(l)?l:"xn--"+pEnc(l)).join(".")};
 if(v.mode==="d")return{result:L.map(l=>/^xn--/i.test(l)&&l.length>4?pDec(l.slice(4)):l).join(".")};throw new Error("Unknown mode")}
const UU=n=>String.fromCharCode(n?32+n:96);
function uue(v){const t=String(v.text);if(!t)throw new Error("Type something");const b=enc(t);const lines=[];
 for(let i=0;i<b.length;i+=45){const c=b.slice(i,i+45);let s=UU(c.length);for(let j=0;j<c.length;j+=3){const x=c[j],y=j+1<c.length?c[j+1]:0,z=j+2<c.length?c[j+2]:0;
  s+=UU(x>>2)+UU(((x&3)<<4)|(y>>4))+UU(((y&15)<<2)|(z>>6))+UU(z&63)}lines.push(s)}
 return{result:"begin 644 data.txt\n"+lines.join("\n")+"\n`\nend",bytes:b.length}}
const CALC={b85:wrap(b85),b58:wrap(b58),puny:wrap(puny),uue:wrap(uue)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('base85-encoder-decoder','Base85 Encoder and Decoder','b85','Encode text to Base85 (RFC 1924 or Ascii85) and decode it back.',[inp('text','Text','Hello, World!','area'),S('mode','Mode',[('e85','Encode, Base85 (RFC 1924)'),('d85','Decode, Base85 (RFC 1924)'),('ea','Encode, Ascii85'),('da','Decode, Ascii85')],'e85')],[('result','Result')],'Developer'),
('base58-encoder-decoder','Base58 Encoder and Decoder','b58','Encode text to Base58 (Bitcoin alphabet) and decode it back.',[inp('text','Text','Hello, World!','area'),S('mode','Mode',[('e','Encode'),('d','Decode')],'e')],[('result','Result')],'Developer'),
('punycode-converter','Punycode Converter','puny','Convert international domain names to xn-- form and back.',[inp('text','Domain or word','bücher.example','area'),S('mode','Mode',[('e','To Punycode'),('d','To Unicode')],'e')],[('result','Result')],'Developer'),
('uuencode-encoder','UUencode Encoder','uue','Encode text as a UUencoded block.',[inp('text','Text','The quick brown fox jumps over the lazy dog.','area')],[('result','UUencoded'),('bytes','Bytes')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev24-pages.json','w'))
print(register(rows),'registered')
