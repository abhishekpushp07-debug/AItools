import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const u8=s=>new TextEncoder().encode(s);
const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
function primes(n){const o=[];for(let k=2;o.length<n;k++){let p=true;for(const q of o){if(q*q>k)break;if(k%q===0){p=false;break}}if(p)o.push(k)}return o}
function isqrt(n){if(n<2n)return n;let x=1n<<BigInt((n.toString(2).length>>1)+1);for(;;){const y=(x+n/x)>>1n;if(y>=x)return x;x=y}}
function icbrt(n){let x=1n<<BigInt(Math.ceil(n.toString(2).length/3)+1);for(;;){const y=(2n*x+n/(x*x))/3n;if(y>=x)return x;x=y}}
const P80=primes(80);
const K256=P80.slice(0,64).map(p=>Number(icbrt(BigInt(p)<<96n)&0xffffffffn));
const IV256=P80.slice(0,8).map(p=>Number(isqrt(BigInt(p)<<64n)&0xffffffffn));
const M64=(1n<<64n)-1n;
const K512=P80.map(p=>icbrt(BigInt(p)<<192n)&M64);
const IV512=P80.slice(0,8).map(p=>isqrt(BigInt(p)<<128n)&M64);
const IV384=P80.slice(8,16).map(p=>isqrt(BigInt(p)<<128n)&M64);
const MD5K=Array.from({length:64},(_,i)=>Math.floor(Math.abs(Math.sin(i+1))*4294967296)>>>0);
const MD5S=[].concat(...[[7,12,17,22],[5,9,14,20],[4,11,16,23],[6,10,15,21]].map(r=>[...r,...r,...r,...r]));
const rl=(x,c)=>((x<<c)|(x>>>(32-c)))>>>0, rr=(x,c)=>((x>>>c)|(x<<(32-c)))>>>0;
function pad(m,bs,lenBytes,le){const n=m.length;const tot=Math.ceil((n+1+lenBytes)/bs)*bs;const b=new Uint8Array(tot);b.set(m);b[n]=0x80;
 const bits=BigInt(n)*8n;for(let i=0;i<8;i++){const byte=Number((bits>>BigInt(8*i))&0xffn);if(le)b[tot-8+i]=byte;else b[tot-1-i]=byte}return b}
function md5(m){const b=pad(m,64,8,true);let a0=0x67452301,b0=0xefcdab89,c0=0x98badcfe,d0=0x10325476;
 for(let o=0;o<b.length;o+=64){const M=[];for(let i=0;i<16;i++)M.push((b[o+4*i]|(b[o+4*i+1]<<8)|(b[o+4*i+2]<<16)|(b[o+4*i+3]<<24))>>>0);
  let A=a0,B=b0,C=c0,D=d0;for(let i=0;i<64;i++){let F,g;if(i<16){F=(B&C)|(~B&D);g=i}else if(i<32){F=(D&B)|(~D&C);g=(5*i+1)%16}else if(i<48){F=B^C^D;g=(3*i+5)%16}else{F=C^(B|~D);g=(7*i)%16}
   F=(F+A+MD5K[i]+M[g])>>>0;A=D;D=C;C=B;B=(B+rl(F,MD5S[i]))>>>0}
  a0=(a0+A)>>>0;b0=(b0+B)>>>0;c0=(c0+C)>>>0;d0=(d0+D)>>>0}
 const r=new Uint8Array(16);[a0,b0,c0,d0].forEach((w,i)=>{for(let j=0;j<4;j++)r[4*i+j]=(w>>>(8*j))&255});return r}
