import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ROWS=[]
def emit(folder,slug,title,desc,cat,body,script,regdesc):
    h=head(title,desc,f"{folder}/{slug}.html",title)
    open(ROOT+f'/{folder}/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+body+'</main>\n<script>'+script+'</script></body></html>')
    ROWS.append([f"{folder}/{slug}.html",title,cat,regdesc])
FOOT='<footer class="mu"><p>Related: %s &middot; <a href="../index.html">All tools</a></p></footer>'
emit('media','voice-recorder','Voice Recorder','Record audio from your microphone and download it.','Media',
"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Voice Recorder</h1>
<p class="mu">Record from your microphone and download the file. The recording stays in your browser; nothing is uploaded.</p>
<div class="row"><button id="start" type="button">Start recording</button> <button id="stop" type="button" disabled>Stop</button></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<p id="tm" aria-live="off">0.0 s</p>
<audio id="au" controls style="display:none;width:100%"></audio>
<dl id="res"></dl>
<p id="dlp" style="display:none"><a id="dl">Download recording</a></p>
"""+FOOT%'<a href="audio-inspector.html">Audio Inspector</a> &middot; <a href="audio-converter.html">Audio Converter</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
const TYPES=["audio/webm;codecs=opus","audio/webm","audio/ogg;codecs=opus","audio/mp4"];
function errMsg(n){if(n==="NotAllowedError"||n==="SecurityError")return"Microphone access was denied";
 if(n==="NotFoundError"||n==="OverconstrainedError")return"No microphone was found";
 if(n==="NotReadableError"||n==="AbortError")return"The microphone is in use by another app";return"Could not start the microphone"}
function ext(m){return /ogg/.test(m)?"ogg":/mp4/.test(m)?"m4a":"webm"}
window.__vr={err:errMsg,ext};
let rec=null,stream=null,chunks=[],t0=0,tick=null,url=null;
function setBtn(r){$("start").disabled=r;$("stop").disabled=!r}
$("start").addEventListener("click",async()=>{
 if(!window.MediaRecorder||!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){$("st").textContent="This browser cannot record audio";return}
 $("st").textContent="Waiting for the microphone...";
 try{stream=await navigator.mediaDevices.getUserMedia({audio:true})}catch(e){$("st").textContent=errMsg(e&&e.name);return}
 const mime=TYPES.find(t=>MediaRecorder.isTypeSupported(t))||"";chunks=[];
 try{rec=mime?new MediaRecorder(stream,{mimeType:mime}):new MediaRecorder(stream)}catch(e){stream.getTracks().forEach(t=>t.stop());$("st").textContent="Could not start the microphone";return}
 rec.ondataavailable=e=>{if(e.data&&e.data.size)chunks.push(e.data)};
 rec.onstop=()=>{clearInterval(tick);stream.getTracks().forEach(t=>t.stop());const secs=(Date.now()-t0)/1000;
  const type=rec.mimeType||mime||"audio/webm";const blob=new Blob(chunks,{type});if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob);
  $("au").src=url;$("au").style.display="";$("dl").href=url;$("dl").download="recording."+ext(type);$("dlp").style.display="";
  $("res").innerHTML=[["Duration",secs.toFixed(1)+" s"],["Size",blob.size+" bytes"],["Format",type]].map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
  $("st").textContent="Recording ready";setBtn(false)};
 $("res").innerHTML="";$("dlp").style.display="none";$("au").style.display="none";
 t0=Date.now();rec.start(250);setBtn(true);$("st").textContent="Recording...";
 tick=setInterval(()=>{$("tm").textContent=((Date.now()-t0)/1000).toFixed(1)+" s"},100)});
$("stop").addEventListener("click",()=>{if(rec&&rec.state!=="inactive")rec.stop()});
})();""","Record audio from your microphone and download it.")
emit('images','webcam-photo','Webcam Photo','Take a photo with your webcam and download it as a PNG.','Images',
"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Webcam Photo</h1>
<p class="mu">Take a photo with your camera and download a PNG. The photo stays in your browser; nothing is uploaded.</p>
<div class="row"><button id="start" type="button">Start camera</button> <button id="snap" type="button" disabled>Take photo</button> <button id="stop" type="button" disabled>Stop camera</button> <label><input type="checkbox" id="mir"> Mirror</label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<video id="vd" autoplay muted playsinline style="display:none;max-width:100%"></video>
<canvas id="cv" style="display:none;max-width:100%;height:auto"></canvas>
<dl id="res"></dl>
<p id="dlp" style="display:none"><a id="dl" download="webcam-photo.png">Download PNG</a></p>
"""+FOOT%'<a href="image-crop.html">Image Crop</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
function errMsg(n){if(n==="NotAllowedError"||n==="SecurityError")return"Camera access was denied";
 if(n==="NotFoundError"||n==="OverconstrainedError")return"No camera was found";
 if(n==="NotReadableError"||n==="AbortError")return"The camera is in use by another app";return"Could not start the camera"}
function flip(w,h,px){if(!(Number.isInteger(w)&&Number.isInteger(h)&&w>=1&&h>=1))throw new Error("Image is empty");
 if(!px||px.length!==w*h*4)throw new Error("Image data does not match its size");
 const o=new Uint8ClampedArray(px.length);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const a=(y*w+x)*4,b=(y*w+(w-1-x))*4;o[b]=px[a];o[b+1]=px[a+1];o[b+2]=px[a+2];o[b+3]=px[a+3]}return o}
window.__wc={err:errMsg,flip:(w,h,px)=>{try{return{out:Array.from(flip(w,h,px))}}catch(e){return{error:e.message}}}};
let stream=null,url=null;
function setBtn(on){$("start").disabled=on;$("snap").disabled=!on;$("stop").disabled=!on}
function stop(){if(stream)stream.getTracks().forEach(t=>t.stop());stream=null;$("vd").srcObject=null;$("vd").style.display="none";setBtn(false)}
$("start").addEventListener("click",async()=>{
 if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){$("st").textContent="This browser cannot use a camera";return}
 $("st").textContent="Waiting for the camera...";
 try{stream=await navigator.mediaDevices.getUserMedia({video:true})}catch(e){$("st").textContent=errMsg(e&&e.name);return}
 const v=$("vd");v.srcObject=stream;v.style.display="";try{await v.play()}catch(e){}
 setBtn(true);$("st").textContent="Camera on"});
$("stop").addEventListener("click",()=>{stop();$("st").textContent="Camera off"});
$("snap").addEventListener("click",()=>{const v=$("vd");if(!v.videoWidth){$("st").textContent="The camera is not ready yet";return}
 const cv=$("cv");cv.width=v.videoWidth;cv.height=v.videoHeight;const g=cv.getContext("2d",{willReadFrequently:true});g.drawImage(v,0,0);
 if($("mir").checked){const im=g.getImageData(0,0,cv.width,cv.height);g.putImageData(new ImageData(flip(cv.width,cv.height,im.data),cv.width,cv.height),0,0)}
 cv.style.display="";$("res").innerHTML="<dt>Size</dt><dd data-k=\"0\">"+cv.width+" x "+cv.height+"</dd>";
 cv.toBlob(b=>{if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(b);$("dl").href=url;$("dlp").style.display="";$("st").textContent="Photo ready"},"image/png")});
window.addEventListener("pagehide",stop);
})();""","Take a photo with your webcam and download a PNG.")
register(ROWS);print("written",len(ROWS))
