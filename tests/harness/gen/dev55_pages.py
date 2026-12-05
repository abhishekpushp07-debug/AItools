import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

GM_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>GIF Maker</h1>
<p class="mu">Turn a set of images into an animated GIF. All frames must be the same size. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="image/*" multiple aria-label="Choose frame images"></div>
<div class="row"><label>Frame delay (ms) <input class="f" name="delay" value="500" inputmode="decimal" autocomplete="off"></label><label>Loop <select class="f" name="loop"><option value="yes" selected>Yes</option><option value="no">No</option></select></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<p id="dlrow" style="display:none"><a id="dl" download="animation.gif">Download GIF</a></p>
<footer class="mu"><p>Related: <a href="video-frames.html">Video Frames</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
GM_SCRIPT=r"""(function(){"use strict";const KIND="gifplan";const OUT=[["frames","Frames"],["dims","Frame size"],["delay","Delay (cs)"],["loop","Loops"]];const $=id=>document.getElementById(id);
const E=m=>({error:m});
function plan(v){const n=Number(v.count);if(!(n>=1))throw new Error("Choose at least one frame image");if(n>50)throw new Error("Up to 50 frames");
 const w=Number(v.width),h=Number(v.height);if(!(w>0&&h>0))throw new Error("Could not read frame size");
 if(w>2000||h>2000)throw new Error("Frames must be at most 2000 x 2000");
 if(String(v.dimsok)==="no")throw new Error("All frames must be the same size");
 const dm=String(v.delay).trim();if(!/^\d{1,5}$/.test(dm))throw new Error("Delay must be a whole number of milliseconds");
 const dms=Number(dm);if(dms<20||dms>60000)throw new Error("Delay must be from 20 to 60000 ms");
 const dcs=Math.round(dms/10);const loop=String(v.loop)!=="no";
 return{frames:n,dims:w+" \u00d7 "+h,delay:dcs,loop:loop?"Forever":"Once"}}
function compute(kind,v){if(kind!=="gifplan")return E("Unknown kind");try{return plan(v)}catch(e){return E(e.message)}}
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
  else{put(prev,width);dict.set(key,next++);if(next===(1<<width)&&width<12)width++;if(next===4096)flush();prev=k}}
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
window.__gif={encode:(frames,w,h,dcs,loop)=>encodeGif(frames,w,h,dcs,loop),qidx,plan:(v)=>{try{return plan(v)}catch(e){return E(e.message)}}};
function vals(){const v={count:frames.length};if(frames.length){const w0=frames[0].width,h0=frames[0].height;v.width=w0;v.height=h0;v.dimsok=frames.every(f=>f.width===w0&&f.height===h0)?"yes":"no"}
 document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
let frames=[];
function render(){const o=$("res");if(!frames.length){o.innerHTML="";return}const r=compute("gifplan",vals());
 if(r.error){o.innerHTML="";$("st").textContent=r.error;$("dlrow").style.display="none";return}
 $("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+r[k]+"</dd>").join("");
 const w=frames[0].width,h=frames[0].height;
 const pix=frames.map(fr=>{const cv=document.createElement("canvas");cv.width=w;cv.height=h;const g=cv.getContext("2d");g.drawImage(fr,0,0);return g.getImageData(0,0,w,h).data});
 const bytes=window.__gif.encode(pix,w,h,r.delay,String(vals().loop)!=="no");
 const blob=new Blob([new Uint8Array(bytes)],{type:"image/gif"});$("dl").href=URL.createObjectURL(blob);$("dlrow").style.display=""}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const files=Array.from($("f").files);frames=[];let bad=false;
 for(const file of files){const el=await new Promise(res=>{const i=new Image();i.onload=()=>res(i);i.onerror=()=>res(null);i.src=URL.createObjectURL(file)});
  if(!el){bad=true;break}frames.push(el)}
 if(bad){frames=[];$("res").innerHTML="";$("st").textContent="One of those files is not an image";return}
 render()})})();"""
h=head("GIF Maker","Turn a set of same-size images into an animated GIF, with frame delay and looping.","media/gif-maker.html","GIF Maker")
open(ROOT+'/media/gif-maker.html','w').write(h.split('<main>')[0]+'<main>'+GM_BODY+'</main>\n<script>'+GM_SCRIPT+'</script></body></html>')
register([["media/gif-maker.html","GIF Maker","Media","Turn a set of same-size images into an animated GIF, with frame delay and looping."]])
print("written")
