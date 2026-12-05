import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ROWS=[]
def emit(folder,slug,title,desc,cat,body,script,regdesc):
    h=head(title,desc,f"{folder}/{slug}.html",title)
    open(ROOT+f'/{folder}/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+body+'</main>\n<script>'+script+'</script></body></html>')
    ROWS.append([f"{folder}/{slug}.html",title,cat,regdesc])
FOOT='<footer class="mu"><p>Related: %s &middot; <a href="../index.html">All tools</a></p></footer>'
def page(slug,title,h1,intro,startlabel,audiolabel,unsupported,errs,getter,rel,regdesc):
    body=f"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>{h1}</h1>
<p class="mu">{intro} The recording stays in your browser; nothing is uploaded.</p>
<div class="row"><button id="start" type="button">{startlabel}</button> <button id="stop" type="button" disabled>Stop</button> <label><input type="checkbox" id="aud"> {audiolabel}</label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<p id="tm" aria-live="off">0.0 s</p>
<video id="pv" controls muted playsinline style="display:none;max-width:100%"></video>
<dl id="res"></dl>
<p id="dlp" style="display:none"><a id="dl">Download recording</a></p>
"""+FOOT%rel
    E=",".join(f'"{k}":"{v}"' for k,v in errs.items())
    script=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const TA=["video/webm;codecs=vp9,opus","video/webm;codecs=vp8,opus","video/webm","video/mp4"],TV=["video/webm;codecs=vp9","video/webm;codecs=vp8","video/webm","video/mp4"];
const EM={%s};
function errMsg(n){return EM[n]||EM[""]}
function ext(m){return /mp4/.test(m)?"mp4":"webm"}
window.__vrec={err:errMsg,ext};
let rec=null,stream=null,chunks=[],t0=0,tick=null,url=null,res="";
function setBtn(r){$("start").disabled=r;$("stop").disabled=!r}
function finish(){if(!rec||rec.state==="inactive")return;rec.stop()}
$("start").addEventListener("click",async()=>{
 if(!window.MediaRecorder||!navigator.mediaDevices||!navigator.mediaDevices.%s){$("st").textContent="%s";return}
 $("st").textContent="Waiting for permission...";
 try{stream=await %s}catch(e){$("st").textContent=errMsg(e&&e.name);return}
 const mime=(stream.getAudioTracks().length?TA:TV).find(t=>MediaRecorder.isTypeSupported(t))||"";chunks=[];
 try{rec=mime?new MediaRecorder(stream,{mimeType:mime}):new MediaRecorder(stream)}catch(e){stream.getTracks().forEach(t=>t.stop());$("st").textContent=errMsg("");return}
 const vt=stream.getVideoTracks()[0];const s=vt&&vt.getSettings?vt.getSettings():{};res=s.width&&s.height?s.width+" x "+s.height:"unknown";
 rec.ondataavailable=e=>{if(e.data&&e.data.size)chunks.push(e.data)};
 rec.onstop=()=>{clearInterval(tick);stream.getTracks().forEach(t=>t.stop());const secs=(Date.now()-t0)/1000;
  const type=rec.mimeType||mime||"video/webm";const blob=new Blob(chunks,{type});if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob);
  $("pv").src=url;$("pv").style.display="";$("dl").href=url;$("dl").download="%s."+ext(type);$("dlp").style.display="";
  $("res").innerHTML=[["Duration",secs.toFixed(1)+" s"],["Size",blob.size+" bytes"],["Format",type],["Resolution",res]].map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
  $("st").textContent="Recording ready";setBtn(false)};
 vt&&vt.addEventListener("ended",finish);
 $("res").innerHTML="";$("dlp").style.display="none";$("pv").style.display="none";
 t0=Date.now();rec.start(250);setBtn(true);$("st").textContent="Recording...";
 tick=setInterval(()=>{$("tm").textContent=((Date.now()-t0)/1000).toFixed(1)+" s"},100)});
$("stop").addEventListener("click",finish);
})();""" % (E,getter[0],unsupported,getter[1],slug)
    emit('media',slug,title,regdesc,'Media',body,script,regdesc)
CAM={"NotAllowedError":"Camera or microphone access was denied","SecurityError":"Camera or microphone access was denied","NotFoundError":"No camera was found","OverconstrainedError":"No camera was found","NotReadableError":"The camera is in use by another app","AbortError":"The camera is in use by another app","":"Could not start the camera"}
SCR={"NotAllowedError":"Screen sharing was cancelled or denied","SecurityError":"Screen sharing was cancelled or denied","NotFoundError":"No screen source was found","NotReadableError":"The screen could not be captured","AbortError":"The screen could not be captured","":"Could not start screen recording"}
page('webcam-recorder','Webcam Recorder','Webcam Recorder','Record video from your camera, with optional sound.','Start recording','Include microphone','This browser cannot record video',CAM,
 ('getUserMedia','navigator.mediaDevices.getUserMedia({video:true,audio:$("aud").checked})'),'<a href="../images/webcam-photo.html">Webcam Photo</a> &middot; <a href="voice-recorder.html">Voice Recorder</a>','Record video from your webcam and download it.')
page('screen-recorder','Screen Recorder','Screen Recorder','Record your screen, a window or a tab, with optional sound.','Start recording','Include audio','This browser cannot record the screen',SCR,
 ('getDisplayMedia','navigator.mediaDevices.getDisplayMedia({video:true,audio:$("aud").checked})'),'<a href="webcam-recorder.html">Webcam Recorder</a> &middot; <a href="voice-recorder.html">Voice Recorder</a>','Record your screen and download it.')
register(ROWS);print("written",len(ROWS))
