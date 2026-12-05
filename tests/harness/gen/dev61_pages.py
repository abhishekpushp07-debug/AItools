import sys,re;sys.path.insert(0,'/tmp/pw/gen')
from common import *
src=open('/tmp/pw/gen/dev57_pages.py').read()
i=src.index('function parseWav');j=src.index('window.__wave')
DEC=src[i:j].replace('\\"','"')
CORE=r"""
function resample(ch,f,n){const L=ch.length,o=new Array(n);
 for(let i=0;i<n;i++){const t=i*f,i0=Math.min(L-1,Math.floor(t)),i1=Math.min(L-1,i0+1),fr=t-i0;
  o[i]=ch[i0]+(ch[i1]-ch[i0])*fr}
 return o}
function enc(chs,sr,bits){const nc=chs.length,len=chs[0].length,bps=bits==="8"?1:bits==="16"?2:bits==="24"?3:4;
 const dl=len*nc*bps;if(dl>400000000)throw new Error("Result is too large");
 const flt=bits==="32f",hs=44,out=new Uint8Array(hs+dl+(dl&1)),v=new DataView(out.buffer);
 const w4=(o,s)=>{for(let k=0;k<4;k++)out[o+k]=s.charCodeAt(k)};
 w4(0,"RIFF");v.setUint32(4,36+dl+(dl&1),true);w4(8,"WAVE");w4(12,"fmt ");v.setUint32(16,16,true);
 v.setUint16(20,flt?3:1,true);v.setUint16(22,nc,true);v.setUint32(24,sr,true);v.setUint32(28,sr*nc*bps,true);
 v.setUint16(32,nc*bps,true);v.setUint16(34,bps*8,true);w4(36,"data");v.setUint32(40,dl,true);
 let p=hs;
 for(let i=0;i<len;i++)for(let c=0;c<nc;c++){let x=chs[c][i];
  if(flt){v.setFloat32(p,x,true)}
  else{x=Math.max(-1,Math.min(1,x));
   if(bits==="8")out[p]=Math.floor(x*127+0.5)+128;
   else if(bits==="16")v.setInt16(p,Math.floor(x*32767+0.5),true);
   else{const q=Math.floor(x*8388607+0.5);out[p]=q&255;out[p+1]=(q>>8)&255;out[p+2]=(q>>16)&255}}
  p+=bps}
 return out}
function bitsOk(b){if(!["8","16","24","32f"].includes(b))throw new Error("Bit depth must be 8, 16, 24 or 32f")}
function conv(chs,sr,o){bitsOk(String(o.bits));
 if(!chs||!chs.length||!chs[0].length)throw new Error("Choose an audio file");
 let c=chs,rate=sr;const rs=String(o.rate==null?"":o.rate).trim();
 if(rs!==""){if(!/^\d{4,6}$/.test(rs)||Number(rs)<3000||Number(rs)>192000)throw new Error("Sample rate must be a whole number from 3000 to 192000");rate=Number(rs)}
 if(o.mono&&c.length>1){const L=c[0].length,m=new Array(L);for(let i=0;i<L;i++){let s=0;for(let k=0;k<c.length;k++)s+=c[k][i];m[i]=s/c.length}c=[m]}
 if(rate!==sr){const f=sr/rate,n=Math.max(1,Math.floor(c[0].length*rate/sr+0.5));c=c.map(a=>resample(a,f,n))}
 return{bytes:enc(c,rate,String(o.bits)),rate,frames:c[0].length,ch:c.length}}
function pitch(chs,sr,o){bitsOk(String(o.bits));
 if(!chs||!chs.length||!chs[0].length)throw new Error("Choose an audio file");
 const ss=String(o.semi).trim();if(!/^-?\d{1,2}(\.\d{1,2})?$/.test(ss)||Math.abs(Number(ss))>12)throw new Error("Semitones must be a number from -12 to 12");
 const f=Math.pow(2,Number(ss)/12),n=Math.max(1,Math.floor(chs[0].length/f+0.5));
 return{bytes:enc(chs.map(a=>resample(a,f,n)),sr,String(o.bits)),rate:sr,frames:n,ch:chs.length}}
"""
def page(slug,title,h1,desc,controls,fn,hook,related,extra_get):
    BODY=f"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>{h1}</h1>
