import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
LIB=r'''
(function(){"use strict";
const $=id=>document.getElementById(id);
const E=m=>{throw new Error(m)};
function parseWav(u){if(u.length<12)return null;const dv=new DataView(u.buffer,u.byteOffset,u.byteLength);const tag=(o)=>String.fromCharCode(u[o],u[o+1],u[o+2],u[o+3]);
 if(tag(0)!=="RIFF"||tag(8)!=="WAVE")return null;let p=12,fmt=null,data=null;
 while(p+8<=u.length){const id=tag(p),sz=dv.getUint32(p+4,true);if(id==="fmt "&&p+24<=u.length)fmt={tag:dv.getUint16(p+8,true),ch:dv.getUint16(p+10,true),rate:dv.getUint32(p+12,true),bits:dv.getUint16(p+22,true)};
  if(id==="data"){data={s:p+8,n:Math.min(sz,u.length-(p+8))};break}p+=8+sz+(sz&1)}
 if(!fmt||!data||fmt.tag!==1||fmt.bits!==16||fmt.ch<1||fmt.ch>8||fmt.rate<1)return null;
 const frames=Math.floor(data.n/(2*fmt.ch)),d=new Int16Array(frames*fmt.ch);for(let i=0;i<d.length;i++)d[i]=dv.getInt16(data.s+2*i,true);return{ch:fmt.ch,rate:fmt.rate,frames,data:d}}
function encodeWav(a){const n=a.data.length,b=new Uint8Array(44+2*n),dv=new DataView(b.buffer);const w=(o,s)=>{for(let i=0;i<4;i++)b[o+i]=s.charCodeAt(i)};
 w(0,"RIFF");dv.setUint32(4,36+2*n,true);w(8,"WAVE");w(12,"fmt ");dv.setUint32(16,16,true);dv.setUint16(20,1,true);dv.setUint16(22,a.ch,true);dv.setUint32(24,a.rate,true);dv.setUint32(28,a.rate*a.ch*2,true);dv.setUint16(32,a.ch*2,true);dv.setUint16(34,16,true);w(36,"data");dv.setUint32(40,2*n,true);
 for(let i=0;i<n;i++)dv.setInt16(44+2*i,a.data[i],true);return b}
async function load(file){const u=new Uint8Array(await file.arrayBuffer());return await loadBytes(u)}
async function loadBytes(u){const w=parseWav(u);if(w)return w;
 const AC=window.AudioContext||window.webkitAudioContext;if(!AC)E("This browser cannot decode that file");const c=new AC();let b;try{b=await c.decodeAudioData(u.buffer.slice(u.byteOffset,u.byteOffset+u.byteLength))}catch(e){c.close();E("Could not decode this file as audio")}c.close();
 const ch=Math.min(b.numberOfChannels,8),fr=b.length,d=new Int16Array(fr*ch);for(let k=0;k<ch;k++){const x=b.getChannelData(k);for(let i=0;i<fr;i++){const v=Math.floor(x[i]*32767+0.5);d[i*ch+k]=v>32767?32767:v<-32768?-32768:v}}return{ch,rate:b.sampleRate,frames:fr,data:d}}
const cl=v=>v>32767?32767:v<-32768?-32768:v;
const rd=x=>Math.floor(x+0.5);
function mapAll(a,fn){const d=new Int16Array(a.data.length);for(let i=0;i<a.frames;i++){const g=fn(i);for(let k=0;k<a.ch;k++)d[i*a.ch+k]=cl(rd(a.data[i*a.ch+k]*g))}return{ch:a.ch,rate:a.rate,frames:a.frames,data:d}}
function num(x,lo,hi,nm){const v=Number(x);if(!Number.isFinite(v)||v<lo||v>hi)E(nm+" must be a number from "+lo+" to "+hi);return v}
const OPS={
 volume(A,p){const g=num(p.pct,0,1000,"Volume")/100;return mapAll(A[0],()=>g)},
 fade(A,p){const a=A[0],fi=num(p.fin,0,3600,"Fade in"),fo=num(p.fout,0,3600,"Fade out");const ni=Math.min(a.frames,Math.floor(fi*a.rate)),no=Math.min(a.frames,Math.floor(fo*a.rate));
  return mapAll(a,i=>{let g=1;if(i<ni)g*=i/ni;if(i>=a.frames-no)g*=(a.frames-1-i)/no;return g})},
 reverse(A){const a=A[0],d=new Int16Array(a.data.length);for(let i=0;i<a.frames;i++)for(let k=0;k<a.ch;k++)d[i*a.ch+k]=a.data[(a.frames-1-i)*a.ch+k];return{ch:a.ch,rate:a.rate,frames:a.frames,data:d}},
 mono(A){const a=A[0];if(a.ch===1)return a;const d=new Int16Array(a.frames);for(let i=0;i<a.frames;i++){let s=0;for(let k=0;k<a.ch;k++)s+=a.data[i*a.ch+k];d[i]=Math.floor(s/a.ch)}return{ch:1,rate:a.rate,frames:a.frames,data:d}},
 normalize(A,p){const a=A[0],t=num(p.pct,1,100,"Target peak");let pk=0;for(const v of a.data)pk=Math.max(pk,Math.abs(v));if(pk===0)E("The audio is silent, nothing to normalize");const g=(t/100*32767)/pk;return mapAll(a,()=>g)},
 speed(A,p){const a=A[0],f=num(p.factor,0.25,4,"Speed factor");const m=Math.floor(a.frames/f);if(m<1)E("The result would be empty");const d=new Int16Array(m*a.ch);
  for(let j=0;j<m;j++){const pos=j*f,i0=Math.floor(pos),fr=pos-i0,i1=Math.min(i0+1,a.frames-1);for(let k=0;k<a.ch;k++){const x=a.data[i0*a.ch+k],y=a.data[i1*a.ch+k];d[j*a.ch+k]=cl(rd(x+(y-x)*fr))}}return{ch:a.ch,rate:a.rate,frames:m,data:d}},
 silence(A,p){const a=A[0],thr=num(p.thr,0,50,"Threshold")/100*32768,mn=num(p.min,1,60000,"Minimum silence");const minF=Math.max(1,Math.ceil(mn*a.rate/1000));
  const sil=new Uint8Array(a.frames);for(let i=0;i<a.frames;i++){let m=0;for(let k=0;k<a.ch;k++)m=Math.max(m,Math.abs(a.data[i*a.ch+k]));sil[i]=m<=thr?1:0}
  const keep=new Uint8Array(a.frames).fill(1);let i=0;while(i<a.frames){if(!sil[i]){i++;continue}let j=i;while(j<a.frames&&sil[j])j++;if(j-i>=minF)for(let q=i;q<j;q++)keep[q]=0;i=j}
  let n=0;for(const k of keep)n+=k;if(!n)E("Everything is silent at this threshold");const d=new Int16Array(n*a.ch);let o=0;for(let q=0;q<a.frames;q++)if(keep[q]){for(let k=0;k<a.ch;k++)d[o++]=a.data[q*a.ch+k]}return{ch:a.ch,rate:a.rate,frames:n,data:d}},
 join(A){if(A.length<2)E("Choose two files");const a=A[0],b=A[1];if(a.ch!==b.ch||a.rate!==b.rate)E("Both files need the same channels and sample rate ("+a.ch+" ch, "+a.rate+" Hz vs "+b.ch+" ch, "+b.rate+" Hz)");const d=new Int16Array(a.data.length+b.data.length);d.set(a.data);d.set(b.data,a.data.length);return{ch:a.ch,rate:a.rate,frames:a.frames+b.frames,data:d}}
};
function info(a){let pk=0,ss=0;for(const v of a.data){pk=Math.max(pk,Math.abs(v));ss+=v*v}return{channels:a.ch,rate:a.rate,frames:a.frames,duration:a.frames/a.rate,peak:pk,peakpct:pk/32768*100,rms:a.data.length?Math.sqrt(ss/a.data.length):0}}
const b64=u=>{let s="";for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)};
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
window.__audio={kind:KIND,async run(kind,list,p){const A=[];for(const s of list)A.push(await loadBytes(unb64(s)));if(kind==="info")return info(A[0]);return b64(encodeWav(OPS[kind](A,p)))},last:0};
function params(){const p={};document.querySelectorAll(".p").forEach(e=>p[e.name]=e.value);return p}
let url=null;
$("go").addEventListener("click",async()=>{const st=$("st");st.textContent="Working...";$("dl").hidden=true;
 try{const files=[...document.querySelectorAll(".fi")].map(e=>e.files[0]);if(files.some(x=>!x))E(files.length>1?"Choose both files":"Choose a file first");const A=[];for(const f of files)A.push(await load(f));
  if(KIND==="info"){const r=info(A[0]);$("res").innerHTML=[["Channels",r.channels],["Sample rate",r.rate+" Hz"],["Frames",r.frames],["Duration",r.duration.toFixed(3)+" s"],["Peak",r.peak+" ("+r.peakpct.toFixed(2)+"% of full scale)"],["RMS",r.rms.toFixed(2)]].map(x=>"<dt>"+x[0]+"</dt><dd>"+x[1]+"</dd>").join("");st.textContent="";window.__audio.last=Date.now();return}
  const out=OPS[KIND](A,params());const bytes=encodeWav(out);if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(new Blob([bytes],{type:"audio/wav"}));
  const dl=$("dl");dl.href=url;dl.download=OUTNAME;dl.hidden=false;dl.textContent="Download "+OUTNAME;st.textContent=out.frames+" frames, "+out.ch+" ch, "+out.rate+" Hz, "+(out.frames/out.rate).toFixed(2)+" s";window.__audio.last=Date.now()}
 catch(e){st.textContent="Error: "+e.message}});
})();
'''
def P(n,l,d,step='any',lo='0'):return '<label>%s <input class="p" type="number" name="%s" value="%s" step="%s" min="%s"></label>'%(l,n,d,step,lo)
TOOLS=[
 ('audio-volume','Audio Volume Changer','volume','Make audio louder or quieter. Samples that go past full scale are clipped.',[P('pct','Volume %','150')],1,'volume.wav'),
 ('audio-fade','Audio Fade In and Out','fade','Add a linear fade in and fade out, in seconds.',[P('fin','Fade in (s)','1'),P('fout','Fade out (s)','1')],1,'faded.wav'),
 ('reverse-audio','Reverse Audio','reverse','Play a sound backwards.',[],1,'reversed.wav'),
 ('stereo-to-mono','Stereo to Mono Converter','mono','Mix every channel down to one mono channel.',[],1,'mono.wav'),
 ('normalize-audio','Normalize Audio','normalize','Scale the audio so its loudest sample reaches a target level.',[P('pct','Target peak % of full scale','100')],1,'normalized.wav'),
 ('audio-speed','Audio Speed Changer','speed','Speed audio up or slow it down by resampling. Pitch changes with speed.',[P('factor','Speed factor','1.5')],1,'speed.wav'),
 ('remove-silence','Remove Silence from Audio','silence','Cut out quiet gaps longer than a minimum length.',[P('thr','Silence threshold % of full scale','1'),P('min','Minimum silence (ms)','300')],1,'trimmed.wav'),
 ('audio-joiner','Audio Joiner','join','Join two audio files with the same sample rate and channels into one WAV.',[],2,'joined.wav'),
 ('audio-inspector','Audio Inspector','info','See channels, sample rate, duration, peak and RMS of an audio file.',[],1,'info'),
]
rows=[];meta=[]
for slug,name,kind,desc,ps,nf,outn in TOOLS:
    path='media/%s.html'%slug;h=head(name,desc,path,name)
    fi=''.join('<div class="row"><label>%s <input type="file" class="fi" accept="audio/*,.wav,.mp3,.m4a,.ogg,.flac,.aac,.opus"></label></div>'%('File %d'%(i+1) if nf>1 else 'Audio file') for i in range(nf))
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s 16-bit WAV files are read and written exactly. MP3, OGG, FLAC and M4A are decoded by your browser, and results are saved as WAV. Nothing is uploaded.</p>
%s
<div class="row">%s</div>
<div class="row"><button id="go">%s</button><a id="dl" hidden>Download</a><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),fi,''.join(ps),'Inspect' if kind=='info' else 'Make WAV',LIB.replace('KIND',json.dumps(kind),1) if False else ('const KIND=%s,OUTNAME=%s;'%(json.dumps(kind),json.dumps(outn)))+LIB)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Media',desc]);meta.append(['au','media/'+slug,kind,[p.split('name="')[1].split('"')[0] for p in ps],nf])
json.dump(meta,open('/tmp/pw/media3-pages.json','w'))
print(register(rows),'registered')
