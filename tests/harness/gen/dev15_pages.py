import sys,re,json,html;sys.path.insert(0,'/tmp/pw/gen')
from common import *
tpl=open(ROOT+'/security/random-hex.html').read()
head=tpl[:tpl.index('<main>')+len('<main>')]
LIB=r'''
const MAGIC=[65,73,84,49],ITER=600000;
const te=new TextEncoder(),td=new TextDecoder("utf-8",{fatal:true});
function b64(u){let s="";for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)}
function unb64(s){s=String(s).replace(/\s+/g,"");if(!s||s.length%4===1||/[^A-Za-z0-9+\/=]/.test(s))throw new Error("That is not valid encrypted text");const r=atob(s),u=new Uint8Array(r.length);for(let i=0;i<r.length;i++)u[i]=r.charCodeAt(i);return u}
async function key(pw,salt,use){const m=await crypto.subtle.importKey("raw",te.encode(pw),"PBKDF2",false,["deriveKey"]);return crypto.subtle.deriveKey({name:"PBKDF2",hash:"SHA-256",salt,iterations:ITER},m,{name:"AES-GCM",length:256},false,[use])}
async function encBytes(data,pw){if(!pw)throw new Error("Enter a password");const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
 const ct=new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv},await key(pw,salt,"encrypt"),data));const o=new Uint8Array(4+16+12+ct.length);o.set(MAGIC,0);o.set(salt,4);o.set(iv,20);o.set(ct,32);return o}
async function decBytes(data,pw){if(!pw)throw new Error("Enter a password");if(data.length<48||MAGIC.some((x,i)=>data[i]!==x))throw new Error("This is not data encrypted by AItools");
 try{return new Uint8Array(await crypto.subtle.decrypt({name:"AES-GCM",iv:data.subarray(20,32)},await key(pw,data.subarray(4,20),"decrypt"),data.subarray(32)))}catch(e){throw new Error("Wrong password, or the data was changed")}}
async function encText(t,pw){return b64(await encBytes(te.encode(t),pw))}
async function decText(s,pw){const d=await decBytes(unb64(s),pw);try{return td.decode(d)}catch(e){throw new Error("Decrypted data is not text")}}
const T4=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;T4[n]=c>>>0}
function crc32(u){let c=0xFFFFFFFF;for(let i=0;i<u.length;i++)c=T4[(c^u[i])&255]^(c>>>8);return((c^0xFFFFFFFF)>>>0).toString(16).padStart(8,"0")}
const hx=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");
async function hashBytes(u){return{sha1:hx(await crypto.subtle.digest("SHA-1",u)),sha256:hx(await crypto.subtle.digest("SHA-256",u)),sha384:hx(await crypto.subtle.digest("SHA-384",u)),sha512:hx(await crypto.subtle.digest("SHA-512",u)),crc32:crc32(u),size:u.length}}
window.__sec={encBytes,decBytes,encText,decText,hashBytes,kind:KIND};
const dl=(u,name)=>{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([u]));a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000)};
let busy=false;
async function run(){if(busy)return;busy=true;$("go").disabled=true;$("st").textContent="Working...";
 try{
  if(KIND==="enct"){$("out").value=await encText($("in").value,$("pw").value)}
  else if(KIND==="dect"){$("out").value=await decText($("in").value,$("pw").value)}
  else{const f=$("file").files[0];if(!f)throw new Error("Choose a file first");const u=new Uint8Array(await f.arrayBuffer());
   if(KIND==="hash"){const h=await hashBytes(u);$("out").value=["SHA-1   "+h.sha1,"SHA-256 "+h.sha256,"SHA-384 "+h.sha384,"SHA-512 "+h.sha512,"CRC-32  "+h.crc32,"Size    "+h.size+" bytes"].join("\n")}
   else if(KIND==="encf"){dl(await encBytes(u,$("pw").value),f.name+".enc");$("out").value="Encrypted "+f.name+" ("+u.length+" bytes). Saved as "+f.name+".enc"}
   else{const d=await decBytes(u,$("pw").value);const nm=/\.enc$/i.test(f.name)&&f.name.length>4?f.name.slice(0,-4):f.name+".dec";dl(d,nm);$("out").value="Decrypted "+f.name+" ("+d.length+" bytes). Saved as "+nm}}
  $("st").textContent="Done."}
 catch(e){$("out").value="";$("st").textContent="Error: "+e.message}
 busy=false;$("go").disabled=false}
$("go").addEventListener("click",run);
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("out").value);$("st").textContent="Copied."}catch(e){$("out").select();$("st").textContent="Press Ctrl+C to copy."}});
'''
def page(d,slug,name,desc,kind,inputs,outlabel,rel):
    h=head.replace('Random Hex Generator',name).replace('security/random-hex.html','%s/%s.html'%(d,slug))
    h=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%html.escape(desc),h)
    h=re.sub(r'"description":"[^"]*"','"description":"%s"'%html.escape(desc),h)
    body='''
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Everything runs in your browser; nothing is uploaded.</p>
%s
<div class="row"><button id="go">%s</button> <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<label>%s<br><textarea id="out" readonly spellcheck="false"></textarea></label>
<footer class="mu"><p>Related: %s<a href="../index.html">All tools</a></p></footer>
</main>
<script>(function(){"use strict";const KIND=%s;const $=id=>document.getElementById(id);%s})();</script></body></html>'''%(name,html.escape(desc),inputs,{'enct':'Encrypt','dect':'Decrypt','encf':'Encrypt file','decf':'Decrypt file','hash':'Calculate'}[kind],outlabel,rel,json.dumps(kind),LIB)
    return h+body
