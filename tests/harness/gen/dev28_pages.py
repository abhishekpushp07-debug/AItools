import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *


EX=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const NAMES={271:"Make",272:"Model",274:"Orientation",305:"Software",306:"DateTime",33434:"ExposureTime",33437:"FNumber",34855:"ISO",36867:"DateTimeOriginal",37386:"FocalLength",42036:"LensModel"};
const SZ={1:1,2:1,3:2,4:4,5:8,7:1};
function seg(u){if(u.length<4||u[0]!==255||u[1]!==216)throw new Error("This is not a JPEG file");let p=2;const out=[];
 while(p+4<=u.length){if(u[p]!==255){break}const m=u[p+1];if(m===255){p++;continue}if(m===218||m===217)break;if(m>=208&&m<=215||m===1){p+=2;continue}const len=u[p+2]*256+u[p+3];if(len<2||p+2+len>u.length)break;out.push({m,s:p,e:p+2+len});p+=2+len}return out}
function isExif(u,s){return u[s.s+1]===225&&u[s.s+4]===69&&u[s.s+5]===120&&u[s.s+6]===105&&u[s.s+7]===102&&u[s.s+8]===0&&u[s.s+9]===0}
function parse(u){const sg=seg(u).filter(s=>s.m===225&&isExif(u,s));if(!sg.length)return{found:false,tags:{}};const s=sg[0],t0=s.s+10,end=s.e;
 const le=u[t0]===73&&u[t0+1]===73;if(!le&&!(u[t0]===77&&u[t0+1]===77))throw new Error("The EXIF data is damaged");
 const r16=o=>{if(o+2>end)throw new Error("The EXIF data is damaged");return le?u[o]|u[o+1]<<8:u[o]<<8|u[o+1]};
 const r32=o=>{if(o+4>end)throw new Error("The EXIF data is damaged");return(le?(u[o]|u[o+1]<<8|u[o+2]<<16|u[o+3]*16777216):(u[o]*16777216|u[o+1]<<16|u[o+2]<<8|u[o+3]))>>>0};
 const tags={};let exifPtr=0;
 function ifd(off,top){let p=t0+off;if(p+2>end)throw new Error("The EXIF data is damaged");const n=r16(p);p+=2;for(let i=0;i<n;i++,p+=12){const tag=r16(p),ty=r16(p+2),cnt=r32(p+4);
  if(top&&tag===34665){exifPtr=r32(p+8);continue}const nm=NAMES[tag];if(!nm||!SZ[ty])continue;const sz=SZ[ty]*cnt;let vo=sz<=4?p+8:t0+r32(p+8);if(vo+sz>end)throw new Error("The EXIF data is damaged");
  let val;if(ty===2){let str="";for(let k=0;k<cnt;k++){if(u[vo+k]===0)break;str+=String.fromCharCode(u[vo+k])}val=str}
  else if(ty===3||ty===4){const a=[];for(let k=0;k<cnt;k++)a.push(ty===3?r16(vo+2*k):r32(vo+4*k));val=a.join(",")}
  else if(ty===5){const a=[];for(let k=0;k<cnt;k++)a.push(r32(vo+8*k)+"/"+r32(vo+8*k+4));val=a.join(",")}else continue;
  tags[tag]=[nm,val]}}
 ifd(r32(t0+4),true);if(exifPtr)ifd(exifPtr,false);const o={};Object.keys(tags).map(Number).sort((a,b)=>a-b).forEach(k=>{o[tags[k][0]]=tags[k][1]});return{found:true,tags:o}}
function strip(u){const sg=seg(u).filter(s=>s.m===225&&isExif(u,s));if(!sg.length)return u.slice();const parts=[];let p=0;for(const s of sg){parts.push(u.subarray(p,s.s));p=s.e}parts.push(u.subarray(p));let n=0;parts.forEach(x=>n+=x.length);const o=new Uint8Array(n);let q=0;parts.forEach(x=>{o.set(x,q);q+=x.length});return o}
window.__exif={parse,strip};
const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;");
$("f").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;try{const u=new Uint8Array(await f.arrayBuffer());
 if($("res")){const r=parse(u);$("res").innerHTML=r.found?"<table>"+Object.entries(r.tags).map(([k,v])=>"<tr><th>"+esc(k)+"</th><td>"+esc(v)+"</td></tr>").join("")+"</table>":"";$("st").textContent=r.found?Object.keys(r.tags).length+" tags found.":"No EXIF data in this file."}
 else{const o=strip(u);const a=$("dl");if(a.href.startsWith("blob:"))URL.revokeObjectURL(a.href);a.href=URL.createObjectURL(new Blob([o],{type:"image/jpeg"}));a.download=f.name.replace(/\.[^.]+$/,"")+"-clean.jpg";a.style.display="";$("st").textContent=o.length<u.length?"Removed "+(u.length-o.length)+" bytes of EXIF.":"No EXIF data found. The file is unchanged."}}
 catch(err){$("st").textContent="Error: "+err.message}});
})();"""
rows=[];meta=[]
def w(slug,name,desc,body,js,rel):
    path='images/%s.html'%slug;h=head(name,desc,path,name)
    page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<footer class="mu"><p>Related: %s<a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,rel,js)
    open(ROOT+'/'+path,'w').write(page);rows.append([path,name,'Images',desc]);meta.append(slug)


w('exif-viewer','EXIF Viewer','Read the camera, date, exposure and other EXIF details inside a JPEG photo.','<div class="row"><input id="f" type="file" accept="image/jpeg" aria-label="Choose a JPEG photo"><span id="st" class="mu" role="status" aria-live="polite"></span></div><div id="res" style="overflow:auto"></div>',EX,'<a href="exif-remover.html">EXIF Remover</a> &middot; ')
w('exif-remover','EXIF Remover','Strip the EXIF data, like camera model and date, from a JPEG without re-encoding the picture.','<div class="row"><input id="f" type="file" accept="image/jpeg" aria-label="Choose a JPEG photo"><a id="dl" href="#" style="display:none"><button type="button">Download clean JPEG</button></a><span id="st" class="mu" role="status" aria-live="polite"></span></div>',EX,'<a href="exif-viewer.html">EXIF Viewer</a> &middot; ')
json.dump(meta,open('/tmp/pw/dev28-pages.json','w'))
print(register(rows),'registered')
