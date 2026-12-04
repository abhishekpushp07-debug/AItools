import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
LIB=r'''
(function(){"use strict";
const $=id=>document.getElementById(id);const E=m=>{throw new Error(m)};
function openVideo(blob){return new Promise((ok,no)=>{const url=URL.createObjectURL(blob);const v=document.createElement("video");v.muted=true;v.preload="auto";v.playsInline=true;
 v.onloadedmetadata=()=>{if(!isFinite(v.duration)||!v.videoWidth)no(new Error("This browser cannot read that video (try MP4 or WebM)"));else ok({v,url})};
 v.onerror=()=>no(new Error("This browser cannot read that video (try MP4 or WebM)"));v.src=url})}
function seek(v,t){return new Promise((ok,no)=>{const to=setTimeout(()=>no(new Error("Seeking timed out")),15000);v.onseeked=()=>{clearTimeout(to);ok()};v.onerror=()=>{clearTimeout(to);no(new Error("Seek failed"))};
 const T=Math.min(t,Math.max(0,v.duration-0.01));if(Math.abs(v.currentTime-T)<1e-6&&v.readyState>=2){clearTimeout(to);ok();return}v.currentTime=T})}
const gcd=(a,b)=>b?gcd(b,a%b):a;
function num(x,lo,hi,nm){const v=Number(String(x).trim());if(String(x).trim()===""||!Number.isFinite(v)||v<lo||v>hi)E(nm+" must be a number from "+lo+" to "+hi);return v}
const toBlob=c=>new Promise((ok,no)=>c.toBlob(b=>b?ok(b):no(new Error("Could not make a PNG")),"image/png"));
async function pngInfo(b){const u=new Uint8Array(await b.arrayBuffer());const dv=new DataView(u.buffer);return{sig:u[0]===0x89&&u[1]===0x50&&u[2]===0x4e&&u[3]===0x47,w:dv.getUint32(16),h:dv.getUint32(20),len:u.length}}
const px=(ctx,x,y)=>{const d=ctx.getImageData(x,y,1,1).data;return[d[0],d[1],d[2]]};
async function frames(V,p){const list=String(p.times).split(",").map(s=>s.trim()).filter(s=>s!=="");if(!list.length)E("Enter at least one time in seconds, like 0,1.5,3");if(list.length>50)E("Up to 50 frames at a time");
 const out=[];const w=V.v.videoWidth,h=V.v.videoHeight;const c=document.createElement("canvas");c.width=w;c.height=h;const ctx=c.getContext("2d",{willReadFrequently:true});
 for(const s of list){const t=num(s,0,1e9,"Time");if(t>V.v.duration)E("Time "+t+" is past the end of the video ("+V.v.duration.toFixed(2)+" s)");await seek(V.v,t);ctx.drawImage(V.v,0,0,w,h);const blob=await toBlob(c);out.push({t,w,h,rgb:px(ctx,w>>1,h>>1),blob})}
 return out}
async function thumbs(V,p){const n=num(p.count,1,24,"Count"),cols=num(p.cols,1,8,"Columns"),tw=num(p.tw,40,640,"Thumbnail width");if(n!==Math.floor(n)||cols!==Math.floor(cols)||tw!==Math.floor(tw))E("Count, columns and width must be whole numbers");
 const vw=V.v.videoWidth,vh=V.v.videoHeight,th=Math.max(1,Math.round(tw*vh/vw)),rows=Math.ceil(n/cols);const c=document.createElement("canvas");c.width=cols*tw;c.height=rows*th;const ctx=c.getContext("2d",{willReadFrequently:true});ctx.fillStyle="#000";ctx.fillRect(0,0,c.width,c.height);
 const times=[],cells=[];for(let i=0;i<n;i++){const t=V.v.duration*(i+0.5)/n;times.push(t);await seek(V.v,t);const x=(i%cols)*tw,y=Math.floor(i/cols)*th;ctx.drawImage(V.v,x,y,tw,th);cells.push(px(ctx,x+(tw>>1),y+(th>>1)))}
 return{canvas:c,w:c.width,h:c.height,rows,cols,count:n,times,cells,blob:await toBlob(c)}}
function info(V,file){const w=V.v.videoWidth,h=V.v.videoHeight,g=gcd(w,h);return{duration:V.v.duration,width:w,height:h,aspect:(w/g)+":"+(h/g),size:file.size,type:file.type||"unknown"}}
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
window.__vid={kind:KIND,async run(kind,b64,p,mime){const f=new Blob([unb64(b64)],{type:mime||"video/webm"});const V=await openVideo(f);try{
 if(kind==="info")return info(V,f);
 if(kind==="frames"){const r=await frames(V,p);const o=[];for(const x of r)o.push({t:x.t,w:x.w,h:x.h,rgb:x.rgb,png:await pngInfo(x.blob)});return o}
 if(kind==="thumbs"){const r=await thumbs(V,p);return{w:r.w,h:r.h,rows:r.rows,cols:r.cols,count:r.count,times:r.times,cells:r.cells,png:await pngInfo(r.blob)}}}finally{URL.revokeObjectURL(V.url)}},last:0};
function params(){const p={};document.querySelectorAll(".p").forEach(e=>p[e.name]=e.value);return p}
let urls=[];
$("go").addEventListener("click",async()=>{const st=$("st"),res=$("res");st.textContent="Working...";res.innerHTML="";urls.forEach(u=>URL.revokeObjectURL(u));urls=[];
 try{const file=$("file").files[0];if(!file)E("Choose a video first");const V=await openVideo(file);
  try{
  if(KIND==="info"){const r=info(V,file);res.innerHTML=[["Duration",r.duration.toFixed(3)+" s"],["Width",r.width+" px"],["Height",r.height+" px"],["Aspect ratio",r.aspect],["File size",r.size+" bytes"],["Type",r.type]].map(x=>"<dt>"+x[0]+"</dt><dd>"+x[1]+"</dd>").join("");st.textContent=""}
  else if(KIND==="frames"){const r=await frames(V,params());for(const x of r){const u=URL.createObjectURL(x.blob);urls.push(u);const name="frame-"+String(x.t).replace(".","_")+"s.png";const fg=document.createElement("figure");fg.innerHTML="<img alt=\"Frame at "+x.t+" s\" style=\"max-width:100%;height:auto\"><figcaption><a class=\"dl\" download=\""+name+"\">Download "+name+"</a></figcaption>";fg.querySelector("img").src=u;fg.querySelector("a").href=u;res.appendChild(fg)}st.textContent=r.length+" frame"+(r.length===1?"":"s")+" ready"}
  else{const r=await thumbs(V,params());const u=URL.createObjectURL(r.blob);urls.push(u);res.innerHTML="<img alt=\"Contact sheet\" style=\"max-width:100%;height:auto\"><p><a class=\"dl\" download=\"contact-sheet.png\">Download contact-sheet.png</a></p>";res.querySelector("img").src=u;res.querySelector("a").href=u;st.textContent=r.count+" thumbnails, "+r.w+" x "+r.h+" px"}
  }finally{URL.revokeObjectURL(V.url)}
  window.__vid.last=Date.now()}
 catch(e){st.textContent="Error: "+e.message}});
})();
'''
def P(n,l,d,step='1',lo='1'):return '<label>%s <input class="p" type="number" name="%s" value="%s" step="%s" min="%s"></label>'%(l,n,d,step,lo)
TOOLS=[
 ('video-inspector','Video Inspector','info','See the duration, size in pixels, aspect ratio and file size of a video.',[],'info'),
 ('video-frames','Video Frames at Chosen Times','frames','Save still frames from a video as PNG files at the times you choose.',['<label>Times in seconds, comma separated <input class="p" type="text" name="times" value="0,1.5,3"></label>'],'frame'),
 ('video-thumbnails','Video Thumbnail Sheet','thumbs','Make one PNG contact sheet of evenly spaced frames from a video.',[P('count','Thumbnails','6'),P('cols','Columns','3'),P('tw','Thumbnail width (px)','160')],'sheet'),
]
rows=[];meta=[]
for slug,name,kind,desc,ps,outn in TOOLS:
    path='media/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Your browser decodes the video, so MP4 and WebM usually work (codec support depends on the browser). Nothing is uploaded.</p>
<div class="row"><label>Video file <input type="file" id="file" class="fi" accept="video/*,.mp4,.webm,.mov,.m4v,.ogv"></label></div>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<div class="row"><button id="go">%s</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<div id="res"></div>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(ps),{'info':'Inspect','frames':'Extract frames','thumbs':'Make sheet'}[kind],'const KIND=%s;'%json.dumps(kind)+LIB)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Media',desc]);meta.append(['vid','media/'+slug,kind,[p.split('name="')[1].split('"')[0] for p in ps]])
json.dump(meta,open('/tmp/pw/media4-pages.json','w'))
print(register(rows),'registered')