function sha1(m){const b=pad(m,64,8,false);let h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0];
 for(let o=0;o<b.length;o+=64){const w=[];for(let i=0;i<16;i++)w.push(((b[o+4*i]<<24)|(b[o+4*i+1]<<16)|(b[o+4*i+2]<<8)|b[o+4*i+3])>>>0);for(let i=16;i<80;i++)w.push(rl(w[i-3]^w[i-8]^w[i-14]^w[i-16],1));
  let [a,bb,c,d,e]=h;for(let i=0;i<80;i++){let f,k;if(i<20){f=(bb&c)|(~bb&d);k=0x5a827999}else if(i<40){f=bb^c^d;k=0x6ed9eba1}else if(i<60){f=(bb&c)|(bb&d)|(c&d);k=0x8f1bbcdc}else{f=bb^c^d;k=0xca62c1d6}
   const t=(rl(a,5)+(f>>>0)+e+k+w[i])>>>0;e=d;d=c;c=rl(bb,30);bb=a;a=t}
  h=[h[0]+a,h[1]+bb,h[2]+c,h[3]+d,h[4]+e].map(x=>x>>>0)}
 const r=new Uint8Array(20);h.forEach((w,i)=>{for(let j=0;j<4;j++)r[4*i+j]=(w>>>(24-8*j))&255});return r}
function sha256(m){const b=pad(m,64,8,false);let h=IV256.slice();
 for(let o=0;o<b.length;o+=64){const w=[];for(let i=0;i<16;i++)w.push(((b[o+4*i]<<24)|(b[o+4*i+1]<<16)|(b[o+4*i+2]<<8)|b[o+4*i+3])>>>0);
  for(let i=16;i<64;i++){const s0=rr(w[i-15],7)^rr(w[i-15],18)^(w[i-15]>>>3),s1=rr(w[i-2],17)^rr(w[i-2],19)^(w[i-2]>>>10);w.push((w[i-16]+s0+w[i-7]+s1)>>>0)}
  let [a,bb,c,d,e,f,g,hh]=h;for(let i=0;i<64;i++){const S1=rr(e,6)^rr(e,11)^rr(e,25),ch=(e&f)^(~e&g),t1=(hh+S1+ch+K256[i]+w[i])>>>0,S0=rr(a,2)^rr(a,13)^rr(a,22),mj=(a&bb)^(a&c)^(bb&c),t2=(S0+mj)>>>0;hh=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=bb;bb=a;a=(t1+t2)>>>0}
  h=[h[0]+a,h[1]+bb,h[2]+c,h[3]+d,h[4]+e,h[5]+f,h[6]+g,h[7]+hh].map(x=>x>>>0)}
 const r=new Uint8Array(32);h.forEach((w,i)=>{for(let j=0;j<4;j++)r[4*i+j]=(w>>>(24-8*j))&255});return r}
const R64=(x,c)=>((x>>BigInt(c))|(x<<BigInt(64-c)))&M64;
function sha512g(m,iv,outLen){const b=pad(m,128,16,false);let h=iv.slice();
 for(let o=0;o<b.length;o+=128){const w=[];for(let i=0;i<16;i++){let x=0n;for(let j=0;j<8;j++)x=(x<<8n)|BigInt(b[o+8*i+j]);w.push(x)}
  for(let i=16;i<80;i++){const s0=R64(w[i-15],1)^R64(w[i-15],8)^(w[i-15]>>7n),s1=R64(w[i-2],19)^R64(w[i-2],61)^(w[i-2]>>6n);w.push((w[i-16]+s0+w[i-7]+s1)&M64)}
  let [a,bb,c,d,e,f,g,hh]=h;for(let i=0;i<80;i++){const S1=R64(e,14)^R64(e,18)^R64(e,41),ch=(e&f)^((~e&M64)&g),t1=(hh+S1+ch+K512[i]+w[i])&M64,S0=R64(a,28)^R64(a,34)^R64(a,39),mj=(a&bb)^(a&c)^(bb&c),t2=(S0+mj)&M64;hh=g;g=f;f=e;e=(d+t1)&M64;d=c;c=bb;bb=a;a=(t1+t2)&M64}
  h=[h[0]+a,h[1]+bb,h[2]+c,h[3]+d,h[4]+e,h[5]+f,h[6]+g,h[7]+hh].map(x=>x&M64)}
 const r=new Uint8Array(64);h.forEach((w,i)=>{for(let j=0;j<8;j++)r[8*i+j]=Number((w>>BigInt(56-8*j))&0xffn)});return r.slice(0,outLen)}
