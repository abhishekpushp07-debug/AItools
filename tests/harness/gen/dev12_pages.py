import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']

nums=r'''
const E=m=>({error:m});
const MT={"html": "text/html", "htm": "text/html", "css": "text/css", "js": "text/javascript", "json": "application/json", "xml": "application/xml", "txt": "text/plain", "csv": "text/csv", "md": "text/markdown", "pdf": "application/pdf", "zip": "application/zip", "gz": "application/gzip", "tar": "application/x-tar", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "svg": "image/svg+xml", "ico": "image/vnd.microsoft.icon", "bmp": "image/bmp", "tiff": "image/tiff", "avif": "image/avif", "mp3": "audio/mpeg", "wav": "audio/x-wav", "ogg": "audio/ogg", "flac": "audio/flac", "mp4": "video/mp4", "webm": "video/webm", "mov": "video/quicktime", "avi": "video/x-msvideo", "mkv": "video/x-matroska", "woff": "font/woff", "woff2": "font/woff2", "ttf": "font/ttf", "otf": "font/otf", "doc": "application/msword", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "xls": "application/vnd.ms-excel", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "ppt": "application/vnd.ms-powerpoint", "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation", "rtf": "application/rtf", "wasm": "application/wasm", "sql": "application/sql", "sh": "text/x-sh", "py": "text/x-python", "java": "text/x-java", "c": "text/x-csrc", "cpp": "text/x-c++src", "mjs": "text/javascript", "epub": "application/epub+zip", "webp": "image/webp", "yaml": "application/yaml", "yml": "application/yaml"};
const num=x=>typeof x==="number"&&isFinite(x);
const CALC={
 vp(v){const W=v.w,H=v.h,x=v.value;if(![W,H,x].every(num))return E("Enter numbers");if(W<=0||H<=0)return E("Viewport must be positive");
  const mn=Math.min(W,H),mx=Math.max(W,H);const base={px:1,vw:W/100,vh:H/100,vmin:mn/100,vmax:mx/100}[v.unit];if(base===undefined)return E("Choose a unit");
  const px=x*base;return{px:px,vw:px/(W/100),vh:px/(H/100),vmin:px/(mn/100),vmax:px/(mx/100)}},
 grid(v){const W=v.w,c=v.cols,g=v.gutter,m=v.margin;if(![W,c,g,m].every(num))return E("Enter numbers");if(!Number.isInteger(c)||c<1||c>64)return E("Columns must be a whole number from 1 to 64");
  if(W<=0||g<0||m<0)return E("Width must be positive; gutter and margin cannot be negative");const col=(W-2*m-(c-1)*g)/c;if(col<=0)return E("Gutters and margins leave no room for columns");
  const sp=n=>n*col+(n-1)*g;return{col:col,gutters:(c-1)*g,span2:c>=2?sp(2):null,span3:c>=3?sp(3):null,span4:c>=4?sp(4):null,pct:col/W*100}},
 mime(v){let t=String(v.q).trim().toLowerCase();if(!t)return E("Enter a file name or extension");const i=t.lastIndexOf(".");const e=i>=0?t.slice(i+1):t;if(!e||/[^a-z0-9]/.test(e))return E("No usable extension");
  const m=MT[e];if(!m)return E("Unknown extension: "+e);return{ext:e,mime:m,family:m.split("/")[0]}}
};
function compute(kind,v){if(kind!=="mime"){v=Object.assign({},v);for(const k of Object.keys(v)){if(k!=="unit"){const s=String(v[k]).trim();v[k]=s===""?NaN:Number(s)}}}return CALC[kind](v)}
'''
PREV=''

CA=[
 ('viewport-calculator','Viewport Units Calculator','vp','Convert between px, vw, vh, vmin and vmax for a given viewport size.',[inp('value','Value','100'),inp('unit','Unit','px','select',[('px','px'),('vw','vw'),('vh','vh'),('vmin','vmin'),('vmax','vmax')]),inp('w','Viewport width (px)','1440'),inp('h','Viewport height (px)','900')],[('px','px'),('vw','vw'),('vh','vh'),('vmin','vmin'),('vmax','vmax')],'Utilities','util'),
 ('grid-calculator','Grid Column Calculator','grid','Work out column width and column spans for a layout grid.',[inp('w','Container width (px)','1200'),inp('cols','Columns','12'),inp('gutter','Gutter (px)','24'),inp('margin','Side margin (px)','0')],[('col','Column width'),('gutters','Total gutters'),('span2','2-column span'),('span3','3-column span'),('span4','4-column span'),('pct','Column % of width')],'Utilities','util'),
 ('mime-lookup','MIME Type Lookup','mime','Find the MIME type for a file extension or file name.',[inp('q','File name or extension','photo.png','text')],[('ext','Extension'),('mime','MIME type'),('family','Family')],'Utilities','util'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat,dirn in CA:
    path='%s/%s.html'%(dirn,slug);h=head(name,desc,path,name)
    lib=nums
    qrdiv=''
    extra=PREV
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
%s
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script>%s</body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),qrdiv,JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',lib),extra)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',dirn+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev12-pages.json','w'))
print(register(rows),'registered')
