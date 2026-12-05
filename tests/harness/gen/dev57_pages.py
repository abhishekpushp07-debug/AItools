import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

AW_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Audio Waveform</h1>
<p class="mu">See an audio file as a waveform image and download it as a PNG. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="audio/*" aria-label="Choose an audio file"></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="wcard" style="display:none"><canvas id="wave" width="900" height="240" style="width:100%;height:auto"></canvas>
<p><a id="dl" download="waveform.png">Download PNG</a></p></div>
<footer class="mu"><p>Related: <a href="audio-inspector.html">Audio Inspector</a> &middot; <a href="audio-trim-wav.html">Audio Trim and WAV Converter</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
AW_SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const OUT=[["dur","Duration"],["sr","Sample rate"],["ch","Channels"],["n","Samples"]];
function peaks(chs,buckets){const L=chs[0].length,out=[];
 for(let b=0;b<buckets;b++){const s=Math.floor(b*L/buckets),e=Math.floor((b+1)*L/buckets);
  if(s>=e){out.push([0,0]);continue}
  let mn=1,mx=-1;
  for(const c of chs)for(let i=s;i<e;i++){const v=c[i];if(v<mn)mn=v;if(v>mx)mx=v}
  out.push([mn,mx])}
 return out}
function parseWav(buf){try{
 const v=new DataView(buf.buffer||buf);const bl=buf.byteLength;
 if(bl<12||v.getUint32(0)!==0x52494646||v.getUint32(8)!==0x57415645)return null;
 let p=12,fmt=null,data=null;
 while(p+8<=bl){const id=v.getUint32(p),sz=v.getUint32(p+4,true);
  if(id===0x666d7420&&sz>=16)fmt={tag:v.getUint16(p+8,true),nc:v.getUint16(p+10,true),sr:v.getUint32(p+12,true),bits:v.getUint16(p+22,true)};
  else if(id===0x64617461){data=[p+8,Math.min(sz,bl-p-8)];break}
  p+=8+sz+(sz&1)}
 if(!fmt||!data||!(fmt.tag===1||fmt.tag===3)||fmt.nc<1||fmt.nc>8||!fmt.sr)return null;
 if(fmt.tag===3&&fmt.bits!==32)return null;
 if(fmt.tag===1&&![8,16,24,32].includes(fmt.bits))return null;
 const bps=fmt.bits/8,len=Math.floor(data[1]/(bps*fmt.nc)),chs=[];
 const rd=(o)=>{if(fmt.tag===3)return v.getFloat32(o,true);
  if(fmt.bits===8)return(v.getUint8(o)-128)/128;
  if(fmt.bits===16)return v.getInt16(o,true)/32768;
  if(fmt.bits===32)return v.getInt32(o,true)/2147483648;
  let x=v.getUint8(o)|v.getUint8(o+1)<<8|v.getUint8(o+2)<<16;if(x>=8388608)x-=16777216;return x/8388608};
 for(let c=0;c<fmt.nc;c++){const a=[];for(let i=0;i<len;i++)a.push(rd(data[0]+(i*fmt.nc+c)*bps));chs.push(a)}
 return{sr:fmt.sr,ch:fmt.nc,len,channels:chs}}catch(e){return null}}
async function decode(buf){const w=parseWav(buf);if(w)return w;
 const AC=window.AudioContext||window.webkitAudioContext;
 if(!AC)return{error:"Could not decode that audio file"};
 const ctx=new AC();
 try{const ab=await ctx.decodeAudioData(buf.slice(0));
  const chs=[];for(let c=0;c<ab.numberOfChannels;c++)chs.push(Array.from(ab.getChannelData(c)));
  return{sr:ab.sampleRate,ch:ab.numberOfChannels,len:ab.length,channels:chs}}
 catch(e){return{error:"Could not decode that audio file"}}
 finally{if(ctx.close)ctx.close()}}
window.__wave={peaks,decode};
function draw(cv,pk){const g=cv.getContext("2d");const W=cv.width,H=cv.height,mid=H/2,amp=H/2-6;
 g.fillStyle="#181b22";g.fillRect(0,0,W,H);
 g.strokeStyle="#2a2f3b";g.beginPath();g.moveTo(0,mid);g.lineTo(W,mid);g.stroke();
 g.fillStyle="#7c5cff";
 for(let x=0;x<W;x++){const b=Math.min(pk.length-1,Math.floor(x*pk.length/W));const mn=pk[b][0],mx=pk[b][1];
  const y0=mid-mx*amp,y1=mid-mn*amp;g.fillRect(x,y0,1,Math.max(1,y1-y0))}}
$("f").addEventListener("change",async()=>{const file=$("f").files[0];
 $("res").innerHTML="";$("wcard").style.display="none";
 if(!file)return;
 if(file.size>50*1024*1024){$("st").textContent="Audio file must be at most 50 MB";return}
 $("st").textContent="Decoding...";
 const r=await decode(await file.arrayBuffer());
 if(r.error){$("st").textContent=r.error;return}
 $("st").textContent="";
 const o={dur:(r.len/r.sr).toFixed(2)+" s",sr:r.sr+" Hz",ch:String(r.ch),n:String(r.len)};
 $("res").innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+o[k]+"</dd>").join("");
 const cv=$("wave");draw(cv,peaks(r.channels,cv.width));
 $("dl").href=cv.toDataURL("image/png");$("wcard").style.display=""});
})();"""
h=head("Audio Waveform","Visualize an audio file as a waveform image and download it as a PNG.","media/audio-waveform.html","Audio Waveform")
open(ROOT+'/media/audio-waveform.html','w').write(h.split('<main>')[0]+'<main>'+AW_BODY+'</main>\n<script>'+AW_SCRIPT+'</script></body></html>')
register([["media/audio-waveform.html","Audio Waveform","Media","Visualize an audio file as a waveform image and download it as a PNG."]])
print("written")
