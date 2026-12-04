import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const WS=/^[ \t\r\n]*$/,TRIM=s=>s.replace(/^[ \t\r\n]+|[ \t\r\n]+$/g,"");
const escT=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"),escA=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;");
const cpl=s=>[...s].length;
function xmlfmt(el,d,unit,out){const pad=unit.repeat(d);let tag="<"+el.nodeName;for(const a of el.attributes)tag+=" "+a.name+'="'+escA(a.value)+'"';
 const items=[];let buf=null;for(const n of el.childNodes){if(n.nodeType===3||n.nodeType===4){buf=(buf===null?"":buf)+n.nodeValue}else if(n.nodeType===1){if(buf!==null){items.push(buf);buf=null}items.push(n)}}if(buf!==null)items.push(buf);
 const parts=items.filter(x=>typeof x!=="string"||!WS.test(x));
 if(!parts.length){out.push(pad+tag+"/>");return}
 if(parts.length===1&&typeof parts[0]==="string"){out.push(pad+tag+">"+escT(TRIM(parts[0]))+"</"+el.nodeName+">");return}
 out.push(pad+tag+">");for(const x of parts){if(typeof x==="string")out.push(pad+unit+escT(TRIM(x)));else xmlfmt(x,d+1,unit,out)}out.push(pad+"</"+el.nodeName+">")}
function stripC(s){let o="",i=0,n=s.length,q=null;while(i<n){const c=s[i];if(q){o+=c;if(c==="\\"&&i+1<n){o+=s[i+1];i+=2;continue}if(c===q)q=null;i++;continue}
  if(c==='"'||c==="'"){q=c;o+=c;i++;continue}if(c==="/"&&s[i+1]==="*"){const j=s.indexOf("*/",i+2);if(j<0)return null;o+=" ";i=j+2;continue}o+=c;i++}
 return q?null:o}
function clean(seg,min){let o="",ins=null,pd=0,sp=false,ns=false;for(let i=0;i<seg.length;i++){const c=seg[i];
  if(ins){o+=c;if(c==="\\"&&i+1<seg.length){o+=seg[i+1];i++}else if(c===ins)ins=null;continue}
  if(/[ \t\r\n\f]/.test(c)){sp=true;continue}
  if(sp&&o!==""&&!ns)o+=" ";sp=false;ns=false;
  if(c==='"'||c==="'"){ins=c;o+=c}else if(c==="("){pd++;o+=c}else if(c===")"){if(pd>0)pd--;o+=c}
  else if(c===","&&pd===0){o+=min?",":", ";ns=true}else o+=c}
 return o.replace(/ +$/,"")}
function colon(s){let ins=null,pd=0;for(let i=0;i<s.length;i++){const c=s[i];if(ins){if(c==="\\")i++;else if(c===ins)ins=null;continue}if(c==='"'||c==="'")ins=c;else if(c==="(")pd++;else if(c===")"){if(pd>0)pd--}else if(c===":"&&pd===0)return i}return -1}
function decl(seg,min){const c=clean(seg,min);if(c===""||c[0]==="@")return c;const k=colon(c);if(k<0)return c;return c.slice(0,k).replace(/ +$/,"")+(min?":":": ")+c.slice(k+1).replace(/^ +/,"")}
function cssfmt(src,min,unit){const s=stripC(src);if(s===null)return null;let depth=0,pd=0,ins=null,buf="";const out=[];let mo="";
 const emit=t=>out.push(unit.repeat(depth)+t);
 for(let i=0;i<s.length;i++){const c=s[i];
  if(ins){buf+=c;if(c==="\\"&&i+1<s.length){buf+=s[i+1];i++}else if(c===ins)ins=null;continue}
  if(c==='"'||c==="'"){ins=c;buf+=c;continue}
  if(c==="("){pd++;buf+=c;continue}if(c===")"){if(pd>0)pd--;buf+=c;continue}
  if(pd>0){buf+=c;continue}
  if(c==="{"){const t=clean(buf,min);if(min)mo+=t+"{";else emit(t+" {");depth++;buf=""}
  else if(c===";"){const t=decl(buf,min);if(t!==""){if(min)mo+=t+";";else emit(t+";")}buf=""}
  else if(c==="}"){const t=decl(buf,min);if(depth===0)return null;if(t!==""){if(min)mo+=t;else emit(t+";")}if(min){if(t===""&&mo.endsWith(";"))mo=mo.slice(0,-1);mo+="}"}depth--;if(!min)emit("}");buf=""}
  else buf+=c}
 if(depth!==0||ins||clean(buf,min)!=="")return null;return min?mo:out.join("\n")}
const CALC={
 xmlfmt(v){const t=String(v.xml);if(!t.trim())return E("Paste some XML");const d=new DOMParser().parseFromString(t,"application/xml");if(d.getElementsByTagName("parsererror").length)return E("That XML is not well-formed");
  const unit=v.indent==="tab"?"\t":v.indent==="4"?"    ":v.indent==="2"?"  ":null;if(unit===null)return E("Choose an indent");const out=[];if(v.decl==="yes")out.push('<?xml version="1.0" encoding="UTF-8"?>');xmlfmt(d.documentElement,0,unit,out);return{xml:out.join("\n"),lines:out.length}},
 cssfmt(v){const t=String(v.css);if(!t.trim())return E("Paste some CSS");const unit=v.indent==="tab"?"\t":v.indent==="4"?"    ":v.indent==="2"?"  ":null;if(unit===null)return E("Choose an indent");if(v.mode!=="beautify"&&v.mode!=="minify")return E("Choose a mode");
  const r=cssfmt(t,v.mode==="minify",unit);if(r===null)return E("Unbalanced braces, quotes or comment");if(r==="")return E("Nothing to format");return{css:r,length:cpl(r)}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
IND=[('2','2 spaces'),('4','4 spaces'),('tab','Tab')]
CA=[
 ('xml-formatter','XML Formatter','xmlfmt','Pretty-print XML with the indent you choose. Comments are removed and whitespace-only text is dropped.',[inp('xml','XML','<root><item id="1">A</item><item id="2"/><list><x>1</x><x>2</x></list></root>','area'),S('indent','Indent',IND,'2'),S('decl','XML declaration',[('no','Leave out'),('yes','Add')],'no')],[('xml','Formatted XML'),('lines','Lines')],'Developer'),
 ('css-formatter','CSS Formatter','cssfmt','Beautify or minify CSS. Comments are removed. Strings and url() contents stay as written.',[inp('css','CSS','a{color:red;background:url(x.png)}\n@media (min-width:600px){.b,.c{margin:0 auto}}','area'),S('mode','Mode',[('beautify','Beautify'),('minify','Minify')],'beautify'),S('indent','Indent',IND,'2')],[('css','Result'),('length','Characters')],'Developer'),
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
json.dump(meta,open('/tmp/pw/dev9b-pages.json','w'))
print(register(rows),'registered')