const sha384=m=>sha512g(m,IV384,48),sha512=m=>sha512g(m,IV512,64);
const ALG={SHA1:[sha1,64],SHA256:[sha256,64],SHA384:[sha384,128],SHA512:[sha512,128]};
function hmac(name,key,msg){const [H,bs]=ALG[name];if(key.length>bs)key=H(key);const k=new Uint8Array(bs);k.set(key);const i=new Uint8Array(bs+msg.length),o=new Uint8Array(bs+(H(new Uint8Array(0)).length));
 for(let x=0;x<bs;x++){i[x]=k[x]^0x36;o[x]=k[x]^0x5c}i.set(msg,bs);const ih=H(i);o.set(ih,bs);return H(o)}
const b64u=b=>{let s="";for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode.apply(null,b.subarray(i,i+8192));return btoa(s).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"")};
function b64uDec(s){if(!/^[A-Za-z0-9_-]*$/.test(s)||s.length%4===1)return null;s=s.replace(/-/g,"+").replace(/_/g,"/");while(s.length%4)s+="=";const t=atob(s);const o=new Uint8Array(t.length);for(let i=0;i<t.length;i++)o[i]=t.charCodeAt(i);return o}
function b32(s){s=String(s).replace(/\s+/g,"").replace(/=+$/,"").toUpperCase();if(!s||!/^[A-Z2-7]+$/.test(s))return null;const A="ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";let bits=0,v=0;const o=[];for(const c of s){v=(v<<5)|A.indexOf(c);bits+=5;if(bits>=8){bits-=8;o.push((v>>bits)&255);v&=(1<<bits)-1}}return Uint8Array.from(o)}
function obj(s){try{const j=JSON.parse(s);return j!==null&&typeof j==="object"&&!Array.isArray(j)?j:null}catch(e){return null}}
const tdec=b=>{try{return new TextDecoder("utf-8",{fatal:true}).decode(b)}catch(e){return null}};
const uint=(s,lo,hi)=>{s=String(s).trim();if(!/^\d{1,12}$/.test(s))return null;const n=Number(s);return n>=lo&&n<=hi?n:null};
const tsint=x=>typeof x==="number"&&Number.isInteger(x)&&x>=0&&x<=253402300799;
const CALC={
 hash(v){const t=String(v.text);if(t.length>100000)return E("Up to 100000 characters");const b=u8(t),k=String(v.key);const o={bytes:b.length,md5:hex(md5(b)),sha1:hex(sha1(b)),sha256:hex(sha256(b)),sha384:hex(sha384(b)),sha512:hex(sha512(b)),hmac256:null,hmac512:null};
  if(k!==""){const kb=u8(k);o.hmac256=hex(hmac("SHA256",kb,b));o.hmac512=hex(hmac("SHA512",kb,b))}return o},
 jwtgen(v){const alg=String(v.alg);if(!/^HS(256|384|512)$/.test(alg))return E("Choose HS256, HS384 or HS512");const p=String(v.payload).trim();if(!obj(p))return E("Payload must be a JSON object");const sec=String(v.secret);if(!sec)return E("Enter a secret");
  const h='{"alg":"'+alg+'","typ":"JWT"}';const si=b64u(u8(h))+"."+b64u(u8(p));const sig=b64u(hmac("SHA"+alg.slice(2),u8(sec),u8(si)));return{token:si+"."+sig,header:h,payload:p,signature:sig}},
 jwtinsp(v){const tok=String(v.token).trim();const parts=tok.split(".");if(parts.length!==3)return E("A JWT has three parts separated by dots");const hb=b64uDec(parts[0]),pb=b64uDec(parts[1]);if(!hb||!pb)return E("Header or payload is not valid base64url");
  const ht=tdec(hb),pt=tdec(pb);if(ht===null||pt===null)return E("Header or payload is not valid UTF-8");const H=obj(ht),Pl=obj(pt);if(!H||!Pl)return E("Header and payload must be JSON objects");if(typeof H.alg!=="string")return E("Header has no alg");
  const nowS=String(v.now).trim();let now;if(nowS==="")now=Math.floor(Date.now()/1000);else{now=uint(nowS,0,253402300799);if(now===null)return E("Time must be whole Unix seconds")}
  for(const k of["exp","nbf"])if(k in Pl&&!tsint(Pl[k]))return E(k+" must be a whole Unix time in seconds");
  let sig="not checked";const sec=String(v.secret);if(/^HS(256|384|512)$/.test(H.alg)&&sec!==""){sig=b64u(hmac("SHA"+H.alg.slice(2),u8(sec),u8(parts[0]+"."+parts[1])))===parts[2]?"valid":"invalid"}
  let st="no expiry";if("exp" in Pl&&Pl.exp<=now)st="expired";else if("nbf" in Pl&&Pl.nbf>now)st="not yet valid";else if("exp" in Pl)st="active";
  return{alg:H.alg,header:ht,payload:pt,signature:sig,status:st,exp:"exp" in Pl?new Date(Pl.exp*1000).toISOString().slice(0,19)+"Z":null}},
 totp(v){const k=b32(v.secret);if(!k)return E("Secret must be Base32 (A-Z, 2-7)");const algn=String(v.algo);if(!/^SHA(1|256|512)$/.test(algn))return E("Choose SHA1, SHA256 or SHA512");const d=uint(v.digits,6,8);if(d===null)return E("Digits must be 6 to 8");const per=uint(v.period,1,300);if(per===null)return E("Period must be 1 to 300 seconds");
  const ts=String(v.time).trim();let t;if(ts==="")t=Math.floor(Date.now()/1000);else{t=uint(ts,0,999999999999);if(t===null)return E("Time must be whole Unix seconds")}
  const ctr=Math.floor(t/per);const msg=new Uint8Array(8);let c=BigInt(ctr);for(let i=7;i>=0;i--){msg[i]=Number(c&0xffn);c>>=8n}
  const h=hmac(algn,k,msg);const o=h[h.length-1]&15;const bin=((h[o]&0x7f)*16777216)+((h[o+1]<<16)|(h[o+2]<<8)|h[o+3]);const code=String(bin%Math.pow(10,d)).padStart(d,"0");return{code,remaining:per-(t%per),counter:ctr}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
AL=lambda l,d:S('alg',l,[(x,x) for x in('HS256','HS384','HS512')],d)
CA=[
 ('hash-generator','Hash Generator','hash','Get MD5, SHA-1, SHA-256, SHA-384 and SHA-512 hashes of text, plus optional HMAC with a key.',[inp('text','Text','hello world','area'),inp('key','HMAC key (optional)','')],[('bytes','UTF-8 bytes'),('md5','MD5'),('sha1','SHA-1'),('sha256','SHA-256'),('sha384','SHA-384'),('sha512','SHA-512'),('hmac256','HMAC-SHA256'),('hmac512','HMAC-SHA512')],'Developer'),
 ('jwt-generator','JWT Generator','jwtgen','Create a signed HS256, HS384 or HS512 JSON Web Token from a JSON payload and a secret.',[AL('Algorithm','HS256'),inp('payload','Payload (JSON object)','{"sub":"1234567890","name":"Ada"}','area'),inp('secret','Secret','your-256-bit-secret')],[('token','Token'),('header','Header'),('payload','Payload'),('signature','Signature')],'Developer'),
 ('jwt-inspect','JWT Inspector','jwtinsp','Decode a JWT, check an HMAC signature with your secret, and see whether it is expired.',[inp('token','JWT','eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwiZXhwIjo0MTAyNDQ0ODAwfQ.signature','area'),inp('secret','Secret (optional, HS256/384/512)',''),inp('now','Check at Unix time (blank = now)','')],[('alg','Algorithm'),('header','Header'),('payload','Payload'),('signature','Signature'),('status','Status'),('exp','Expires (UTC)')],'Developer'),
 ('totp-generator','TOTP Generator','totp','Generate one-time codes (RFC 6238) from a Base32 secret. Works offline in your browser.',[inp('secret','Base32 secret','JBSWY3DPEHPK3PXP'),S('algo','Algorithm',[('SHA1','SHA1'),('SHA256','SHA256'),('SHA512','SHA512')],'SHA1'),S('digits','Digits',[('6','6'),('7','7'),('8','8')],'6'),inp('period','Period (seconds)','30'),inp('time','Unix time (blank = now)','')],[('code','Code'),('remaining','Seconds left'),('counter','Counter')],'Developer'),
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
json.dump(meta,open('/tmp/pw/sec6-pages.json','w'))
print(register(rows),'registered')
