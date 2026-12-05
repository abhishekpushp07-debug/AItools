import sys,re;sys.path.insert(0,'/tmp/pw/gen')
from common import *
src=open('/tmp/pw/gen/dev57_pages.py').read()
i=src.index('function parseWav');j=src.index('window.__wave')
DEC=src[i:j].replace('\\"','"')
BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Audio Spectrogram</h1>
<p class="mu">Plot how the frequencies in an audio file change over time and download the image as a PNG. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="audio/*" aria-label="Choose an audio file"></div>
<div class="row"><label>FFT size <select class="f" name="fft"><option>256</option><option selected>512</option><option>1024</option><option>2048</option></select></label><label>Hop (samples) <input class="f" name="hop" value="256" inputmode="decimal" autocomplete="off"></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="wcard" style="display:none"><canvas id="spec" width="900" height="300" style="width:100%;height:auto"></canvas>
<p><a id="dl" download="spectrogram.png">Download PNG</a></p></div>
<footer class="mu"><p>Related: <a href="audio-waveform.html">Audio Waveform</a> &middot; <a href="audio-inspector.html">Audio Inspector</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const OUT=[["frames","Frames"],["bins","Frequency bins"],["res","Frequency step"],["dur","Duration"]];
"""+DEC+r"""
function fft(re,im){const n=re.length;
 for(let i=1,j=0;i<n;i++){let bit=n>>1;for(;j&bit;bit>>=1)j^=bit;j^=bit;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
 for(let len=2;len<=n;len<<=1){const ang=-2*Math.PI/len;
  for(let i=0;i<n;i+=len)for(let k=0;k<len/2;k++){const wr=Math.cos(ang*k),wi=Math.sin(ang*k);
   const a=i+k,b=a+len/2;const xr=re[b]*wr-im[b]*wi,xi=re[b]*wi+im[b]*wr;
   re[b]=re[a]-xr;im[b]=im[a]-xi;re[a]+=xr;im[a]+=xi}}}
function plan(v){const N=Number(v.fft);if(![256,512,1024,2048].includes(N))throw new Error("FFT size must be 256, 512, 1024 or 2048");
 const hs=String(v.hop).trim();if(!/^\d{1,5}$/.test(hs))throw new Error("Hop must be a whole number of samples");
 const hop=Number(hs);if(hop<1||hop>N)throw new Error("Hop must be from 1 to the FFT size");
 const L=Number(v.len);if(!(L>=1))throw new Error("Choose an audio file");
 if(L<N)throw new Error("Audio is shorter than the FFT size");
 const frames=Math.floor((L-N)/hop)+1;if(frames>5000)throw new Error("Too many frames, increase the hop");
 return{N,hop,frames}}
function stft(chs,N,hop){const L=chs[0].length,nc=chs.length;const p=plan({fft:N,hop,len:L});
 const mono=new Float64Array(L);for(let i=0;i<L;i++){let s=0;for(let c=0;c<nc;c++)s+=chs[c][i];mono[i]=s/nc}
 const win=new Float64Array(N);for(let i=0;i<N;i++)win[i]=0.5-0.5*Math.cos(2*Math.PI*i/N);
 const out=[];
 for(let f=0;f<p.frames;f++){const re=new Float64Array(N),im=new Float64Array(N),o=f*hop;
  for(let i=0;i<N;i++)re[i]=mono[o+i]*win[i];
  fft(re,im);const m=[];for(let k=0;k<=N/2;k++)m.push(Math.hypot(re[k],im[k]));out.push(m)}
 return out}
function safe(chs,N,hop){try{return{mags:stft(chs,N,hop)}}catch(e){return{error:e.message}}}
window.__spec={stft:safe,plan:v=>{try{return plan(v)}catch(e){return{error:e.message}}}};
let cur=null;
function render(){if(!cur)return;const v={fft:document.querySelector('[name=fft]').value,hop:document.querySelector('[name=hop]').value,len:cur.len};
 let p;try{p=plan(v)}catch(e){$("st").textContent=e.message;$("res").innerHTML="";$("wcard").style.display="none";return}
 $("st").textContent="";
 const r=safe(cur.channels,p.N,p.hop);if(r.error){$("st").textContent=r.error;return}
 const mags=r.mags,bins=p.N/2+1;
 const o={frames:String(mags.length),bins:String(bins),res:(cur.sr/p.N).toFixed(2)+" Hz",dur:(cur.len/cur.sr).toFixed(2)+" s"};
 $("res").innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+o[k]+"</dd>").join("");
 const cv=$("spec"),g=cv.getContext("2d"),W=cv.width,H=cv.height;g.fillStyle="#000";g.fillRect(0,0,W,H);
 const img=g.getImageData(0,0,W,H);
 for(let x=0;x<W;x++){const fr=mags[Math.min(mags.length-1,Math.floor(x*mags.length/W))];
  for(let y=0;y<H;y++){const k=Math.min(bins-1,Math.floor((H-1-y)*bins/H));const db=20*Math.log10(fr[k]/p.N+1e-9);
   const t=Math.max(0,Math.min(1,(db+100)/100));const i=(y*W+x)*4;
   img.data[i]=Math.floor(255*Math.min(1,t*2));img.data[i+1]=Math.floor(255*Math.max(0,t*2-1));img.data[i+2]=Math.floor(120*t);img.data[i+3]=255}}
 g.putImageData(img,0,0);$("dl").href=cv.toDataURL("image/png");$("wcard").style.display=""}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const file=$("f").files[0];cur=null;$("res").innerHTML="";$("wcard").style.display="none";
 if(!file)return;if(file.size>50*1024*1024){$("st").textContent="Audio file must be at most 50 MB";return}
 $("st").textContent="Decoding...";const r=await decode(await file.arrayBuffer());
 if(r.error){$("st").textContent=r.error;return}
 cur=r;render()});
})();"""
h=head("Audio Spectrogram","Plot the frequencies of an audio file over time as a spectrogram image.","media/audio-spectrogram.html","Audio Spectrogram")
open(ROOT+'/media/audio-spectrogram.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
register([["media/audio-spectrogram.html","Audio Spectrogram","Media","Plot the frequencies of an audio file over time as a spectrogram image."]])
print("written")