<p class="mu">{desc} Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="audio/*" aria-label="Choose an audio file"></div>
<div class="row">{controls}</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<p id="dlp" style="display:none"><a id="dl" download="{slug}.wav">Download WAV</a></p>
<footer class="mu"><p>Related: {related} &middot; <a href="../index.html">All tools</a></p></footer>
"""
    SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
"""+DEC+CORE+r"""
const run=(chs,sr,o)=>{try{const r=%s(chs,sr,o);return{bytes:Array.from(r.bytes),rate:r.rate,frames:r.frames,ch:r.ch}}catch(e){return{error:e.message}}};
window.%s={run:run};
let cur=null,url=null;
function render(){$("res").innerHTML="";$("dlp").style.display="none";if(!cur)return;
 const o=%s;let r;try{r=%s(cur.channels,cur.sr,o)}catch(e){$("st").textContent=e.message;return}
 $("st").textContent="";if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(new Blob([r.bytes],{type:"audio/wav"}));
 const rows=[["Channels",r.ch],["Sample rate",r.rate+" Hz"],["Frames",r.frames],["Duration",(r.frames/r.rate).toFixed(3)+" s"],["File size",r.bytes.length+" bytes"]];
 $("res").innerHTML=rows.map(([l,x],i)=>"<dt>"+l+"</dt><dd data-k=\""+i+"\">"+x+"</dd>").join("");
 $("dl").href=url;$("dlp").style.display=""}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const file=$("f").files[0];cur=null;$("res").innerHTML="";$("dlp").style.display="none";
 if(!file)return;if(file.size>50*1024*1024){$("st").textContent="Audio file must be at most 50 MB";return}
 $("st").textContent="Decoding...";const r=await decode(await file.arrayBuffer());
 if(r.error){$("st").textContent=r.error;return}
 cur=r;render()});
})();""" % (fn,hook,extra_get,fn)
    h=head(title,desc,f"media/{slug}.html",h1)
    open(ROOT+f'/media/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
BITS='<label>Bit depth <select class="f" name="bits"><option>8</option><option selected>16</option><option>24</option><option>32f</option></select></label>'
page('audio-converter','Audio Converter','Audio Converter','Convert any audio file to WAV: pick the bit depth, sample rate and mono or stereo.',
 BITS+'<label>Sample rate (Hz, blank keeps) <input class="f" name="rate" value="" inputmode="decimal" autocomplete="off"></label><label><input class="f" type="checkbox" name="mono"> Mix to mono</label>',
 'conv','__aconv','<a href="stereo-to-mono.html">Stereo to Mono</a> &middot; <a href="audio-inspector.html">Audio Inspector</a>',
 '{bits:document.querySelector("[name=bits]").value,rate:document.querySelector("[name=rate]").value,mono:document.querySelector("[name=mono]").checked}')
page('audio-pitch','Audio Pitch Shifter','Audio Pitch Shifter','Raise or lower the pitch by semitones. Speed changes with pitch, like a tape.',
 '<label>Semitones (-12 to 12) <input class="f" name="semi" value="2" inputmode="decimal" autocomplete="off"></label>'+BITS,
 'pitch','__apitch','<a href="audio-speed.html">Audio Speed</a> &middot; <a href="audio-volume.html">Audio Volume</a>',
 '{semi:document.querySelector("[name=semi]").value,bits:document.querySelector("[name=bits]").value}')
register([["media/audio-converter.html","Audio Converter","Media","Convert audio to WAV with chosen bit depth, sample rate and channels."],
["media/audio-pitch.html","Audio Pitch Shifter","Media","Shift audio pitch up or down by semitones and download a WAV."]])
print("written")
