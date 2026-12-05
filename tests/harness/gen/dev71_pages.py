import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ROWS=[]
def emit(folder,slug,title,desc,cat,body,script,regdesc):
    h=head(title,desc,f"{folder}/{slug}.html",title)
    open(ROOT+f'/{folder}/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+body+'</main>\n<script>'+script+'</script></body></html>')
    ROWS.append([f"{folder}/{slug}.html",title,cat,regdesc])
FOOT='<footer class="mu"><p>Related: %s &middot; <a href="../index.html">All tools</a></p></footer>'
ENGINE=r"""
function even(n){return n-(n%2)}
function dims(sw,sh,w,h,keep){
 if(!(Number.isInteger(sw)&&Number.isInteger(sh)&&sw>=1&&sh>=1))throw new Error("The video has no picture");
 if(!Number.isInteger(w)||w<16||w>4096)throw new Error("Width must be a whole number from 16 to 4096");
 if(keep){const hh=even(Math.floor(sh*w/sw+0.5));if(hh<2)throw new Error("Height is too small");return{w:even(w),h:hh}}
 if(!Number.isInteger(h)||h<16||h>4096)throw new Error("Height must be a whole number from 16 to 4096");
 return{w:even(w),h:even(h)}}
function range(dur,s,e){
 if(!(isFinite(dur)&&dur>0))throw new Error("The video has no duration");
 if(!(isFinite(s)&&isFinite(e)))throw new Error("Enter a start and an end time");
 if(s<0)throw new Error("Start cannot be negative");
 if(e>dur+0.001)throw new Error("End is after the end of the video");
 if(e<=s)throw new Error("End must be after start");
 return Math.floor((e-s)*1000+0.5)/1000}
const $=id=>document.getElementById(id);
function once(el,ev){return new Promise((ok,no)=>{const f=()=>{el.removeEventListener(ev,f);el.removeEventListener("error",er);ok()};const er=()=>{el.removeEventListener(ev,f);el.removeEventListener("error",er);no(new Error("This file could not be read as a video"))};el.addEventListener(ev,f);el.addEventListener("error",er)})}
async function load(file){
 const v=document.createElement("video");v.preload="auto";v.playsInline=true;v.src=URL.createObjectURL(file);
 await once(v,"loadedmetadata");return v}
async function encode(v,o){
 // o: start,end,w,h,audio("none"|"mix"|"only"),video(bool)
 const AC=window.AudioContext||window.webkitAudioContext;let stream,actx=null,dst=null;
 if(o.video){const cv=document.createElement("canvas");cv.width=o.w;cv.height=o.h;o.cv=cv;stream=cv.captureStream(30)}else stream=new MediaStream();
 if(o.audio!=="none"&&v.mozCaptureStream){v.muted=false;(v.captureStream||v.mozCaptureStream).call(v).getAudioTracks().forEach(t=>stream.addTrack(t))}
 else if(o.audio!=="none"&&AC){actx=new AC();const src=actx.createMediaElementSource(v);dst=actx.createMediaStreamDestination();src.connect(dst);dst.stream.getAudioTracks().forEach(t=>stream.addTrack(t));if(actx.state==="suspended")await actx.resume()}
 else v.muted=true;
 const hasA=stream.getAudioTracks().length>0;
 const T=o.mimes?o.mimes:o.video?(hasA?["video/webm;codecs=vp8,opus","video/webm"]:["video/webm;codecs=vp8","video/webm"]):["audio/webm;codecs=opus","audio/webm"];
 const mime=T.find(t=>MediaRecorder.isTypeSupported(t))||"";
 const ro={};if(mime)ro.mimeType=mime;if(o.vbps){ro.videoBitsPerSecond=o.vbps;ro.audioBitsPerSecond=Math.min(128000,Math.max(24000,Math.floor(o.vbps*0.2)))}const rec=new MediaRecorder(stream,ro);const chunks=[];
 rec.ondataavailable=e=>{if(e.data&&e.data.size)chunks.push(e.data)};
 const done=new Promise(ok=>{rec.onstop=ok});
 if(o.start>0){const sk=once(v,"seeked");v.currentTime=o.start;await sk}else v.currentTime=0;
 const g=o.video?o.cv.getContext("2d"):null;
 v.playbackRate=o.rate||1;rec.start(250);await v.play();
 await new Promise(ok=>{const tick=()=>{if(g){if(o.draw)o.draw(g,v,o.cv);else g.drawImage(v,0,0,o.cv.width,o.cv.height)}if(o.onp)o.onp(Math.min(1,(v.currentTime-o.start)/(o.end-o.start)));
  if(v.currentTime>=o.end||v.ended){ok();return}requestAnimationFrame(tick)};tick()});
 v.pause();rec.stop();await done;stream.getTracks().forEach(t=>t.stop());if(actx)actx.close();
 return{blob:new Blob(chunks,{type:rec.mimeType||mime||(o.video?"video/webm":"audio/webm")}),type:rec.mimeType||mime}}
function cropRect(sw,sh,x,y,w,h){
 if(![sw,sh,x,y,w,h].every(Number.isInteger))throw new Error("Crop values must be whole numbers");
 if(x<0||y<0)throw new Error("Left and top cannot be negative");
 if(w<16||h<16)throw new Error("Crop width and height must be at least 16");
 if(x+w>sw||y+h>sh)throw new Error("The crop area is outside the video");
 return{x,y,w:even(w),h:even(h)}}
function rotDims(sw,sh,d){
 if(![90,180,270].includes(d))throw new Error("Rotation must be 90, 180 or 270 degrees");
 return(d===180)?{w:even(sw),h:even(sh)}:{w:even(sh),h:even(sw)}}
function rate(r){if(!(isFinite(r)&&r>=0.25&&r<=4))throw new Error("Speed must be from 0.25 to 4");return r}
function compressPlan(sw,sh,pct,kbps){
 if(!Number.isInteger(pct)||pct<10||pct>100)throw new Error("Size must be a whole number from 10 to 100 percent");
 if(!Number.isInteger(kbps)||kbps<30||kbps>20000)throw new Error("Bitrate must be a whole number from 30 to 20000 kbps");
 const w=even(Math.floor(sw*pct/100+0.5)),h=even(Math.floor(sh*pct/100+0.5));
 if(w<16||h<16)throw new Error("The video would be too small, use a larger size");
 return{w,h,bps:kbps*1000}}
function gifPlan(vd,sw,sh,start,dur,fps,w){
 if(!(isFinite(vd)&&vd>0))throw new Error("The video has no duration");
 if(!Number.isInteger(fps)||fps<1||fps>15)throw new Error("Frames per second must be a whole number from 1 to 15");
 if(!Number.isInteger(w)||w<16||w>480)throw new Error("Width must be a whole number from 16 to 480");
 if(!(isFinite(start)&&start>=0))throw new Error("Start cannot be negative");
 if(!(isFinite(dur)&&dur>=0.2&&dur<=10))throw new Error("Length must be from 0.2 to 10 seconds");
 const n=Math.floor(dur*fps+1e-9);if(n<1)throw new Error("Length is too short for this frame rate");
 const times=[];for(let i=0;i<n;i++)times.push(Math.floor((start+i/fps)*1000+0.5)/1000);
 if(times[n-1]>=vd)throw new Error("The range goes past the end of the video");
 return{n,w,h:Math.max(1,Math.floor(sh*w/sw+0.5)),dcs:Math.floor(100/fps+0.5),times}}
// 216-entry RGB cube palette (6 levels/channel), padded to 256
const PAL=[];for(let r=0;r<6;r++)for(let g=0;g<6;g++)for(let b=0;b<6;b++)PAL.push(r*51,g*51,b*51);
while(PAL.length<768)PAL.push(0,0,0);
function qidx(r,g,b){const q=x=>{const v=Math.floor(x*6/256);return v>5?5:v};return 36*q(r)+6*q(g)+q(b)}
function lzw(indices,minCode){const out=[];let cur=0,nb=0;
 const emit=c=>{cur|=c<<nb;nb+=minCode?0:0;};
 const bits=[];let acc=0,acn=0;const put=(c,w)=>{acc|=c<<acn;acn+=w;while(acn>=8){bits.push(acc&255);acc>>=8;acn-=8}};
 const clear=1<<minCode,eoi=clear+1;let next=eoi+1,width=minCode+1;let dict=new Map();
 const flush=()=>{put(clear,width);dict=new Map();next=eoi+1;width=minCode+1};
 put(clear,width);let prev=indices[0];
 for(let i=1;i<indices.length;i++){const k=indices[i];const key=prev*256+k;
  if(dict.has(key)){prev=dict.get(key)}
  else{put(prev,width);dict.set(key,next++);if(next===(1<<width)+1&&width<12)width++;if(next===4096)flush();prev=k}}
 put(prev,width);put(eoi,width);if(acn>0)bits.push(acc&255);return bits}
function encodeGif(frames,w,h,dcs,loop){const bytes=[71,73,70,56,57,97];
 const push=(...a)=>bytes.push(...a);
 push(w&255,w>>8,h&255,h>>8,0xF7,0,0);
 push(...PAL);
 if(loop){push(0x21,0xFF,11);push(...[78,69,84,83,67,65,80,69,50,46,48]);push(3,1,0,0,0)}
 frames.forEach(px=>{push(0x21,0xF9,4,0,dcs&255,dcs>>8,0,0);
  push(0x2C,0,0,0,0,w&255,w>>8,h&255,h>>8,0);
  const idx=new Uint8Array(w*h);
  for(let i=0,p=0;i<idx.length;i++,p+=4){idx[i]=px[p+3]<128?0:qidx(px[p],px[p+1],px[p+2])}
  push(8);const data=lzw(idx,8);
  for(let i=0;i<data.length;i+=255){const n=Math.min(255,data.length-i);push(n);for(let j=0;j<n;j++)push(data[i+j])}
  push(0)});
 push(0x3B);return bytes}
function fmtB(n){return n+" bytes"}
async function run(opts){
 const f=$("f").files[0];if(!f){$("st").textContent="Choose a video file first";return}
 $("go").disabled=true;$("dlp").style.display="none";$("pv").style.display="none";$("res").innerHTML="";
 let v;try{$("st").textContent="Reading the video...";v=await load(f)}catch(e){$("st").textContent=e.message;$("go").disabled=false;return}
 let plan;try{plan=opts.plan(v)}catch(e){$("st").textContent=e.message;$("go").disabled=false;return}
 try{$("st").textContent="Processing in real time, keep this tab open...";
  const r=await encode(v,Object.assign({onp:p=>{$("pg").value=p}},plan.enc));
  if(!r.blob.size)throw new Error("The browser produced an empty file");
  const url=URL.createObjectURL(r.blob);const pv=$("pv");pv.src=url;pv.style.display="";
  $("dl").href=url;$("dl").download=opts.name(f.name,r.type);$("dlp").style.display="";
  $("res").innerHTML=plan.info.concat([["Size",fmtB(r.blob.size)],["Format",r.type||"webm"]]).map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
  $("st").textContent="Done"}
 catch(e){$("st").textContent=e&&e.message?e.message:"Processing failed"}
 $("go").disabled=false}
function base(n){return n.replace(/\.[^.]*$/,"")||"video"}
"""
HEAD=lambda t,intro,opts:f"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>{t}</h1>
<p class="mu">{intro} Runs in your browser in real time, so a 10 second clip takes about 10 seconds. Nothing is uploaded. The result is a WebM file.</p>
<div class="row"><label>Video file <input type="file" id="f" accept="video/*,.mp4,.webm,.mov,.ogv,.m4v"></label></div>
{opts}
<div class="row"><button id="go" type="button">Start</button> <progress id="pg" max="1" value="0"></progress></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<video id="pv" controls playsinline style="display:none;max-width:100%"></video>
<dl id="res"></dl>
<p id="dlp" style="display:none"><a id="dl">Download result</a></p>
"""
def S(hook,body):return '(function(){"use strict";'+ENGINE+hook+body+'})();'

HK='window.__vt={compressPlan,gifPlan,encodeGif,qidx,formats:()=>FORMATS.filter(f=>MediaRecorder.isTypeSupported(f[1])).map(f=>f[0])};'
FORM=r"""const FORMATS=[["webm-vp8","video/webm;codecs=vp8,opus"],["webm-vp9","video/webm;codecs=vp9,opus"],["mp4","video/mp4"]];"""
emit('media','video-compress','Video Compress','Make a video file smaller by lowering its size and bitrate, in your browser.','Media',
HEAD('Video Compress','Pick a picture size and a target bitrate. Lower numbers make a smaller file with less detail.','<div class="row"><label>Picture size % <input type="number" id="p" value="50" min="10" max="100"></label> <label>Bitrate (kbps) <input type="number" id="b" value="150" min="30" max="20000"></label></div>')
+FOOT%'<a href="video-resize.html">Video Resize</a> &middot; <a href="video-converter.html">Video Converter</a>',
S(HK,FORM+'$("go").addEventListener("click",()=>run({name:n=>base(n)+"-compressed.webm",plan:v=>{const c=compressPlan(v.videoWidth,v.videoHeight,parseInt($("p").value,10),parseInt($("b").value,10));return{enc:{start:0,end:v.duration,w:c.w,h:c.h,audio:"mix",video:true,vbps:c.bps},info:[["Picture",c.w+" x "+c.h],["Target bitrate",c.bps/1000+" kbps"]]}}}));'),
'Shrink a video by lowering its size and bitrate, in your browser.')
emit('media','video-converter','Video Converter','Convert a video to WebM (VP8 or VP9) or MP4 when your browser supports it.','Media',
HEAD('Video Converter','Choose an output format. Only formats your browser can write are enabled. The MP4 option writes an MP4 container, but the video codec inside is chosen by your browser and can be VP9 or H.264, so some older players may not open it.','<div class="row"><label>Format <select id="fm"><option value="webm-vp8">WebM (VP8)</option><option value="webm-vp9">WebM (VP9)</option><option value="mp4">MP4</option></select></label></div>')
+FOOT%'<a href="video-compress.html">Video Compress</a> &middot; <a href="extract-audio.html">Extract Audio</a>',
S(HK,FORM+'(function(){const ok=window.__vt.formats();[...$("fm").options].forEach(o=>{if(!ok.includes(o.value)){o.disabled=true;o.textContent+=" (not supported here)"}});if($("fm").selectedOptions[0].disabled){const f=[...$("fm").options].find(o=>!o.disabled);if(f)$("fm").value=f.value}})();$("go").addEventListener("click",()=>run({name:(n,t)=>base(n)+(/mp4/.test(t||"")?".mp4":".webm"),plan:v=>{const fm=FORMATS.find(f=>f[0]===$("fm").value);if(!fm||!MediaRecorder.isTypeSupported(fm[1]))throw new Error("This format is not supported by your browser");if(!(v.duration>0))throw new Error("The video has no duration");return{enc:{start:0,end:v.duration,w:even(v.videoWidth),h:even(v.videoHeight),audio:"mix",video:true,mimes:[fm[1]]},info:[["Format",$("fm").value]]}}}));'),
'Convert a video to WebM or MP4 when your browser supports it.')
emit('media','video-to-gif','Video to GIF','Turn a section of a video into an animated GIF, in your browser.','Media',
HEAD('Video to GIF','Pick a start time, length, frame rate and width. GIFs use a fixed 216-color palette, so colors are approximate. Frames are grabbed by seeking, not in real time.','<div class="row"><label>Start (s) <input type="number" id="s" value="0" min="0" step="0.1"></label> <label>Length (s) <input type="number" id="d" value="2" min="0.2" max="10" step="0.1"></label> <label>FPS <input type="number" id="fps" value="5" min="1" max="15"></label> <label>Width <input type="number" id="w" value="160" min="16" max="480"></label></div>').replace('<div class="row"><button id="go" type="button">Start</button> <progress id="pg" max="1" value="0"></progress></div>','<div class="row"><button id="go" type="button">Make GIF</button> <progress id="pg" max="1" value="0"></progress></div>').replace('<video id="pv" controls playsinline style="display:none;max-width:100%"></video>','<img id="gv" alt="GIF preview" style="display:none;max-width:100%"><video id="pv" style="display:none"></video>')
+FOOT%'<a href="video-frames.html">Video Frames</a> &middot; <a href="gif-maker.html">GIF Maker</a>',
S(HK,FORM+r"""$("go").addEventListener("click",async()=>{
 const f=$("f").files[0];if(!f){$("st").textContent="Choose a video file first";return}
 $("go").disabled=true;$("dlp").style.display="none";$("gv").style.display="none";$("res").innerHTML="";
 try{$("st").textContent="Reading the video...";const v=await load(f);
  const p=gifPlan(v.duration,v.videoWidth,v.videoHeight,parseFloat($("s").value),parseFloat($("d").value),parseInt($("fps").value,10),parseInt($("w").value,10));
  const cv=document.createElement("canvas");cv.width=p.w;cv.height=p.h;const g=cv.getContext("2d",{willReadFrequently:true});const frames=[];
  $("st").textContent="Grabbing frames...";
  for(let i=0;i<p.n;i++){const sk=once(v,"seeked");v.currentTime=p.times[i];await sk;g.drawImage(v,0,0,p.w,p.h);frames.push(g.getImageData(0,0,p.w,p.h).data);$("pg").value=(i+1)/p.n}
  $("st").textContent="Encoding...";const bytes=new Uint8Array(encodeGif(frames,p.w,p.h,p.dcs,true));
  const url=URL.createObjectURL(new Blob([bytes],{type:"image/gif"}));$("gv").src=url;$("gv").style.display="";$("dl").href=url;$("dl").download=base(f.name)+".gif";$("dlp").style.display="";
  $("res").innerHTML=[["Frames",p.n],["Picture",p.w+" x "+p.h],["Frame delay",p.dcs*10+" ms"],["Size",bytes.length+" bytes"]].map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
  $("st").textContent="Done"}
 catch(e){$("st").textContent=e&&e.message?e.message:"Could not make the GIF"}
 $("go").disabled=false});"""),
'Turn part of a video into an animated GIF, in your browser.')
register(ROWS);print("written",len(ROWS))
