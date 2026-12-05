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
 const T=o.video?(hasA?["video/webm;codecs=vp8,opus","video/webm"]:["video/webm;codecs=vp8","video/webm"]):["audio/webm;codecs=opus","audio/webm"];
 const mime=T.find(t=>MediaRecorder.isTypeSupported(t))||"";
 const rec=mime?new MediaRecorder(stream,{mimeType:mime}):new MediaRecorder(stream);const chunks=[];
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
  $("dl").href=url;$("dl").download=opts.name(f.name);$("dlp").style.display="";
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
def S(hook,body):return '(function(){"use strict";'+ENGINE+body+hook+'})();'

HK='window.__vt={cropRect,rotDims,rate};'
emit('media','video-crop','Video Crop','Crop a video to a rectangle, in your browser.','Media',
HEAD('Video Crop','Enter the left, top, width and height of the area to keep, in pixels.','<div class="row"><label>Left <input type="number" id="x" value="0" min="0"></label> <label>Top <input type="number" id="y" value="0" min="0"></label> <label>Width <input type="number" id="w" value="160" min="16"></label> <label>Height <input type="number" id="h" value="120" min="16"></label></div>')
+FOOT%'<a href="video-resize.html">Video Resize</a> &middot; <a href="video-rotate.html">Video Rotate</a>',
S(HK,'$("go").addEventListener("click",()=>run({name:n=>base(n)+"-crop.webm",plan:v=>{const c=cropRect(v.videoWidth,v.videoHeight,parseInt($("x").value,10),parseInt($("y").value,10),parseInt($("w").value,10),parseInt($("h").value,10));return{enc:{start:0,end:v.duration,w:c.w,h:c.h,audio:"mix",video:true,draw:(g,vv,cv)=>g.drawImage(vv,c.x,c.y,c.w,c.h,0,0,c.w,c.h)},info:[["Picture",c.w+" x "+c.h]]}}}));'),
'Crop a video to a rectangle, in your browser.')
emit('media','video-rotate','Video Rotate','Rotate a video by 90, 180 or 270 degrees, in your browser.','Media',
HEAD('Video Rotate','Turn the video clockwise.','<div class="row"><label>Rotate clockwise <select id="r"><option value="90">90 degrees</option><option value="180">180 degrees</option><option value="270">270 degrees</option></select></label></div>')
+FOOT%'<a href="video-crop.html">Video Crop</a> &middot; <a href="video-resize.html">Video Resize</a>',
S(HK,'$("go").addEventListener("click",()=>run({name:n=>base(n)+"-rotated.webm",plan:v=>{const d=parseInt($("r").value,10);const o=rotDims(v.videoWidth,v.videoHeight,d);const sw=v.videoWidth,sh=v.videoHeight;return{enc:{start:0,end:v.duration,w:o.w,h:o.h,audio:"mix",video:true,draw:(g,vv,cv)=>{g.save();g.translate(cv.width/2,cv.height/2);g.rotate(d*Math.PI/180);g.drawImage(vv,-sw/2,-sh/2,sw,sh);g.restore()}},info:[["Picture",o.w+" x "+o.h]]}}}));'),
'Rotate a video by 90, 180 or 270 degrees, in your browser.')
emit('media','video-speed','Video Speed','Make a video faster or slower, in your browser.','Media',
HEAD('Video Speed','Speed is a multiplier: 2 plays twice as fast, 0.5 plays at half speed. The sound keeps its pitch.','<div class="row"><label>Speed <input type="number" id="r" value="2" min="0.25" max="4" step="0.05"></label></div>')
+FOOT%'<a href="video-trim.html">Video Trim</a> &middot; <a href="audio-speed.html">Audio Speed</a>',
S(HK,'$("go").addEventListener("click",()=>run({name:n=>base(n)+"-speed.webm",plan:v=>{const r=rate(parseFloat($("r").value));if(!(v.duration>0))throw new Error("The video has no duration");const w=even(v.videoWidth),h=even(v.videoHeight);return{enc:{start:0,end:v.duration,w,h,audio:"mix",video:true,rate:r},info:[["Speed",r+"x"],["Expected length",(Math.floor(v.duration/r*10+0.5)/10)+" s"]]}}}));'),
'Speed a video up or slow it down, in your browser.')
register(ROWS);print("written",len(ROWS))
