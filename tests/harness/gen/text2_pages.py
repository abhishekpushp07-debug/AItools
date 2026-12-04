import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
JSE=open('/tmp/pw/gen/skel_enc.txt').read().replace('.addEventListener("change",run)','.addEventListener("input",run)')
JSC=open('/tmp/pw/gen/skel.txt').read()
exec(JSE.replace('JS=r','JSENC=r',1).replace("\nJS=","\nJSENC=")) if False else None
ns={};exec(JSE,{},ns);JSENC=ns['JS']
ns={};exec(JSC,{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
TXT=r'''
const E=m=>{throw new Error(m)};
const STY={bold:[0x1D400,0x1D41A,0x1D7CE],italic:[0x1D434,0x1D44E,0],bolditalic:[0x1D468,0x1D482,0],script:[0x1D49C,0x1D4B6,0],boldscript:[0x1D4D0,0x1D4EA,0],fraktur:[0x1D504,0x1D51E,0],boldfraktur:[0x1D56C,0x1D586,0],doublestruck:[0x1D538,0x1D552,0x1D7D8],sans:[0x1D5A0,0x1D5BA,0x1D7E2],sansbold:[0x1D5D4,0x1D5EE,0x1D7EC],sansitalic:[0x1D608,0x1D622,0],sansbolditalic:[0x1D63C,0x1D656,0],mono:[0x1D670,0x1D68A,0x1D7F6]};
const EXC={italic:{h:0x210E},script:{B:0x212C,E:0x2130,F:0x2131,H:0x210B,I:0x2110,L:0x2112,M:0x2133,R:0x211B,e:0x212F,g:0x210A,o:0x2134},fraktur:{C:0x212D,H:0x210C,I:0x2111,R:0x211C,Z:0x2128},doublestruck:{C:0x2102,H:0x210D,N:0x2115,P:0x2119,Q:0x211A,R:0x211D,Z:0x2124}};
function sty(t,st){const s=STY[st];if(!s)E("Unknown style");return Array.from(t,c=>{const cp=c.codePointAt(0);const x=EXC[st]&&EXC[st][c];if(x)return String.fromCodePoint(x);
 if(c>="A"&&c<="Z")return String.fromCodePoint(s[0]+cp-65);if(c>="a"&&c<="z")return String.fromCodePoint(s[1]+cp-97);if(c>="0"&&c<="9"&&s[2])return String.fromCodePoint(s[2]+cp-48);return c}).join("")}
function bubble(t){return Array.from(t,c=>{const cp=c.codePointAt(0);if(c>="A"&&c<="Z")return String.fromCodePoint(0x24B6+cp-65);if(c>="a"&&c<="z")return String.fromCodePoint(0x24D0+cp-97);if(c==="0")return "\u24EA";if(c>="1"&&c<="9")return String.fromCodePoint(0x2460+cp-49);return c}).join("")}
const SC={a:0x1D00,b:0x299,c:0x1D04,d:0x1D05,e:0x1D07,f:0xA730,g:0x262,h:0x29C,i:0x26A,j:0x1D0A,k:0x1D0B,l:0x29F,m:0x1D0D,n:0x274,o:0x1D0F,p:0x1D18,q:0xA7AF,r:0x280,s:0xA731,t:0x1D1B,u:0x1D1C,v:0x1D20,w:0x1D21,y:0x28F,z:0x1D22};
const SCR={};for(const k in SC)SCR[String.fromCodePoint(SC[k])]=k;
const UD={a:"\u0250",b:"q",c:"\u0254",d:"p",e:"\u01DD",f:"\u025F",g:"\u0183",h:"\u0265",i:"\u1D09",j:"\u027E",k:"\u029E",l:"l",m:"\u026F",n:"u",o:"o",p:"d",q:"b",r:"\u0279",s:"s",t:"\u0287",u:"n",v:"\u028C",w:"\u028D",x:"x",y:"\u028E",z:"z",A:"\u2200",B:"\u15FA",C:"\u0186",D:"\u15E1",E:"\u018E",F:"\u2132",G:"\u2141",H:"H",I:"I",J:"\u017F",K:"\u22CA",L:"\u2142",M:"W",N:"N",O:"O",P:"\u0500",Q:"\u038C",R:"\u1D1A",S:"S",T:"\u22A5",U:"\u2229",V:"\u039B",W:"M",X:"X",Y:"\u2144",Z:"Z","1":"\u0196","2":"\u1105","3":"\u0190","4":"\u3123","5":"\u03DB","6":"9","7":"\u3125","8":"8","9":"6","0":"0",".":"\u02D9",",":"'","'":",","?":"\u00BF","!":"\u00A1","(":")",")":"(","[":"]","]":"[","{":"}","}":"{","<":">",">":"<","_":"\u203E",";":"\u061B","&":"\u214B"};
const MARKS={strike:"\u0336",short:"\u0335",underline:"\u0332",dunder:"\u0333",over:"\u0305",slash:"\u0338"};
const STRIP=new Set([0x305,0x332,0x333,0x335,0x336,0x338]);
function plain(t){return Array.from(t).map(c=>{const cp=c.codePointAt(0);if(STRIP.has(cp))return"";if((cp>=0x1D400&&cp<=0x1D7FF)||(cp>=0x2460&&cp<=0x24FF)||(cp>=0x2100&&cp<=0x214F)||(cp>=0xFF01&&cp<=0xFF5E))return c.normalize("NFKC");if(SCR[c])return SCR[c];return c}).join("")}
const FN={
 fancy:(t,o)=>sty(t,o.style||"bold"),bold:t=>sty(t,"bold"),italic:t=>sty(t,"italic"),cursive:t=>sty(t,"boldscript"),bubble:t=>bubble(t),
 smallcaps:t=>Array.from(t,c=>(c>="a"&&c<="z"&&SC[c])?String.fromCodePoint(SC[c]):c).join(""),
 upside:t=>Array.from(t,c=>UD[c]!==undefined?UD[c]:c).reverse().join(""),
 strike:(t,o)=>{const m=MARKS[o.style||"strike"];return Array.from(t,c=>(c==="\n"||c==="\r")?c:c+m).join("")},
 plain:t=>plain(t)
};
function convert(t,o){return FN[KIND](t,o||{})}
'''
nums=r'''
const E=m=>({error:m});
const WRE=/[\p{L}\p{N}]+(?:['\u2019][\p{L}\p{N}]+)*/gu;
const words=t=>t.match(WRE)||[];
const cpn=t=>Array.from(t).length;
const sents=t=>t.split(/[.!?\u2026]+(?:\s+|$)/).filter(x=>x.trim()!=="");
const paras=t=>t.split(/\n[ \t\r]*\n/).filter(x=>x.trim()!=="");
const CALC={
 words(v){const t=String(v.text),w=words(t);return{words:w.length,unique:new Set(w.map(x=>x.toLowerCase())).size,chars:cpn(t),nospace:Array.from(t).filter(c=>!/\s/.test(c)).length}},
 chars(v){const t=String(v.text),a=Array.from(t);return{chars:a.length,nospace:a.filter(c=>!/\s/.test(c)).length,letters:a.filter(c=>/\p{L}/u.test(c)).length,digits:a.filter(c=>/\p{Nd}/u.test(c)).length,spaces:a.filter(c=>/\s/.test(c)).length,punct:a.filter(c=>/\p{P}/u.test(c)).length,bytes:new TextEncoder().encode(t).length}},
 sentences(v){const t=String(v.text),s=sents(t),w=words(t).length;return{sentences:s.length,words:w,avg:s.length?w/s.length:null}},
 paragraphs(v){const t=String(v.text);return{paragraphs:paras(t).length,words:words(t).length}},
 lines(v){const t=String(v.text);if(t==="")return{lines:0,blank:0,nonblank:0,longest:0};const L=t.split("\n");const nb=L.filter(x=>x.trim()!=="").length;return{lines:L.length,nonblank:nb,blank:L.length-nb,longest:Math.max(...L.map(x=>cpn(x.replace(/\r$/,""))))}},
 reading(v){const t=String(v.text),n=words(t).length;const rs=Math.floor(n/238*60+0.5),ss=Math.floor(n/150*60+0.5);const f=s=>s<60?s+" sec":Math.floor(s/60)+" min "+(s%60)+" sec";return{words:n,read:f(rs),readsec:rs,speak:f(ss),speaksec:ss}},
 analyzer(v){const t=String(v.text),w=words(t);if(!w.length)return E("Enter some text");const m=new Map();for(const x of w){const k=x.toLowerCase();m.set(k,(m.get(k)||0)+1)}let top=null,tc=0;for(const [k,c] of m){if(c>tc){top=k;tc=c}}let lw=w[0];for(const x of w)if(cpn(x)>cpn(lw))lw=x;const s=sents(t);
  return{words:w.length,unique:m.size,diversity:m.size/w.length,avgword:w.reduce((a,x)=>a+cpn(x),0)/w.length,longest:lw,top:top,topcount:tc,sentences:s.length,avgsent:s.length?w.length/s.length:null}}
};
function compute(kind,v){return CALC[kind](v)}
'''
DIRSEL=lambda n,l,opts,d=None:'<label>%s <select class="opt" name="%s">%s</select></label>'%(l,n,''.join('<option value="%s"%s>%s</option>'%(v,' selected' if v==d else '',t) for v,t in opts))
FS=DIRSEL('style','Style',[(k,t) for k,t in [('bold','Bold'),('italic','Italic'),('bolditalic','Bold italic'),('script','Script'),('boldscript','Bold script'),('fraktur','Fraktur'),('boldfraktur','Bold fraktur'),('doublestruck','Double-struck'),('sans','Sans-serif'),('sansbold','Sans bold'),('sansitalic','Sans italic'),('sansbolditalic','Sans bold italic'),('mono','Monospace')]],'bold')
SS=DIRSEL('style','Style',[('strike','Strikethrough'),('short','Short strike'),('underline','Underline'),('dunder','Double underline'),('over','Overline'),('slash','Slash')],'strike')
T='Hello World 2026'
TX=[
 ('fancy-text-generator','Fancy Text Generator','fancy','Turn plain text into 13 Unicode font styles you can paste anywhere.',FS,T,'Text'),
 ('bold-text-generator','Bold Text Generator','bold','Make bold text with Unicode characters that work in bios and posts.','',T,'Text'),
 ('italic-text-generator','Italic Text Generator','italic','Make italic text with Unicode characters.','',T,'Text'),
 ('cursive-text-generator','Cursive Text Generator','cursive','Make cursive script text with Unicode characters.','',T,'Text'),
 ('bubble-text','Bubble Text Generator','bubble','Put letters and digits inside circles.','',T,'Text'),
 ('small-caps-text','Small Caps Text Generator','smallcaps','Turn lowercase letters into small capitals.','','Small caps look like this',  'Text'),
 ('upside-down-text','Upside Down Text Generator','upside','Flip text upside down.','','Hello, World!','Text'),
 ('strikethrough-text','Strikethrough Text Generator','strike','Add a strikethrough, underline or other line to every character.',SS,T,'Text'),
 ('fancy-to-plain-text','Fancy Text to Plain Text','plain','Turn styled Unicode text back into plain letters and digits.','','\U0001D407\U0001D41E\U0001D425\U0001D425\U0001D428 \u24E6\u24DE\u24E1\u24DB\u24D3','Text'),
]
CA=[
 ('word-counter','Word Counter','words','Count words, unique words and characters.',[inp('text','Text','The quick brown fox jumps over the lazy dog. The end.','area')],[('words','Words'),('unique','Unique words'),('chars','Characters'),('nospace','Characters without spaces')],'Text'),
 ('character-counter','Character Counter','chars','Characters, letters, digits, spaces, punctuation and bytes.',[inp('text','Text','Hello, World! 123','area')],[('chars','Characters'),('nospace','Without spaces'),('letters','Letters'),('digits','Digits'),('spaces','Spaces'),('punct','Punctuation'),('bytes','UTF-8 bytes')],'Text'),
 ('sentence-counter','Sentence Counter','sentences','Count sentences and average sentence length.',[inp('text','Text','First one. Second one! Is this the third? Yes.','area')],[('sentences','Sentences'),('words','Words'),('avg','Words per sentence')],'Text'),
 ('paragraph-counter','Paragraph Counter','paragraphs','Count paragraphs separated by blank lines.',[inp('text','Text','Para one.\n\nPara two\nstill two.\n\nPara three.','area')],[('paragraphs','Paragraphs'),('words','Words')],'Text'),
 ('line-counter','Line Counter','lines','Count lines, blank lines and the longest line.',[inp('text','Text','one\n\nthree\nfour','area')],[('lines','Lines'),('nonblank','Non-empty lines'),('blank','Blank lines'),('longest','Longest line (chars)')],'Text'),
 ('reading-time','Reading Time Calculator','reading','Reading time at 238 words per minute and speaking time at 150.',[inp('text','Text','Paste your article here to see how long it takes to read.','area')],[('words','Words'),('read','Reading time'),('readsec','Reading seconds'),('speak','Speaking time'),('speaksec','Speaking seconds')],'Text'),
 ('text-analyzer','Text Analyzer','analyzer','Word variety, average lengths, longest and most common word.',[inp('text','Text','the cat and the dog and the bird. Cats are great!','area')],[('words','Words'),('unique','Unique words'),('diversity','Lexical diversity'),('avgword','Average word length'),('longest','Longest word'),('top','Most common word'),('topcount','Times used'),('sentences','Sentences'),('avgsent','Words per sentence')],'Text'),
]
rows=[];meta=[]
D={'Text':'text'}
for slug,name,kind,desc,ctl,sample,cat in TX:
    d=D[cat];path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Paste here" style="min-height:140px">%s</textarea>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:140px"></textarea>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JSENC.replace('%KIND%',json.dumps(kind)).replace('%LIB%',TXT))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['tx',d+'/'+slug,kind])
for slug,name,kind,desc,fields,out,cat in CA:
    d=D[cat];path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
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
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',d+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/text2-pages.json','w'))
print(register(rows),'registered')
