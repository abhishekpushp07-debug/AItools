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
 rec.start(250);await v.play();
 await new Promise(ok=>{const tick=()=>{if(g)g.drawImage(v,0,0,o.cv.width,o.cv.height);if(o.onp)o.onp(Math.min(1,(v.currentTime-o.start)/(o.end-o.start)));
  if(v.currentTime>=o.end||v.ended){ok();return}requestAnimationFrame(tick)};tick()});
 v.pause();rec.stop();await done;stream.getTracks().forEach(t=>t.stop());if(actx)actx.close();
 return{blob:new Blob(chunks,{type:rec.mimeType||mime||(o.video?"video/webm":"audio/webm")}),type:rec.mimeType||mime}}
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
# trim
emit('media','video-trim','Video Trim','Cut a clip out of a video between a start and end time, in your browser.','Media',
HEAD('Video Trim','Pick a start and end time to keep.','<div class="row"><label>Start (seconds) <input type="number" id="s" value="0" min="0" step="0.1"></label> <label>End (seconds) <input type="number" id="e" value="5" min="0" step="0.1"></label></div>')
+FOOT%'<a href="video-inspector.html">Video Inspector</a> &middot; <a href="video-frames.html">Video Frames</a>',
S('window.__vt={dims,range};','$("go").addEventListener("click",()=>run({name:n=>base(n)+"-trim.webm",plan:v=>{const s=parseFloat($("s").value),e=parseFloat($("e").value);const len=range(v.duration,s,e);return{enc:{start:s,end:e,w:v.videoWidth,h:v.videoHeight,audio:"mix",video:true},info:[["Length",len+" s"],["Picture",v.videoWidth+" x "+v.videoHeight]]}}}));'),
'Cut a clip from a video between two times, in your browser.')
emit('media','video-resize','Video Resize','Change the width and height of a video, in your browser.','Media',
HEAD('Video Resize','Set a new width and height.','<div class="row"><label>Width <input type="number" id="w" value="160" min="16" max="4096"></label> <label>Height <input type="number" id="h" value="120" min="16" max="4096"></label> <label><input type="checkbox" id="k" checked> Keep aspect ratio (height is calculated)</label></div>')
+FOOT%'<a href="video-trim.html">Video Trim</a> &middot; <a href="video-inspector.html">Video Inspector</a>',
S('window.__vt={dims,range};','$("go").addEventListener("click",()=>run({name:n=>base(n)+"-resized.webm",plan:v=>{const d=dims(v.videoWidth,v.videoHeight,parseInt($("w").value,10),parseInt($("h").value,10),$("k").checked);return{enc:{start:0,end:v.duration,w:d.w,h:d.h,audio:"mix",video:true},info:[["Picture",d.w+" x "+d.h]]}}}));'),
'Resize a video to a new width and height, in your browser.')
emit('media','mute-video','Mute Video','Remove the sound from a video, in your browser.','Media',
HEAD('Mute Video','Remove the audio track and keep the picture.','')
+FOOT%'<a href="video-trim.html">Video Trim</a> &middot; <a href="extract-audio.html">Extract Audio</a>',
S('window.__vt={dims,range};','$("go").addEventListener("click",()=>run({name:n=>base(n)+"-muted.webm",plan:v=>{if(!(v.duration>0))throw new Error("The video has no duration");return{enc:{start:0,end:v.duration,w:even(v.videoWidth),h:even(v.videoHeight),audio:"none",video:true},info:[["Picture",even(v.videoWidth)+" x "+even(v.videoHeight)]]}}}));'),
'Remove the audio track from a video, in your browser.')
emit('media','extract-audio','Extract Audio','Save the sound from a video as an audio file, in your browser.','Media',
HEAD('Extract Audio','Save only the sound from a video.','')
+FOOT%'<a href="mute-video.html">Mute Video</a> &middot; <a href="audio-converter.html">Audio Converter</a>',
S('window.__vt={dims,range};','$("go").addEventListener("click",()=>run({name:n=>base(n)+".webm",plan:v=>{if(!(v.duration>0))throw new Error("The video has no duration");return{enc:{start:0,end:v.duration,w:0,h:0,audio:"mix",video:false},info:[["Length",(Math.floor(v.duration*10+0.5)/10)+" s"]]}}}));'),
'Extract the sound of a video as an audio file, in your browser.')
register(ROWS);print("written",len(ROWS))
