import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const A=c=>c>=65&&c<=90?65:c>=97&&c<=122?97:0;
function shiftText(t,f){let o="",n=0;for(const ch of String(t)){const c=ch.codePointAt(0),b=A(c);if(b){o+=String.fromCharCode(b+((c-b+f(n))%26+26)%26);n++}else o+=ch}return{o,n}}
function caesar(v){const s=String(v.shift).trim();if(!/^-?\d{1,3}$/.test(s))throw new Error("Shift must be a whole number like 3");let k=Number(s);if(v.mode==="dec")k=-k;else if(v.mode!=="enc")throw new Error("Unknown mode");const r=shiftText(v.text,()=>k);return{result:r.o,letters:r.n}}
function vig(v){const key=String(v.key).trim().toLowerCase();if(!/^[a-z]+$/.test(key))throw new Error("The key must be letters only");const sg=v.mode==="dec"?-1:v.mode==="enc"?1:0;if(!sg)throw new Error("Unknown mode");const r=shiftText(v.text,n=>sg*(key.charCodeAt(n%key.length)-97));return{result:r.o,letters:r.n}}
function atbash(v){let o="",n=0;for(const ch of String(v.text)){const c=ch.codePointAt(0),b=A(c);if(b){o+=String.fromCharCode(b+25-(c-b));n++}else o+=ch}return{result:o,letters:n}}
const NA="Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey Xray Yankee Zulu".split(" ");
const ND="Zero One Two Tree Fower Fife Six Seven Eight Niner".split(" ");
function nato(v){const w=[];for(const ch of String(v.text)){const c=ch.toLowerCase();if(c>="a"&&c<="z"&&c.length===1)w.push(NA[c.charCodeAt(0)-97]);else if(c>="0"&&c<="9"&&c.length===1)w.push(ND[+c]);else if(c===" ")w.push("(space)")}
 if(!w.length)throw new Error("Type some letters or digits");return{result:w.join(" "),words:w.length}}
function anag(v){const cl=t=>String(t).toLowerCase().replace(/[^a-z0-9]/g,"");const a=cl(v.a),b=cl(v.b);if(!a||!b)throw new Error("Both texts need at least one letter or digit");
 const srt=s=>s.split("").sort().join("");return{anagram:srt(a)===srt(b)?"yes":"no",lena:a.length,lenb:b.length}}
function nl(v){const s=String(v.start).trim();if(!/^\d{1,6}$/.test(s))throw new Error("Start must be a whole number, 0 to 999999");const st=Number(s);const L=String(v.text).split("\n");const last=st+L.length-1;const w=v.pad==="zero"?String(last).length:0;
 if(v.pad!=="zero"&&v.pad!=="none")throw new Error("Unknown padding");const sep=String(v.sep);return{result:L.map((l,i)=>String(st+i).padStart(w,"0")+sep+l).join("\n"),lines:L.length}}
const CALC={caesar:wrap(caesar),vig:wrap(vig),atbash:wrap(atbash),nato:wrap(nato),anag:wrap(anag),nl:wrap(nl)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
ED=[('enc','Encode'),('dec','Decode')]
CA=[
('caesar-cipher','Caesar Cipher','caesar','Shift letters by a fixed number to encode or decode a message.',[inp('text','Text','Hello, World!','area'),inp('shift','Shift','3'),S('mode','Mode',ED,'enc')],[('result','Result'),('letters','Letters shifted')],'Text'),
('vigenere-cipher','Vigenere Cipher','vig','Encode or decode text with a repeating letter key.',[inp('text','Text','Attack at dawn','area'),inp('key','Key (letters)','lemon'),S('mode','Mode',ED,'enc')],[('result','Result'),('letters','Letters shifted')],'Text'),
('atbash-cipher','Atbash Cipher','atbash','Swap each letter with its mirror in the alphabet (A and Z, B and Y).',[inp('text','Text','Hello, World!','area')],[('result','Result'),('letters','Letters swapped')],'Text'),
('nato-phonetic-alphabet','NATO Phonetic Alphabet Converter','nato','Spell text with the NATO alphabet, like Alfa Bravo Charlie.',[inp('text','Text','Call 911','area')],[('result','Spelled out'),('words','Words')],'Text'),
('anagram-checker','Anagram Checker','anag','Check if two texts use the same letters and digits, ignoring case, spaces and punctuation.',[inp('a','First text','Dormitory'),inp('b','Second text','Dirty room')],[('anagram','Anagram'),('lena','Characters in first'),('lenb','Characters in second')],'Text'),
('line-numberer','Add Line Numbers to Text','nl','Put a number in front of every line of your text.',[inp('text','Text','alpha\nbeta\ngamma','area'),inp('start','Start at','1'),inp('sep','After the number',': '),S('pad','Padding',[('none','None'),('zero','Zeros')],'none')],[('result','Numbered text'),('lines','Lines')],'Text'),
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
json.dump(meta,open('/tmp/pw/dev23-pages.json','w'))
print(register(rows),'registered')
