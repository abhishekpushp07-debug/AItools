import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
LIB=r'''
const T=(label,mime,exts,kind)=>({label,mime,exts,kind});
const TY={
 png:T("PNG image","image/png",["png"],"image"),jpeg:T("JPEG image","image/jpeg",["jpg","jpeg","jpe"],"image"),gif:T("GIF image","image/gif",["gif"],"image"),webp:T("WebP image","image/webp",["webp"],"image"),
 bmp:T("BMP image","image/bmp",["bmp"],"image"),tiff:T("TIFF image","image/tiff",["tif","tiff"],"image"),ico:T("ICO icon","image/x-icon",["ico"],"image"),avif:T("AVIF image","image/avif",["avif"],"image"),heic:T("HEIC image","image/heic",["heic","heif"],"image"),psd:T("Photoshop document","image/vnd.adobe.photoshop",["psd"],"image"),
 mp4:T("MP4 video","video/mp4",["mp4","m4v"],"video"),mov:T("QuickTime video","video/quicktime",["mov","qt"],"video"),webm:T("WebM video","video/webm",["webm"],"video"),mkv:T("Matroska video","video/x-matroska",["mkv"],"video"),avi:T("AVI video","video/x-msvideo",["avi"],"video"),
 m4a:T("M4A audio","audio/mp4",["m4a"],"audio"),mp3:T("MP3 audio","audio/mpeg",["mp3"],"audio"),wav:T("WAV audio","audio/wav",["wav"],"audio"),ogg:T("Ogg container","audio/ogg",["ogg","oga","ogv","opus"],"audio"),flac:T("FLAC audio","audio/flac",["flac"],"audio"),
 pdf:T("PDF document","application/pdf",["pdf"],"document"),rtf:T("RTF document","application/rtf",["rtf"],"document"),ps:T("PostScript document","application/postscript",["ps","eps","ai"],"document"),ole:T("Legacy Office document","application/x-ole-storage",["doc","xls","ppt","msg"],"document"),
 docx:T("Word document (DOCX)","application/vnd.openxmlformats-officedocument.wordprocessingml.document",["docx"],"document"),xlsx:T("Excel workbook (XLSX)","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",["xlsx"],"document"),pptx:T("PowerPoint presentation (PPTX)","application/vnd.openxmlformats-officedocument.presentationml.presentation",["pptx"],"document"),
 zip:T("ZIP archive","application/zip",["zip"],"archive"),gz:T("GZIP archive","application/gzip",["gz","tgz"],"archive"),bz2:T("BZIP2 archive","application/x-bzip2",["bz2"],"archive"),xz:T("XZ archive","application/x-xz",["xz"],"archive"),"7z":T("7-Zip archive","application/x-7z-compressed",["7z"],"archive"),rar:T("RAR archive","application/vnd.rar",["rar"],"archive"),tar:T("TAR archive","application/x-tar",["tar"],"archive"),
 sqlite:T("SQLite database","application/vnd.sqlite3",["sqlite","sqlite3","db"],"data"),exe:T("Windows executable","application/vnd.microsoft.portable-executable",["exe","dll"],"program"),elf:T("ELF executable","application/x-elf",["elf","so","o",""],"program"),wasm:T("WebAssembly module","application/wasm",["wasm"],"program"),
 woff:T("WOFF font","font/woff",["woff"],"font"),woff2:T("WOFF2 font","font/woff2",["woff2"],"font"),ttf:T("TrueType font","font/ttf",["ttf"],"font"),otf:T("OpenType font","font/otf",["otf"],"font"),
 svg:T("SVG image","image/svg+xml",["svg"],"text"),html:T("HTML document","text/html",["html","htm"],"text"),xml:T("XML document","application/xml",["xml"],"text"),json:T("JSON data","application/json",["json"],"text"),text:T("Plain text","text/plain",null,"text"),
 empty:T("Empty file","application/x-empty",null,"empty"),bin:T("Unknown binary data","application/octet-stream",null,"unknown")};
function at(u,o,a){if(u.length<o+a.length)return false;for(let i=0;i<a.length;i++)if(u[o+i]!==a[i])return false;return true}
const A=s=>Array.from(s,c=>c.charCodeAt(0));
function asc(u,a,b){let s="";for(let i=a;i<Math.min(b,u.length);i++)s+=String.fromCharCode(u[i]);return s}
function sniffKey(u){
 if(u.length===0)return"empty";
 if(at(u,0,[0x89,0x50,0x4e,0x47,0x0d,0x0a,0x1a,0x0a]))return"png";
 if(at(u,0,[0xff,0xd8,0xff]))return"jpeg";
 if(at(u,0,A("GIF87a"))||at(u,0,A("GIF89a")))return"gif";
 if(at(u,0,A("RIFF"))&&u.length>=12){const t=asc(u,8,12);if(t==="WEBP")return"webp";if(t==="WAVE")return"wav";if(t==="AVI ")return"avi"}
 if(at(u,4,A("ftyp"))){const b=asc(u,8,12);if(b==="avif"||b==="avis")return"avif";if(["heic","heix","hevc","hevx","mif1","msf1"].includes(b))return"heic";if(b==="qt  ")return"mov";if(b==="M4A ")return"m4a";return"mp4"}
 if(at(u,0,A("8BPS")))return"psd";
 if(at(u,0,[0x49,0x49,0x2a,0])||at(u,0,[0x4d,0x4d,0,0x2a]))return"tiff";
 if(at(u,0,[0,0,1,0]))return"ico";
 if(at(u,0,A("BM"))&&u.length>=14)return"bmp";
 if(at(u,0,[0x1a,0x45,0xdf,0xa3]))return asc(u,0,64).includes("webm")?"webm":"mkv";
 if(at(u,0,A("ID3"))||(u.length>=2&&u[0]===0xff&&(u[1]&0xe0)===0xe0&&(u[1]&0x06)!==0))return"mp3";
 if(at(u,0,A("OggS")))return"ogg";
 if(at(u,0,A("fLaC")))return"flac";
 if(at(u,0,A("%PDF-")))return"pdf";
 if(at(u,0,A("{\\rtf")))return"rtf";
 if(at(u,0,A("%!PS")))return"ps";
 if(at(u,0,[0xd0,0xcf,0x11,0xe0,0xa1,0xb1,0x1a,0xe1]))return"ole";
 if(at(u,0,A("PK\x03\x04"))||at(u,0,A("PK\x05\x06"))){const h=asc(u,0,8192);if(h.includes("word/"))return"docx";if(h.includes("xl/"))return"xlsx";if(h.includes("ppt/"))return"pptx";return"zip"}
 if(at(u,0,[0x1f,0x8b]))return"gz";
 if(at(u,0,A("BZh")))return"bz2";
 if(at(u,0,[0xfd,0x37,0x7a,0x58,0x5a,0]))return"xz";
 if(at(u,0,[0x37,0x7a,0xbc,0xaf,0x27,0x1c]))return"7z";
 if(at(u,0,A("Rar!\x1a\x07")))return"rar";
 if(at(u,257,A("ustar")))return"tar";
 if(at(u,0,A("SQLite format 3\0")))return"sqlite";
 if(at(u,0,A("MZ")))return"exe";
 if(at(u,0,[0x7f,0x45,0x4c,0x46]))return"elf";
 if(at(u,0,[0,0x61,0x73,0x6d]))return"wasm";
 if(at(u,0,A("wOFF")))return"woff";
 if(at(u,0,A("wOF2")))return"woff2";
 if(at(u,0,[0,1,0,0,0]))return"ttf";
 if(at(u,0,A("OTTO")))return"otf";
 let s;try{const d=new TextDecoder("utf-8",{fatal:true});s=d.decode(u.subarray(0,65536),{stream:true})}catch(e){return"bin"}
 if(s.charCodeAt(0)===0xfeff)s=s.slice(1);
 for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);if(c<32&&c!==9&&c!==10&&c!==12&&c!==13)return"bin"}
 const t=s.trim(),l=t.toLowerCase();
 if(l.startsWith("<svg")||(l.startsWith("<?xml")&&l.includes("<svg")))return"svg";
 if(l.startsWith("<!doctype html")||l.startsWith("<html"))return"html";
 if(l.startsWith("<?xml"))return"xml";
 if((t[0]==="{"||t[0]==="[")&&u.length<=65536){try{JSON.parse(t);return"json"}catch(e){}}
 return"text"}
function extOf(n){const i=n.lastIndexOf(".");return i<=0?"":n.slice(i+1).toLowerCase()}
function sniff(u,name){const k=sniffKey(u),t=TY[k];const e=extOf(name||"");let m="n/a";if(t.exts)m=t.exts.includes(e)?"yes":"no";return{key:k,label:t.label,mime:t.mime,kind:t.kind,ext:t.exts&&t.exts[0]||"",match:m}}
function human(n){if(n<1024)return n+" B";const U=["KB","MB","GB","TB"];let v=n,i=-1;do{v/=1024;i++}while(v>=1024&&i<3);
 // exact half-up rounding of v to 2 decimals
 const sc=Math.pow(1024,i+1);const c=Math.floor((n*200+sc)/(2*sc));return (c/100).toFixed(2)+" "+U[i]}
function hex(b){return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("")}
async function sha(alg,u){return hex(await crypto.subtle.digest(alg,u))}
async function bytesOf(f){return new Uint8Array(await f.arrayBuffer())}
function pct10(b,t){return t===0?"0.0":(Math.floor((b*2000+t)/(2*t))/10).toFixed(1)}
function sizes(list){const n=list.length;let tot=0;for(const f of list)tot+=f.size;const by=new Map();for(const f of list){const e=extOf(f.name)||"(none)";const o=by.get(e)||{c:0,b:0};o.c++;o.b+=f.size;by.set(e,o)}
 const rows=[...by].sort((a,b)=>b[1].b-a[1].b||(a[0]<b[0]?-1:a[0]>b[0]?1:0)).map(([e,o])=>e+"\t"+o.c+"\t"+o.b+"\t"+human(o.b)+"\t"+pct10(o.b,tot)+"%");
 let big=null,small=null;for(const f of list){if(!big||f.size>big.size)big=f;if(!small||f.size<small.size)small=f}
 return{count:n,total:tot,totalh:human(tot),avgh:n?human(Math.floor((tot*2+n)/(2*n))):"n/a",largest:big?big.name:"n/a",largestsize:big?big.size:0,smallest:small?small.name:"n/a",smallestsize:small?small.size:0,rows:rows.join("\n")}}
async function dups(list){const g=new Map(),order=[];for(const f of list){const h=await sha("SHA-256",f.u8);if(!g.has(h)){g.set(h,[]);order.push(h)}g.get(h).push(f)}
 const gr=order.map(h=>g.get(h)).filter(a=>a.length>1);let extra=0,waste=0;for(const a of gr){extra+=a.length-1;waste+=a[0].size*(a.length-1)}
 return{files:list.length,groups:gr.length,extra:extra,wasted:waste,wastedh:human(waste),detail:gr.map((a,i)=>"Group "+(i+1)+" ("+a.length+" files, "+human(a[0].size)+"): "+a.map(f=>f.name).join(", ")).join("\n")}}
async function compare(a,b){const same=a.length===b.length;let p=0;const m=Math.min(a.length,b.length);while(p<m&&a[p]===b[p])p++;const eq=same&&p===a.length;let d=0;if(same){for(let i=p;i<a.length;i++)if(a[i]!==b[i])d++}
 return{same:eq?"yes":"no",sizea:a.length,sizeb:b.length,sha_a:await sha("SHA-256",a),sha_b:await sha("SHA-256",b),first:eq?"none":String(p),diffs:same?String(d):"n/a"}}
async function inspect(f,u){const s=sniff(u,f.name);return{name:f.name,size:f.size,human:human(f.size),label:s.label,mime:s.mime,match:s.match,modified:new Date(f.lastModified).toISOString(),sha256:await sha("SHA-256",u),sha1:await sha("SHA-1",u),head:Array.from(u.subarray(0,16),x=>x.toString(16).padStart(2,"0")).join(" ")}}
'''
RENDER={
'detect':r'''
const F=$("f");function show(r,labels){const d=$("res");d.innerHTML="";for(const [k,l] of labels){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=l;dd.textContent=r[k];dd.setAttribute("data-k",k);d.append(dt,dd)}}
F.addEventListener("change",async()=>{$("st").textContent="";const f=F.files[0];if(!f)return;try{const u=await bytesOf(f);const r=sniff(u,f.name);r.name=f.name;r.size=f.size;r.human=human(f.size);r.nameext=extOf(f.name)||"(none)";show(r,[["name","File"],["size","Size (bytes)"],["label","Detected type"],["mime","MIME type"],["kind","Category"],["ext","Usual extension"],["nameext","Extension in name"],["match","Name matches content"]])}catch(e){$("st").textContent="Error: "+e.message}});
window.__ft={sniff,human,kind:KIND};''',
'inspect':r'''
const F=$("f");F.addEventListener("change",async()=>{$("st").textContent="";const f=F.files[0];if(!f)return;try{const u=await bytesOf(f);const r=await inspect(f,u);const d=$("res");d.innerHTML="";for(const [k,l] of [["name","Name"],["size","Size (bytes)"],["human","Size"],["label","Type"],["mime","MIME type"],["match","Extension matches content"],["modified","Last modified (UTC)"],["sha256","SHA-256"],["sha1","SHA-1"],["head","First 16 bytes"]]){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=l;dd.textContent=r[k];dd.setAttribute("data-k",k);d.append(dt,dd)}}catch(e){$("st").textContent="Error: "+e.message}});
window.__ft={sniff,human,inspect,kind:KIND};''',
'compare':r'''
const FA=$("fa"),FB=$("fb");async function go(){$("st").textContent="";const a=FA.files[0],b=FB.files[0];if(!a||!b)return;try{const r=await compare(await bytesOf(a),await bytesOf(b));const d=$("res");d.innerHTML="";for(const [k,l] of [["same","Identical"],["sizea","Size A (bytes)"],["sizeb","Size B (bytes)"],["sha_a","SHA-256 A"],["sha_b","SHA-256 B"],["first","First difference at byte"],["diffs","Differing bytes"]]){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=l;dd.textContent=r[k];dd.setAttribute("data-k",k);d.append(dt,dd)}}catch(e){$("st").textContent="Error: "+e.message}}
FA.addEventListener("change",go);FB.addEventListener("change",go);window.__ft={compare,kind:KIND};''',
'dups':r'''
const F=$("f");F.addEventListener("change",async()=>{$("st").textContent="";if(!F.files.length)return;try{const L=[];for(const f of F.files)L.push({name:f.name,size:f.size,u8:await bytesOf(f)});const r=await dups(L);const d=$("res");d.innerHTML="";for(const [k,l] of [["files","Files checked"],["groups","Duplicate groups"],["extra","Extra copies"],["wasted","Wasted bytes"],["wastedh","Wasted space"]]){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=l;dd.textContent=r[k];dd.setAttribute("data-k",k);d.append(dt,dd)}$("det").textContent=r.detail||"No duplicates found."}catch(e){$("st").textContent="Error: "+e.message}});
window.__ft={dups,human,kind:KIND};''',
'sizes':r'''
const F=$("f");F.addEventListener("change",()=>{$("st").textContent="";if(!F.files.length)return;const r=sizes(Array.from(F.files,f=>({name:f.name,size:f.size})));const d=$("res");d.innerHTML="";for(const [k,l] of [["count","Files"],["total","Total (bytes)"],["totalh","Total"],["avgh","Average size"],["largest","Largest file"],["largestsize","Largest (bytes)"],["smallest","Smallest file"],["smallestsize","Smallest (bytes)"]]){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=l;dd.textContent=r[k];dd.setAttribute("data-k",k);d.append(dt,dd)}$("det").textContent="By extension (extension, files, bytes, size, share)\n"+r.rows});
window.__ft={sizes,human,kind:KIND};'''}
PAGES=[
 ('file-type-detector','File Type Detector','detect','Find out what a file really is by reading its first bytes, not its name.',[('f','File',False)],False),
 ('file-inspector','File Inspector','inspect','Name, size, real type, MIME type, SHA-256, SHA-1 and the first bytes of a file.',[('f','File',False)],False),
 ('file-compare','File Compare','compare','Check if two files are identical and where they first differ.',[('fa','File A',False),('fb','File B',False)],False),
 ('duplicate-files','Duplicate File Finder','dups','Find files with identical content among the ones you pick.',[('f','Files',True)],True),
 ('file-size-analyzer','File Size Analyzer','sizes','Total size, largest and smallest file, and size by extension for a set of files.',[('f','Files',True)],True),
]
rows=[];meta=[]
for slug,name,kind,desc,ins,det in PAGES:
    path='files/%s.html'%slug;h=head(name,desc,path,name)
    js='(function(){"use strict";const KIND=%s;const $=id=>document.getElementById(id);\n%s\n%s\n})();'%(json.dumps(kind),LIB,RENDER[kind])
    fi=''.join('<label>%s <input type="file" id="%s"%s></label>'%(l,i,' multiple' if m else '') for i,l,m in ins)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Files are read in your browser and never uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
%s
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),fi,'<pre id="det" style="white-space:pre-wrap;overflow-x:auto"></pre>' if det else '',js)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Files',desc]);meta.append(['files/'+slug,kind])
json.dump(meta,open('/tmp/pw/files-pages.json','w'))
print(register(rows),'registered')
