import sys,re,json,html;sys.path.insert(0,'/tmp/pw/gen')
from common import *
tpl=open(ROOT+'/security/random-hex.html').read()
head=tpl[:tpl.index('<main>')+len('<main>')]
foot_css=head
JS=r'''<script>(function(){"use strict";const KIND=%KIND%;const $=id=>document.getElementById(id);
const b64=u=>{let s="";for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)};
const unb64u=s=>{s=s.replace(/-/g,"+").replace(/_/g,"/");while(s.length%%4)s+="=";const r=atob(s),u=new Uint8Array(r.length);for(let i=0;i<r.length;i++)u[i]=r.charCodeAt(i);return u};
const pem=(label,buf)=>{const b=b64(new Uint8Array(buf));return "-----BEGIN "+label+"-----\n"+b.match(/.{1,64}/g).join("\n")+"\n-----END "+label+"-----\n"};
const T={"rsa-2048":{n:"RSA",a:{name:"RSASSA-PKCS1-v1_5",modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:"SHA-256"},u:["sign","verify"]},
"rsa-3072":{n:"RSA",a:{name:"RSASSA-PKCS1-v1_5",modulusLength:3072,publicExponent:new Uint8Array([1,0,1]),hash:"SHA-256"},u:["sign","verify"]},
"rsa-4096":{n:"RSA",a:{name:"RSASSA-PKCS1-v1_5",modulusLength:4096,publicExponent:new Uint8Array([1,0,1]),hash:"SHA-256"},u:["sign","verify"]},
"ec-p256":{n:"EC",a:{name:"ECDSA",namedCurve:"P-256"},u:["sign","verify"],c:"nistp256"},
"ec-p384":{n:"EC",a:{name:"ECDSA",namedCurve:"P-384"},u:["sign","verify"],c:"nistp384"},
"ec-p521":{n:"EC",a:{name:"ECDSA",namedCurve:"P-521"},u:["sign","verify"],c:"nistp521"}};
const str=u=>{const o=new Uint8Array(4+u.length);new DataView(o.buffer).setUint32(0,u.length);o.set(u,4);return o};
const enc=s=>new TextEncoder().encode(s);
const mp=u=>{let i=0;while(i<u.length-1&&u[i]===0)i++;u=u.subarray(i);if(u[0]&128){const o=new Uint8Array(u.length+1);o.set(u,1);u=o}return str(u)};
const cat=a=>{let n=0;a.forEach(x=>n+=x.length);const o=new Uint8Array(n);let p=0;a.forEach(x=>{o.set(x,p);p+=x.length});return o};
async function make(type,comment){const t=T[type];if(!t)throw new Error("Choose a key type");
 if(!(window.crypto&&crypto.subtle))throw new Error("This browser has no WebCrypto (needs HTTPS or localhost)");
 const kp=await crypto.subtle.generateKey(t.a,true,t.u);
 const priv=pem("PRIVATE KEY",await crypto.subtle.exportKey("pkcs8",kp.privateKey));
 const spki=await crypto.subtle.exportKey("spki",kp.publicKey);const pub=pem("PUBLIC KEY",spki);
 const r={type,priv,pub};
 if(KIND==="ssh"){const j=await crypto.subtle.exportKey("jwk",kp.publicKey);let blob;
  if(t.n==="RSA")blob=cat([str(enc("ssh-rsa")),mp(unb64u(j.e)),mp(unb64u(j.n))]);
  else{const len={nistp256:32,nistp384:48,nistp521:66}[t.c];const pad=(u)=>{const o=new Uint8Array(len);o.set(u,len-u.length);return o};
   blob=cat([str(enc("ecdsa-sha2-"+t.c)),str(enc(t.c)),str(cat([new Uint8Array([4]),pad(unb64u(j.x)),pad(unb64u(j.y))]))])}
  const algo=t.n==="RSA"?"ssh-rsa":"ecdsa-sha2-"+t.c;const c=String(comment||"").replace(/[\r\n]/g," ").trim();
  r.line=algo+" "+b64(blob)+(c?" "+c:"");
  const h=new Uint8Array(await crypto.subtle.digest("SHA-256",blob));r.fp="SHA256:"+b64(h).replace(/=+$/,"")}
 return r}
window.__keys={make,kind:KIND};
let busy=false;
async function run(){if(busy)return;busy=true;$("go").disabled=true;$("st").textContent="Generating...";
 try{const r=await make($("type").value,$("cmt")?$("cmt").value:"");$("priv").value=r.priv;if(KIND==="ssh"){$("pub").value=r.line;$("fp").value=r.fp}else $("pub").value=r.pub;$("st").textContent="Done."}
 catch(e){$("priv").value="";$("pub").value="";if($("fp"))$("fp").value="";$("st").textContent="Error: "+e.message}
 busy=false;$("go").disabled=false}
$("go").addEventListener("click",run);
for(const id of["cp","cpp"]){}
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("pub").value);$("st").textContent="Public key copied."}catch(e){$("pub").select();$("st").textContent="Press Ctrl+C to copy."}});
$("cpp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("priv").value);$("st").textContent="Private key copied. Keep it secret."}catch(e){$("priv").select();$("st").textContent="Press Ctrl+C to copy."}});
run()})();</script></body></html>'''
def page(slug,name,desc,kind,types,extra,related):
    h=head.replace('Random Hex Generator',name).replace('security/random-hex.html','security/%s.html'%slug)
    h=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%html.escape(desc),h)
    h=re.sub(r'"description":"[^"]*"','"description":"%s"'%html.escape(desc),h)
    opts=''.join('<option value="%s">%s</option>'%(v,l) for v,l in types)
    body='''
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Keys are made in your browser with WebCrypto and never leave this page. Generate keys only on a device you trust.</p>
<div class="row"><label>Key type <select id="type" name="type">%s</select></label>%s<button id="go">Generate</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
%s
<footer class="mu"><p>Related: %s<a href="../index.html">All tools</a></p></footer>
</main>
'''%(name,html.escape(desc),opts,extra[0],extra[1],related)
    return h+body+JS.replace('%KIND%',json.dumps(kind)).replace('%%','%')