PW='<div class="row"><label>Password <input id="pw" type="password" autocomplete="off" style="width:16em"></label></div>'
TXT=lambda l:'<label>%s<br><textarea id="in" spellcheck="false" aria-label="%s"></textarea></label>'%(l,l)
FIL='<div class="row"><label>File <input id="file" type="file"></label></div>'
note='<p class="mu">Format: AES-256-GCM, key from your password with PBKDF2-SHA-256 (600,000 rounds), random salt and nonce. Lose the password and the data cannot be recovered.</p>'
rel='<a href="../security/random-hex.html">Random Hex Generator</a> &middot; <a href="../security/rsa-key-generator.html">RSA Key Pair Generator</a> &middot; '
P=[('security','encrypt-text','Encrypt Text','Encrypt text with a password (AES-256-GCM) and get a base64 message you can share.','enct',TXT('Text to encrypt')+PW+note,'Encrypted message (base64)'),
 ('security','decrypt-text','Decrypt Text','Decrypt a message made by the AItools Encrypt Text tool, using its password.','dect',TXT('Encrypted message (base64)')+PW+note,'Decrypted text'),
 ('security','encrypt-file','Encrypt File','Encrypt any file with a password (AES-256-GCM). The result downloads as a .enc file.','encf',FIL+PW+note,'Result'),
 ('security','decrypt-file','Decrypt File','Decrypt a .enc file made by the AItools Encrypt File tool, using its password.','decf',FIL+PW+note,'Result'),
 ('files','file-hash','File Hash Calculator','Get SHA-1, SHA-256, SHA-384, SHA-512 and CRC-32 checksums of any file.','hash',FIL,'Checksums')]
rows=[];meta=[]
for d,slug,name,desc,kind,inp_,ol in P:
    open(ROOT+'/%s/%s.html'%(d,slug),'w').write(page(d,slug,name,desc,kind,inp_,ol,rel))
    rows.append(['%s/%s.html'%(d,slug),name,'Security' if d=='security' else 'Files',desc]);meta.append([d,slug,kind])
print(register(rows),'registered')
json.dump(meta,open('/tmp/pw/dev15-pages.json','w'))
