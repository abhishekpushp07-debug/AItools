import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
MORSE={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..','0':'-----','1':'.----','2':'..---','3':'...--','4':'....-','5':'.....','6':'-....','7':'--...','8':'---..','9':'----.','.':'.-.-.-',',':'--..--','?':'..--..',"'":'.----.','!':'-.-.--','/':'-..-.','(':'-.--.',')':'-.--.-','&':'.-...',':':'---...',';':'-.-.-.','=':'-...-','+':'.-.-.','-':'-....-','_':'..--.-','"':'.-..-.','$':'...-..-','@':'.--.-.'}
json.dump(MORSE,open('/tmp/pw/morse.json','w'))
JSLIB=r'''
const MORSE=%MORSE%;const RMORSE=Object.fromEntries(Object.entries(MORSE).map(([k,v])=>[v,k]));
const te=new TextEncoder(),td=new TextDecoder("utf-8",{fatal:true});
const bytes=s=>[...te.encode(s)];const str=a=>td.decode(new Uint8Array(a));
const tok=s=>s.split(/\s+/).filter(Boolean);
const B64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function b64e(a){let o="";for(let i=0;i<a.length;i+=3){const n=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);o+=B64[n>>18&63]+B64[n>>12&63]+(i+1<a.length?B64[n>>6&63]:"=")+(i+2<a.length?B64[n&63]:"=")}return o}
function b64d(s){s=s.replace(/\s+/g,"").replace(/-/g,"+").replace(/_/g,"/").replace(/=+$/,"");if(/[^A-Za-z0-9+\/]/.test(s)||s.length%4===1)throw new Error("Not valid Base64");const a=[];let b=0,n=0;for(const c of s){b=(b<<6)|B64.indexOf(c);n+=6;if(n>=8){n-=8;a.push((b>>n)&255);b&=(1<<n)-1}}return a}
const B32="ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
function b32e(a){let o="",b=0,n=0;for(const x of a){b=(b<<8)|x;n+=8;while(n>=5){n-=5;o+=B32[(b>>n)&31];b&=(1<<n)-1}}if(n)o+=B32[(b<<(5-n))&31];while(o.length%8)o+="=";return o}
function b32d(s){s=s.replace(/\s+/g,"").replace(/=+$/,"").toUpperCase();if(/[^A-Z2-7]/.test(s))throw new Error("Not valid Base32");const a=[];let b=0,n=0;for(const c of s){b=(b<<5)|B32.indexOf(c);n+=5;if(n>=8){n-=8;a.push((b>>n)&255);b&=(1<<n)-1}}return a}
const ENT={amp:"&",lt:"<",gt:">",quot:'"',apos:"'",nbsp:"\u00a0",copy:"\u00a9",reg:"\u00ae"};
function hexTok(s){return s.replace(/0x/gi,"").replace(/[\s:,]+/g,"")}
function nums(s,re,base,max){return tok(s).map(t=>{if(!re.test(t))throw new Error("Invalid value: "+t);const v=parseInt(t,base);if(v>max)throw new Error("Out of range: "+t);return v})}
const FN={
 base64:(t)=>b64e(bytes(t)),
 base64d:(t)=>str(b64d(t)),
 urlenc:(t)=>encodeURIComponent(t),
 urldec:(t)=>decodeURIComponent(t),
 htmlenc:(t,o)=>{let r=t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");if(o.all)r=[...r].map(c=>c.codePointAt(0)>127?"&#"+c.codePointAt(0)+";":c).join("");return r},
 htmldec:(t)=>t.replace(/&(?:#(\d+)|#[xX]([0-9a-fA-F]+)|([A-Za-z]+));/g,(m,d,h,n)=>{if(n)return Object.prototype.hasOwnProperty.call(ENT,n)?ENT[n]:m;const v=d?parseInt(d,10):parseInt(h,16);if(!(v>0&&v<=0x10FFFF)||(v>=0xD800&&v<=0xDFFF))return"\ufffd";return String.fromCodePoint(v)}),
 hexenc:(t,o)=>{const sep={space:" ",none:"",colon:":"}[o.sep||"space"];return bytes(t).map(b=>{const h=b.toString(16).padStart(2,"0");return o.upper?h.toUpperCase():h}).join(sep)},
 hexdec:(t)=>{const h=hexTok(t);if(/[^0-9a-fA-F]/.test(h)||h.length%2)throw new Error("Not valid hex");const a=[];for(let i=0;i<h.length;i+=2)a.push(parseInt(h.substr(i,2),16));return str(a)},
 rot13:(t)=>t.replace(/[A-Za-z]/g,c=>{const b=c<"a"?65:97;return String.fromCharCode((c.charCodeAt(0)-b+13)%26+b)}),
 binary:(t,o)=>o.dir==="dec"?(()=>{const s=t.replace(/[\s]+/g,"");if(/[^01]/.test(s)||s.length%8)throw new Error("Need groups of 8 bits (0 and 1 only)");const a=[];for(let i=0;i<s.length;i+=8)a.push(parseInt(s.substr(i,8),2));return str(a)})():bytes(t).map(b=>b.toString(2).padStart(8,"0")).join(" "),
 octal:(t,o)=>o.dir==="dec"?str(nums(t,/^[0-7]{1,3}$/,8,255)):bytes(t).map(b=>b.toString(8).padStart(3,"0")).join(" "),
 ascii:(t,o)=>o.dir==="dec"?str(nums(t,/^[0-9]{1,3}$/,10,255)):bytes(t).join(" "),
 codepoint:(t,o)=>o.dir==="dec"?String.fromCodePoint(...nums(t.replace(/U\+/gi,""),/^[0-9a-fA-F]{1,6}$/,16,0x10FFFF).map(v=>{if(v>=0xD800&&v<=0xDFFF)throw new Error("Surrogate code point");return v})):[...t].map(c=>"U+"+c.codePointAt(0).toString(16).toUpperCase().padStart(4,"0")).join(" "),
 unicode:(t,o)=>o.dir==="dec"?t.replace(/\\u([0-9a-fA-F]{4})/g,(m,h)=>String.fromCharCode(parseInt(h,16))):(()=>{let r="";for(let i=0;i<t.length;i++){const u=t.charCodeAt(i);r+=(u>=32&&u<=126)?t[i]:"\\u"+u.toString(16).padStart(4,"0")}return r})(),
 base32:(t,o)=>o.dir==="dec"?str(b32d(t)):b32e(bytes(t)),
 morse:(t,o)=>o.dir==="dec"?t.trim().split(/\s*\/\s*|\n+/).map(w=>tok(w).map(c=>RMORSE[c]||"?").join("")).join(" "):tok(t).map(w=>[...w.toUpperCase()].filter(c=>MORSE[c]).map(c=>MORSE[c]).join(" ")).filter(Boolean).join(" / "),
};
function convert(t,o){return FN[KIND](t,o||{})}
'''
JS=r'''(function(){"use strict";const KIND=%KIND%;const $=id=>document.getElementById(id);
%LIB%
function opts(){const o={};document.querySelectorAll(".opt").forEach(e=>{o[e.name]=e.type==="checkbox"?e.checked:e.value});return o}
window.__enc={convert,kind:KIND,opts};
function run(){try{$("out").value=convert($("in").value,opts());$("st").textContent="";$("st").className="mu"}catch(e){$("out").value="";$("st").textContent="Error: "+e.message}}
$("in").addEventListener("input",run);document.querySelectorAll(".opt").forEach(e=>e.addEventListener("change",run));
$("cp").addEventListener("click",async()=>{try{await navigator.clipboard.writeText($("out").value);$("st").textContent="Copied."}catch(e){$("out").select();$("st").textContent="Press Ctrl+C to copy."}});
run()})();'''
DIR=lambda a,b:'<select class="opt" name="dir" aria-label="Direction"><option value="enc">%s</option><option value="dec">%s</option></select>'%(a,b)
CHK=lambda n,l:'<label><input type="checkbox" class="opt" name="%s"> %s</label>'%(n,l)
T=[
 ('base64','Base64 Encoder','base64','Encode text to Base64 (UTF-8).','','Hello, AItools!'),
 ('base64-decode','Base64 Decoder','base64d','Decode Base64 or URL-safe Base64 back to text.','','SGVsbG8sIEFJdG9vbHMh'),
 ('url-encoder','URL Encoder','urlenc','Percent-encode text for use in a URL.','','name=Abhishek Pushp&city=Delhi/NCR'),
 ('url-decoder','URL Decoder','urldec','Decode percent-encoded URL text.','','name%3DAbhishek%20Pushp%26city%3DDelhi%2FNCR'),
 ('html-entities','HTML Entity Encoder','htmlenc','Escape &, <, >, quotes and optionally all non-ASCII characters as HTML entities.',CHK('all','Also encode non-ASCII'),'<a href="x">Café & more</a>'),
 ('html-decode','HTML Entity Decoder','htmldec','Decode named and numeric HTML entities.','','&lt;b&gt;Caf&#233; &amp; &#x1F600;&lt;/b&gt;'),
 ('hex-encoder','Text to Hex','hexenc','Convert text to hexadecimal bytes.','<select class="opt" name="sep" aria-label="Separator"><option value="space">Space</option><option value="none">None</option><option value="colon">Colon</option></select> '+CHK('upper','Uppercase'),'Hello'),
 ('hex-decoder','Hex to Text','hexdec','Convert hexadecimal bytes back to text.','','48 65 6c 6c 6f'),
 ('binary-converter','Text to Binary Converter','binary','Convert text to binary and back.',DIR('Text to binary','Binary to text'),'Hi'),
 ('ascii-converter','ASCII Converter','ascii','Convert text to decimal byte values and back.',DIR('Text to decimal','Decimal to text'),'Hi!'),
 ('octal-converter','Octal Converter','octal','Convert text to octal byte values and back.',DIR('Text to octal','Octal to text'),'Hi!'),
 ('base32-encoder','Base32 Encoder','base32','Encode text to Base32 (RFC 4648) or decode it.',DIR('Encode','Decode'),'Hello'),
 ('rot13','ROT13 Cipher','rot13','Apply the ROT13 letter rotation. Running it twice restores the text.','','Hello, World!'),
 ('morse-code','Morse Code Translator','morse','Translate text to Morse code and back.',DIR('Text to Morse','Morse to text'),'SOS HELP'),
 ('unicode-converter','Unicode Escape Converter','unicode','Convert text to \\uXXXX escapes and back.',DIR('Text to escapes','Escapes to text'),'Café ☕'),
 ('code-point-converter','Code Point Converter','codepoint','Convert text to Unicode code points (U+XXXX) and back.',DIR('Text to code points','Code points to text'),'Hi ☕'),
]
rows=[]
for slug,name,kind,desc,ctl,sample in T:
    path='dev/%s.html'%slug;h=head(name,desc,path,name).replace('../index.html','../index.html')
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Type or paste here">%s</textarea>
<div class="row">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false"></textarea>
<footer class="mu"><p>Related: <a href="encode-hash.html">Encode &amp; Hash</a> &middot; <a href="jwt-decoder.html">JWT Decoder</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JS.replace('%KIND%',json.dumps(kind)).replace('%LIB%',JSLIB.replace('%MORSE%',json.dumps(MORSE))))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Developer',desc])
print(register(rows),'registered')
