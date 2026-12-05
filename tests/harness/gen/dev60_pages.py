import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Font Inspector</h1>
<p class="mu">Read the names, metrics and tables of a TTF, OTF or WOFF font file. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept=".ttf,.otf,.woff,font/ttf,font/otf,font/woff" aria-label="Choose a font file"></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="responsive-font-calculator.html">Responsive Font Calculator</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const OUT=[["format","Format"],["family","Family"],["subfamily","Style"],["fullname","Full name"],["version","Version"],["psname","PostScript name"],["glyphs","Glyphs"],["upem","Units per em"],["weight","Weight class"],["tables","Tables"],["taglist","Table tags"]];
const E=m=>{const e=new Error(m);return e};
const tag=(v,o)=>String.fromCharCode(v.getUint8(o),v.getUint8(o+1),v.getUint8(o+2),v.getUint8(o+3));
async function inflate(u8){const ds=new DecompressionStream("deflate");const w=ds.writable.getWriter();w.write(u8);w.close();
 return new Uint8Array(await new Response(ds.readable).arrayBuffer())}
async function readTables(buf){const b=new Uint8Array(buf);if(b.length<12)throw E("That file is not a font");
 const v=new DataView(b.buffer,b.byteOffset,b.byteLength);const sig=tag(v,0);const tabs=new Map();
 if(sig==="wOF2")throw E("WOFF2 is not supported, use TTF, OTF or WOFF");
 if(sig==="ttcf")throw E("Font collections (TTC) are not supported");
 if(sig==="wOFF"){const n=v.getUint16(12);if(b.length<44+20*n)throw E("Font file is truncated");
  for(let i=0;i<n;i++){const o=44+20*i,t=tag(v,o),off=v.getUint32(o+4),cl=v.getUint32(o+8),ol=v.getUint32(o+12);
   if(off+cl>b.length)throw E("Font file is truncated");
   let d=b.slice(off,off+cl);if(cl<ol){try{d=await inflate(d)}catch(e){throw E("Font file is corrupt")}if(d.length!==ol)throw E("Font file is corrupt")}
   tabs.set(t,d)}
  return{format:"WOFF ("+(tag(v,4)==="OTTO"?"CFF":"TrueType")+")",tabs}}
 if(!(sig==="\u0000\u0001\u0000\u0000"||sig==="true"||sig==="OTTO"))throw E("That file is not a font");
 const n=v.getUint16(4);if(b.length<12+16*n)throw E("Font file is truncated");
 for(let i=0;i<n;i++){const o=12+16*i,t=tag(v,o),off=v.getUint32(o+8),len=v.getUint32(o+12);
  if(off+len>b.length)throw E("Font file is truncated");tabs.set(t,b.slice(off,off+len))}
 return{format:sig==="OTTO"?"OpenType (CFF)":"TrueType",tabs}}
function names(t){const r={};if(!t||t.length<6)return r;const v=new DataView(t.buffer,t.byteOffset,t.byteLength);
 const cnt=v.getUint16(2),so=v.getUint16(4);const win={},mac={};
 for(let i=0;i<cnt;i++){const o=6+12*i;if(o+12>t.length)break;const pl=v.getUint16(o),en=v.getUint16(o+2),la=v.getUint16(o+4),id=v.getUint16(o+6),len=v.getUint16(o+8),off=v.getUint16(o+10);
  if(so+off+len>t.length)continue;const raw=t.subarray(so+off,so+off+len);
  if(pl===3&&en===1&&la===0x409&&!(id in win)){let s="";for(let k=0;k+1<raw.length;k+=2)s+=String.fromCharCode(raw[k]<<8|raw[k+1]);win[id]=s}
  else if(pl===1&&en===0&&la===0&&!(id in mac)){let s="";for(const c of raw)s+=String.fromCharCode(c);mac[id]=s}}
 for(const id of [1,2,4,5,6])r[id]=id in win?win[id]:(id in mac?mac[id]:"-");return r}
async function inspect(buf){const {format,tabs}=await readTables(buf);
 if(!tabs.has("head")||!tabs.has("maxp"))throw E("Font is missing required tables");
 const h=tabs.get("head"),m=tabs.get("maxp");if(h.length<20||m.length<6)throw E("Font file is truncated");
 const hv=new DataView(h.buffer,h.byteOffset,h.byteLength),mv=new DataView(m.buffer,m.byteOffset,m.byteLength);
 const nm=names(tabs.get("name"));let weight="-";const os=tabs.get("OS/2");if(os&&os.length>=6)weight=String(new DataView(os.buffer,os.byteOffset,os.byteLength).getUint16(4));
 const tg=Array.from(tabs.keys()).sort();
 return{format,family:nm[1]||"-",subfamily:nm[2]||"-",fullname:nm[4]||"-",version:nm[5]||"-",psname:nm[6]||"-",glyphs:String(mv.getUint16(4)),upem:String(hv.getUint16(18)),weight,tables:String(tabs.size),taglist:tg.join(" ")}}
async function safe(buf){try{return await inspect(buf)}catch(e){return{error:e.message}}}
window.__font={inspect:safe};
$("f").addEventListener("change",async()=>{const f=$("f").files[0];$("res").innerHTML="";if(!f)return;
 if(f.size>30*1024*1024){$("st").textContent="Font must be at most 30 MB";return}
 const r=await safe(await f.arrayBuffer());if(r.error){$("st").textContent=r.error;return}
 $("st").textContent="";$("res").innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\"></dd>").join("");
 OUT.forEach(([k])=>{$("res").querySelector('[data-k="'+k+'"]').textContent=r[k]})});
})();"""
h=head("Font Inspector","Read the names, metrics and tables of a TTF, OTF or WOFF font file.","design/font-inspector.html","Font Inspector")
open(ROOT+'/design/font-inspector.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
register([["design/font-inspector.html","Font Inspector","Design","Read the names, metrics and tables of a TTF, OTF or WOFF font file."]])
print("written")