RSAT=[("rsa-2048","RSA 2048"),("rsa-3072","RSA 3072"),("rsa-4096","RSA 4096")]
ECT=[("ec-p256","ECDSA P-256"),("ec-p384","ECDSA P-384"),("ec-p521","ECDSA P-521")]
std=('','<label>Public key (PEM)<br><textarea id="pub" readonly spellcheck="false" aria-label="Public key"></textarea></label><button id="cp">Copy public key</button><br><label>Private key (PKCS#8 PEM)<br><textarea id="priv" readonly spellcheck="false" aria-label="Private key"></textarea></label><button id="cpp">Copy private key</button>')
ssh=('<label>Comment <input id="cmt" value="me@aitools" style="width:12em"></label>','<label>Public key (add to authorized_keys)<br><textarea id="pub" readonly spellcheck="false" aria-label="Public key" style="min-height:70px"></textarea></label><button id="cp">Copy public key</button><br><label>Fingerprint (SHA256)<br><input id="fp" readonly type="text" aria-label="Fingerprint"></label><br><label>Private key (PKCS#8 PEM)<br><textarea id="priv" readonly spellcheck="false" aria-label="Private key"></textarea></label><button id="cpp">Copy private key</button><p class="mu">The private key is standard PKCS#8 PEM. Current OpenSSH reads it directly (save it as a file and run chmod 600 on it).</p>')
rel='<a href="random-hex.html">Random Hex Generator</a> &middot; <a href="../util/password-generator.html">Password Generator</a> &middot; '
P=[('rsa-key-generator','RSA Key Pair Generator','Generate an RSA key pair (2048, 3072 or 4096 bit) as PEM files.','rsa',RSAT,std),
 ('key-pair-generator','Key Pair Generator','Generate an RSA or ECDSA (P-256, P-384, P-521) key pair as PEM files.','pair',RSAT[:2]+ECT,std),
 ('ssh-key-generator','SSH Key Generator','Generate an SSH key pair (RSA or ECDSA) with the public key line and SHA256 fingerprint.','ssh',RSAT[:2]+ECT[:2],ssh)]
rows=[];meta=[]
for slug,name,desc,kind,types,ex in P:
    open(ROOT+'/security/%s.html'%slug,'w').write(page(slug,name,desc,kind,types,ex,rel))
    rows.append(['security/%s.html'%slug,name,'Security',desc]);meta.append([slug,kind,[t[0] for t in types]])
print(register(rows),'registered')
json.dump(meta,open('/tmp/pw/dev14-pages.json','w'))
